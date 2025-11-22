import os
import sys
import subprocess
import time
import requests
import zipfile
import io
import platform

def install_with_retry(package, max_retries=3):
    """Устанавливает пакет с повторными попытками"""
    for attempt in range(max_retries):
        try:
            print(f"🔄 Попытка установки {package}... (попытка {attempt + 1}/{max_retries})")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package, 
                "--timeout", "60", "--retries", "3"
            ])
            print(f"✅ {package} успешно установлен")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Ошибка установки {package}: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 30
                print(f"⏳ Ожидание {wait_time} секунд перед повторной попыткой...")
                time.sleep(wait_time)
    return False

def install_chromedriver():
    """Автоматическая установка ChromeDriver"""
    print("\n🔍 Установка ChromeDriver...")
    
    try:
        # Определяем версию Chrome
        import winreg
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
            chrome_version, _ = winreg.QueryValueEx(key, "version")
            print(f"✅ Найден Chrome версии: {chrome_version}")
        except:
            print("❌ Не удалось определить версию Chrome")
            chrome_version = "124.0.6367.0"  # Последняя стабильная версия
        
        major_version = chrome_version.split('.')[0]
        
        # Скачиваем ChromeDriver
        url = f"https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/{chrome_version}/win64/chromedriver-win64.zip"
        print(f"📥 Скачивание ChromeDriver для версии {major_version}...")
        
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            with zipfile.ZipFile(io.BytesIO(response.content)) as zip_file:
                zip_file.extractall(".")
            print("✅ ChromeDriver успешно установлен")
            return True
        else:
            print("❌ Не удалось скачать ChromeDriver автоматически")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка установки ChromeDriver: {e}")
        return False

def check_chromedriver():
    """Проверяет наличие ChromeDriver"""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Пробуем найти chromedriver в разных местах
        driver_paths = [
            "chromedriver.exe",
            "chromedriver-win64/chromedriver.exe", 
            "./chromedriver.exe"
        ]
        
        for path in driver_paths:
            try:
                driver = webdriver.Chrome(executable_path=path, options=options)
                driver.quit()
                print(f"✅ ChromeDriver работает корректно: {path}")
                return True
            except:
                continue
                
        print("❌ ChromeDriver не найден")
        return False
        
    except Exception as e:
        print(f"❌ Проблема с ChromeDriver: {e}")
        return False

def main():
    packages = [
        "selenium",
        "pystray", 
        "Pillow",
        "pyinstaller"
    ]
    
    print("🚀 Установка зависимостей для Loliland Collector...")
    print("=" * 50)
    
    all_success = True
    for package in packages:
        success = install_with_retry(package)
        if not success:
            all_success = False
            print(f"⚠️ Не удалось установить {package}")
    
    print("\n" + "=" * 50)
    if all_success:
        print("✅ Все зависимости успешно установлены!")
        
        print("\n🔍 Проверка ChromeDriver...")
        if not check_chromedriver():
            print("\n📥 Попытка автоматической установки ChromeDriver...")
            if not install_chromedriver():
                print("\n📥 Ручная установка ChromeDriver:")
                print("1. Откройте https://chromedriver.chromium.org/")
                print("2. Скачайте версию, совместимую с вашим Chrome")
                print("3. Распакуйте chromedriver.exe в папку с программой")
    else:
        print("❌ Некоторые зависимости не установлены")
        print("Попробуйте установить вручную:")
        print("pip install selenium pystray Pillow pyinstaller")
    
    print("\n🎯 Настройка завершена!")

if __name__ == "__main__":
    main()