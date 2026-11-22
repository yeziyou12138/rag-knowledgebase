from repositories import knowledge_repo
from fastapi import HTTPException   # 文件顶部导入

def create_knowledge_base(name: str, description: str = "") -> int:
    """创建知识库，返回新 id。"""
    return knowledge_repo.create_knowledge_base(name, description)

def list_knowledge_bases() -> list:
    """列出所有知识库，返回字典列表。"""
    rows = knowledge_repo.list_knowledge_bases()
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "name": row[1],
            "description": row[2],
            "created_at": row[3],
        })
    return result





def get_knowledge_base(kb_id: int):
    """按 id 查单个知识库详情，带文档数和 chunk 数统计；不存在抛 404。"""
    result = knowledge_repo.get_knowledge_base_with_stats(kb_id)
    if result is None:
        raise HTTPException(status_code=404, detail="知识库不存在")
    return result


def update_knowledge_base(kb_id: int, name: str, description: str = ""):
    """更新知识库名称和描述；不存在抛 404。"""
    affected = knowledge_repo.update_knowledge_base(kb_id, name, description)
    if affected == 0:
        raise HTTPException(status_code=404, detail="知识库不存在")
    return {"message": "更新成功"}


def delete_knowledge_base(kb_id: int) -> None:
    """按 id 删除；不存在抛 404。"""
    affected = knowledge_repo.delete_knowledge_base(kb_id)
    if affected == 0: raise HTTPException(status_code=404, detail="知识库不存在")

