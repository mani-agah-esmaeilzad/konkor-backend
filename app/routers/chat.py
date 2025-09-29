from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from .. import rag_service

router = APIRouter(
    prefix="/chat",
    tags=["Chatbot"]
)

class ChatQuery(BaseModel):
    question: str

@router.post("/rag")
def ask_rag_question(query: ChatQuery):
    if not query.question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty"
        )
    try:
        answer = rag_service.ask_question(query.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )