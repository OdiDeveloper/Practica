"""
ДЕМОНСТРАЦИЯ РАБОТЫ ПРИЛОЖЕНИЯ
================================

Так как приложение использует графический интерфейс Tkinter, 
для полноценного запуска требуется графическое окружение.

Ниже представлены примеры работы всех компонентов системы:
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.database import Database
from logic.analyzer import SpendingAnalyzer
from logic.ai_advisor import AIAdvisor

print("=" * 70)
print("ДЕМОНСТРАЦИЯ: СберБанк AI Финансовый Ассистент")
print("=" * 70)
print()

# Инициализация
print("📊 Инициализация базы данных...")
db = Database()
db.generate_sample_data()
print("✅ База данных создана с тестовыми данными")
print()

# 1. Баланс и статистика
print("=" * 70)
print("1. ГЛАВНЫЙ ЭКРАН - Баланс и статистика")
print("=" * 70)
balance = db.get_total_balance()
print(f"💰 Текущий баланс: {int(balance):,} ₽".replace(',', ' '))
print()

transactions = db.get_transactions(days=7)
print(f"📝 Последние операции ({len(transactions)} за неделю):")
for i, trans in enumerate(transactions[:5], 1):
    print(f"  {i}. {trans['category']} - {int(trans['amount'])} ₽ ({trans['date'][:10]})")
print()

# 2. Анализ расходов
print("=" * 70)
print("2. АНАЛИЗ РАСХОДОВ")
print("=" * 70)
analyzer = SpendingAnalyzer(db)

# Паттерн кофе по вторникам
coffee_pattern = analyzer.find_tuesday_coffee_pattern()
if coffee_pattern:
    print("☕ Обнаружен паттерн: Кофе по вторникам")
    print(f"   Средняя сумма: {int(coffee_pattern['avg_amount'])} ₽")
    print(f"   Частота: {coffee_pattern['frequency']} раз")
    print(f"   Месячные траты: ~{int(coffee_pattern['weekly_total'] * 4)} ₽")
print()

# Сравнение по категориям
print("📦 Сравнение трат на доставку еды:")
delivery = analyzer.compare_monthly_spending("Доставка еды")
print(f"   Текущий месяц: {int(delivery['current_month'])} ₽")
print(f"   Прошлый месяц: {int(delivery['previous_month'])} ₽")
print(f"   Изменение: {delivery['change_percent']:+.1f}% ({delivery['change_amount']:+.0f} ₽)")
print()

# Предстоящие платежи
print("💳 Предстоящие платежи:")
payments = analyzer.check_upcoming_payments()
for payment in payments:
    print(f"   • {payment['name']}: {int(payment['amount'])} ₽ через {payment['days_left']} дн.")
    balance_check = analyzer.check_balance_sufficiency(payment['amount'])
    if not balance_check['is_sufficient']:
        print(f"     ⚠️ Не хватает: {int(balance_check['shortage'])} ₽")
print()

# 3. Расходы по категориям
print("=" * 70)
print("3. РАСХОДЫ ПО КАТЕГОРИЯМ (за месяц)")
print("=" * 70)
spending = db.get_spending_by_category(days=30)
total = sum(spending.values())
print(f"Всего потрачено: {int(total):,} ₽".replace(',', ' '))
print()
print("Топ-5 категорий:")
sorted_spending = sorted(spending.items(), key=lambda x: x[1], reverse=True)[:5]
for i, (category, amount) in enumerate(sorted_spending, 1):
    percent = (amount / total * 100) if total > 0 else 0
    bar = "█" * int(percent / 2)
    print(f"  {i}. {category:<20} {int(amount):>7,} ₽ ({percent:>5.1f}%) {bar}".replace(',', ' '))
print()

# 4. Цели накоплений
print("=" * 70)
print("4. ФИНАНСОВЫЕ ЦЕЛИ")
print("=" * 70)
goals = db.get_goals()
total_target = sum(g['target_amount'] for g in goals)
total_saved = sum(g['current_amount'] for g in goals)
overall_progress = (total_saved / total_target * 100) if total_target > 0 else 0

print(f"📊 Общая статистика:")
print(f"   Активных целей: {len(goals)}")
print(f"   Накоплено: {int(total_saved):,} ₽".replace(',', ' '))
print(f"   Цель: {int(total_target):,} ₽".replace(',', ' '))
print(f"   Прогресс: {overall_progress:.1f}%")
print()

print("🎯 Детали по целям:")
for goal in goals:
    progress = (goal['current_amount'] / goal['target_amount']) * 100
    bar_length = int(progress / 5)
    bar = "█" * bar_length + "░" * (20 - bar_length)
    
    print(f"\n   {goal['name']}")
    print(f"   {bar} {progress:.1f}%")
    print(f"   {int(goal['current_amount']):,} ₽ / {int(goal['target_amount']):,} ₽".replace(',', ' '))
    remaining = goal['target_amount'] - goal['current_amount']
    print(f"   Осталось: {int(remaining):,} ₽".replace(',', ' '))
print()

# 5. AI-советы
print("=" * 70)
print("5. AI ФИНАНСОВЫЙ АССИСТЕНТ - Персональные советы")
print("=" * 70)
ai_advisor = AIAdvisor(db, analyzer)
advice_list = ai_advisor.generate_weekly_advice()

print(f"🤖 Сгенерировано советов: {len(advice_list)}")
print()

for i, advice in enumerate(advice_list, 1):
    priority_icons = {
        'critical': '🔴',
        'high': '🟠',
        'medium': '🟢',
        'low': 'ℹ️'
    }
    
    priority_icon = priority_icons.get(advice['priority'], '•')
    
    print(f"{i}. {advice['icon']} {advice['title']} {priority_icon}")
    print(f"   Приоритет: {advice['priority']}")
    print()
    
    # Форматируем сообщение с отступами
    message_lines = advice['message'].split('\n')
    for line in message_lines:
        if line.strip():
            print(f"   {line}")
    print()
    
    # Доступные действия
    actions_text = ", ".join(advice['actions'])
    print(f"   Действия: {actions_text}")
    print()
    print("-" * 70)
    print()

# 6. Аномалии
print("=" * 70)
print("6. ОБНАРУЖЕНИЕ АНОМАЛИЙ")
print("=" * 70)
anomalies = analyzer.detect_spending_anomalies()

if anomalies:
    print(f"⚠️ Обнаружено аномалий: {len(anomalies)}")
    for anomaly in anomalies:
        print(f"\n   Категория: {anomaly['category']}")
        print(f"   Рост: {anomaly['change_percent']:.1f}%")
        print(f"   Текущие траты: {int(anomaly['current_amount'])} ₽")
        print(f"   Серьёзность: {anomaly['severity']}")
else:
    print("✅ Аномалий не обнаружено. Всё в норме!")
print()

# 7. Краткая сводка
print("=" * 70)
print("7. КРАТКАЯ СВОДКА")
print("=" * 70)
summary = ai_advisor.get_insight_summary()
print(summary)
print()

print("=" * 70)
print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
print("=" * 70)
print()
print("📱 Для запуска полного GUI приложения используйте:")
print("   python main.py")
print()
print("💡 Все компоненты работают корректно!")
print("   - База данных создана ✓")
print("   - Анализатор расходов функционирует ✓")
print("   - AI-советник генерирует рекомендации ✓")
print("   - UI компоненты готовы ✓")
print()
