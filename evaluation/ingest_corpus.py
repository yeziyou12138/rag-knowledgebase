"""
评测语料批量入库脚本：把 docs/corpus/ 下所有 .txt/.md 文件导入指定知识库。

用法：
    python evaluation/ingest_corpus.py --kb-id 27
    python evaluation/ingest_corpus.py --kb-id 27 --chunk-size 300
    python evaluation/ingest_corpus.py --kb-id 27 --strategy length --chunk-size 500

支持两种切分策略（和 document_service.py 一致）：
  - sentence（默认）：按句子边界切分
  - length：按字数硬切

入库完成后会打印每个文档的 chunk 数量和总计，方便确认语料规模。
"""
import argparse
import sys
from pathlib import Path

# 把项目根目录加到模块搜索路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.document_service import split_by_sentence, split_by_length, parse_text
from services.embedding_service import get_embedding
from repositories import document_repo, chunk_repo

CORPUS_DIR = Path(__file__).parent.parent / "docs" / "corpus"


def ingest_file(file_path: Path, kb_id: int, strategy: str, chunk_size: int, overlap: int) -> dict:
    """解析单个文件 → 切分 → 向量化 → 入库，返回统计信息。"""
    ext = file_path.suffix.lstrip(".").lower()
    text = parse_text(ext, str(file_path))
    if not text.strip():
        return {"filename": file_path.name, "chunks": 0, "error": "文件为空"}

    # 切分
    if strategy == "length":
        chunks = split_by_length(text, chunk_size=chunk_size, overlap=overlap)
    else:
        chunks = split_by_sentence(text, chunk_size=chunk_size)

    if not chunks:
        return {"filename": file_path.name, "chunks": 0, "error": "切分结果为空"}

    # 文档元数据入库
    doc_id = document_repo.create_document(
        kb_id=kb_id,
        filename=file_path.name,
        stored_name=file_path.name,
        file_type=ext,
        file_path=str(file_path),
    )

    # 逐块转向量并入库
    items = []
    for text_block in chunks:
        vec = get_embedding(text_block)
        items.append((text_block, vec))

    chunk_num = chunk_repo.insert_chunks(doc_id, kb_id, items)
    return {"filename": file_path.name, "doc_id": doc_id, "chunks": chunk_num}


def main():
    parser = argparse.ArgumentParser(description="批量导入评测语料到知识库")
    parser.add_argument("--kb-id", type=int, required=True, help="目标知识库 ID")
    parser.add_argument("--strategy", choices=["sentence", "length"], default="sentence",
                        help="切分策略（默认 sentence）")
    parser.add_argument("--chunk-size", type=int, default=200, help="chunk 大小（默认 200）")
    parser.add_argument("--overlap", type=int, default=40, help="重叠字数（仅 length 策略生效，默认 40）")
    args = parser.parse_args()

    if not CORPUS_DIR.exists():
        print(f"❌ 语料目录不存在：{CORPUS_DIR}")
        sys.exit(1)

    files = sorted(CORPUS_DIR.glob("*"))
    files = [f for f in files if f.suffix.lower() in (".txt", ".md")]

    if not files:
        print(f"❌ 语料目录下没有 .txt/.md 文件：{CORPUS_DIR}")
        sys.exit(1)

    print(f"[INFO] 语料目录：{CORPUS_DIR}")
    print(f"[INFO] 发现 {len(files)} 个文档")
    print(f"[INFO] 策略={args.strategy}, chunk_size={args.chunk_size}, overlap={args.overlap}")
    print(f"[INFO] 目标知识库 kb_id={args.kb_id}")
    print("=" * 60)

    total_chunks = 0
    results = []

    for f in files:
        print(f"  处理 {f.name} ...", end=" ", flush=True)
        try:
            info = ingest_file(f, args.kb_id, args.strategy, args.chunk_size, args.overlap)
            total_chunks += info["chunks"]
            results.append(info)
            print(f"OK {info['chunks']} chunks (doc_id={info.get('doc_id', 'N/A')})")
        except Exception as e:
            results.append({"filename": f.name, "chunks": 0, "error": str(e)})
            print(f"FAIL {e}")

    print("=" * 60)
    print(f"[DONE] 入库完成：{len(results)} 个文档，共 {total_chunks} 个 chunks")

    # 输出每个文档的 chunk 明细，方便后续标注
    print("\n[DETAIL] 各文档 chunk 数量明细：")
    for r in results:
        status = f"{r['chunks']} chunks" if "error" not in r else f"ERROR: {r['error']}"
        print(f"  {r['filename']:<35} {status}")


if __name__ == "__main__":
    main()
