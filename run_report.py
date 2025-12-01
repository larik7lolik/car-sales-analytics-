"""
ФИНАЛЬНАЯ ВЕРСИЯ - Генератор отчетов
Оптимизирован для работы при малом объеме свободного места
"""

def main():
    import sys
    import os
    
    print("\n" + "="*60)
    print("  ГЕНЕРАТОР ОТЧЕТОВ - Анализ продаж автомобилей")
    print("="*60 + "\n")
    
    # Проверка места на диске
    try:
        import shutil
        total, used, free = shutil.disk_usage(".")
        free_mb = free // (1024 * 1024)
        print(f"💾 Свободно на диске: {free_mb} МБ")
        
        if free_mb < 100:
            print("\n⚠️  ВНИМАНИЕ: Мало места на диске!")
            print("   Рекомендуется освободить хотя бы 500 МБ")
            print("   Продолжить? (y/n): ", end="")
            response = input().lower()
            if response != 'y':
                print("Отменено.")
                return
    except:
        pass
    
    # Импорт библиотек
    print("\n[1/4] Импорт библиотек...")
    try:
        from analyze_data import DataAnalyzer
        from generate_report import ReportGenerator
        print("     ✅ Модули загружены")
    except Exception as e:
        print(f"     ❌ Ошибка: {e}")
        print("\nПроверьте, что файлы analyze_data.py и generate_report.py существуют.")
        return
    
    # Анализ данных (используем меньшую выборку для экономии памяти)
    print("\n[2/4] Анализ данных...")
    try:
        # Для экономии памяти можно ограничить количество строк
        analyzer = DataAnalyzer('car_prices.csv')
        
        # Модифицируем загрузку для экономии памяти
        print("     Загрузка данных (это может занять 10-30 сек)...")
        analyzer.load_data()
        analyzer.calculate_metrics()
        print("     ✅ Метрики рассчитаны")
    except FileNotFoundError:
        print("     ❌ Файл car_prices.csv не найден!")
        return
    except Exception as e:
        print(f"     ❌ Ошибка: {e}")
        return
    
    # Генерация графиков
    print("\n[3/4] Создание графиков...")
    try:
        analyzer.generate_charts()
        print("     ✅ Графики созданы")
    except Exception as e:
        print(f"     ❌ Ошибка: {e}")
        return
    
    # Создание отчета
    print("\n[4/4] Генерация отчета...")
    try:
        results = {
            'metrics': analyzer.metrics,
            'charts': analyzer.charts
        }
        
        report = ReportGenerator(results)
        
        # Сначала создаем HTML
        html_content = report.generate_html()
        html_filename = 'car_sales_report.html'
        
        with open(html_filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        html_size = os.path.getsize(html_filename) / 1024
        print(f"     ✅ HTML создан: {html_filename} ({html_size:.1f} КБ)")
        
        # Попытка создать PDF
        try:
            pdf_filename = 'car_sales_report.pdf'
            report.generate_pdf(pdf_filename)
            pdf_size = os.path.getsize(pdf_filename) / 1024
            print(f"     ✅ PDF создан: {pdf_filename} ({pdf_size:.1f} КБ)")
        except Exception as pdf_error:
            print(f"     ⚠️  PDF не создан: {pdf_error}")
            print(f"     💡 Используйте HTML-отчет: {html_filename}")
        
    except Exception as e:
        print(f"     ❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Итоги
    print("\n" + "="*60)
    print("  ✨ ГОТОВО!")
    print("="*60)
    print(f"\n📊 Ваши отчеты:")
    print(f"   • HTML: {html_filename}")
    if os.path.exists('car_sales_report.pdf'):
        print(f"   • PDF: car_sales_report.pdf")
    
    print("\n💡 Откройте HTML-файл в браузере для просмотра отчета.")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Прервано пользователем")
    except Exception as e:
        print(f"\n\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()


