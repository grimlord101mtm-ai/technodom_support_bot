import aiosqlite
import random
from datetime import datetime
from config import Config

class Database:
    def __init__(self, db_name=Config.DB_NAME):
        self.db_name = db_name
    
    async def create_tables(self):
        async with aiosqlite.connect(self.db_name) as db:
            # Таблица обращений
            await db.execute('''
                CREATE TABLE IF NOT EXISTS appeals (
                    appeal_id TEXT PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_id INTEGER NOT NULL,
                    username TEXT NOT NULL,
                    first_name TEXT,
                    question TEXT NOT NULL,
                    status TEXT DEFAULT 'pending'
                )
            ''')
            
            # Таблица логов взаимодействий
            await db.execute('''
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    user_id INTEGER NOT NULL,
                    username TEXT NOT NULL,
                    question TEXT,
                    response_type TEXT,
                    response_content TEXT,
                    ai_confidence REAL,
                    feedback TEXT,
                    appeal_id TEXT
                )
            ''')
            
            # Индексы для ускорения запросов
            await db.execute('CREATE INDEX IF NOT EXISTS idx_appeals_user ON appeals(user_id)')
            await db.execute('CREATE INDEX IF NOT EXISTS idx_interactions_user ON interactions(user_id)')
            await db.execute('CREATE INDEX IF NOT EXISTS idx_appeals_status ON appeals(status)')
            await db.commit()
    
    async def log_appeal(self, user_id: int, username: str, first_name: str, question: str) -> str:
        """Логирует обращение к оператору и возвращает ID обращения"""
        while True:
            # Генерация уникального ID: дата + 6 случайных цифр
            timestamp_part = datetime.now().strftime(Config.APPEAL_ID_FORMAT)[:14]
            random_part = ''.join([str(random.randint(0, 9)) for _ in range(6)])
            appeal_id = f"{timestamp_part}{random_part}"
            
            # Проверка уникальности
            async with aiosqlite.connect(self.db_name) as db:
                cursor = await db.execute(
                    "SELECT 1 FROM appeals WHERE appeal_id = ?", 
                    (appeal_id,)
                )
                exists = await cursor.fetchone()
                
            if not exists:
                break
        
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                '''INSERT INTO appeals 
                (appeal_id, user_id, username, first_name, question)
                VALUES (?, ?, ?, ?, ?)''',
                (appeal_id, user_id, username, first_name, question[:Config.MAX_QUESTION_LENGTH])
            )
            await db.commit()
        
        return appeal_id
    
    async def log_interaction(
        self, 
        user_id: int, 
        username: str,
        question: str = None,
        response_type: str = None,
        response_content: str = None,
        ai_confidence: float = None,
        feedback: str = None,
        appeal_id: str = None
    ):
        """Логирует взаимодействие с ботом"""
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                '''INSERT INTO interactions 
                (user_id, username, question, response_type, response_content, 
                 ai_confidence, feedback, appeal_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (user_id, username, question, response_type, response_content, 
                 ai_confidence, feedback, appeal_id)
            )
            await db.commit()
    
    async def get_pending_appeals(self):
        """Получает все ожидающие обращения"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "SELECT * FROM appeals WHERE status = 'pending'"
            )
            return await cursor.fetchall()
    
    async def mark_appeal_processed(self, appeal_id: str):
        """Помечает обращение как обработанное"""
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE appeals SET status = 'processed' WHERE appeal_id = ?",
                (appeal_id,)
            )
            await db.commit()