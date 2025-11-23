import time
import datetime
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
import threading
import pystray
from PIL import Image
import sys
import logging

class CoinCollector:
    def __init__(self):
        self.data_file = "coin_data.txt"
        self.log_file = "coin_collector.log"
        self.stats_file = "coin_stats.txt"
        self.setup_logging()
        self.load_data()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
    def load_data(self):
        """Загружает данные из файла"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if lines:
                        # Берем последнюю запись для общего количества
                        last_line = lines[-1]
                        if "Всего:" in last_line:
                            self.total_coins = int(last_line.split("Всего:")[1].strip().split(")")[0])
                        else:
                            self.total_coins = 0
                    else:
                        self.total_coins = 0
            else:
                self.total_coins = 0
                
            logging.info(f"Загружено данных: {self.total_coins} монет")
        except Exception as e:
            logging.error(f"Ошибка загрузки данных: {e}")
            self.total_coins = 0
            
    def save_data(self, coins_added=50):
        """Сохраняет данные в файл"""
        try:
            self.total_coins += coins_added
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Добавляем запись в историю
            with open(self.data_file, 'a', encoding='utf-8') as f:
                f.write(f"{current_time}: +{coins_added} монет (Всего: {self.total_coins})\n")
            
            # Обновляем статистику
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                f.write("=== АВТОМАТИЧЕСКИЙ СБОРЩИК МОНЕТ LOLILAND ===\n")
                f.write(f"Последнее обновление: {current_time}\n")
                f.write(f"Всего собрано монет: {self.total_coins}\n")
                f.write(f"Количество сборов: {self.total_coins // 50}\n")
                f.write(f"Следующий сбор: через 24 часа\n")
                f.write(f"Статус: Активен\n")
            
            logging.info(f"Данные сохранены: +{coins_added} монет. Всего: {self.total_coins}")
            return True
            
        except Exception as e:
            logging.error(f"Ошибка сохранения данных: {e}")
            return False
    
    def find_clickable_button(self, driver):
        """Ищет кликабельную кнопку бонуса"""
        button_selectors = [
            "button.button-p:not([disabled])",
            "button[class*='button-p']:not([disabled])",
            ".cabinet-content_content button:not([disabled])",
            "button.size_medium:not([disabled])",
            "button[type='button']:not([disabled])",
            ".bonus-button:not([disabled])",
            "[class*='bonus'] button:not([disabled])",
            "[class*='reward'] button:not([disabled])",
            "button.button-p",  # Пробуем даже заблокированные
            ".cabinet-content_content button",
            "button",  # Любая кнопка
        ]
        
        for selector in button_selectors:
            try:
                logging.info(f"Поиск кнопки: {selector}")
                button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                
                # Проверяем, что кнопка видимая и доступная
                if button.is_displayed() and button.is_enabled():
                    logging.info(f"Кнопка найдена: {selector}")
                    return button
                    
            except (TimeoutException, NoSuchElementException):
                continue
            except Exception as e:
                logging.warning(f"Ошибка при поиске {selector}: {e}")
                continue
        
        logging.error("Ни одна кнопка не найдена")
        return None
            
    def collect_coins(self):
        """Основная функция сбора монет"""
        driver = None
        try:
            logging.info("Запуск браузера...")
            
            # Настройки Chrome - УПРОЩЕННЫЕ ДЛЯ СТАБИЛЬНОСТИ
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Старый headless для стабильности
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1280,720")  # Уменьшен размер
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")  # Ускоряет загрузку
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            # Используем ChromeDriver
            service = Service(executable_path=r"chromedriver.exe")
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            driver.implicitly_wait(10)
            
            URL = "https://loliland.ru/ru/cabinet/bonus"
            logging.info(f"Переход на страницу: {URL}")
            driver.get(URL)
            
            # Ждем загрузки страницы
            time.sleep(10)  # Увеличили время ожидания
            logging.info("Страница загружена")
            
            # Сохраняем скриншот для отладки
            try:
                driver.save_screenshot("page_before_click.png")
                logging.info("Скриншот сохранен: page_before_click.png")
            except:
                logging.warning("Не удалось сохранить скриншот")
            
            # Ищем кнопку
            button = self.find_clickable_button(driver)
            
            if not button:
                logging.error("Не удалось найти кнопку для нажатия")
                # Сохраняем HTML для анализа
                try:
                    with open("page_source.html", "w", encoding="utf-8") as f:
                        f.write(driver.page_source)
                    logging.info("HTML страницы сохранен: page_source.html")
                except:
                    pass
                return False
            
            # Получаем информацию о кнопке
            button_text = button.text.replace('\n', ' ')
            button_classes = button.get_attribute("class")
            is_disabled = button.get_attribute("disabled")
            
            logging.info(f"Информация о кнопке:")
            logging.info(f"   Текст: {button_text}")
            logging.info(f"   Классы: {button_classes}")
            logging.info(f"   Заблокирована: {is_disabled}")
            
            # Прокручиваем к кнопке
            driver.execute_script("arguments[0].scrollIntoView(true);", button)
            time.sleep(2)
            
            # Пробуем нажать кнопку
            logging.info("Попытка нажать кнопку...")
            try:
                # Сначала обычный клик
                button.click()
                logging.info("Кнопка нажата через .click()")
            except Exception as e:
                logging.warning(f"Ошибка обычного клика: {e}, пробуем JavaScript...")
                try:
                    driver.execute_script("arguments[0].click();", button)
                    logging.info("Кнопка нажата через JavaScript")
                except Exception as js_e:
                    logging.error(f"Ошибка JavaScript клика: {js_e}")
                    return False
            
            # Ждем обработки нажатия
            time.sleep(5)
            
            # Сохраняем скриншот после нажатия
            try:
                driver.save_screenshot("page_after_click.png")
                logging.info("Скриншот после нажатия: page_after_click.png")
            except:
                pass
            
            # Сохраняем данные о сборе
            success = self.save_data(50)
            
            if success:
                logging.info("Сбор монет завершен успешно!")
            else:
                logging.error("Ошибка при сохранении данных")
                
            return success
            
        except Exception as e:
            logging.error(f"Критическая ошибка при сборе монет: {e}")
            return False
            
        finally:
            if driver:
                try:
                    driver.quit()
                    logging.info("Браузер закрыт")
                except:
                    pass

class TrayApp:
    def __init__(self):
        self.collector = CoinCollector()
        self.icon = None
        self.running = True
        
    def create_icon(self):
        """Создает иконку для трея"""
        # Создаем зеленую иконку
        image = Image.new('RGB', (64, 64), color='#2E7D32')
        return image
        
    def on_quit(self, icon, item):
        """Обработчик выхода"""
        logging.info("Завершение работы программы...")
        self.running = False
        icon.stop()
        
    def show_status(self, icon, item):
        """Показывает статус"""
        status_msg = f"Loliland Collector\nВсего монет: {self.collector.total_coins}\nСтатус: Активен"
        icon.notify(status_msg, "Статус программы")
        
    def manual_collect(self, icon, item):
        """Ручной запуск сбора"""
        logging.info("Ручной запуск сбора...")
        success = self.collector.collect_coins()
        if success:
            icon.notify(f"Собрано +50 монет!\nВсего: {self.collector.total_coins}", "Ручной сбор")
        else:
            icon.notify("Ошибка при сборе", "Ручной сбор")
        
    def run_scheduled_task(self):
        """Запускает задачу по расписанию"""
        logging.info("Планировщик запущен")
        
        while self.running:
            try:
                current_time = datetime.datetime.now()
                logging.info(f"Проверка времени: {current_time}")
                
                # Запускаем сбор
                logging.info("Запуск автоматического сбора...")
                success = self.collector.collect_coins()
                
                if success:
                    logging.info("Автоматический сбор завершен")
                    if self.icon:
                        self.icon.notify(
                            f"Автосбор завершен!\n+50 монет\nВсего: {self.collector.total_coins}", 
                            "Loliland Collector"
                        )
                else:
                    logging.error("Ошибка автоматического сбора")
                    if self.icon:
                        self.icon.notify(
                            "Ошибка автоматического сбора\nПроверьте логи", 
                            "Loliland Collector"
                        )
                
                # Ждем 24 часа до следующего запуска
                next_run = current_time + datetime.timedelta(hours=24)
                logging.info(f"Следующий запуск: {next_run}")
                
                # Ждем 24 часа, проверяя каждую минуту не вышли ли
                for _ in range(24 * 60):
                    if not self.running:
                        break
                    time.sleep(60)
                    
            except Exception as e:
                logging.error(f"Ошибка в планировщике: {e}")
                time.sleep(3600)  # Ждем час при ошибке
                
    def run(self):
        """Запускает приложение"""
        # Запускаем фоновую задачу в отдельном потоке
        scheduler_thread = threading.Thread(target=self.run_scheduled_task, daemon=True)
        scheduler_thread.start()
        
        # Создаем меню для иконки в трее
        menu = pystray.Menu(
            pystray.MenuItem("Статус", self.show_status),
            pystray.MenuItem("Собрать сейчас", self.manual_collect),
            pystray.MenuItem("Выход", self.on_quit)
        )
        
        # Создаем иконку в системном трее
        self.icon = pystray.Icon(
            "loliland_collector", 
            self.create_icon(), 
            "Loliland Collector", 
            menu
        )
        
        logging.info("Программа запущена и работает в трее")
        self.icon.run()

def main():
    """Главная функция"""
    print("=" * 50)
    print("       LOLILAND COLLECTOR")
    print("=" * 50)
    print("Автоматический сбор бонусов")
    print("Работает каждые 24 часа")
    print("Логи: coin_collector.log")
    print("Данные: coin_data.txt")
    print("Статистика: coin_stats.txt")
    print("=" * 50)
    print("Для управления: правая кнопка по иконке в трее")
    print("Для выхода: правая кнопка -> Выход")
    print("=" * 50)
    
    # Запускаем приложение
    app = TrayApp()
    app.run()

if __name__ == "__main__":
    main()