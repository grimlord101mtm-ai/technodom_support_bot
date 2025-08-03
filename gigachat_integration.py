import os
import re
import asyncio
from gigachat import GigaChat
from gigachat.models import Chat, Messages
from config import Config
from security import mask_sensitive_data

class GigaChatIntegration:
    def __init__(self):
        self.token = Config.GIGACHAT_API_KEY
        self.scope = "GIGACHAT_API_PERS"
        self.model = "GigaChat:latest"
        self.verify_ssl_certs = False
        self.knowledge_cache = None
        self.last_cache_update = None

    async def load_knowledge_base(self):
        """Асинхронная загрузка базы знаний с кэшированием"""
        if self.knowledge_cache and self.last_cache_update:
            # Проверяем, не обновлялся ли файл
            file_mtime = os.path.getmtime("knowledge_base/main_kb.txt")
            if file_mtime <= self.last_cache_update:
                return self.knowledge_cache
        
        try:
            with open("knowledge_base/main_kb.txt", "r", encoding="utf-8") as f:
                self.knowledge_cache = f.read()
                self.last_cache_update = os.path.getmtime("knowledge_base/main_kb.txt")
                return self.knowledge_cache
        except Exception as e:
            print(f"Ошибка загрузки базы знаний: {e}")
            return ""
    
    def generate_prompt(self, user_question, knowledge):
        """Генерация промпта с контекстом"""
        masked_question = mask_sensitive_data(user_question)
        
        return f"""
        [КОНТЕКСТ]
        Ты - AI-ассистент магазина "ТехноДом". Отвечай ТОЛЬКО на основе предоставленной информации.
        Отвечай кратко (1-3 предложения), профессионально, на русском языке.
        Если вопрос касается гарантии, возврата или персональных данных - предложи связаться с оператором.
        
        [БАЗА ЗНАНИЙ]
        {knowledge}
        
        [ВОПРОС ПОЛЬЗОВАТЕЛЯ]
        {masked_question}
        """
    
    async def get_ai_response(self, user_question):
        """Асинхронное получение ответа от GigaChat"""
        try:
            # Загрузка базы знаний
            knowledge = await self.load_knowledge_base()
            
            # Инициализация клиента
            client = GigaChat(
                credentials=self.token,
                scope=self.scope,
                model=self.model,
                verify_ssl_certs=self.verify_ssl_certs,
                timeout=15
            )
            
            # Формирование промпта
            prompt = self.generate_prompt(user_question, knowledge)
            
            # Формирование сообщения
            messages = [Messages(role="system", content=prompt)]
            
            # Отправка запроса
            response = client.chat(Chat(messages=messages))
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Ошибка GigaChat: {e}")
            return None
        finally:
            if 'client' in locals():
                client.close()
    
    def requires_operator(self, user_question):
        """Проверка на чувствительные темы с помощью regex"""
        question_lower = user_question.lower()
        for topic in Config.SENSITIVE_TOPICS:
            if re.search(rf'\b{topic}\b', question_lower):
                return True
        return False