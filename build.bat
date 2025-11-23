@echo off
chcp 65001 >nul
echo Сборка Loliland Collector...

pip install -r requirements.txt

pyinstaller --onefile --windowed --name="LolilandCollector" --icon=icon.ico main.py

if %errorlevel% equ 0 (
    echo Сборка завершена!
    echo Файл: dist\LolilandCollector.exe
    echo Не забудьте файлы config.json и chromedriver.exe
) else (
    echo Ошибка сборки
)

pause