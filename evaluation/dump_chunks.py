"""
导出指定知识库的所有 chunks，按文档分组输出。
用于人工核对锚点标注、检查切分效果。

用法：
    python evaluation/dump_chunks.py --kb-id 27
    python evaluation/dump_chunks.py --kb-id 27 -o evaluation/all_chunks.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from database import get_connection


def dump_chunks(kb_id: int) -> list[dict]:
    """查询指定知识库的所有 chunks，按文档名 + chunk_index 排序。"""
    conn = get_connection()
    cur = conn.cursor()
    sql = """
        SELECT d.filename, c.chunk_index, c.content, c.document_id
        FROM chunks c
        JOIN documents d ON c.document_id = d.id
        WHERE c.kb_id = %s
        ORDER BY d.filename, c.chunk_index
    """
    cur.execute(sql, (kb_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    results = []
    for filename, chunk_index, content, document_id in rows:
        results.append({
            "filename": filename,
            "chunk_index": chunk_index,
            "content": content,
            "document_id": document_id,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description="导出知识库所有 chunks")
    parser.add_argument("--kb-id", type=int, required=True, help="知识库 ID")
    parser.add_argument("-o", "--output", type=str, default=None, help="输出 JSON 文件路径（不指定则打印到终端）")
    args = parser.parse_args()

    chunks = dump_chunks(args.kb_id)

    if not chunks:
        print(f"[WARN] 知识库 kb_id={args.kb_id} 中没有 chunks")
        sys.exit(0)

    # 按文档分组统计
    doc_stats = {}
    for c in chunks:
        doc_stats.setdefault(c["filename"], 0)
        doc_stats[c["filename"]] += 1

    print(f"[INFO] 知识库 kb_id={args.kb_id}: {len(chunks)} chunks, {len(doc_stats)} docs")
    for fname, count in sorted(doc_stats.items()):
        print(f"  {fname:<35} {count} chunks")

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n[SAVED] {out_path}")
    else:
        print("\n" + "=" * 60)
        current_doc = None
        for c in chunks:
            if c["filename"] != current_doc:
                current_doc = c["filename"]
                print(f"\n[DOC] {current_doc}")
            preview = c["content"][:80].replace("\n", " ")
            print(f"  [{c['chunk_index']:>2}] {preview}...")


if __name__ == "__main__":
    main()
