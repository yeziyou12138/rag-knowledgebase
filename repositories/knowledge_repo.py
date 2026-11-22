from database import get_connection


def create_knowledge_base(name: str, description: str = "") -> int:
    """向 knowledge_bases 插入一条知识库，返回新记录的 id。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO knowledge_bases (name, description) VALUES (%s, %s) RETURNING id", (name, description))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id

def list_knowledge_bases() -> list:
    """查询全部知识库，按 id 升序返回所有行。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, description, created_at FROM knowledge_bases ORDER BY id ASC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_knowledge_base(kb_id: int):
    """按 id 查询单条知识库；查到返回一行元组，查不到返回 None。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, description, created_at FROM knowledge_bases WHERE id = %s", (kb_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def delete_knowledge_base(kb_id: int) -> int:
    """按 id 删除知识库，返回受影响行数（1=删到，0=不存在）。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM knowledge_bases WHERE id = %s", (kb_id,))
    affected = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return affected


def update_knowledge_base(kb_id: int, name: str, description: str = "") -> int:
    """更新知识库名称和描述，返回受影响行数。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE knowledge_bases SET name = %s, description = %s WHERE id = %s",
        (name, description, kb_id)
    )
    affected = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return affected


def get_knowledge_base_with_stats(kb_id: int) -> dict | None:
    """查知识库详情，带文档数和 chunk 数统计。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT kb.id, kb.name, kb.description, kb.created_at,
               COUNT(DISTINCT d.id) AS doc_count,
               COUNT(c.id) AS chunk_count
        FROM knowledge_bases kb
        LEFT JOIN documents d ON d.kb_id = kb.id
        LEFT JOIN chunks c ON c.document_id = d.id
        WHERE kb.id = %s
        GROUP BY kb.id, kb.name, kb.description, kb.created_at
        """,
        (kb_id,)
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "name": row[1],
        "description": row[2],
        "created_at": row[3].isoformat() if row[3] else None,
        "doc_count": row[4],
        "chunk_count": row[5],
    }
