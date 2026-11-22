from openai import OpenAI

from config import API_KEY, BASE_URL, EMBEDDING_MODEL

# 向量服务客户端只建一次：api_key 和接口地址来自 config，不写死在代码里
_client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def get_embedding(text: str) -> list[float]:
    """把一段文本转成向量（浮点数列表）。
    B3 存库时对每个文本块调用；C 检索时对用户问题调用。"""
    # input 用列表包住一句话，兼容接口的批量输入习惯
    resp = _client.embeddings.create(model=EMBEDDING_MODEL, input=[text])
    # data 是结果列表，第 0 条对应这一句；embedding 字段就是那串小数坐标
    return resp.data[0].embedding


if __name__ == "__main__":
    # 自测：拿一句中文转向量，打印向量个数（维度）和前 5 个小数
    vec = get_embedding("退货需要在签收后7天内申请")
    print("维度 =", len(vec))
    print("前5个数 =", vec[:5])
