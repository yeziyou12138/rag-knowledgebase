import os

from dotenv import load_dotenv

load_dotenv()


DB_CONFIG={
    "host":os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "dbname": os.getenv("DB_NAME")
}

API_KEY=os.getenv("DASHSCOPE_API_KEY")
BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
CHAT_MODEL = os.getenv("CHAT_MODEL")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")

REDIS_CONFIG = {
    "host": os.getenv("REDIS_HOST"),
    "port": int(os.getenv("REDIS_PORT")),
    "db": int(os.getenv("REDIS_DB")),
}

# 上传文件保存目录：以本文件所在目录为项目根目录，拼接 uploads 子目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")