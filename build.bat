@echo off
chcp 65001 >nul
echo ========================================
echo    ФИНАЛЬНАЯ СБОРКА LOLILAND COLLECTOR
echo ========================================

echo.
echo 📦 Проверка зависимостей...
python -c "import selenium, pystray, PIL" 2>nul
if %errorlevel% neq 0 (
    echo ❌ Установка зависимостей...
    pip install -r requirements.txt
)

echo.
echo 🚀 Сборка EXE файла...
pyinstaller --onefile --windowed --name="LolilandCollector" --icon=icon.ico main.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ СБОРКА ЗАВЕРШЕНА!
    echo 📁 EXE файл: dist\LolilandCollector.exe
    echo.
    echo 🎯 ИНСТРУКЦИЯ:
    echo 1. Запустите LolilandCollector.exe
    echo 2. Программа появится в системном трее
    echo 3. Автосбор каждые 24 часа
    echo 4. Правый клик по иконке для управления
    echo.
) else (
    echo.
    echo ❌ Ошибка при сборке!
)

echo.
pause