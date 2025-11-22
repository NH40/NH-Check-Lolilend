@echo off
chcp 65001 >nul
echo ========================================
echo    Сборка Loliland Collector
echo ========================================

echo.
echo 📦 Проверка зависимостей...
python -c "import selenium, pystray, PIL, pyinstaller" 2>nul
if %errorlevel% neq 0 (
    echo ❌ Не все зависимости установлены
    echo 🚀 Запуск установщика...
    python install.py
)

echo.
echo 🎨 Создание иконки...
python create_icon.py

echo.
echo 🔨 Сборка EXE файла...
pyinstaller --onefile --windowed --name="LolilandCollector" --icon=icon.ico main.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ Сборка завершена успешно!
    echo 📁 EXE файл: dist\LolilandCollector.exe
    echo.
    echo 🚀 Запустите LolilandCollector.exe
) else (
    echo.
    echo ❌ Ошибка при сборке!
    echo 💡 Попробуйте: pip install pyinstaller
)

echo.
pause