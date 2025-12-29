"""
Экран целей и накоплений
"""
import tkinter as tk
from ui.components import *


class GoalsScreen(tk.Frame):
    """Экран целей"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS['secondary'])
        self.controller = controller
        self.db = controller.db
        
        # Заголовок
        header = HeaderBar(self, title="Мои цели", 
                          show_back=True, 
                          back_command=self.controller.show_main_screen)
        header.pack(fill='x')
        
        # Контент
        content = tk.Frame(self, bg=COLORS['secondary'])
        content.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Общая статистика
        self.create_stats(content)
        
        # Список целей
        self.create_goals_list(content)
    
    def create_stats(self, parent):
        """Статистика по целям"""
        stats_frame = tk.Frame(parent, bg=COLORS['secondary'])
        stats_frame.pack(fill='x', pady=(0, 20))
        
        goals = self.db.get_goals()
        total_target = sum(g['target_amount'] for g in goals)
        total_saved = sum(g['current_amount'] for g in goals)
        total_progress = (total_saved / total_target * 100) if total_target > 0 else 0
        
        # Карточки статистики
        stat_cards = [
            ('🎯', f'{len(goals)}', 'Активных целей', COLORS['primary']),
            ('💰', f'{int(total_saved):,} ₽'.replace(',', ' '), 'Накоплено', COLORS['success']),
            ('📈', f'{int(total_progress)}%', 'Общий прогресс', COLORS['warning'])
        ]
        
        cards_container = tk.Frame(stats_frame, bg=COLORS['secondary'])
        cards_container.pack(fill='x')
        
        for i, (icon, value, title, color) in enumerate(stat_cards):
            card = StatCard(cards_container, title, value, icon, color)
            card.pack(side='left', fill='both', expand=True, 
                     padx=(0, 10 if i < 2 else 0))
    
    def create_goals_list(self, parent):
        """Список целей"""
        # Заголовок
        title = tk.Label(parent, text='Ваши цели', 
                        font=('Segoe UI', 14, 'bold'), 
                        bg=COLORS['secondary'], fg=COLORS['text'])
        title.pack(anchor='w', pady=(0, 15))
        
        # Цели
        goals = self.db.get_goals()
        
        for goal in goals:
            self.create_goal_card(parent, goal)
    
    def create_goal_card(self, parent, goal):
        """Карточка цели"""
        card = tk.Frame(parent, bg=COLORS['white'], 
                       relief='solid', borderwidth=1)
        card.configure(highlightbackground=COLORS['border'], 
                      highlightthickness=1)
        card.pack(fill='x', pady=(0, 15))
        
        # Заголовок цели
        header = tk.Frame(card, bg=COLORS['white'])
        header.pack(fill='x', padx=20, pady=(15, 10))
        
        # Иконка
        goal_icons = {
            'ноутбук': '💻',
            'отпуск': '✈️',
            'безопасности': '🛡️'
        }
        
        icon = '🎯'
        for key, emoji in goal_icons.items():
            if key in goal['name'].lower():
                icon = emoji
                break
        
        icon_label = tk.Label(header, text=icon, font=('Segoe UI', 28), 
                             bg=COLORS['white'])
        icon_label.pack(side='left', padx=(0, 15))
        
        # Название и дедлайн
        info_frame = tk.Frame(header, bg=COLORS['white'])
        info_frame.pack(side='left', fill='both', expand=True)
        
        name_label = tk.Label(info_frame, text=goal['name'], 
                             font=('Segoe UI', 13, 'bold'), 
                             bg=COLORS['white'], fg=COLORS['text'], 
                             anchor='w')
        name_label.pack(fill='x')
        
        if goal.get('deadline'):
            from datetime import datetime
            deadline = datetime.strptime(goal['deadline'], '%Y-%m-%d')
            deadline_str = deadline.strftime('%d.%m.%Y')
            
            deadline_label = tk.Label(info_frame, 
                                     text=f'До {deadline_str}', 
                                     font=('Segoe UI', 9), 
                                     bg=COLORS['white'], 
                                     fg=COLORS['text_light'], 
                                     anchor='w')
            deadline_label.pack(fill='x', pady=(3, 0))
        
        # Прогресс
        progress_frame = tk.Frame(card, bg=COLORS['white'])
        progress_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        current = goal['current_amount']
        target = goal['target_amount']
        progress_percent = (current / target * 100) if target > 0 else 0
        
        progress_bar = ProgressBar(progress_frame, width=500, height=25, 
                                  progress=progress_percent, 
                                  bg=COLORS['white'])
        progress_bar.pack(fill='x')
        
        # Суммы
        amounts_frame = tk.Frame(card, bg=COLORS['white'])
        amounts_frame.pack(fill='x', padx=20, pady=(5, 15))
        
        current_label = tk.Label(amounts_frame, 
                                text=f'{int(current):,} ₽'.replace(',', ' '), 
                                font=('Segoe UI', 11, 'bold'), 
                                bg=COLORS['white'], fg=COLORS['primary'])
        current_label.pack(side='left')
        
        target_label = tk.Label(amounts_frame, 
                               text=f'из {int(target):,} ₽'.replace(',', ' '), 
                               font=('Segoe UI', 11), 
                               bg=COLORS['white'], fg=COLORS['text_light'])
        target_label.pack(side='left', padx=(5, 0))
        
        remaining = target - current
        remaining_label = tk.Label(amounts_frame, 
                                  text=f'Осталось: {int(remaining):,} ₽'.replace(',', ' '), 
                                  font=('Segoe UI', 10), 
                                  bg=COLORS['white'], fg=COLORS['text_light'])
        remaining_label.pack(side='right')
        
        # Кнопка пополнения
        button_frame = tk.Frame(card, bg=COLORS['white'])
        button_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        add_btn = RoundedButton(button_frame, '➕ Пополнить', 
                               command=lambda g=goal: self.add_to_goal(g),
                               width=150, height=40, radius=8)
        add_btn.pack(side='left')
    
    def add_to_goal(self, goal):
        """Добавить средства к цели"""
        # Простой диалог для демо
        from tkinter import simpledialog
        
        amount = simpledialog.askfloat(
            'Пополнение цели',
            f'Сколько хотите добавить к цели "{goal["name"]}"?',
            minvalue=0
        )
        
        if amount:
            self.db.update_goal_amount(goal['id'], amount)
            tk.messagebox.showinfo(
                'Успешно!',
                f'Добавлено {int(amount)} ₽ к цели "{goal["name"]}"'
            )
            # Перезагрузка экрана
            self.controller.show_goals()
