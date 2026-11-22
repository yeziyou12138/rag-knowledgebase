from fastapi import APIRouter
from pydantic import BaseModel
from services import knowledge_service
from schemas import KnowledgeBaseCreate

router = APIRouter(prefix="/knowledge-bases", tags=["知识库"])


class KnowledgeBaseUpdate(BaseModel):
    name: str
    description: str = ""


# POST /knowledge-bases —— 创建
@router.post("")
def create_knowledge_base(req: KnowledgeBaseCreate):
    new_id = knowledge_service.create_knowledge_base(req.name, req.description)
    return {"id": new_id}


# GET /knowledge-bases —— 列表
@router.get("")
def list_knowledge_bases():
    result = knowledge_service.list_knowledge_bases()
    return result


# GET /knowledge-bases/{kb_id} —— 查单个（带文档数、chunk 数统计）
@router.get("/{kb_id}")
def get_knowledge_base(kb_id: int):
    result = knowledge_service.get_knowledge_base(kb_id)
    return result


# PUT /knowledge-bases/{kb_id} —— 更新知识库名称和描述
@router.put("/{kb_id}")
def update_knowledge_base(kb_id: int, req: KnowledgeBaseUpdate):
    result = knowledge_service.update_knowledge_base(kb_id, req.name, req.description)
    return result


# DELETE /knowledge-bases/{kb_id} —— 删除
@router.delete("/{kb_id}")
def delete_knowledge_base(kb_id: int):
    knowledge_service.delete_knowledge_base(kb_id)
    return {"message": "删除成功"}
