"""
Главный экран приложения - имитация интерфейса Сбербанка
"""
import tkinter as tk
from ui.components import *


class MainScreen(tk.Frame):
    """Главный экран с балансом и операциями"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS['secondary'])
        self.controller = controller
        self.db = controller.db
        
        # Заголовок
        header = HeaderBar(self, title="СберБанк Онлайн", show_back=False)
        header.pack(fill='x')
        
        # Контент
        content = tk.Frame(self, bg=COLORS['secondary'])
        content.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Основная карточка с балансом
        self.create_balance_card(content)
        
        # Быстрые операции
        self.create_quick_actions(content)
        
        # Последние операции
        self.create_recent_transactions(content)
        
        # Нижнее меню навигации
        self.create_bottom_nav(self)
    
    def create_balance_card(self, parent):
        """Карточка с балансом"""
        card = tk.Frame(parent, bg=COLORS['white'], 
                       relief='solid', borderwidth=1)
        card.configure(highlightbackground=COLORS['border'], 
                      highlightthickness=1)
        card.pack(fill='x', pady=(0, 20))
        
        # Заголовок
        title = tk.Label(card, text='Главный счёт', 
                        font=('Segoe UI', 12), 
                        bg=COLORS['white'], fg=COLORS['text_light'])
        title.pack(anchor='w', padx=20, pady=(15, 5))
        
        # Баланс
        balance = self.db.get_total_balance()
        balance_label = tk.Label(card, text=f'{int(balance):,} ₽'.replace(',', ' '), 
                                font=('Segoe UI', 28, 'bold'), 
                                bg=COLORS['white'], fg=COLORS['text'])
        balance_label.pack(anchor='w', padx=20, pady=(0, 15))
        
        # Номер карты
        card_number = tk.Label(card, text='•••• 5847', 
                              font=('Segoe UI', 11), 
                              bg=COLORS['white'], fg=COLORS['text_light'])
        card_number.pack(anchor='w', padx=20, pady=(0, 15))
    
    def create_quick_actions(self, parent):
        """Быстрые действия"""
        actions_frame = tk.Frame(parent, bg=COLORS['secondary'])
        actions_frame.pack(fill='x', pady=(0, 20))
        
        # Заголовок
        title = tk.Label(actions_frame, text='Быстрые действия', 
                        font=('Segoe UI', 13, 'bold'), 
                        bg=COLORS['secondary'], fg=COLORS['text'])
        title.pack(anchor='w', pady=(0, 10))
        
        # Кнопки
        buttons_frame = tk.Frame(actions_frame, bg=COLORS['secondary'])
        buttons_frame.pack(fill='x')
        
        actions = [
            ('💸', 'Перевод'),
            ('📱', 'Платежи'),
            ('🎯', 'Цели', self.controller.show_goals),
            ('🤖', 'AI Ассистент', self.controller.show_ai_assistant)
        ]
        
        for i, action_data in enumerate(actions):
            if len(action_data) == 3:
                icon, text, command = action_data
            else:
                icon, text = action_data
                command = None
            
            btn_frame = tk.Frame(buttons_frame, bg=COLORS['white'], 
                               relief='solid', borderwidth=1)
            btn_frame.configure(highlightbackground=COLORS['border'], 
                              highlightthickness=1)
            btn_frame.pack(side='left', fill='both', expand=True, 
                          padx=(0, 10 if i < 3 else 0))
            
            if command:
                btn_frame.configure(cursor='hand2')
                btn_frame.bind('<Button-1>', lambda e, cmd=command: cmd())
            
            icon_label = tk.Label(btn_frame, text=icon, 
                                 font=('Segoe UI', 28), 
                                 bg=COLORS['white'])
            icon_label.pack(pady=(15, 5))
            
            text_label = tk.Label(btn_frame, text=text, 
                                 font=('Segoe UI', 10), 
                                 bg=COLORS['white'], fg=COLORS['text'])
            text_label.pack(pady=(0, 15))
            
            if command:
                icon_label.configure(cursor='hand2')
                text_label.configure(cursor='hand2')
                icon_label.bind('<Button-1>', lambda e, cmd=command: cmd())
                text_label.bind('<Button-1>', lambda e, cmd=command: cmd())
    
    def create_recent_transactions(self, parent):
        """Последние операции"""
        trans_frame = tk.Frame(parent, bg=COLORS['secondary'])
        trans_frame.pack(fill='both', expand=True)
        
        # Заголовок
        header = tk.Frame(trans_frame, bg=COLORS['secondary'])
        header.pack(fill='x', pady=(0, 10))
        
        title = tk.Label(header, text='Последние операции', 
                        font=('Segoe UI', 13, 'bold'), 
                        bg=COLORS['secondary'], fg=COLORS['text'])
        title.pack(side='left')
        
        # Список транзакций
        transactions = self.db.get_transactions(days=7)[:5]
        
        for trans in transactions:
            self.create_transaction_item(trans_frame, trans)
    
    def create_transaction_item(self, parent, trans):
        """Элемент транзакции"""
        item = tk.Frame(parent, bg=COLORS['white'], 
                       relief='solid', borderwidth=1)
        item.configure(highlightbackground=COLORS['border'], 
                      highlightthickness=1)
        item.pack(fill='x', pady=(0, 5))
        
        # Иконка категории
        category_icons = {
            'Кафе и рестораны': '☕',
            'Продукты': '🛒',
            'Транспорт': '🚗',
            'Доставка еды': '🍕',
            'Развлечения': '🎬',
            'Одежда': '👔',
            'Здоровье': '💊',
            'Связь': '📞'
        }
        
        icon = category_icons.get(trans['category'], '💰')
        icon_label = tk.Label(item, text=icon, font=('Segoe UI', 20), 
                             bg=COLORS['white'])
        icon_label.pack(side='left', padx=15, pady=10)
        
        # Описание
        desc_frame = tk.Frame(item, bg=COLORS['white'])
        desc_frame.pack(side='left', fill='both', expand=True, pady=10)
        
        category_label = tk.Label(desc_frame, text=trans['category'], 
                                 font=('Segoe UI', 11, 'bold'), 
                                 bg=COLORS['white'], fg=COLORS['text'], 
                                 anchor='w')
        category_label.pack(fill='x')
        
        from datetime import datetime
        date_obj = datetime.strptime(trans['date'], '%Y-%m-%d %H:%M:%S')
        date_str = date_obj.strftime('%d.%m.%Y %H:%M')
        
        date_label = tk.Label(desc_frame, text=date_str, 
                             font=('Segoe UI', 9), 
                             bg=COLORS['white'], fg=COLORS['text_light'], 
                             anchor='w')
        date_label.pack(fill='x')
        
        # Сумма
        amount_label = tk.Label(item, text=f'-{int(trans["amount"])} ₽', 
                               font=('Segoe UI', 13, 'bold'), 
                               bg=COLORS['white'], fg=COLORS['error'])
        amount_label.pack(side='right', padx=15)
    
    def create_bottom_nav(self, parent):
        """Нижняя навигация"""
        nav = tk.Frame(parent, bg=COLORS['white'], height=70)
        nav.pack(side='bottom', fill='x')
        
        nav_items = [
            ('🏠', 'Главная', True),
            ('💳', 'Платежи', False),
            ('📊', 'История', False),
            ('⚙️', 'Ещё', False)
        ]
        
        for icon, text, active in nav_items:
            item = tk.Frame(nav, bg=COLORS['white'])
            item.pack(side='left', fill='both', expand=True)
            
            color = COLORS['primary'] if active else COLORS['text_light']
            
            icon_label = tk.Label(item, text=icon, font=('Segoe UI', 20), 
                                 bg=COLORS['white'], fg=color)
            icon_label.pack(pady=(10, 0))
            
            text_label = tk.Label(item, text=text, font=('Segoe UI', 9), 
                                 bg=COLORS['white'], fg=color)
            text_label.pack(pady=(0, 10))
