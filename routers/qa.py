from fastapi import APIRouter
from schemas import AskRequest
from services import qa_service, session_service

router = APIRouter(prefix="/knowledge-bases", tags=["问答"])


@router.post("/{kb_id}/ask")
def ask(kb_id: int, payload: AskRequest):
    return qa_service.answer(kb_id, payload.question, payload.top_k, payload.session_id )


@router.delete("/chat/{session_id}")
def clear_chat(session_id: str):
    """清空某个会话的历史消息，用户想重新开始聊的时候调。"""
    session_service.clear_history(session_id)
    return {"message": "会话已清空"}
