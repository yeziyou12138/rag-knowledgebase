from database import get_connection


def create_document(kb_id: int, filename: str, stored_name: str,
                    file_type: str, file_path: str) -> int:
    """向 documents 插入一条文档元数据，返回新记录 id。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO documents (kb_id, filename, stored_name, file_type, file_path) "
        "VALUES (%s, %s, %s, %s, %s) RETURNING id",
        (kb_id, filename, stored_name, file_type, file_path)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def list_documents(kb_id: int) -> list[dict]:
    """列出某个知识库里的所有文档，带上每个文档的 chunk 数量。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT d.id, d.filename, d.file_type, d.created_at, COUNT(c.id) AS chunk_count "
        "FROM documents d "
        "LEFT JOIN chunks c ON c.document_id = d.id "
        "WHERE d.kb_id = %s "
        "GROUP BY d.id, d.filename, d.file_type, d.created_at "
        "ORDER BY d.id",
        (kb_id,)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {
            "id": row[0],
            "filename": row[1],
            "file_type": row[2],
            "created_at": row[3].isoformat() if row[3] else None,
            "chunk_count": row[4],
        }
        for row in rows
    ]


def get_document(doc_id: int) -> dict | None:
    """查单个文档详情，带 chunk 数量。"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT d.id, d.kb_id, d.filename, d.file_type, d.created_at, COUNT(c.id) AS chunk_count "
        "FROM documents d "
        "LEFT JOIN chunks c ON c.document_id = d.id "
        "WHERE d.id = %s "
        "GROUP BY d.id, d.kb_id, d.filename, d.file_type, d.created_at",
        (doc_id,)
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "kb_id": row[1],
        "filename": row[2],
        "file_type": row[3],
        "created_at": row[4].isoformat() if row[4] else None,
        "chunk_count": row[5],
    }


def delete_document(doc_id: int) -> bool:
    """删除一个文档：先删 chunks，再删 documents 记录，返回是否真的删了。"""
    conn = get_connection()
    cur = conn.cursor()
    # 先删 chunks（外键关联）
    cur.execute("DELETE FROM chunks WHERE document_id = %s", (doc_id,))
    # 再删 documents 记录
    cur.execute("DELETE FROM documents WHERE id = %s", (doc_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return deleted
