"""
Главный файл приложения - Персональный финансовый ассистент Сбербанка
Учебная работа
""" 
import tkinter as tk
from tkinter import ttk
import sys
import os

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.database import Database
from logic.analyzer import SpendingAnalyzer
from logic.ai_advisor import AIAdvisor
from ui.main_screen import MainScreen
from ui.ai_assistant_screen import AIAssistantScreen
from ui.goals_screen import GoalsScreen


class SberAIAssistantApp(tk.Tk):
    """Главное приложение"""
    
    def __init__(self):
        super().__init__()
        
        # Настройка окна
        self.title('СберБанк - AI Финансовый Ассистент')
        self.geometry('600x800')
        self.resizable(False, False)
        
        # Инициализация компонентов
        self.db = Database()
        self.db.generate_sample_data()
        
        self.analyzer = SpendingAnalyzer(self.db)
        self.ai_advisor = AIAdvisor(self.db, self.analyzer)
        
        # Контейнер для экранов
        self.container = tk.Frame(self)
        self.container.pack(fill='both', expand=True)
        
        # Словарь экранов
        self.frames = {}
        
        # Создание экранов
        self.create_screens()
        
        # Показываем главный экран
        self.show_main_screen()
    
    def create_screens(self):
        """Создание всех экранов приложения"""
        screen_classes = {
            'main': MainScreen,
            'ai_assistant': AIAssistantScreen,
            'goals': GoalsScreen
        }
        
        for name, ScreenClass in screen_classes.items():
            frame = ScreenClass(self.container, self)
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky='nsew')
    
    def show_screen(self, screen_name):
        """Показать указанный экран"""
        frame = self.frames.get(screen_name)
        if frame:
            frame.tkraise()
    
    def show_main_screen(self):
        """Показать главный экран"""
        self.show_screen('main')
    
    def show_ai_assistant(self):
        """Показать экран AI-ассистента"""
        # Перезагружаем советы при каждом открытии
        ai_screen = self.frames.get('ai_assistant')
        if ai_screen:
            ai_screen.load_advice()
        self.show_screen('ai_assistant')
    
    def show_goals(self):
        """Показать экран целей"""
        # Пересоздаём экран для обновления данных
        self.frames['goals'].destroy()
        self.frames['goals'] = GoalsScreen(self.container, self)
        self.frames['goals'].grid(row=0, column=0, sticky='nsew')
        self.show_screen('goals')


def main():
    """Точка входа в приложение"""
    try:
        app = SberAIAssistantApp()
        
        # Центрирование окна
        app.update_idletasks()
        width = app.winfo_width()
        height = app.winfo_height()
        x = (app.winfo_screenwidth() // 2) - (width // 2)
        y = (app.winfo_screenheight() // 2) - (height // 2)
        app.geometry(f'{width}x{height}+{x}+{y}')
        
        # Запуск приложения
        app.mainloop()
        
    except Exception as e:
        import traceback
        print(f"Ошибка запуска приложения: {e}")
        print(traceback.format_exc())


if __name__ == '__main__':
    main()
