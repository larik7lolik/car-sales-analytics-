"""
Скрипт для анализа данных о продажах автомобилей
Включает:
- Загрузку данных с помощью Pandas
- Расчет ключевых метрик
- Генерацию визуализаций с помощью Matplotlib
- Создание профессионального отчета
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
from datetime import datetime
import numpy as np
import base64
from io import BytesIO
import warnings

warnings.filterwarnings('ignore')

# Установка стиля для графиков
matplotlib.use('Agg')  # Backend для генерации изображений без отображения
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 10


class DataAnalyzer:
    """Класс для анализа данных о продажах автомобилей"""
    
    def __init__(self, csv_file):
        """
        Инициализация анализатора
        
        Args:
            csv_file: путь к CSV файлу с данными
        """
        self.csv_file = csv_file
        self.df = None
        self.metrics = {}
        self.charts = {}
        
    def load_data(self):
        """Загрузка данных из CSV файла"""
        print("📊 Загрузка данных...")
        
        # Загружаем данные
        self.df = pd.read_csv(self.csv_file, low_memory=False)
        
        # Конвертируем числовые столбцы ПЕРЕД преобразованием дат
        numeric_columns = ['year', 'condition', 'odometer', 'mmr', 'sellingprice']
        for col in numeric_columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # Преобразуем дату продажи (errors='coerce' игнорирует некорректные даты)
        self.df['saledate'] = pd.to_datetime(self.df['saledate'], errors='coerce')
        
        print(f"✅ Загружено {len(self.df)} записей")
        
        # Проверяем наличие валидных дат
        valid_dates = self.df['saledate'].notna()
        if valid_dates.any():
            print(f"📅 Период данных: {self.df.loc[valid_dates, 'saledate'].min()} - {self.df.loc[valid_dates, 'saledate'].max()}")
        
    def calculate_metrics(self):
        """Расчет ключевых метрик"""
        print("\n📈 Расчет метрик...")
        
        # Метрика 1: Средняя цена продажи
        avg_price = self.df['sellingprice'].mean()
        self.metrics['avg_selling_price'] = f"${avg_price:,.2f}"
        
        # Метрика 2: Общая сумма продаж
        total_sales = self.df['sellingprice'].sum()
        self.metrics['total_sales'] = f"${total_sales:,.2f}"
        
        # Метрика 3: Средний пробег (odometer)
        avg_odometer = self.df['odometer'].mean()
        self.metrics['avg_odometer'] = f"{avg_odometer:,.0f} miles"
        
        # Метрика 4: Количество автомобилей в хорошем состоянии (condition >= 40)
        condition_numeric = pd.to_numeric(self.df['condition'], errors='coerce')
        good_condition = len(condition_numeric[condition_numeric >= 40])
        total_with_condition = len(condition_numeric[condition_numeric.notna()])
        good_condition_pct = (good_condition / total_with_condition * 100) if total_with_condition > 0 else 0
        self.metrics['good_condition_count'] = f"{good_condition:,} ({good_condition_pct:.1f}%)"
        
        # Дополнительные метрики для детализации
        self.metrics['total_vehicles'] = f"{len(self.df):,}"
        self.metrics['unique_makes'] = f"{self.df['make'].nunique():,}"
        
        # Безопасная обработка диапазона дат
        valid_dates = self.df['saledate'].dropna()
        if len(valid_dates) > 0:
            self.metrics['date_range'] = f"{valid_dates.min().strftime('%d.%m.%Y')} - {valid_dates.max().strftime('%d.%m.%Y')}"
        else:
            self.metrics['date_range'] = "N/A"
        
        # Средняя разница между MMR и ценой продажи
        price_diff = (self.df['sellingprice'] - self.df['mmr']).mean()
        self.metrics['avg_price_diff'] = f"${price_diff:,.2f}"
        
        print("✅ Метрики рассчитаны:")
        for key, value in self.metrics.items():
            print(f"   - {key}: {value}")
    
    def generate_charts(self):
        """Генерация графиков"""
        print("\n📊 Генерация графиков...")
        
        # График 1: Распределение цен продажи
        self.charts['price_distribution'] = self._create_price_distribution()
        
        # График 2: ТОП-10 производителей по количеству продаж
        self.charts['top_makes'] = self._create_top_makes_chart()
        
        # График 3: Динамика продаж по месяцам
        self.charts['sales_trend'] = self._create_sales_trend()
        
        # График 4: Соотношение MMR и цены продажи
        self.charts['price_comparison'] = self._create_price_comparison()
        
        print("✅ Графики созданы")
    
    def _create_price_distribution(self):
        """График распределения цен продажи"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Фильтруем выбросы (цены до $100,000)
        prices = self.df[self.df['sellingprice'] <= 100000]['sellingprice']
        
        ax.hist(prices, bins=50, color='#3498db', edgecolor='black', alpha=0.7)
        ax.set_xlabel('Цена продажи ($)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Количество автомобилей', fontsize=12, fontweight='bold')
        ax.set_title('Распределение цен продажи автомобилей', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)
        
        # Добавляем среднюю линию
        mean_price = prices.mean()
        ax.axvline(mean_price, color='red', linestyle='--', linewidth=2, 
                   label=f'Средняя: ${mean_price:,.0f}')
        ax.legend(fontsize=10)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_top_makes_chart(self):
        """График ТОП-10 производителей"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Подсчитываем количество продаж по производителям
        top_makes = self.df['make'].value_counts().head(10)
        
        colors = plt.cm.Set3(range(len(top_makes)))
        bars = ax.barh(range(len(top_makes)), top_makes.values, color=colors, edgecolor='black')
        ax.set_yticks(range(len(top_makes)))
        ax.set_yticklabels(top_makes.index)
        ax.set_xlabel('Количество продаж', fontsize=12, fontweight='bold')
        ax.set_title('ТОП-10 производителей по количеству продаж', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='x')
        
        # Добавляем значения на столбцы
        for i, (bar, value) in enumerate(zip(bars, top_makes.values)):
            ax.text(value + 500, i, f'{value:,}', va='center', fontweight='bold')
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_sales_trend(self):
        """График динамики продаж по месяцам"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Фильтруем только записи с валидными датами
        df_with_dates = self.df[self.df['saledate'].notna()].copy()
        
        # Убеждаемся, что saledate is datetime
        df_with_dates['saledate'] = pd.to_datetime(df_with_dates['saledate'], errors='coerce')
        df_with_dates = df_with_dates[df_with_dates['saledate'].notna()]
        
        # Группируем по месяцам
        df_with_dates['year_month'] = df_with_dates['saledate'].dt.to_period('M')
        monthly_sales = df_with_dates.groupby('year_month').agg({
            'sellingprice': ['count', 'sum']
        })
        
        monthly_sales.columns = ['count', 'total']
        monthly_sales.index = monthly_sales.index.to_timestamp()
        
        # График количества продаж
        ax1 = ax
        ax1.plot(monthly_sales.index, monthly_sales['count'], 
                marker='o', linewidth=2, markersize=6, color='#e74c3c', label='Количество продаж')
        ax1.set_xlabel('Дата', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Количество продаж', fontsize=12, fontweight='bold', color='#e74c3c')
        ax1.tick_params(axis='y', labelcolor='#e74c3c')
        ax1.grid(True, alpha=0.3)
        
        # График общей суммы продаж на второй оси
        ax2 = ax1.twinx()
        ax2.plot(monthly_sales.index, monthly_sales['total'] / 1e6, 
                marker='s', linewidth=2, markersize=6, color='#2ecc71', label='Сумма продаж (млн $)')
        ax2.set_ylabel('Сумма продаж (млн $)', fontsize=12, fontweight='bold', color='#2ecc71')
        ax2.tick_params(axis='y', labelcolor='#2ecc71')
        
        ax1.set_title('Динамика продаж по месяцам', fontsize=14, fontweight='bold', pad=20)
        
        # Объединяем легенды
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_price_comparison(self):
        """График сравнения MMR и цены продажи"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Фильтруем данные и берем выборку для читаемости
        sample_df = self.df[(self.df['mmr'] <= 80000) & (self.df['sellingprice'] <= 80000)].sample(
            min(1000, len(self.df)), random_state=42
        )
        
        ax.scatter(sample_df['mmr'], sample_df['sellingprice'], 
                  alpha=0.5, s=20, color='#9b59b6', edgecolor='black', linewidth=0.5)
        
        # Линия y=x для показа идеального соответствия
        max_val = max(sample_df['mmr'].max(), sample_df['sellingprice'].max())
        ax.plot([0, max_val], [0, max_val], 'r--', linewidth=2, label='Линия равенства')
        
        ax.set_xlabel('MMR (Market Retail Value) ($)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Цена продажи ($)', fontsize=12, fontweight='bold')
        ax.set_title('Соотношение MMR и цены продажи', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=10)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig):
        """Конвертация графика в base64 для вставки в HTML"""
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode()
        plt.close(fig)
        return image_base64
    
    def run_analysis(self):
        """Запуск полного анализа"""
        self.load_data()
        self.calculate_metrics()
        self.generate_charts()
        
        return {
            'metrics': self.metrics,
            'charts': self.charts
        }


if __name__ == "__main__":
    # Тестовый запуск
    analyzer = DataAnalyzer('car_prices.csv')
    results = analyzer.run_analysis()
    
    print("\n" + "="*50)
    print("🎉 Анализ завершен!")
    print("="*50)

