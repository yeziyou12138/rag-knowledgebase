from fastapi import APIRouter
from schemas import SearchRequest
from services import retrieval_service

router = APIRouter(prefix="/knowledge-bases", tags=["检索"])


@router.post("/{kb_id}/search")
def search(kb_id: int, payload: SearchRequest):
    return {
    "question": payload.question,
    "results": retrieval_service.search(kb_id, payload.question, payload.top_k)}
