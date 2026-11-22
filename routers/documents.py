from fastapi import APIRouter, UploadFile, File

from services import document_service

router = APIRouter(prefix="/knowledge-bases", tags=["文档"])


# POST /knowledge-bases/{kb_id}/documents —— 上传文档到指定知识库
@router.post("/{kb_id}/documents")
async def upload_document(kb_id: int, file: UploadFile = File(...)):
    result = await document_service.upload_document(kb_id, file)
    return result


# GET /knowledge-bases/{kb_id}/documents —— 列出知识库下所有文档
@router.get("/{kb_id}/documents")
def list_documents(kb_id: int):
    result = document_service.list_documents(kb_id)
    return result


# GET /documents/{doc_id} —— 查单个文档详情
@router.get("/documents/{doc_id}")
def get_document(doc_id: int):
    result = document_service.get_document(doc_id)
    return result


# DELETE /documents/{doc_id} —— 删除文档
@router.delete("/documents/{doc_id}")
def delete_document(doc_id: int):
    result = document_service.delete_document(doc_id)
    return result

