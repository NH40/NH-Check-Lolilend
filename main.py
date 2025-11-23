import time
import datetime
import json
import os
import pickle
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
import threading
import pystray
from PIL import Image
import sys
import logging

class LolilandBot:
    def __init__(self):
        self.config_file = "config.json"
        self.data_file = "coin_data.txt"
        self.log_file = "coin_collector.log"
        self.stats_file = "coin_stats.txt"
        self.load_config()
        self.setup_logging()
        self.load_data()
        
    def load_config(self):
        """Загружает конфигурацию из файла"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                # Создаем конфиг по умолчанию
                self.config = {
                    "access_id": "YOUR_ACCESS_ID_HERE",
                    "access_token": "YOUR_ACCESS_TOKEN_HERE",
                    "bonus_url": "https://loliland.ru/ru/cabinet/bonus",
                    "domain": "loliland.ru",
                    "check_interval_hours": 24
                }
                self.save_config()
                
            logging.info("Конфиг загружен")
        except Exception as e:
            logging.error(f"Ошибка загрузки конфига: {e}")
            self.config = {}
        
    def save_config(self):
        """Сохраняет конфигурацию"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logging.info("Конфиг сохранен")
        except Exception as e:
            logging.error(f"Ошибка сохранения конфига: {e}")
        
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
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    if lines:
                        last_line = lines[-1]
                        if "Всего:" in last_line:
                            self.total_coins = int(last_line.split("Всего:")[1].strip().split(")")[0])
                        else:
                            self.total_coins = 0
                    else:
                        self.total_coins = 0
            else:
                self.total_coins = 0
            logging.info(f"Загружено: {self.total_coins} монет")
        except Exception as e:
            logging.error(f"Ошибка загрузки: {e}")
            self.total_coins = 0
            
    def save_data(self, coins_added=50):
        try:
            self.total_coins += coins_added
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            with open(self.data_file, 'a', encoding='utf-8') as f:
                f.write(f"{current_time}: +{coins_added} монет (Всего: {self.total_coins})\n")
            
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                f.write("=== АВТОМАТИЧЕСКИЙ СБОРЩИК МОНЕТ ===\n")
                f.write(f"Обновлено: {current_time}\n")
                f.write(f"Всего монет: {self.total_coins}\n")
                f.write(f"Сборов: {self.total_coins // 50}\n")
                f.write(f"Следующий сбор: через 24 часа\n")
                f.write(f"Используется прямой доступ\n")
            
            logging.info(f"Сохранено: +{coins_added} монет. Всего: {self.total_coins}")
            return True
        except Exception as e:
            logging.error(f"Ошибка сохранения: {e}")
            return False

    def set_access_cookies(self, driver):
        """Устанавливает access cookies для обхода авторизации"""
        try:
            # Сначала загружаем основную страницу чтобы установить домен
            driver.get(f"https://{self.config['domain']}")
            time.sleep(2)
            
            # Очищаем существующие cookies
            driver.delete_all_cookies()
            
            # Устанавливаем access cookies
            access_cookies = [
                {
                    'name': 'access_id',
                    'value': self.config['access_id'],
                    'domain': self.config['domain'],
                    'path': '/'
                },
                {
                    'name': 'access_token', 
                    'value': self.config['access_token'],
                    'domain': self.config['domain'],
                    'path': '/'
                }
            ]
            
            for cookie in access_cookies:
                driver.add_cookie(cookie)
            
            logging.info("Access cookies установлены")
            return True
            
        except Exception as e:
            logging.error(f"Ошибка установки cookies: {e}")
            return False

    def verify_access(self, driver):
        """Проверяет что доступ работает"""
        try:
            # Перезагружаем страницу с установленными cookies
            driver.get(self.config["bonus_url"])
            time.sleep(5)
            
            # Сохраняем скриншот для проверки
            driver.save_screenshot("access_check.png")
            
            # Проверяем что мы на странице бонусов (а не на странице входа)
            current_url = driver.current_url
            page_title = driver.title
            page_source = driver.page_source
            
            logging.info(f"Текущий URL: {current_url}")
            logging.info(f"Заголовок страницы: {page_title}")
            
            # Признаки успешного доступа
            success_indicators = [
                "bonus" in current_url,
                "cabinet" in current_url,
                "бонус" in page_source.lower(),
                "награда" in page_source.lower(),
                "bonus" in page_source.lower()
            ]
            
            # Признаки неудачного доступа (редирект на логин)
            failure_indicators = [
                "login" in current_url,
                "auth" in current_url,
                "войти" in page_source.lower(),
                "логин" in page_source.lower()
            ]
            
            if any(success_indicators):
                logging.info("✅ Доступ к странице бонусов получен!")
                return True
            elif any(failure_indicators):
                logging.error("❌ Доступ запрещен - редирект на страницу входа")
                return False
            else:
                logging.warning("⚠️ Неизвестный статус доступа")
                return True
                
        except Exception as e:
            logging.error(f"Ошибка проверки доступа: {e}")
            return False

    def find_bonus_button(self, driver):
        """Ищет кнопку получения бонуса"""
        selectors = [
            "button.button-p:not([disabled])",
            "button[class*='button-p']:not([disabled])",
            ".cabinet-content_content button:not([disabled])",
            "button.size_medium:not([disabled])",
            "button.button-p",
            ".bonus-button",
            "button",
        ]
        
        for selector in selectors:
            try:
                button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                if button.is_displayed():
                    button_text = button.text.lower()
                    # Проверяем что это похоже на кнопку бонуса
                    if any(word in button_text for word in ['бонус', 'получить', 'награда', 'bonus', 'get', 'claim']):
                        logging.info(f"Найдена кнопка бонуса: {selector} - {button.text}")
                        return button
            except:
                continue
        
        # Если не нашли по селекторам, ищем по тексту
        try:
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for button in buttons:
                if button.is_displayed() and button.is_enabled():
                    button_text = button.text.lower()
                    if any(word in button_text for word in ['бонус', 'получить', 'награда']):
                        logging.info(f"Найдена кнопка бонуса по тексту: {button.text}")
                        return button
        except:
            pass
            
        logging.error("Кнопка бонуса не найдена")
        return None
            
    def collect_bonus(self):
        """Основная функция сбора бонуса через прямой доступ"""
        driver = None
        try:
            logging.info("Запуск браузера для прямого доступа")
            
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1280,720")
            
            service = Service(executable_path=r"chromedriver.exe")
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Устанавливаем access cookies
            if not self.set_access_cookies(driver):
                logging.error("Не удалось установить access cookies")
                return False
            
            # Проверяем доступ
            if not self.verify_access(driver):
                logging.error("Нет доступа к странице бонусов")
                return False
            
            # Сохраняем скриншот страницы бонусов
            driver.save_screenshot("bonus_page.png")
            logging.info("Страница бонусов загружена")
            
            # Ищем кнопку бонуса
            button = self.find_bonus_button(driver)
            if not button:
                logging.error("Кнопка бонуса не найдена")
                # Сохраняем HTML для отладки
                with open("bonus_page.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                return False
            
            # Нажимаем кнопку
            logging.info(f"Нажимаем кнопку: {button.text}")
            try:
                button.click()
            except:
                driver.execute_script("arguments[0].click();", button)
                
            logging.info("Кнопка бонуса нажата")
            time.sleep(5)
            
            # Сохраняем скриншот после нажатия
            driver.save_screenshot("after_bonus_click.png")
            
            success = self.save_data(50)
            return success
            
        except Exception as e:
            logging.error(f"Ошибка сбора бонуса: {e}")
            return False
        finally:
            if driver:
                driver.quit()
                logging.info("Браузер закрыт")

class TrayApp:
    def __init__(self):
        self.bot = LolilandBot()
        self.icon = None
        self.running = True
        
    def create_icon(self):
        image = Image.new('RGB', (64, 64), color='green')
        return image
        
    def on_quit(self, icon, item):
        logging.info("Выход")
        self.running = False
        icon.stop()
        
    def show_status(self, icon, item):
        status_msg = f"Монет: {self.bot.total_coins}\nДоступ: Прямой\nСтатус: Активен"
        icon.notify(status_msg, "Loliland Collector")
        
    def edit_config(self, icon, item):
        """Открывает конфиг для редактирования"""
        try:
            os.startfile("config.json")
            logging.info("Конфиг открыт для редактирования")
        except Exception as e:
            logging.error(f"Не удалось открыть конфиг: {e}")
        
    def manual_collect(self, icon, item):
        logging.info("Ручной сбор")
        success = self.bot.collect_bonus()
        if success:
            icon.notify(f"+50 монет! Всего: {self.bot.total_coins}", "Успех")
        else:
            icon.notify("Ошибка сбора", "Ошибка")
        
    def run_scheduled_task(self):
        logging.info("Планировщик запущен")
        
        while self.running:
            try:
                logging.info("Автосбор...")
                success = self.bot.collect_bonus()
                
                if success and self.icon:
                    self.icon.notify(f"+50 монет\nВсего: {self.bot.total_coins}", "Автосбор")
                
                # Ждем указанное в конфиге время
                interval_hours = self.bot.config.get("check_interval_hours", 24)
                for _ in range(interval_hours * 60):
                    if not self.running:
                        break
                    time.sleep(60)
                    
            except Exception as e:
                logging.error(f"Ошибка планировщика: {e}")
                time.sleep(3600)
                
    def run(self):
        scheduler_thread = threading.Thread(target=self.run_scheduled_task, daemon=True)
        scheduler_thread.start()
        
        menu = pystray.Menu(
            pystray.MenuItem("Статус", self.show_status),
            pystray.MenuItem("Собрать сейчас", self.manual_collect),
            pystray.MenuItem("Настройки", self.edit_config),
            pystray.MenuItem("Выход", self.on_quit)
        )
        
        self.icon = pystray.Icon("loliland_collector", self.create_icon(), "Loliland Collector", menu)
        self.icon.run()

def main():
    print("LOLILAND COLLECTOR")
    print("Прямой доступ через Access Token")
    print("Автосбор каждые 24 часа")
    print("Иконка в трее")
    print("Настройки в config.json")
    
    app = TrayApp()
    app.run()

if __name__ == "__main__":
    main()