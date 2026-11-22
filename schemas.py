from pydantic import BaseModel, Field

class SearchRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="检索问题，不能为空")
    top_k: int = Field(default=5, ge=1, le=20, description="返回前 K 条，范围 1-20")

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="用户问题，不能为空")
    top_k: int = Field(default=5, ge=1, le=20, description="返回前 K 条，范围 1-20")
    session_id: str | None = Field(default=None, max_length=100, description="会话 ID，多轮对话用")

class KnowledgeBaseCreate(BaseModel):
    """创建知识库时，前端请求体的数据格式。"""
    name: str = Field(..., min_length=1, max_length=100, description="知识库名称，不能为空")
    description: str = Field(default="", max_length=500, description="知识库描述")