"""
База данных для хранения транзакций, целей и настроек пользователя
"""
import sqlite3
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class Database:
    def __init__(self, db_name: str = "sber_assistant.db"):
        self.db_name = db_name
        self.conn = None
        self.init_database()
    
    def connect(self):
        """Создание подключения к БД"""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def init_database(self):
        """Инициализация структуры БД"""
        conn = self.connect()
        cursor = conn.cursor()
        
        # Таблица транзакций
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                day_of_week TEXT
            )
        """)
        
        # Таблица целей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                created_date TEXT NOT NULL,
                deadline TEXT
            )
        """)
        
        # Таблица настроек и лимитов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                limit_amount REAL,
                notification_enabled INTEGER DEFAULT 1
            )
        """)
        
        # Таблица AI-советов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_advice (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                advice_type TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                data TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def generate_sample_data(self):
        """Генерация примерных данных для демонстрации"""
        conn = self.connect()
        cursor = conn.cursor()
        
        # Проверяем, есть ли уже данные
        cursor.execute("SELECT COUNT(*) FROM transactions")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Генерация транзакций за последние 60 дней
        categories = {
            "Кафе и рестораны": (200, 800),
            "Продукты": (500, 2500),
            "Транспорт": (50, 300),
            "Доставка еды": (400, 1200),
            "Развлечения": (500, 2000),
            "Одежда": (1000, 5000),
            "Здоровье": (300, 2000),
            "Связь": (300, 600),
        }
        
        days_of_week = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        
        transactions = []
        for i in range(60):
            date = datetime.now() - timedelta(days=i)
            day_name = days_of_week[date.weekday()]
            
            # Больше транзакций в будние дни
            num_transactions = random.randint(2, 5) if date.weekday() < 5 else random.randint(1, 3)
            
            for _ in range(num_transactions):
                category = random.choice(list(categories.keys()))
                min_amt, max_amt = categories[category]
                amount = round(random.uniform(min_amt, max_amt), 2)
                
                # Специальный паттерн: кофе по вторникам
                if day_name == "Вторник" and category == "Кафе и рестораны":
                    amount = round(random.uniform(320, 380), 2)
                
                transactions.append((
                    date.strftime("%Y-%m-%d %H:%M:%S"),
                    category,
                    amount,
                    f"{category} - покупка",
                    day_name
                ))
        
        cursor.executemany("""
            INSERT INTO transactions (date, category, amount, description, day_of_week)
            VALUES (?, ?, ?, ?, ?)
        """, transactions)
        
        # Добавляем цели
        goals = [
            ("Новый ноутбук", 85000, 12000, datetime.now().strftime("%Y-%m-%d"), 
             (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d")),
            ("Отпуск", 150000, 45000, datetime.now().strftime("%Y-%m-%d"),
             (datetime.now() + timedelta(days=270)).strftime("%Y-%m-%d")),
            ("Подушка безопасности", 200000, 78000, datetime.now().strftime("%Y-%m-%d"), None)
        ]
        
        cursor.executemany("""
            INSERT INTO goals (name, target_amount, current_amount, created_date, deadline)
            VALUES (?, ?, ?, ?, ?)
        """, goals)
        
        # Добавляем настройки лимитов
        limits = [
            ("Доставка еды", 15000),
            ("Развлечения", 20000),
            ("Кафе и рестораны", 10000)
        ]
        
        cursor.executemany("""
            INSERT INTO settings (category, limit_amount)
            VALUES (?, ?)
        """, limits)
        
        conn.commit()
        conn.close()
    
    def get_transactions(self, days: int = 30) -> List[Dict]:
        """Получить транзакции за последние N дней"""
        conn = self.connect()
        cursor = conn.cursor()
        
        date_from = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        cursor.execute("""
            SELECT * FROM transactions 
            WHERE date >= ?
            ORDER BY date DESC
        """, (date_from,))
        
        transactions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return transactions
    
    def get_spending_by_category(self, days: int = 30) -> Dict[str, float]:
        """Получить расходы по категориям"""
        conn = self.connect()
        cursor = conn.cursor()
        
        date_from = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        cursor.execute("""
            SELECT category, SUM(amount) as total
            FROM transactions
            WHERE date >= ?
            GROUP BY category
            ORDER BY total DESC
        """, (date_from,))
        
        result = {row['category']: row['total'] for row in cursor.fetchall()}
        conn.close()
        return result
    
    def get_goals(self) -> List[Dict]:
        """Получить все цели"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM goals ORDER BY id")
        goals = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return goals
    
    def update_goal_amount(self, goal_id: int, amount: float):
        """Обновить сумму цели"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE goals 
            SET current_amount = current_amount + ?
            WHERE id = ?
        """, (amount, goal_id))
        
        conn.commit()
        conn.close()
    
    def get_total_balance(self) -> float:
        """Получить общий баланс (симуляция)"""
        return round(random.uniform(45000, 125000), 2)
    
    def save_ai_advice(self, advice_type: str, message: str, data: Optional[str] = None):
        """Сохранить AI-совет"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO ai_advice (date, advice_type, message, data)
            VALUES (?, ?, ?, ?)
        """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), advice_type, message, data))
        
        conn.commit()
        conn.close()
    
    def get_recent_advice(self, limit: int = 10) -> List[Dict]:
        """Получить последние советы"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM ai_advice
            ORDER BY date DESC
            LIMIT ?
        """, (limit,))
        
        advice = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return advice
    
    def update_advice_status(self, advice_id: int, status: str):
        """Обновить статус совета (принят/отклонен)"""
        conn = self.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE ai_advice 
            SET status = ?
            WHERE id = ?
        """, (status, advice_id))
        
        conn.commit()
        conn.close()
