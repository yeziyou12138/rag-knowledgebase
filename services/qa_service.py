from services.retrieval_service import search
from services.llm_service import chat
from services.session_service import get_history, save_turn

SYSTEM_PROMPT = """你是企业知识库助手，负责根据资料回答用户问题。

规则：
1. 只根据【资料】里的内容回答，不要用通用知识补充。
2. 资料里找不到答案时，直接回答“知识库中没有相关信息”，不要猜测。
3. 回答简洁，直接给结论，不要复述资料原文。"""


# 检索最高分低于这个值，就直接判“知识库没有”，不再调模型。
# 实测：相关问题能到 0.66，库里没有的问题最高只有 0.36，0.45 能把两者分开。
MIN_SCORE = 0.45


# Query Rewriting 的 Prompt：把模糊的指代问题改写成完整问题，方便向量检索
REWRITE_PROMPT = """根据下面的对话历史，把用户的最新问题改写成一个独立、完整的问题。

用户是在追问上一个话题的相关细节，不是重复问同一个问题。你要推断出用户真正想问的具体方面。

例子：
- 历史：用户问"退货需要几天？"，助手答"3个工作日"
- 用户问："那运费呢？"
- 改写后：退货的运费由谁承担？

- 历史：用户问"怎么申请退款？"，助手答"在订单页点申请退款"
- 用户问："那它有时间限制吗？"
- 改写后：申请退款有时间限制吗？

要求：
1. 补全指代（"它""那""这个"），推断出用户真正想问的具体方面
2. 不要简单重复上一轮的问题，要体现出用户在追问新的细节
3. 只输出改写后的问题本身，不要解释，不要加引号
4. 如果问题已经很完整，直接原样输出

对话历史：
{history}

最新问题：{question}

改写后的问题："""


def rewrite_question(question: str, history: list[dict]) -> str:
    """
    如果有历史，让 LLM 把模糊问题改写成完整问题（补全指代）。
    没有历史就直接返回原问题。
    """
    if not history:
        return question

    # 把历史拼成文本，给 LLM 看
    history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])

    prompt = REWRITE_PROMPT.format(history=history_text, question=question)
    rewritten = chat([{"role": "user", "content": prompt}])

    # 去掉可能的引号和多余空白
    return rewritten.strip().strip('"').strip("'")


def answer(kb_id: int, question: str, top_k: int = 5, session_id: str | None = None) -> dict:
    """检索 -> 拼提示词 -> 调模型 -> 返回答案和来源。"""

    # 第一步：先读历史
    history = get_history(session_id)

    # 第二步：如果有历史，把模糊问题改写成完整问题，再去检索
    search_question = rewrite_question(question, history)

    # 第三步：用改写后的问题去检索
    chunks = search(kb_id, search_question, top_k)

    # 兜底一：一块都没检索到（知识库是空的，或 kb_id 不存在）
    if not chunks:
        return {"answer": "知识库中没有相关信息。", "sources": [], "rewritten_question": search_question}

    # 兜底二：检索到了，但最高分够不上阈值，说明库里其实没这个内容
    if chunks[0]["score"] < MIN_SCORE:
        return {"answer": "知识库中没有相关信息。", "sources": chunks, "rewritten_question": search_question}

    documents = "\n".join([f"[{i}] {chunk['content']}" for i, chunk in enumerate(chunks, start=1)])

    # 拼 messages：system 角色 + 历史对话 + 本次的资料和原始问题
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,  # 展开历史消息，插在 system 后面
        {"role": "user", "content": documents},
        {"role": "user", "content": question}  # 注意：这里用原始问题，不是改写后的
    ]
    reply = chat(messages)

    # 答完之后，把这一轮存进 Redis（拒答的不存，避免污染上下文）
    save_turn(session_id, question, reply)

    return {"answer": reply, "sources": chunks, "rewritten_question": search_question}
