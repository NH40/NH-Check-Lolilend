from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    # Создаем изображение 64x64
    img = Image.new('RGB', (64, 64), color='#4CAF50')  # Зеленый фон
    draw = ImageDraw.Draw(img)
    
    # Рисуем круг
    draw.ellipse([8, 8, 56, 56], fill='#FFD700', outline='white', width=2)
    
    # Рисуем букву L
    try:
        font = ImageFont.truetype("arial.ttf", 30)
    except:
        font = ImageFont.load_default()
    
    draw.text((32, 32), 'L', fill='black', font=font, anchor='mm')
    
    # Сохраняем как иконку
    img.save('icon.ico', format='ICO')
    print("✅ Иконка создана: icon.ico")

if __name__ == "__main__":
    create_icon()