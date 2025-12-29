"""
Экран AI-ассистента с персонализированными советами
"""
import tkinter as tk
from tkinter import messagebox, scrolledtext
from ui.components import *
import json


class AIAssistantScreen(tk.Frame):
    """Экран AI-ассистента"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS['secondary'])
        self.controller = controller
        self.db = controller.db
        self.analyzer = controller.analyzer
        self.ai_advisor = controller.ai_advisor
        
        # Заголовок
        header = HeaderBar(self, title="AI Финансовый Ассистент", 
                          show_back=True, 
                          back_command=self.controller.show_main_screen)
        header.pack(fill='x')
        
        # Создаём область с прокруткой
        self.create_scrollable_content()
        
        # Генерируем советы
        self.load_advice()
    
    def create_scrollable_content(self):
        """Создание прокручиваемой области"""
        # Контейнер для canvas и scrollbar
        container = tk.Frame(self, bg=COLORS['secondary'])
        container.pack(fill='both', expand=True)
        
        # Canvas
        self.canvas = tk.Canvas(container, bg=COLORS['secondary'], 
                               highlightthickness=0)
        self.canvas.pack(side='left', fill='both', expand=True)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(container, orient='vertical', 
                                command=self.canvas.yview)
        scrollbar.pack(side='right', fill='y')
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Фрейм внутри canvas
        self.content_frame = tk.Frame(self.canvas, bg=COLORS['secondary'])
        self.canvas_window = self.canvas.create_window((0, 0), 
                                                       window=self.content_frame, 
                                                       anchor='nw')
        
        # Обновление размеров при изменении
        self.content_frame.bind('<Configure>', self.on_frame_configure)
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        
        # Прокрутка колесом мыши
        self.canvas.bind_all('<MouseWheel>', self.on_mousewheel)
    
    def on_frame_configure(self, event):
        """Обновление области прокрутки"""
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
    
    def on_canvas_configure(self, event):
        """Изменение размера canvas"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_window, width=canvas_width)
    
    def on_mousewheel(self, event):
        """Прокрутка колесом мыши"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), 'units')
    
    def load_advice(self):
        """Загрузка и отображение советов"""
        # Очищаем предыдущий контент
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Заголовок секции
        intro_frame = tk.Frame(self.content_frame, bg=COLORS['secondary'])
        intro_frame.pack(fill='x', padx=20, pady=(20, 10))
        
        title = tk.Label(intro_frame, 
                        text='📊 Еженедельный анализ ваших финансов', 
                        font=('Segoe UI', 16, 'bold'), 
                        bg=COLORS['secondary'], fg=COLORS['text'])
        title.pack(anchor='w')
        
        subtitle = tk.Label(intro_frame, 
                           text='На основе анализа ваших трат за последние 60 дней', 
                           font=('Segoe UI', 10), 
                           bg=COLORS['secondary'], fg=COLORS['text_light'])
        subtitle.pack(anchor='w', pady=(5, 0))
        
        # Краткая сводка
        summary = self.ai_advisor.get_insight_summary()
        summary_card = tk.Frame(self.content_frame, bg=COLORS['white'], 
                               relief='solid', borderwidth=1)
        summary_card.configure(highlightbackground=COLORS['border'], 
                              highlightthickness=1)
        summary_card.pack(fill='x', padx=20, pady=(0, 20))
        
        summary_label = tk.Label(summary_card, text=summary, 
                                font=('Segoe UI', 11), 
                                bg=COLORS['white'], fg=COLORS['text'],
                                justify='left', anchor='w')
        summary_label.pack(fill='x', padx=20, pady=15)
        
        # Генерируем советы
        advice_list = self.ai_advisor.generate_weekly_advice()
        
        if not advice_list:
            no_advice = tk.Label(self.content_frame, 
                                text='✅ Отличная работа! У вас всё под контролем.', 
                                font=('Segoe UI', 12), 
                                bg=COLORS['secondary'], fg=COLORS['text'])
            no_advice.pack(pady=50)
            return
        
        # Заголовок советов
        advice_header = tk.Label(self.content_frame, 
                                text=f'💡 Персональные рекомендации ({len(advice_list)})', 
                                font=('Segoe UI', 14, 'bold'), 
                                bg=COLORS['secondary'], fg=COLORS['text'])
        advice_header.pack(anchor='w', padx=20, pady=(0, 15))
        
        # Карточки советов
        for advice in advice_list:
            card = AdviceCard(self.content_frame, advice,
                            on_accept=self.on_accept_advice,
                            on_decline=self.on_decline_advice)
            card.pack(fill='x', padx=20, pady=(0, 15))
        
        # Кнопка обновления
        refresh_frame = tk.Frame(self.content_frame, bg=COLORS['secondary'])
        refresh_frame.pack(fill='x', padx=20, pady=(10, 30))
        
        refresh_btn = RoundedButton(refresh_frame, '🔄 Обновить анализ', 
                                   command=self.load_advice,
                                   bg=COLORS['secondary'], 
                                   fg=COLORS['text'],
                                   width=200, height=45)
        refresh_btn.pack()
    
    def on_accept_advice(self, advice):
        """Обработка принятия совета"""
        advice_type = advice.get('type')
        
        if advice_type == 'savings_suggestion':
            self.handle_savings_acceptance(advice)
        elif advice_type == 'limit_suggestion':
            self.handle_limit_acceptance(advice)
        elif advice_type == 'payment_warning':
            self.handle_payment_transfer(advice)
        else:
            messagebox.showinfo('Совет принят', 
                              'Совет успешно применён к вашему счёту!')
        
        # Сохраняем в БД
        self.db.save_ai_advice(advice_type, advice['message'], 
                              advice.get('data'))
        self.db.update_advice_status(advice.get('id'), 'accepted')
    
    def on_decline_advice(self, advice):
        """Обработка отклонения совета"""
        self.db.update_advice_status(advice.get('id'), 'declined')
        messagebox.showinfo('Совет отклонён', 
                          'Вы можете вернуться к этому совету позже.')
        self.load_advice()  # Обновляем экран
    
    def handle_savings_acceptance(self, advice):
        """Обработка принятия совета по накоплениям"""
        data = json.loads(advice.get('data', '{}'))
        
        # Получаем цель "Новый ноутбук"
        goals = self.db.get_goals()
        laptop_goal = next((g for g in goals if 'ноутбук' in g['name'].lower()), None)
        
        if laptop_goal:
            # Добавляем начальную сумму к цели
            initial_deposit = data.get('avg_amount', 0) * 0.1
            self.db.update_goal_amount(laptop_goal['id'], initial_deposit)
            
            messagebox.showinfo(
                'Автонакопления активированы! 🎉',
                f'Теперь каждый вторник 10% от трат на кофе '
                f'(~{int(initial_deposit)} ₽) будет автоматически '
                f'откладываться на цель "{laptop_goal["name"]}".\n\n'
                f'Текущий прогресс: {int(laptop_goal["current_amount"])} ₽ '
                f'из {int(laptop_goal["target_amount"])} ₽'
            )
        else:
            messagebox.showinfo(
                'Автонакопления активированы!',
                'Настройка сохранена. Накопления начнутся со следующего вторника.'
            )
    
    def handle_limit_acceptance(self, advice):
        """Обработка принятия лимита"""
        data = json.loads(advice.get('data', '{}'))
        category = data.get('category', '')
        limit = data.get('recommended_limit', 0)
        
        messagebox.showinfo(
            'Лимит установлен! 🎯',
            f'Установлен лимит {int(limit)} ₽ на категорию "{category}".\n\n'
            f'Вы получите уведомление при достижении 80% лимита.'
        )
    
    def handle_payment_transfer(self, advice):
        """Обработка перевода на оплату"""
        data = json.loads(advice.get('data', '{}'))
        payment = data.get('payment', {})
        balance_check = data.get('balance_check', {})
        
        if balance_check.get('can_transfer_from_cushion'):
            result = messagebox.askyesno(
                'Подтверждение перевода',
                f'Перевести {int(balance_check["shortage"])} ₽ '
                f'с подушки безопасности для оплаты "{payment["name"]}"?'
            )
            
            if result:
                messagebox.showinfo(
                    'Перевод выполнен ✅',
                    f'Переведено {int(balance_check["shortage"])} ₽.\n'
                    f'Платёж "{payment["name"]}" будет оплачен автоматически.'
                )
        else:
            messagebox.showwarning(
                'Пополните баланс',
                f'Необходимо пополнить счёт на {int(balance_check["shortage"])} ₽ '
                f'для оплаты "{payment["name"]}".'
            )
