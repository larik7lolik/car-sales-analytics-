"""
Скрипт для генерации PDF-отчета
Использует библиотеку WeasyPrint для конвертации HTML в PDF
"""

from analyze_data import DataAnalyzer
from datetime import datetime
from weasyprint import HTML
import os


# HTML шаблон отчета
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчет по анализу продаж автомобилей</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f4f4f4;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
            border-radius: 10px;
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 36px;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 2px;
        }}
        
        .header p {{
            font-size: 16px;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section-title {{
            font-size: 24px;
            color: #667eea;
            margin-bottom: 20px;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .metric-card {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .metric-card:hover {{
            transform: translateY(-5px);
        }}
        
        .metric-label {{
            font-size: 14px;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }}
        
        .metric-value {{
            font-size: 28px;
            font-weight: bold;
            color: #333;
        }}
        
        .chart {{
            margin: 30px 0;
            text-align: center;
        }}
        
        .chart img {{
            max-width: 100%;
            height: auto;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .chart-title {{
            font-size: 18px;
            color: #555;
            margin-bottom: 15px;
            font-weight: 600;
        }}
        
        .footer {{
            background: #333;
            color: white;
            text-align: center;
            padding: 20px;
            font-size: 14px;
        }}
        
        .highlight {{
            background: #fff3cd;
            padding: 20px;
            border-left: 4px solid #ffc107;
            border-radius: 5px;
            margin: 20px 0;
        }}
        
        .insight-box {{
            background: #d1ecf1;
            border-left: 4px solid #0c5460;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        
        .insight-box h3 {{
            color: #0c5460;
            margin-bottom: 10px;
        }}
        
        @page {{
            size: A4;
            margin: 1cm;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Отчет по анализу продаж</h1>
            <p>Автомобильный рынок - Детальный анализ данных</p>
            <p style="margin-top: 10px; font-size: 14px;">Дата создания: {report_date}</p>
        </div>
        
        <div class="content">
            <!-- Секция: Обзор данных -->
            <div class="section">
                <h2 class="section-title">📋 Обзор данных</h2>
                <div class="highlight">
                    <p><strong>Всего автомобилей:</strong> {total_vehicles}</p>
                    <p><strong>Уникальных производителей:</strong> {unique_makes}</p>
                    <p><strong>Период анализа:</strong> {date_range}</p>
                </div>
            </div>
            
            <!-- Секция: Ключевые метрики -->
            <div class="section">
                <h2 class="section-title">📈 Ключевые метрики</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-label">Средняя цена продажи</div>
                        <div class="metric-value">{avg_selling_price}</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Общая сумма продаж</div>
                        <div class="metric-value">{total_sales}</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Средний пробег</div>
                        <div class="metric-value">{avg_odometer}</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-label">Автомобили в хорошем состоянии</div>
                        <div class="metric-value">{good_condition_count}</div>
                    </div>
                </div>
                
                <div class="insight-box">
                    <h3>💡 Ключевые выводы</h3>
                    <p><strong>Разница MMR vs Цена продажи:</strong> {avg_price_diff}</p>
                    <p>Положительное значение означает, что автомобили в среднем продаются дороже их рыночной стоимости (MMR), 
                    что может свидетельствовать о высоком спросе или эффективной стратегии ценообразования.</p>
                </div>
            </div>
            
            <!-- Секция: Визуализации -->
            <div class="section">
                <h2 class="section-title">📊 Аналитические графики</h2>
                
                <div class="chart">
                    <div class="chart-title">Распределение цен продажи</div>
                    <img src="data:image/png;base64,{chart_price_distribution}" alt="Price Distribution">
                </div>
                
                <div class="chart" style="page-break-before: always;">
                    <div class="chart-title">ТОП-10 производителей</div>
                    <img src="data:image/png;base64,{chart_top_makes}" alt="Top Makes">
                </div>
                
                <div class="chart" style="page-break-before: always;">
                    <div class="chart-title">Динамика продаж по месяцам</div>
                    <img src="data:image/png;base64,{chart_sales_trend}" alt="Sales Trend">
                </div>
                
                <div class="chart" style="page-break-before: always;">
                    <div class="chart-title">MMR vs Цена продажи</div>
                    <img src="data:image/png;base64,{chart_price_comparison}" alt="Price Comparison">
                </div>
            </div>
            
            <!-- Секция: Рекомендации -->
            <div class="section">
                <h2 class="section-title">💼 Рекомендации</h2>
                <div class="insight-box">
                    <h3>Стратегические выводы:</h3>
                    <ul style="margin-left: 20px; margin-top: 10px;">
                        <li>Фокус на популярных производителях из ТОП-10 для максимизации оборота</li>
                        <li>Учитывать сезонные колебания спроса при планировании закупок</li>
                        <li>Оптимизировать ценообразование на основе разницы между MMR и фактической ценой продажи</li>
                        <li>Обратить внимание на автомобили с низким пробегом - они показывают лучшую динамику продаж</li>
                    </ul>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>© 2025 Автоматизированная система аналитики | Создано с помощью Python, Pandas, Matplotlib, WeasyPrint</p>
        </div>
    </div>
</body>
</html>
"""


class ReportGenerator:
    """Класс для генерации PDF-отчета"""
    
    def __init__(self, analyzer_results):
        """
        Инициализация генератора отчетов
        
        Args:
            analyzer_results: результаты анализа данных
        """
        self.metrics = analyzer_results['metrics']
        self.charts = analyzer_results['charts']
        
    def generate_html(self):
        """Генерация HTML из шаблона"""
        print("\n🔧 Генерация HTML-отчета...")
        
        html_content = HTML_TEMPLATE.format(
            report_date=datetime.now().strftime('%d.%m.%Y %H:%M'),
            # Метрики
            avg_selling_price=self.metrics['avg_selling_price'],
            total_sales=self.metrics['total_sales'],
            avg_odometer=self.metrics['avg_odometer'],
            good_condition_count=self.metrics['good_condition_count'],
            total_vehicles=self.metrics['total_vehicles'],
            unique_makes=self.metrics['unique_makes'],
            date_range=self.metrics['date_range'],
            avg_price_diff=self.metrics['avg_price_diff'],
            # Графики
            chart_price_distribution=self.charts['price_distribution'],
            chart_top_makes=self.charts['top_makes'],
            chart_sales_trend=self.charts['sales_trend'],
            chart_price_comparison=self.charts['price_comparison']
        )
        
        return html_content
    
    def generate_pdf(self, output_filename='report.pdf'):
        """
        Генерация PDF из HTML
        
        Args:
            output_filename: имя выходного PDF файла
        """
        print(f"\n📄 Генерация PDF-файла: {output_filename}...")
        
        html_content = self.generate_html()
        
        # Конвертация HTML в PDF с помощью WeasyPrint
        HTML(string=html_content).write_pdf(output_filename)
        
        file_size = os.path.getsize(output_filename) / 1024  # в KB
        print(f"✅ PDF-отчет успешно создан!")
        print(f"   📁 Файл: {output_filename}")
        print(f"   📦 Размер: {file_size:.2f} KB")
        
        return output_filename


def main():
    """Основная функция для запуска генерации отчета"""
    print("="*60)
    print("🚀 ЗАПУСК ГЕНЕРАЦИИ ОТЧЕТА")
    print("="*60)
    
    # Шаг 1: Анализ данных
    print("\n[1/3] Анализ данных...")
    analyzer = DataAnalyzer('car_prices.csv')
    results = analyzer.run_analysis()
    
    # Шаг 2: Генерация отчета
    print("\n[2/3] Создание отчета...")
    report_generator = ReportGenerator(results)
    
    # Шаг 3: Создание PDF
    print("\n[3/3] Генерация PDF...")
    pdf_filename = report_generator.generate_pdf('car_sales_report.pdf')
    
    print("\n" + "="*60)
    print("🎉 ОТЧЕТ УСПЕШНО СОЗДАН!")
    print("="*60)
    print(f"\n📊 Ваш отчет готов: {pdf_filename}")
    print("   Откройте файл для просмотра детального анализа.")
    
    return pdf_filename


if __name__ == "__main__":
    main()


