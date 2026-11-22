from openai import OpenAI

from config import API_KEY, BASE_URL, CHAT_MODEL

_client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def chat(messages: list[dict]) -> str:
    """发一组对话消息，返回模型回复的纯文本。"""
    response = _client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    reply = chat([{"role": "user", "content": "用一句话介绍你自己"}])
    print(reply)
