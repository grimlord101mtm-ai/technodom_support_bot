import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    GIGACHAT_API_KEY = os.getenv('GIGACHAT_API_KEY')
    SENSITIVE_TOPICS = os.getenv('SENSITIVE_TOPICS', 'гарантия,претензия,возврат').split(',')
    ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID', '123456789')
    DB_NAME = "technodom_bot.db"
    SUPPORT_HOURS = "Пн-Пт, 9:00-18:00"
    SUPPORT_PHONE = "8-800-555-****"
    PICKUP_POINTS_URL = "https://technodom.**/contacts"
    MAX_QUESTION_LENGTH = 500
    APPEAL_ID_FORMAT = "%Y%m%d%H%M%S%f"