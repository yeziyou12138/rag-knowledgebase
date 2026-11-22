"""
RAG 检索评测脚本（v2）：支持锚点匹配 + 多文档报告。

命中定义：Top-K 结果中，存在某个 chunk 的 content 包含该题的 anchor 子串，即算召回成功。
锚点标注的好处：换 chunk_size / 切分策略重跑实验时，标注集无需修改。

用法：
    python evaluation/run_eval.py --kb-id 27
    python evaluation/run_eval.py --kb-id 27 --top-k 5
    python evaluation/run_eval.py --kb-id 27 --questions evaluation/questions.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.retrieval_service import search


def run_evaluation(kb_id: int, top_k: int, questions_file: str) -> dict:
    """跑一轮评测，返回结果字典。"""
    base = Path(__file__).parent
    q_path = Path(questions_file) if questions_file else base / "questions.json"

    questions = json.loads(q_path.read_text(encoding="utf-8"))

    print(f"[EVAL] kb_id={kb_id}, Top-{top_k}, questions={len(questions)}")
    print(f"[EVAL] questions file: {q_path}")
    print("=" * 70)

    hit_count = 0
    results = []

    for q in questions:
        qid = str(q["id"])
        question = q["question"]
        anchor = q["anchor"]
        category = q.get("category", "unknown")

        # 检索
        chunks = search(kb_id, question, top_k)

        # 锚点匹配：Top-K 中任一 chunk 的 content 包含 anchor 即命中
        # 归一化：去掉所有空格再匹配，避免空格/格式差异导致假阴性
        anchor_normalized = anchor.replace(" ", "").replace("\u3000", "")
        hit_chunk = None
        for c in chunks:
            content_normalized = c["content"].replace(" ", "").replace("\u3000", "")
            if anchor_normalized in content_normalized:
                hit_chunk = c
                break

        hit = hit_chunk is not None
        if hit:
            hit_count += 1

        top_score = chunks[0]["score"] if chunks else 0
        status = "HIT" if hit else "MISS"

        # 打印摘要
        hit_info = ""
        if hit_chunk:
            hit_info = f" -> {hit_chunk['filename']}[{hit_chunk['chunk_index']}]"
        print(f"  {qid:>2}. [{category}] {question:<30} {status} (top={top_score:.3f}){hit_info}")

        results.append({
            "id": qid,
            "question": question,
            "category": category,
            "anchor": anchor,
            "hit": hit,
            "top_score": top_score,
            "hit_filename": hit_chunk["filename"] if hit_chunk else None,
            "hit_chunk_index": hit_chunk["chunk_index"] if hit_chunk else None,
            "actual_top3": [
                {"filename": c["filename"], "chunk_index": c["chunk_index"], "score": c["score"]}
                for c in chunks[:3]
            ],
        })

    total = len(questions)
    hit_rate = hit_count / total * 100 if total > 0 else 0

    print("=" * 70)
    print(f"[RESULT] hit rate: {hit_count}/{total} = {hit_rate:.0f}%")

    # 按类别统计
    cat_stats = {}
    for r in results:
        cat = r["category"]
        cat_stats.setdefault(cat, {"hit": 0, "total": 0})
        cat_stats[cat]["total"] += 1
        if r["hit"]:
            cat_stats[cat]["hit"] += 1

    if len(cat_stats) > 1:
        print("\n[CATEGORY] hit rate by category:")
        for cat, stats in sorted(cat_stats.items()):
            rate = stats["hit"] / stats["total"] * 100
            print(f"  {cat:<15} {stats['hit']}/{stats['total']} = {rate:.0f}%")

    return {
        "kb_id": kb_id,
        "top_k": top_k,
        "hit_count": hit_count,
        "total": total,
        "hit_rate": round(hit_rate, 1),
        "results": results,
        "category_stats": cat_stats,
    }


def save_results(result: dict, output_dir: Path):
    """保存评测结果到 JSON 和 Markdown。"""
    # JSON
    json_path = output_dir / "result.json"
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    # Markdown
    md_lines = [
        "# RAG 检索评测结果",
        "",
        "## 评测口径",
        "",
        "- **评测对象**：检索是否召回正确知识片段（检索命中率）",
        "- **不是** LLM 最终回答正确率",
        f"- **命中定义**：Top-{result['top_k']} 结果中存在 chunk 内容包含锚点子串即算召回成功",
        "- **锚点标注**：每道题用正确答案 chunk 中的唯一子串作为锚点，换 chunk_size 无需重新标注",
        "",
        "## 测试集",
        "",
        f"- 共 {result['total']} 个问题",
        f"- 知识库 kb_id={result['kb_id']}",
        f"- Top-K = {result['top_k']}",
        "",
        "## 结果记录",
        "",
        "| # | 类别 | 问题 | 命中 | 最高分 | 命中来源 |",
        "|---|---|---|---|---|---|",
    ]

    for r in result["results"]:
        status = "Y" if r["hit"] else "N"
        source = f"{r['hit_filename']}[{r['hit_chunk_index']}]" if r["hit"] else "-"
        md_lines.append(
            f"| {r['id']} | {r['category']} | {r['question']} | {status} | {r['top_score']:.4f} | {source} |"
        )

    md_lines.extend([
        "",
        "## 总结",
        "",
        f"- **命中率：{result['hit_count']}/{result['total']} = {result['hit_rate']}%**",
        "",
        "## 分类统计",
        "",
        "| 类别 | 命中 | 总数 | 命中率 |",
        "|---|---|---|---|",
    ])

    for cat, stats in sorted(result.get("category_stats", {}).items()):
        rate = stats["hit"] / stats["total"] * 100
        md_lines.append(f"| {cat} | {stats['hit']} | {stats['total']} | {rate:.0f}% |")

    md_path = output_dir / "result.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"\n[SAVED] result.json: {json_path}")
    print(f"[SAVED] result.md: {md_path}")


def main():
    parser = argparse.ArgumentParser(description="RAG 检索评测 v2")
    parser.add_argument("--kb-id", type=int, required=True, help="知识库 ID")
    parser.add_argument("--top-k", type=int, default=3, help="Top-K（默认 3）")
    parser.add_argument("--questions", type=str, default=None, help="问题文件路径（默认 evaluation/questions.json）")
    args = parser.parse_args()

    result = run_evaluation(args.kb_id, args.top_k, args.questions)
    save_results(result, Path(__file__).parent)


if __name__ == "__main__":
    main()
