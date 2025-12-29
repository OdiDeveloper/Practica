#!/usr/bin/env python3
# -*- coding: utf-8 -*- 
"""
Тестовый скрипт для проверки AI-логики без GUI
(согласован с реальным API Database)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.database import Database
from logic.ai_advisor import AIAdvisor
from logic.analyzer import SpendingAnalyzer




def print_separator(char='=', length=60):
    print(char * length)


def main():
    print_separator()
    print("  ТЕСТ AI ФИНАНСОВОГО АССИСТЕНТА")
    print_separator()

    # ------------------------------------------------------------------
    # [1] Инициализация базы данных
    # ------------------------------------------------------------------
    print("\n[1] Инициализация базы данных...")
    db = Database()
    db.generate_sample_data()
    print("✅ База данных создана и заполнена тестовыми данными")

    # ------------------------------------------------------------------
    # [2] Получение базовой информации
    # ------------------------------------------------------------------
    print("\n[2] Получение информации о пользователе...")

    balance = db.get_total_balance()
    print(f"💰 Общий баланс: {balance:,.2f} ₽")

    # ------------------------------------------------------------------
    # [3] Финансовые цели
    # ------------------------------------------------------------------
    print("\n[3] Финансовые цели:")
    goals = db.get_goals()

    if goals:
        for i, goal in enumerate(goals, 1):
            progress = (
                goal["current_amount"] / goal["target_amount"] * 100
                if goal["target_amount"] else 0
            )
            print(f"\n   {i}. {goal['name']}")
            print(f"      Цель: {goal['target_amount']:,.0f} ₽")
            print(f"      Накоплено: {goal['current_amount']:,.0f} ₽")
            print(f"      Прогресс: {progress:.1f}%")
    else:
        print("   Цели не заданы")

    # ------------------------------------------------------------------
    # [4] Анализ транзакций
    # ------------------------------------------------------------------
    print("\n[4] Анализ транзакций за последние 30 дней...")
    transactions = db.get_transactions(days=30)
    print(f"📊 Всего операций: {len(transactions)}")

    print("\n   Последние операции:")
        
        
    for i, trans in enumerate(transactions[:5], 1):
        date_str = trans["date"]
        category = trans["category"]
        description = trans["description"]
        amount = trans["amount"]

    print(f"   {i}. {category}: {description}")
    print(f"      -{amount:,.2f} ₽ ({date_str[:10]})")


    # ------------------------------------------------------------------
    # [5] Инициализация AI-ассистента
    # ------------------------------------------------------------------
    print("\n[5] Инициализация AI-ассистента...")
  
    analyzer = SpendingAnalyzer(db)
    advisor = AIAdvisor(db, analyzer)


    print("✅ AI-ассистент готов к работе")

    # ------------------------------------------------------------------
    # [6] Анализ расходов по категориям
    # ------------------------------------------------------------------
          
    print("\n[6] Анализ расходов по категориям за месяц:")
    spending = db.get_spending_by_category(days=30)

    for category, total in sorted(spending.items(), key=lambda x: x[1], reverse=True):
        print(f"   • {category}: {total:,.0f} ₽")





    # ------------------------------------------------------------------
    # [7] Генерация AI-рекомендаций
    # ------------------------------------------------------------------
    print("\n[7] Генерация персонализированных рекомендаций...")
    print_separator()


    advices = advisor.generate_weekly_advice()


    if advices:
        print(f"\n✨ Сгенерировано {len(advices)} рекомендаций:\n")
        for i, advice in enumerate(advices, 1):
            print_separator()
            print(f"РЕКОМЕНДАЦИЯ #{i}")
            print(f"Тип: {advice['type'].upper()}")
            print_separator()
          
            if "icon" in advice:
                print(f"\nИконка: {advice['icon']}")

            print(advice["message"])

            if "priority" in advice:
                print(f"\nПриоритет: {advice['priority']}")

            

            if "metadata" in advice:
                print("\nМетаданные:")
                for k, v in advice["metadata"].items():
                    if isinstance(v, float):
                        print(f"  • {k}: {v:,.2f}")
                    else:
                        print(f"  • {k}: {v}")
    else:
        print("\n🎉 Отлично! Новых рекомендаций нет.")

    # ------------------------------------------------------------------
    # [8] Итоговая статистика
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 60)
    print(f"\n📊 Транзакций: {len(transactions)}")
    print(f"🎯 Целей: {len(goals)}")
    print(f"🤖 AI-рекомендаций: {len(advices)}")
    print("\n✅ ТЕСТ ЗАВЕРШЁН УСПЕШНО!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
