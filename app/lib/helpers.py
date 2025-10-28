from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import os

def draw_picture(total_countries: int, top_five_countries: list[str], last_refresh: datetime):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cache_dir = os.path.join(base_dir, '..', 'cache')
    os.makedirs(cache_dir, exist_ok=True)

    output_path = os.path.join(cache_dir, 'summary.png')
    
    size = (700, 600)
    
    new_image = Image.new('RGB', size, color='white')

    draw = ImageDraw.Draw(new_image)

    try:
        font=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMono.ttf", size=12, encoding='unic')
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (150, 75),
        f'Total number of countries: {total_countries}',
        fill='black',
        font=font
    )

    for i in range(len(top_five_countries)):
        position= i+1
        draw.text(
            (150, 75 + (position * 20)),
            f'{top_five_countries[i]}',
            fill='black',
            font=font
        )

    draw.text(
        (150, 400),
        f'{last_refresh.isoformat().replace("+00:00", "Z")}',
        fill='black',
        font=font
    )

    new_image.save(output_path)
    print("Image saved successfully at ../cache/summary.png")

