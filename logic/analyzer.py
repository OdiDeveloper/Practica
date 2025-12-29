"""
Анализатор расходов - выявление паттернов и аномалий
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import json


class SpendingAnalyzer:
    def __init__(self, db):
        self.db = db
    
    def analyze_weekly_patterns(self) -> Dict[str, List[Dict]]:
        """Анализ еженедельных паттернов трат"""
        transactions = self.db.get_transactions(days=60)
        
        # Группировка по дням недели и категориям
        patterns = defaultdict(lambda: defaultdict(list))
        
        for trans in transactions:
            day = trans['day_of_week']
            category = trans['category']
            amount = trans['amount']
            patterns[day][category].append(amount)
        
        # Вычисление средних значений
        result = {}
        for day, categories in patterns.items():
            result[day] = []
            for category, amounts in categories.items():
                if len(amounts) >= 3:  # Минимум 3 транзакции для паттерна
                    avg_amount = sum(amounts) / len(amounts)
                    result[day].append({
                        'category': category,
                        'avg_amount': round(avg_amount, 2),
                        'frequency': len(amounts),
                        'total': round(sum(amounts), 2)
                    })
        
        return result
    
    def find_tuesday_coffee_pattern(self) -> Optional[Dict]:
        """Специальный анализ паттерна кофе по вторникам"""
        patterns = self.analyze_weekly_patterns()
        
        if 'Вторник' not in patterns:
            return None
        
        tuesday_data = patterns['Вторник']
        for item in tuesday_data:
            if item['category'] == 'Кафе и рестораны' and item['frequency'] >= 4:
                return {
                    'day': 'Вторник',
                    'category': 'Кафе и рестораны',
                    'avg_amount': item['avg_amount'],
                    'frequency': item['frequency'],
                    'weekly_total': item['avg_amount'] * 4  # Примерно 4 вторника в месяце
                }
        
        return None
    
    def compare_monthly_spending(self, category: str) -> Dict[str, float]:
        """Сравнение трат по категории за этот и прошлый месяц"""
        # Текущий месяц
        current_month_transactions = self.db.get_transactions(days=30)
        current_total = sum(
            t['amount'] for t in current_month_transactions 
            if t['category'] == category
        )
        
        # Предыдущий месяц (30-60 дней назад)
        all_transactions = self.db.get_transactions(days=60)
        date_30_days_ago = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        previous_total = sum(
            t['amount'] for t in all_transactions
            if t['category'] == category and t['date'] < date_30_days_ago
        )
        
        if previous_total > 0:
            change_percent = ((current_total - previous_total) / previous_total) * 100
        else:
            change_percent = 0
        
        return {
            'category': category,
            'current_month': round(current_total, 2),
            'previous_month': round(previous_total, 2),
            'change_percent': round(change_percent, 2),
            'change_amount': round(current_total - previous_total, 2)
        }
    
    def check_upcoming_payments(self) -> List[Dict]:
        """Проверка предстоящих платежей (симуляция)"""
        # Для демо создаём фиктивные предстоящие платежи
        today = datetime.now()
        
        payments = [
            {
                'name': 'Ипотека',
                'amount': 25000,
                'date': (today + timedelta(days=3)).strftime("%Y-%m-%d"),
                'days_left': 3,
                'recurring': True
            },
            {
                'name': 'Коммунальные услуги',
                'amount': 4500,
                'date': (today + timedelta(days=7)).strftime("%Y-%m-%d"),
                'days_left': 7,
                'recurring': True
            }
        ]
        
        return payments
    
    def check_balance_sufficiency(self, required_amount: float) -> Dict:
        """Проверка достаточности средств"""
        balance = self.db.get_total_balance()
        goals = self.db.get_goals()
        
        # Находим подушку безопасности
        safety_cushion = next(
            (g for g in goals if 'безопасности' in g['name'].lower()), 
            None
        )
        
        is_sufficient = balance >= required_amount
        can_transfer_from_cushion = (
            safety_cushion and 
            safety_cushion['current_amount'] >= required_amount
        )
        
        return {
            'balance': balance,
            'required': required_amount,
            'is_sufficient': is_sufficient,
            'shortage': max(0, required_amount - balance),
            'can_transfer_from_cushion': can_transfer_from_cushion,
            'cushion_amount': safety_cushion['current_amount'] if safety_cushion else 0
        }
    
    def suggest_savings_from_pattern(self, pattern: Dict, goal_name: str) -> Dict:
        """Предложение автоматических накоплений из паттерна"""
        savings_percent = 0.1  # 10%
        weekly_savings = pattern['avg_amount'] * savings_percent
        monthly_savings = weekly_savings * 4  # 4 недели
        
        goals = self.db.get_goals()
        goal = next((g for g in goals if g['name'] == goal_name), None)
        
        if goal:
            remaining = goal['target_amount'] - goal['current_amount']
            months_to_goal = remaining / monthly_savings if monthly_savings > 0 else 0
        else:
            remaining = 0
            months_to_goal = 0
        
        return {
            'pattern': pattern,
            'savings_percent': savings_percent * 100,
            'weekly_savings': round(weekly_savings, 2),
            'monthly_savings': round(monthly_savings, 2),
            'goal': goal_name,
            'months_to_goal': round(months_to_goal, 1),
            'remaining_to_goal': round(remaining, 2) if goal else 0
        }
    
    def detect_spending_anomalies(self) -> List[Dict]:
        """Обнаружение аномалий в тратах"""
        anomalies = []
        
        # Проверяем рост трат по категориям
        categories = ['Доставка еды', 'Развлечения', 'Кафе и рестораны']
        
        for category in categories:
            comparison = self.compare_monthly_spending(category)
            if comparison['change_percent'] > 20:  # Рост более 20%
                anomalies.append({
                    'type': 'spending_increase',
                    'category': category,
                    'change_percent': comparison['change_percent'],
                    'current_amount': comparison['current_month'],
                    'severity': 'high' if comparison['change_percent'] > 30 else 'medium'
                })
        
        return anomalies
    
    def calculate_category_limits(self) -> Dict[str, float]:
        """Рассчитать рекомендуемые лимиты по категориям"""
        spending = self.db.get_spending_by_category(days=90)  # За 3 месяца
        
        limits = {}
        for category, total in spending.items():
            # Средний месячный расход + 15% буфер
            monthly_avg = total / 3
            recommended_limit = monthly_avg * 1.15
            limits[category] = round(recommended_limit, 2)
        
        return limits
