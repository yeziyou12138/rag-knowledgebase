# ===== 项目2 RAG-KnowledgeBase 镜像（compose 已联调验证）=====
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
# psycopg2-binary / pymupdf 用预编译 wheel；容器内 pip 走清华源
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
