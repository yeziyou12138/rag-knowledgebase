import json

import redis

from config import REDIS_CONFIG

# 全局一个 Redis 连接，进程启动时建一次，后面复用
_r = redis.Redis(**REDIS_CONFIG, decode_responses=True)

# 每个会话最多留多少条消息（5 轮对话 = 10 条）
MAX_MESSAGES = 10
# 会话过期时间（秒）：1 小时没人说话就自动清掉
TTL_SECONDS = 3600


def _key(session_id: str) -> str:
    """拼 Redis key：chat:abc123"""
    return f"chat:{session_id}"


def get_history(session_id: str | None) -> list[dict]:
    """
    从 Redis 读这个会话的历史消息。
    返回格式：[{"role":"user","content":"..."}, {"role":"assistant","content":"..."}, ...]
    session_id 为空就返回空列表（单轮模式）。
    """
    if not session_id:
        return []

    key = _key(session_id)
    raw_list = _r.lrange(key, 0, -1)  # 拿 list 里全部元素

    # 每条是 JSON 字符串，转成 dict
    return [json.loads(item) for item in raw_list]


def save_turn(session_id: str | None, question: str, answer: str) -> None:
    """
    把这一轮对话存进 Redis：用户问了什么 + 助手答了什么。
    存完只留最近 MAX_MESSAGES 条，并刷新过期时间。
    session_id 为空就不存（单轮模式不需要历史）。
    """
    if not session_id:
        return

    key = _key(session_id)

    # 两条消息：user 的问题、assistant 的回答
    user_msg = json.dumps({"role": "user", "content": question}, ensure_ascii=False)
    assistant_msg = json.dumps({"role": "assistant", "content": answer}, ensure_ascii=False)

    # RPUSH：从 list 右边追加
    _r.rpush(key, user_msg, assistant_msg)

    # LTRIM：只留最近 10 条，老的扔掉
    # 下标 -10 到 -1 就是最后 10 条
    _r.ltrim(key, -MAX_MESSAGES, -1)

    # EXPIRE：每次有人说话就刷新 1 小时过期时间
    _r.expire(key, TTL_SECONDS)


def clear_history(session_id: str) -> None:
    """
    清空某个会话的所有历史消息。
    用户想重新开始聊的时候调。
    """
    if not session_id:
        return

    key = _key(session_id)
    _r.delete(key)  # 直接删整个 key
