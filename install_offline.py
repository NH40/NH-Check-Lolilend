import os
import sys
import subprocess
import time

def install_with_retry(package, max_retries=5):
    """Устанавливает пакет с повторными попытками"""
    for attempt in range(max_retries):
        try:
            print(f"Попытка установки {package}... (попытка {attempt + 1}/{max_retries})")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--timeout", "60"])
            print(f"✓ {package} успешно установлен")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Ошибка установки {package}: {e}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 30  # Увеличиваем время ожидания
                print(f"Ожидание {wait_time} секунд перед повторной попыткой...")
                time.sleep(wait_time)
    return False

def main():
    packages = [
        "selenium",
        "pystray", 
        "Pillow"
    ]
    
    print("Установка зависимостей с повторными попытками...")
    
    for package in packages:
        success = install_with_retry(package)
        if not success:
            print(f"Не удалось установить {package} после нескольких попыток")
            print("Попробуйте установить вручную:")
            print(f"pip install {package} --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org")
    
    print("\nУстановка завершена!")

if __name__ == "__main__":
    main()