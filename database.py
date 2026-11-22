import psycopg2
from config import DB_CONFIG

def get_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

def init_tables():
    conn = get_connection()
    cur = conn.cursor()

    # 0. 先启用 pgvector 扩展；不执行这一句，下面 vector(1024) 类型数据库不认识
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_bases (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id SERIAL PRIMARY KEY,
            kb_id INTEGER,
            filename VARCHAR(255) NOT NULL,
            stored_name VARCHAR(255) NOT NULL,
            file_type VARCHAR(20),
            file_path TEXT,
            uploaded_at TIMESTAMP DEFAULT NOW()
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id SERIAL PRIMARY KEY,
            document_id INTEGER NOT NULL,
            kb_id INTEGER,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)

    # B2：给已存在的 chunks 表补一列向量。vector(1024) 的 1024 来自 B1 实测维度
    # ADD COLUMN IF NOT EXISTS：重复启动不会报错、也不会清空已有数据
    cur.execute("ALTER TABLE chunks ADD COLUMN IF NOT EXISTS embedding vector(1024)")

    conn.commit()
    cur.close()
    conn.close()

if __name__=="__main__":
    init_tables()
    conn = get_connection()
    print("Connection successful!")
    conn.close()
