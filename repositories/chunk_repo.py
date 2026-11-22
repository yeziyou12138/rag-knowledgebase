from database import get_connection

def search_chunks(kb_id: int, query_vec: list[float], top_k: int = 5) -> list[tuple]:
    """在指定知识库里，找出和 query_vec 最像的 top_k 个块，同时返回文档来源。"""
    conn = get_connection()
    cur = conn.cursor()
    vec_str = "[" + ",".join(str(x) for x in query_vec) + "]"
    sql = """
        SELECT c.chunk_index, c.content, c.embedding <=> %s::vector AS distance,
               c.document_id, d.filename
        FROM chunks c
        JOIN documents d ON c.document_id = d.id
        WHERE c.kb_id = %s
        ORDER BY distance
        LIMIT %s
    """
    cur.execute(sql, (vec_str, kb_id, top_k))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def insert_chunks(document_id: int, kb_id: int,
                  items: list[tuple[str, list[float]]]) -> int:
    """items = [(块文本, 该块向量), ...]，批量插入并返回条数。"""
    conn = get_connection()
    cur = conn.cursor()
    rows = []
    for idx, (content, vec) in enumerate(items):
        vec_str = "[" + ",".join(str(x) for x in vec) + "]"
        rows.append((document_id, kb_id, idx, content, vec_str))
    cur.executemany(
        "INSERT INTO chunks (document_id, kb_id, chunk_index, content, embedding) VALUES (%s, %s, %s, %s, %s)",
        rows
    )
    conn.commit()
    cur.close()
    conn.close()
    return len(items)

