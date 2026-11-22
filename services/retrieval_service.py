from fastapi import HTTPException
from services.embedding_service import get_embedding
from repositories import chunk_repo


def search(kb_id: int, question: str, top_k: int = 5) -> list[dict]:
    """问题转向量 -> 找最像的块 -> 组装成字典列表（含文档来源）。"""
    question = question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="问题不能为空")
    question_vec = get_embedding(question)
    chunks = chunk_repo.search_chunks(kb_id, question_vec, top_k)
    results = []
    for chunk in chunks:
        results.append({
            "chunk_index": chunk[0],
            "content": chunk[1],
            "score": round(1 - chunk[2], 4),
            "document_id": chunk[3],
            "filename": chunk[4],
        })
    return results
