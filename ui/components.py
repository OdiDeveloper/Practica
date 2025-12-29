"""
Переиспользуемые UI компоненты в стиле Сбербанка
"""
import tkinter as tk
from tkinter import ttk, font


# Цветовая схема Сбербанка
COLORS = {
    'primary': '#21A038',      # Зелёный Сбера
    'primary_dark': '#1a7f2c',
    'secondary': '#F5F5F5',    # Светло-серый фон
    'text': '#333333',
    'text_light': '#666666',
    'white': '#FFFFFF',
    'error': '#E31E24',        # Красный для предупреждений
    'warning': '#FF9800',
    'success': '#4CAF50',
    'border': '#E0E0E0',
    'card_bg': '#FAFAFA'
}


class Card(tk.Frame):
    """Карточка с тенью"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS['white'], **kwargs)
        self.configure(relief='flat', borderwidth=0)
        
        # Эффект тени через дополнительный фрейм
        self.shadow = tk.Frame(parent, bg='#DDDDDD')
        self.shadow.place(x=kwargs.get('x', 0) + 2, y=kwargs.get('y', 0) + 2, 
                         width=kwargs.get('width', 100) + 4, 
                         height=kwargs.get('height', 100) + 4)
        self.lift()


class RoundedButton(tk.Canvas):
    """Кнопка со скруглёнными углами"""
    def __init__(self, parent, text, command=None, bg=COLORS['primary'], 
                 fg=COLORS['white'], width=200, height=45, radius=10):
        super().__init__(parent, width=width, height=height, 
                        bg=parent['bg'], highlightthickness=0)
        
        self.command = command
        self.bg_color = bg
        self.fg_color = fg
        self.text = text
        self.radius = radius
        
        self.draw_button()
        self.bind('<Button-1>', self.on_click)
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
    
    def draw_button(self, color=None):
        """Отрисовка кнопки"""
        self.delete('all')
        
        color = color or self.bg_color
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        radius = self.radius
        
        # Рисуем скруглённый прямоугольник
        self.create_arc(0, 0, radius*2, radius*2, 
                       start=90, extent=90, fill=color, outline=color)
        self.create_arc(width-radius*2, 0, width, radius*2, 
                       start=0, extent=90, fill=color, outline=color)
        self.create_arc(0, height-radius*2, radius*2, height, 
                       start=180, extent=90, fill=color, outline=color)
        self.create_arc(width-radius*2, height-radius*2, width, height, 
                       start=270, extent=90, fill=color, outline=color)
        
        self.create_rectangle(radius, 0, width-radius, height, 
                            fill=color, outline=color)
        self.create_rectangle(0, radius, width, height-radius, 
                            fill=color, outline=color)
        
        # Текст
        self.create_text(width/2, height/2, text=self.text, 
                        fill=self.fg_color, font=('Segoe UI', 12, 'bold'))
    
    def on_enter(self, event):
        """Наведение мыши"""
        darker = self._darken_color(self.bg_color)
        self.draw_button(darker)
    
    def on_leave(self, event):
        """Уход мыши"""
        self.draw_button()
    
    def on_click(self, event):
        """Клик по кнопке"""
        if self.command:
            self.command()
    
    def _darken_color(self, color):
        """Затемнение цвета"""
        if color == COLORS['primary']:
            return COLORS['primary_dark']
        return color


class IconLabel(tk.Frame):
    """Метка с иконкой"""
    def __init__(self, parent, icon, text, **kwargs):
        super().__init__(parent, bg=kwargs.get('bg', COLORS['white']))
        
        # Иконка (эмодзи)
        icon_label = tk.Label(self, text=icon, font=('Segoe UI', 24), 
                             bg=self['bg'], fg=COLORS['text'])
        icon_label.pack(side='left', padx=(0, 10))
        
        # Текст
        text_label = tk.Label(self, text=text, font=('Segoe UI', 11), 
                             bg=self['bg'], fg=COLORS['text_light'], 
                             justify='left')
        text_label.pack(side='left', fill='both', expand=True)


class ProgressBar(tk.Canvas):
    """Прогресс-бар"""
    def __init__(self, parent, width=300, height=20, progress=0, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg=kwargs.get('bg', COLORS['white']), 
                        highlightthickness=0)
        
        self.progress = progress
        self.draw_progress()
    
    def draw_progress(self):
        """Отрисовка прогресса"""
        self.delete('all')
        
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        
        # Фон
        self.create_rectangle(0, 0, width, height, 
                            fill=COLORS['secondary'], outline=COLORS['border'])
        
        # Прогресс
        progress_width = width * (self.progress / 100)
        if progress_width > 0:
            self.create_rectangle(0, 0, progress_width, height, 
                                fill=COLORS['primary'], outline='')
        
        # Текст процентов
        self.create_text(width/2, height/2, 
                        text=f'{int(self.progress)}%', 
                        fill=COLORS['text'], font=('Segoe UI', 9, 'bold'))
    
    def set_progress(self, value):
        """Установить значение прогресса"""
        self.progress = max(0, min(100, value))
        self.draw_progress()


class HeaderBar(tk.Frame):
    """Заголовок страницы"""
    def __init__(self, parent, title, show_back=False, back_command=None):
        super().__init__(parent, bg=COLORS['primary'], height=60)
        self.pack_propagate(False)
        
        # Кнопка назад
        if show_back:
            back_btn = tk.Label(self, text='←', font=('Segoe UI', 20, 'bold'),
                               bg=COLORS['primary'], fg=COLORS['white'], 
                               cursor='hand2')
            back_btn.pack(side='left', padx=15)
            if back_command:
                back_btn.bind('<Button-1>', lambda e: back_command())
        
        # Заголовок
        title_label = tk.Label(self, text=title, font=('Segoe UI', 16, 'bold'),
                              bg=COLORS['primary'], fg=COLORS['white'])
        title_label.pack(side='left', padx=15)


class AdviceCard(tk.Frame):
    """Карточка AI-совета"""
    def __init__(self, parent, advice, on_accept=None, on_decline=None):
        super().__init__(parent, bg=COLORS['white'], 
                        relief='solid', borderwidth=1, bd=1)
        self.configure(highlightbackground=COLORS['border'], 
                      highlightthickness=1)
        
        self.advice = advice
        self.on_accept = on_accept
        self.on_decline = on_decline
        
        # Верхняя часть с иконкой и заголовком
        header = tk.Frame(self, bg=COLORS['white'])
        header.pack(fill='x', padx=15, pady=(15, 10))
        
        # Иконка
        icon_label = tk.Label(header, text=advice.get('icon', '💡'), 
                             font=('Segoe UI', 32), bg=COLORS['white'])
        icon_label.pack(side='left', padx=(0, 15))
        
        # Заголовок и приоритет
        title_frame = tk.Frame(header, bg=COLORS['white'])
        title_frame.pack(side='left', fill='both', expand=True)
        
        title_label = tk.Label(title_frame, text=advice.get('title', ''), 
                              font=('Segoe UI', 13, 'bold'), 
                              bg=COLORS['white'], fg=COLORS['text'], 
                              anchor='w')
        title_label.pack(fill='x')
        
        # Бадж приоритета
        priority = advice.get('priority', 'low')
        priority_colors = {
            'critical': COLORS['error'],
            'high': COLORS['warning'],
            'medium': COLORS['primary'],
            'low': COLORS['text_light']
        }
        priority_text = {
            'critical': '🔴 Критично',
            'high': '🟠 Важно',
            'medium': '🟢 Рекомендация',
            'low': 'ℹ️ Инфо'
        }
        
        priority_label = tk.Label(title_frame, 
                                 text=priority_text.get(priority, ''), 
                                 font=('Segoe UI', 9), 
                                 bg=COLORS['white'], 
                                 fg=priority_colors.get(priority),
                                 anchor='w')
        priority_label.pack(fill='x', pady=(3, 0))
        
        # Сообщение
        message_label = tk.Label(self, text=advice.get('message', ''), 
                                font=('Segoe UI', 11), 
                                bg=COLORS['white'], fg=COLORS['text_light'],
                                wraplength=550, justify='left', anchor='w')
        message_label.pack(fill='x', padx=15, pady=(0, 15))
        
        # Кнопки действий
        actions_frame = tk.Frame(self, bg=COLORS['white'])
        actions_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        actions = advice.get('actions', [])
        if 'accept' in actions:
            accept_btn = RoundedButton(actions_frame, 'Принять', 
                                      command=self._on_accept_click,
                                      width=140, height=40, radius=8)
            accept_btn.pack(side='left', padx=(0, 10))
        
        if 'decline' in actions:
            decline_btn = RoundedButton(actions_frame, 'Отклонить', 
                                       command=self._on_decline_click,
                                       bg=COLORS['secondary'], 
                                       fg=COLORS['text'],
                                       width=140, height=40, radius=8)
            decline_btn.pack(side='left')
    
    def _on_accept_click(self):
        """Обработка принятия совета"""
        if self.on_accept:
            self.on_accept(self.advice)
    
    def _on_decline_click(self):
        """Обработка отклонения совета"""
        if self.on_decline:
            self.on_decline(self.advice)


class StatCard(tk.Frame):
    """Карточка статистики"""
    def __init__(self, parent, title, value, icon='📊', color=COLORS['primary']):
        super().__init__(parent, bg=COLORS['white'], 
                        relief='solid', borderwidth=1)
        self.configure(highlightbackground=COLORS['border'], 
                      highlightthickness=1)
        
        # Иконка
        icon_label = tk.Label(self, text=icon, font=('Segoe UI', 32), 
                             bg=COLORS['white'])
        icon_label.pack(pady=(15, 5))
        
        # Значение
        value_label = tk.Label(self, text=value, 
                              font=('Segoe UI', 20, 'bold'), 
                              bg=COLORS['white'], fg=color)
        value_label.pack()
        
        # Заголовок
        title_label = tk.Label(self, text=title, 
                              font=('Segoe UI', 10), 
                              bg=COLORS['white'], fg=COLORS['text_light'])
        title_label.pack(pady=(5, 15))
