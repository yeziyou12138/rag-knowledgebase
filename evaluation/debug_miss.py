"""
查 3 个 MISS 问题的详情：
- 每个问题的 Top-3 检索结果
- anchor 到底在哪个 chunk 里
- 为什么没命中
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.retrieval_service import search

KB_ID = 27

miss_questions = [
    {
        "id": 7,
        "question": "商家多久能把货发出来？",
        "anchor": "订单付款成功后，商家需在48小时内完成出库发货",
    },
    {
        "id": 8,
        "question": "积分会不会过期？",
        "anchor": "积分有效期为自获得之日起12个月",
    },
    {
        "id": 10,
        "question": "供应商保证金交多少？",
        "anchor": "普通类目5,000元，食品类目10,000元",
    },
]

for q in miss_questions:
    print(f"\n{'='*70}")
    print(f"问题 {q['id']}: {q['question']}")
    print(f"锚点: {q['anchor']}")
    print(f"{'='*70}")

    # 用问题检索 Top-3
    chunks = search(KB_ID, q["question"], top_k=3)
    print(f"\n用问题检索 Top-3:")
    for i, c in enumerate(chunks, 1):
        has_anchor = "✓" if q["anchor"] in c["content"] else "✗"
        preview = c["content"][:60].replace("\n", " ")
        print(f"  {i}. [{c['filename']} chunk={c['chunk_index']}] score={c['score']:.4f} 锚点={has_anchor}")
        print(f"     {preview}...")

    # 用 anchor 检索，看 anchor 到底在哪个 chunk
    anchor_chunks = search(KB_ID, q["anchor"], top_k=3)
    print(f"\n用锚点检索 Top-3（看锚点真正在哪个 chunk）:")
    for i, c in enumerate(anchor_chunks, 1):
        has_anchor = "✓" if q["anchor"] in c["content"] else "✗"
        preview = c["content"][:60].replace("\n", " ")
        print(f"  {i}. [{c['filename']} chunk={c['chunk_index']}] score={c['score']:.4f} 锚点={has_anchor}")
        print(f"     {preview}...")
