import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from ui.components import *
from logic.ai_advisor import AIAdvisor

class AIAssistantScreen(tk.Frame):
    """Экран AI-ассистента"""
    def __init__(self, parent, database, **kwargs):
        super().__init__(parent, bg=COLORS['background'], **kwargs)
        
        self.db = database
        self.ai_advisor = AIAdvisor(database)
        
        self.build_ui()
        
    def build_ui(self):
        """Построение интерфейса"""
        # Верхняя панель
        header = HeaderBar(self, title="AI Финансовый помощник")
        header.pack(fill=tk.X)
        
        # Прокручиваемый контент
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        self.content = scroll_frame.scrollable_frame
        
        # Приветствие
        self._create_welcome_section()
        
        # Сводка по финансам
        self._create_summary_section()
        
        # Советы от AI
        self._create_advices_section()
        
        # Кнопка генерации новых советов
        self._create_generate_button()
    
    def _create_welcome_section(self):
        """Создание приветственной секции"""
        welcome_card = SberCard(self.content)
        welcome_card.pack(fill=tk.X, padx=16, pady=16)
        
        # Иконка
        icon_label = tk.Label(
            welcome_card.content,
            text="🤖",
            font=('Segoe UI', 48),
            bg=COLORS['card_bg']
        )
        icon_label.pack()
        
        # Заголовок
        title_label = tk.Label(
            welcome_card.content,
            text="Ваш персональный финансовый ассистент",
            font=('Segoe UI', 16, 'bold'),
            bg=COLORS['card_bg'],
            fg=COLORS['text_primary']
        )
        title_label.pack(pady=(8, 4))
        
        # Описание
        desc_label = tk.Label(
            welcome_card.content,
            text="Я анализирую ваши траты и даю персональные рекомендации\nдля эффективного управления финансами",
            font=('Segoe UI', 11),
            bg=COLORS['card_bg'],
            fg=COLORS['text_secondary'],
            justify=tk.CENTER
        )
        desc_label.pack()
    
    def _create_summary_section(self):
        """Создание сводки по финансам"""
        summary = self.ai_advisor.get_spending_summary(days=30)
        
        summary_label = tk.Label(
            self.content,
            text="Анализ за последний месяц",
            font=('Segoe UI', 14, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['text_primary']
        )
        summary_label.pack(anchor='w', padx=16, pady=(16, 8))
        
        summary_card = SberCard(self.content)
        summary_card.pack(fill=tk.X, padx=16, pady=8)
        
        # Доходы и расходы
        income_frame = tk.Frame(summary_card.content, bg=COLORS['card_bg'])
        income_frame.pack(fill=tk.X, pady=4)
        
        tk.Label(
            income_frame,
            text="Доходы:",
            font=('Segoe UI', 11),
            bg=COLORS['card_bg'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            income_frame,
            text=f"+{summary['total_income']:,.2f} ₽",
            font=('Segoe UI', 11, 'bold'),
            bg=COLORS['card_bg'],
            fg=COLORS['success']
        ).pack(side=tk.RIGHT)
        
        expense_frame = tk.Frame(summary_card.content, bg=COLORS['card_bg'])
        expense_frame.pack(fill=tk.X, pady=4)
        
        tk.Label(
            expense_frame,
            text="Расходы:",
            font=('Segoe UI', 11),
            bg=COLORS['card_bg'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            expense_frame,
            text=f"-{summary['total_expense']:,.2f} ₽",
            font=('Segoe UI', 11, 'bold'),
            bg=COLORS['card_bg'],
            fg=COLORS['danger']
        ).pack(side=tk.RIGHT)
        
        # Разделитель
        tk.Frame(summary_card.content, bg=COLORS['border'], height=1).pack(fill=tk.X, pady=8)
        
        # Изменение баланса
        balance_change = summary['balance_change']
        balance_color = COLORS['success'] if balance_change > 0 else COLORS['danger']
        balance_prefix = '+' if balance_change > 0 else ''
        
        balance_frame = tk.Frame(summary_card.content, bg=COLORS['card_bg'])
        balance_frame.pack(fill=tk.X, pady=4)
        
        tk.Label(
            balance_frame,
            text="Изменение:",
            font=('Segoe UI', 11),
            bg=COLORS['card_bg'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            balance_frame,
            text=f"{balance_prefix}{balance_change:,.2f} ₽",
            font=('Segoe UI', 12, 'bold'),
            bg=COLORS['card_bg'],
            fg=balance_color
        ).pack(side=tk.RIGHT)
        
        # Топ категорий
        if summary['top_categories']:
            tk.Frame(summary_card.content, bg=COLORS['border'], height=1).pack(fill=tk.X, pady=8)
            
            tk.Label(
                summary_card.content,
                text="Топ-3 категории расходов:",
                font=('Segoe UI', 10, 'bold'),
                bg=COLORS['card_bg'],
                fg=COLORS['text_primary']
            ).pack(anchor='w', pady=(4, 8))
            
            for category, amount in summary['top_categories']:
                cat_frame = tk.Frame(summary_card.content, bg=COLORS['card_bg'])
                cat_frame.pack(fill=tk.X, pady=2)
                
                tk.Label(
                    cat_frame,
                    text=f"• {category}",
                    font=('Segoe UI', 10),
                    bg=COLORS['card_bg'],
                    fg=COLORS['text_secondary']
                ).pack(side=tk.LEFT)
                
                tk.Label(
                    cat_frame,
                    text=f"{amount:,.0f} ₽",
                    font=('Segoe UI', 10, 'bold'),
                    bg=COLORS['card_bg'],
                    fg=COLORS['text_primary']
                ).pack(side=tk.RIGHT)
    
    def _create_advices_section(self):
        """Создание секции с советами"""
        advices_label = tk.Label(
            self.content,
            text="Персональные рекомендации",
            font=('Segoe UI', 14, 'bold'),
            bg=COLORS['background'],
            fg=COLORS['text_primary']
        )
        advices_label.pack(anchor='w', padx=16, pady=(16, 8))
        
        # Генерация советов
        advices = self.ai_advisor.generate_weekly_advices()
        
        if advices:
            for advice in advices:
                self._create_advice_card(advice)
        else:
            # Если советов нет
            no_advices_card = SberCard(self.content)
            no_advices_card.pack(fill=tk.X, padx=16, pady=8)
            
            tk.Label(
                no_advices_card.content,
                text="🎉 Отличная работа!",
                font=('Segoe UI', 14, 'bold'),
                bg=COLORS['card_bg'],
                fg=COLORS['success']
            ).pack(pady=(0, 8))
            
            tk.Label(
                no_advices_card.content,
                text="На данный момент у меня нет новых рекомендаций.\nВы отлично управляете своими финансами!",
                font=('Segoe UI', 11),
                bg=COLORS['card_bg'],
                fg=COLORS['text_secondary'],
                justify=tk.CENTER
            ).pack()
    
    def _create_advice_card(self, advice):
        """Создание карточки с советом"""
        advice_card = AdviceCard(
            self.content,
            advice,
            on_accept=lambda: self._handle_accept(advice),
            on_decline=lambda: self._handle_decline(advice)
        )
        advice_card.pack(fill=tk.X, padx=16, pady=8)
    
    def _create_generate_button(self):
        """Создание кнопки генерации новых советов"""
        btn_frame = tk.Frame(self.content, bg=COLORS['background'])
        btn_frame.pack(pady=(16, 80))  # Отступ для навигации
        
        generate_btn = SberButton(
            btn_frame,
            text="🔄 Обновить рекомендации",
            style='secondary',
            command=self._refresh_advices
        )
        generate_btn.pack()
    
    def _handle_accept(self, advice):
        """Обработка принятия совета"""
        advice_type = advice['type']
        metadata = advice.get('metadata', {})
        
        if advice_type == 'savings':
            # Автосохранение
            category = metadata.get('category', '')
            savings = metadata.get('savings', 0)
            
            messagebox.showinfo(
                "Настроено!",
                f"✅ Автосохранение настроено!\n\n"
                f"Теперь при каждой покупке в категории \"{category}\" "
                f"будет откладываться {savings:.0f} ₽ на вашу цель."
            )
        
        elif advice_type == 'limit':
            # Установка лимита
            category = metadata.get('category', '')
            current = metadata.get('current', 0)
            suggested_limit = current * 0.8  # Предлагаем снизить на 20%
            
            messagebox.showinfo(
                "Лимит установлен!",
                f"✅ Лимит на \"{category}\" установлен!\n\n"
                f"Рекомендуемый лимит: {suggested_limit:.0f} ₽/месяц\n"
                f"Вы получите уведомление при достижении 80% лимита."
            )
        
        elif advice_type == 'urgent':
            # Перевод средств
            shortage = metadata.get('shortage', 0)
            
            messagebox.showinfo(
                "Перевод выполнен!",
                f"✅ Средства переведены!\n\n"
                f"Переведено {shortage:.2f} ₽ с подушкового счёта.\n"
                f"Ваш платёж будет выполнен вовремя."
            )
            
            # Обновляем баланс
            current_balance = self.db.get_balance()
            self.db.connect()
            self.db.cursor.execute(
                "UPDATE settings SET value = ? WHERE key = 'balance'",
                (str(current_balance + shortage),)
            )
            self.db.conn.commit()
            self.db.disconnect()
        
        elif advice_type == 'optimization':
            # Включение уведомлений
            messagebox.showinfo(
                "Уведомления включены!",
                "✅ Уведомления о станциях метро включены!\n\n"
                "Теперь перед каждой поездкой на такси вы будете получать "
                "информацию о ближайших станциях метро."
            )
        
        elif advice_type == 'motivation':
            # Увеличение взноса
            goal_name = metadata.get('goal_name', '')
            suggested = metadata.get('suggested_contribution', 0)
            
            messagebox.showinfo(
                "Взнос увеличен!",
                f"✅ Взнос на цель \"{goal_name}\" увеличен!\n\n"
                f"Новый ежемесячный взнос: {suggested:.0f} ₽\n"
                f"Вы достигнете цели быстрее!"
            )
        
        # Обновляем интерфейс
        self._refresh_advices()
    
    def _handle_decline(self, advice):
        """Обработка отклонения совета"""
        messagebox.showinfo(
            "Хорошо",
            "Совет сохранён. Вы можете вернуться к нему позже."
        )
    
    def _refresh_advices(self):
        """Обновление советов"""
        # Очищаем текущий контент
        for widget in self.content.winfo_children():
            widget.destroy()
        
        # Пересоздаём интерфейс
        self._create_welcome_section()
        self._create_summary_section()
        self._create_advices_section()
        self._create_generate_button()

class AdviceDetailScreen(tk.Frame):
    """Детальный экран совета (для будущего расширения)"""
    def __init__(self, parent, advice_data, on_back, **kwargs):
        super().__init__(parent, bg=COLORS['background'], **kwargs)
        
        self.advice = advice_data
        self.on_back = on_back
        
        # Верхняя панель с кнопкой назад
        header = HeaderBar(
            self,
            title="Детали рекомендации",
            show_back=True,
            on_back=on_back
        )
        header.pack(fill=tk.X)
        
        # Прокручиваемый контент
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        content = scroll_frame.scrollable_frame
        
        # Детали совета
        detail_card = SberCard(content)
        detail_card.pack(fill=tk.X, padx=16, pady=16)
        
        # Заголовок
        title_label = tk.Label(
            detail_card.content,
            text=self._get_advice_title(),
            font=('Segoe UI', 16, 'bold'),
            bg=COLORS['card_bg'],
            fg=COLORS['text_primary']
        )
        title_label.pack(anchor='w', pady=(0, 12))
        
        # Текст совета
        text_label = tk.Label(
            detail_card.content,
            text=advice_data['text'],
            font=('Segoe UI', 11),
            bg=COLORS['card_bg'],
            fg=COLORS['text_primary'],
            justify=tk.LEFT,
            wraplength=450
        )
        text_label.pack(anchor='w')
    
    def _get_advice_title(self):
        """Получить заголовок совета"""
        advice_type = self.advice['type']
        titles = {
            'savings': '💡 Умная экономия',
            'limit': '⚠️ Контроль расходов',
            'urgent': '🔔 Важное уведомление',
            'optimization': '💰 Возможность экономии',
            'motivation': '🎯 Прогресс по цели'
        }
        return titles.get(advice_type, 'Рекомендация')
