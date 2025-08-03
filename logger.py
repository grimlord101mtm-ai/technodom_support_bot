from database import Database
from config import Config

db = Database()

async def log_interaction(
    user_id: int,
    username: str,
    question: str = None,
    response_type: str = None,
    response_content: str = None,
    ai_confidence: float = None,
    feedback: str = None,
    appeal_id: str = None
):
    """Асинхронное логирование взаимодействия"""
    await db.log_interaction(
        user_id=user_id,
        username=username,
        question=question,
        response_type=response_type,
        response_content=response_content,
        ai_confidence=ai_confidence,
        feedback=feedback,
        appeal_id=appeal_id
    )