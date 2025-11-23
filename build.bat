@echo off
chcp 65001 >nul
echo ========================================
echo    Сборка Loliland Collector в EXE
echo ========================================

echo.
echo 📦 Проверка зависимостей...
pip install -r requirements.txt

echo.
echo 🔨 Сборка EXE файла...
pyinstaller --onefile --windowed --name="LolilandCollector" --icon=icon.ico main.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ Сборка завершена успешно!
    echo.
    echo 📁 Файлы для работы:
    echo   1. dist\LolilandCollector.exe - основная программа
    echo   2. chromedriver.exe - драйвер браузера
    echo   3. config.json - настройки
    echo.
    echo 🚀 Для запуска:
    echo   - Скопируйте все 3 файла в одну папку
    echo   - Запустите LolilandCollector.exe
    echo.
    echo ⚙️  Настройка:
    echo   - Откройте config.json
    echo   - Замените YOUR_ACCESS_ID_HERE и YOUR_ACCESS_TOKEN_HERE
    echo   - Сохраните файл
    echo.
) else (
    echo.
    echo ❌ Ошибка при сборке!
    echo.
)

echo.
pause