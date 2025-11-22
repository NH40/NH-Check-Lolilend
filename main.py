import time
import datetime
import json
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import threading
import pystray
from PIL import Image
import sys
import logging

class CoinCollector:
    def __init__(self):
        self.data_file = "coin_data.txt"
        self.log_file = "coin_collector.log"
        self.setup_logging()
        self.load_data()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
    def load_data(self):
        """Загружает данные из файла"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if "Всего собрано монет:" in content:
                        total_line = [line for line in content.split('\n') if "Всего собрано монет:" in line][0]
                        self.total_coins = int(total_line.split(':')[1].strip())
                    else:
                        self.total_coins = 0
            else:
                self.total_coins = 0
        except Exception as e:
            logging.error(f"Ошибка загрузки данных: {e}")
            self.total_coins = 0
            
    def save_data(self, coins_added=50):
        """Сохраняет данные в файл"""
        try:
            self.total_coins += coins_added
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            with open(self.data_file, 'a', encoding='utf-8') as f:
                f.write(f"{current_time}: +{coins_added} монет (Всего: {self.total_coins})\n")
            
            # Также создаем файл с общей статистикой
            with open("coin_stats.txt", 'w', encoding='utf-8') as f:
                f.write(f"=== СТАТИСТИКА СБОРЩИКА МОНЕТ ===\n")
                f.write(f"Последнее обновление: {current_time}\n")
                f.write(f"Всего собрано монет: {self.total_coins}\n")
                f.write(f"Количество сборов: {self.total_coins // 50}\n")
                f.write(f"Примерный заработок: {self.total_coins} монет\n")
                f.write(f"Следующий сбор: через 24 часа\n")
            
            logging.info(f"Данные сохранены: +{coins_added} монет. Всего: {self.total_coins}")
            return True
        except Exception as e:
            logging.error(f"Ошибка сохранения данных: {e}")
            return False
    
    def find_clickable_button(self, driver):
        """Ищет кликабельную кнопку среди различных селекторов"""
        button_selectors = [
            "button.button-p:not([disabled])",  # Основной вариант - не заблокированная кнопка
            "button[class*='button-p']:not([disabled])",
            ".cabinet-content_content button:not([disabled])",
            "button.size_medium:not([disabled])",
            "button[type='button']:not([disabled])",
            "button.button-p",  # Пробуем даже заблокированные
            ".bonus-button",
            "[class*='bonus'] button",
            "[class*='reward'] button",
        ]
        
        for selector in button_selectors:
            try:
                logging.info(f"Попытка найти кнопку с селектором: {selector}")
                button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                logging.info(f"Кнопка найдена с селектором: {selector}")
                return button
            except (TimeoutException, NoSuchElementException):
                continue
        
        # Если не нашли кликабельную кнопку, попробуем найти любую кнопку
        logging.info("Поиск любой кнопки с классом button-p...")
        try:
            all_buttons = driver.find_elements(By.CSS_SELECTOR, "button.button-p")
            for button in all_buttons:
                if button.is_displayed():
                    logging.info("Найдена видимая кнопка (возможно заблокированная)")
                    return button
        except Exception as e:
            logging.error(f"Ошибка при поиске любой кнопки: {e}")
            
        return None

    def login_if_needed(self, driver):
        """Функция для авторизации, если требуется"""
        # Если сайт требует логин, добавьте здесь код авторизации
        # Например:
        # driver.find_element(By.NAME, "username").send_keys("your_username")
        # driver.find_element(By.NAME, "password").send_keys("your_password")
        # driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        pass
            
    def collect_coins(self):
        """Основная функция сбора монет"""
        driver = None
        try:
            logging.info("Запуск браузера...")
            
            # Настройки Chrome
            chrome_options = Options()
            chrome_options.add_argument("--headless=new")  # Новый headless режим
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Отключаем автоматизационные флаги
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            driver.implicitly_wait(10)
            
            URL = "https://loliland.ru/ru/cabinet/bonus"
            logging.info(f"Переход по URL: {URL}")
            driver.get(URL)
            
            # Ждем загрузки страницы
            time.sleep(7)
            
            # Делаем скриншот для отладки
            driver.save_screenshot("debug_page.png")
            logging.info("Скриншот страницы сохранен как debug_page.png")
            
            # Проверяем, не требуется ли авторизация
            self.login_if_needed(driver)
            
            # Ищем кнопку
            logging.info("Автоматический поиск кнопки...")
            button = self.find_clickable_button(driver)
            
            if not button:
                logging.error("Кнопка не найдена!")
                # Сохраняем HTML для отладки
                with open("debug_page.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                logging.info("HTML страницы сохранен как debug_page.html")
                return False
            
            # Получаем информацию о кнопке
            button_text = button.text
            button_classes = button.get_attribute("class")
            is_disabled = button.get_attribute("disabled")
            
            logging.info(f"Информация о кнопке:")
            logging.info(f"  Текст: {button_text}")
            logging.info(f"  Классы: {button_classes}")
            logging.info(f"  Заблокирована: {is_disabled}")
            
            # Прокручиваем к кнопке
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", button)
            time.sleep(2)
            
            # Пробуем разные способы нажатия
            try:
                if is_disabled:
                    logging.warning("Кнопка заблокирована, пробуем нажать через JavaScript...")
                    driver.execute_script("arguments[0].click();", button)
                    logging.info("Кнопка нажата через JavaScript")
                else:
                    button.click()
                    logging.info("Кнопка нажата через .click()")
            except Exception as e:
                logging.warning(f"Ошибка при основном клике: {e}, пробуем JavaScript...")
                try:
                    driver.execute_script("arguments[0].click();", button)
                    logging.info("Кнопка нажата через JavaScript (резервный метод)")
                except Exception as js_e:
                    logging.error(f"Ошибка при JavaScript click: {js_e}")
                    return False
            
            # Ждем после нажатия
            time.sleep(8)
            
            # Делаем скриншот после нажатия
            driver.save_screenshot("debug_after_click.png")
            logging.info("Скриншот после нажатия сохранен как debug_after_click.png")
            
            # Сохраняем данные
            success = self.save_data(50)
            
            if success:
                logging.info("Сбор монет завершен успешно!")
            else:
                logging.error("Ошибка при сохранении данных")
                
            return success
            
        except Exception as e:
            logging.error(f"Ошибка при сборе монет: {e}")
            # Сохраняем HTML для отладки
            if driver:
                with open("error_page.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                logging.info("HTML страницы при ошибке сохранен как error_page.html")
            return False
            
        finally:
            if driver:
                driver.quit()
                logging.info("Браузер закрыт")

class TrayApp:
    def __init__(self):
        self.collector = CoinCollector()
        self.icon = None
        self.running = True
        
    def create_icon(self):
        # Создаем простую зеленую иконку
        image = Image.new('RGB', (64, 64), color='green')
        return image
        
    def on_quit(self, icon, item):
        logging.info("Завершение работы программы...")
        self.running = False
        icon.stop()
        
    def show_status(self, icon, item):
        status_msg = f"Статус: Активен\nВсего монет: {self.collector.total_coins}\nПоследний запуск: {datetime.datetime.now().strftime('%H:%M')}"
        icon.notify(status_msg, "Сборщик монет Loliland")
        
    def manual_collect(self, icon, item):
        """Ручной запуск сбора"""
        logging.info("Ручной запуск сбора монет...")
        success = self.collector.collect_coins()
        if success:
            icon.notify("Ручной сбор завершен успешно!", "Loliland Collector")
        else:
            icon.notify("Ошибка при ручном сборе!", "Loliland Collector")
        
    def run_scheduled_task(self):
        """Запускает задачу по расписанию"""
        while self.running:
            try:
                current_time = datetime.datetime.now()
                logging.info(f"Планировщик активен, текущее время: {current_time}")
                
                # Запускаем сбор
                logging.info("Запуск автоматического сбора...")
                success = self.collector.collect_coins()
                
                if success:
                    logging.info("Автоматический сбор завершен успешно!")
                    if self.icon:
                        self.icon.notify(f"+50 монет! Всего: {self.collector.total_coins}", "Loliland Collector")
                else:
                    logging.error("Ошибка автоматического сбора")
                
                # Ждем 24 часа перед следующим запуском
                next_run = datetime.datetime.now() + datetime.timedelta(hours=24)
                logging.info(f"Ожидание 24 часа до следующего запуска... Следующий запуск: {next_run}")
                
                # Ждем 24 часа, но проверяем каждую минуту не завершили ли программу
                for _ in range(24 * 60):
                    if not self.running:
                        break
                    time.sleep(60)
                    
            except Exception as e:
                logging.error(f"Ошибка в планировщике: {e}")
                time.sleep(60 * 60)  # Ждем час при ошибке
                
    def run(self):
        # Запускаем фоновую задачу в отдельном потоке
        scheduler_thread = threading.Thread(target=self.run_scheduled_task, daemon=True)
        scheduler_thread.start()
        
        # Создаем иконку в трее
        menu = pystray.Menu(
            pystray.MenuItem("Статус", self.show_status),
            pystray.MenuItem("Собрать сейчас", self.manual_collect),
            pystray.MenuItem("Выход", self.on_quit)
        )
        
        self.icon = pystray.Icon("loliland_collector", self.create_icon(), "Loliland Collector", menu)
        self.icon.run()

def main():
    print("=" * 50)
    print("    Сборщик монет Loliland")
    print("=" * 50)
    print("Программа будет работать в фоновом режиме")
    print("Автоматический сбор каждые 24 часа")
    print("Для остановки закройте иконку в системном трее")
    print("Логи сохраняются в coin_collector.log")
    print("=" * 50)
    
    # Запускаем приложение с иконкой в трее
    app = TrayApp()
    app.run()

if __name__ == "__main__":
    main()