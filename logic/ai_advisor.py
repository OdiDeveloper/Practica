"""
AI-советник - генерация персонализированных финансовых советов
"""
from typing import List, Dict
import random
import json


class AIAdvisor:
    def __init__(self, db, analyzer):
        self.db = db
        self.analyzer = analyzer
    
    def generate_weekly_advice(self) -> List[Dict]:
        """Генерация еженедельных советов"""
        advice_list = []
        
        # 1. Анализ паттерна кофе по вторникам
        coffee_pattern = self.analyzer.find_tuesday_coffee_pattern()
        if coffee_pattern:
            advice = self._create_coffee_savings_advice(coffee_pattern)
            advice_list.append(advice)
        
        # 2. Проверка роста трат по категориям
        delivery_comparison = self.analyzer.compare_monthly_spending("Доставка еды")
        if delivery_comparison['change_percent'] > 25:
            advice = self._create_delivery_limit_advice(delivery_comparison)
            advice_list.append(advice)
        
        # 3. Проверка предстоящих платежей
        upcoming_payments = self.analyzer.check_upcoming_payments()
        for payment in upcoming_payments:
            if payment['days_left'] <= 3:
                balance_check = self.analyzer.check_balance_sufficiency(payment['amount'])
                if not balance_check['is_sufficient']:
                    advice = self._create_payment_warning_advice(payment, balance_check)
                    advice_list.append(advice)
        
        # 4. Общие рекомендации по накоплениям
        goals = self.db.get_goals()
        for goal in goals:
            if goal['current_amount'] < goal['target_amount']:
                progress = (goal['current_amount'] / goal['target_amount']) * 100
                if progress < 50:
                    advice = self._create_goal_progress_advice(goal)
                    advice_list.append(advice)
        
        # 5. Детекция аномалий
        anomalies = self.analyzer.detect_spending_anomalies()
        for anomaly in anomalies:
            if anomaly['severity'] == 'high':
                advice = self._create_anomaly_advice(anomaly)
                advice_list.append(advice)
        
        return advice_list[:5]  # Максимум 5 советов
    
    def _create_coffee_savings_advice(self, pattern: Dict) -> Dict:
        """Создать совет по накоплениям с кофе"""
        goals = self.db.get_goals()
        laptop_goal = next((g for g in goals if 'ноутбук' in g['name'].lower()), None)
        
        if laptop_goal:
            suggestion = self.analyzer.suggest_savings_from_pattern(
                pattern, 
                laptop_goal['name']
            )
            
            message = (
                f"💡 Я вижу, что вы каждый вторник тратите на кофе "
                f"примерно {int(pattern['avg_amount'])} рублей. "
                f"Предлагаю автоматически откладывать 10% от этой суммы "
                f"({int(suggestion['weekly_savings'])} ₽ в неделю) "
                f"на вашу цель \"{laptop_goal['name']}\". "
                f"\n\nТак вы накопите ~{int(suggestion['monthly_savings'])} ₽ в месяц "
                f"и достигнете цели за {suggestion['months_to_goal']} месяцев."
            )
        else:
            message = (
                f"💡 Я вижу, что вы каждый вторник тратите на кофе "
                f"примерно {int(pattern['avg_amount'])} рублей. "
                f"Предлагаю автоматически откладывать 10% от этой суммы "
                f"на накопления."
            )
        
        return {
            'id': random.randint(1000, 9999),
            'type': 'savings_suggestion',
            'icon': '☕',
            'title': 'Умные накопления с кофе',
            'message': message,
            'priority': 'medium',
            'actions': ['accept', 'decline', 'customize'],
            'data': json.dumps(pattern)
        }
    
    def _create_delivery_limit_advice(self, comparison: Dict) -> Dict:
        """Создать совет по лимиту на доставку"""
        recommended_limit = comparison['previous_month'] * 1.1  # +10% от прошлого месяца
        
        message = (
            f"📦 Вы тратите на доставку еды на "
            f"{int(comparison['change_percent'])}% больше, "
            f"чем в прошлом месяце "
            f"(+{int(comparison['change_amount'])} ₽).\n\n"
            f"Текущие траты: {int(comparison['current_month'])} ₽\n"
            f"Прошлый месяц: {int(comparison['previous_month'])} ₽\n\n"
            f"Хотите установить лимит {int(recommended_limit)} ₽ на следующий месяц?"
        )
        
        return {
            'id': random.randint(1000, 9999),
            'type': 'limit_suggestion',
            'icon': '🛵',
            'title': 'Рост трат на доставку',
            'message': message,
            'priority': 'high',
            'actions': ['accept', 'decline', 'customize'],
            'data': json.dumps({
                'category': 'Доставка еды',
                'recommended_limit': recommended_limit,
                'current_spending': comparison['current_month']
            })
        }
    
    def _create_payment_warning_advice(self, payment: Dict, balance_check: Dict) -> Dict:
        """Создать предупреждение о платеже"""
        if balance_check['can_transfer_from_cushion']:
            message = (
                f"⚠️ Следующий платёж по категории \"{payment['name']}\" "
                f"будет списан через {payment['days_left']} дн. "
                f"({int(payment['amount'])} ₽)\n\n"
                f"На счёте недостаточно средств.\n"
                f"Текущий баланс: {int(balance_check['balance'])} ₽\n"
                f"Нужно: {int(payment['amount'])} ₽\n"
                f"Не хватает: {int(balance_check['shortage'])} ₽\n\n"
                f"Перевести с подушки безопасности?"
            )
        else:
            message = (
                f"⚠️ Следующий платёж по категории \"{payment['name']}\" "
                f"будет списан через {payment['days_left']} дн. "
                f"({int(payment['amount'])} ₽)\n\n"
                f"На счёте недостаточно средств.\n"
                f"Пополните баланс на {int(balance_check['shortage'])} ₽"
            )
        
        return {
            'id': random.randint(1000, 9999),
            'type': 'payment_warning',
            'icon': '💳',
            'title': f'Предстоящий платёж: {payment["name"]}',
            'message': message,
            'priority': 'critical',
            'actions': ['transfer', 'remind', 'dismiss'],
            'data': json.dumps({
                'payment': payment,
                'balance_check': balance_check
            })
        }
    
    def _create_goal_progress_advice(self, goal: Dict) -> Dict:
        """Создать совет по прогрессу цели"""
        progress = (goal['current_amount'] / goal['target_amount']) * 100
        remaining = goal['target_amount'] - goal['current_amount']
        
        message = (
            f"🎯 Прогресс цели \"{goal['name']}\": {int(progress)}%\n\n"
            f"Накоплено: {int(goal['current_amount'])} ₽\n"
            f"Цель: {int(goal['target_amount'])} ₽\n"
            f"Осталось: {int(remaining)} ₽\n\n"
            f"Увеличьте ежемесячные отчисления на 2000 ₽, "
            f"чтобы достичь цели быстрее!"
        )
        
        return {
            'id': random.randint(1000, 9999),
            'type': 'goal_progress',
            'icon': '🎯',
            'title': f'Цель: {goal["name"]}',
            'message': message,
            'priority': 'low',
            'actions': ['increase', 'view', 'dismiss'],
            'data': json.dumps(goal)
        }
    
    def _create_anomaly_advice(self, anomaly: Dict) -> Dict:
        """Создать совет по аномалии"""
        message = (
            f"📊 Обнаружен необычный рост трат в категории "
            f"\"{anomaly['category']}\" на {int(anomaly['change_percent'])}%\n\n"
            f"Текущий месяц: {int(anomaly['current_amount'])} ₽\n\n"
            f"Рекомендую пересмотреть бюджет по этой категории."
        )
        
        return {
            'id': random.randint(1000, 9999),
            'type': 'anomaly_alert',
            'icon': '📈',
            'title': 'Необычная активность',
            'message': message,
            'priority': 'medium',
            'actions': ['view_details', 'set_limit', 'dismiss'],
            'data': json.dumps(anomaly)
        }
    
    def get_insight_summary(self) -> str:
        """Получить краткую сводку инсайтов"""
        spending = self.db.get_spending_by_category(days=30)
        total_spending = sum(spending.values())
        top_category = max(spending.items(), key=lambda x: x[1]) if spending else ('', 0)
        
        goals = self.db.get_goals()
        total_saved = sum(g['current_amount'] for g in goals)
        
        summary = (
            f"За последний месяц:\n"
            f"💰 Всего потрачено: {int(total_spending)} ₽\n"
            f"🏆 Топ категория: {top_category[0]} ({int(top_category[1])} ₽)\n"
            f"🎯 Накоплено на цели: {int(total_saved)} ₽"
        )
        
        return summary
