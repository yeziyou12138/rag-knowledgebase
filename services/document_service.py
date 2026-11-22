import os
import re
import time
import pymupdf
from fastapi import HTTPException, UploadFile
from services.embedding_service import get_embedding
from config import UPLOAD_DIR
from repositories import document_repo, chunk_repo

def split_by_length(text: str, chunk_size: int = 200, overlap: int = 40) -> list[str]:
    """策略一：按字数硬切，相邻块重叠 overlap 个字。"""
    text = text.strip()
    if not text:
        return []
    if overlap >= chunk_size:
        raise ValueError("overlap must be less than chunk_size")
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunks.append(text[start:end])
        if end == n:          # 已经切到末尾，收工
            break
        start += chunk_size - overlap
    return chunks


def split_by_sentence(text: str, chunk_size: int = 200) -> list[str]:
    """策略二：优先在句子边界断开；单句本身超长时退化成硬切。"""
    text = text.strip()
    if not text:
        return []
    sentences = re.split(r"(?<=[。！？\n])", text)
    chunks = []
    current = ""
    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        sep = " " if current and current[-1] not in "。！？" else ""
        candidate = current + sep + sent
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            # current 为空说明第一句就塞不进，空串不能进 chunks
            if current:
                chunks.append(current)
            current = sent
            # 这一句自己就超过 chunk_size（PDF 无标点的长段），只能硬切到不超长为止
            while len(current) > chunk_size:
                chunks.append(current[:chunk_size])
                current = current[chunk_size:]
    if current:
        chunks.append(current)
    return chunks

# 允许上传的文件扩展名（小写）
ALLOWED_EXTENSIONS = {"txt", "md", "pdf"}
def parse_text(file_type: str, file_path: str) -> str:
    """按类型把文件读成纯文本。"""
    if file_type in ("txt", "md"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    if file_type == "pdf":
        doc = pymupdf.open(file_path)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text
    return ""


async def upload_document(kb_id: int, file: UploadFile) -> dict:
    """接收上传文件：校验类型、保存到 uploads 目录、元数据入库，返回文档 id。"""
    # 1. 取出原始文件名，先判断前端到底有没有选文件
    filename = file.filename
    if not filename:
        raise HTTPException(status_code=400, detail="未选择文件")

    # 2. 取扩展名并转小写，校验是否在白名单内
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型 .{ext}，仅支持 txt/md/pdf")

    # 3. 确保 uploads 目录存在（第一次运行时目录可能还没创建）
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # 4. 生成不重复的磁盘文件名：时间戳 + 原文件名，避免同名互相覆盖
    stored_name = f"{int(time.time())}_{filename}"
    file_path = os.path.join(UPLOAD_DIR, stored_name)

    # 5. 读取上传文件的字节内容，以二进制方式写入磁盘
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    # 先把文档元数据写进 documents 表并拿到 doc_id，后续 chunks 行要用它关联
    doc_id = document_repo.create_document(
        kb_id=kb_id, filename=filename, stored_name=stored_name,
        file_type=ext, file_path=file_path,
    )

    text = parse_text(ext, file_path)
    chunk_texts = split_by_sentence(text)

    # 逐块转向量：每个文本块对应一个向量，组装成 (文本, 向量) 列表交给 repo 入库
    items = []
    for text_block in chunk_texts:
        vec = get_embedding(text_block)
        items.append((text_block, vec))

    chunk_num = chunk_repo.insert_chunks(doc_id, kb_id, items)
    return {"id": doc_id, "filename": filename, "chunks": chunk_num}


def list_documents(kb_id: int) -> list[dict]:
    """列出某个知识库里的所有文档。"""
    return document_repo.list_documents(kb_id)


def get_document(doc_id: int) -> dict:
    """查单个文档详情，不存在就报错。"""
    doc = document_repo.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    return doc


def delete_document(doc_id: int) -> dict:
    """删除一个文档：先删 chunks，再删记录。"""
    deleted = document_repo.delete_document(doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="文档不存在")
    return {"message": "删除成功"}



