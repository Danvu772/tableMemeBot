from bs4 import BeautifulSoup
import requests
import re
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageSequence

async def generateMeme(pair):
    tenor_url, text = pair
    backGif = extractTenor(tenor_url)
    if backGif is not None and isinstance(text, str):
        add_text_to_gif(backGif, text)
    else:
        print('invalid pair, skipping')

def extractTenor(url):
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Failed to fetch page, status code: {response.status_code}")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    gif_container = soup.find("div", id="single-gif-container")
    if not gif_container:
        print("Div with ID 'single-gif-container' not found.")
        return None

    img_tag = gif_container.find("img")
    if not img_tag or "src" not in img_tag.attrs:
        print("No image found inside 'single-gif-container'.")
        return None

    watermark_image_url = img_tag["src"]
    matched = re.search(r"(?<=/m/)[^/]+", watermark_image_url)
    
    if not matched:
        print("Error with processing GIF.")
        return None

    return f'https://c.tenor.com/{matched.group()}/tenor.gif'

def add_text_to_gif(gif_url, text):
    """Fetches GIF, adds text centered at the bottom, with an outlined font whose size scales proportionally to the image."""

    font_path = "resources/fonts/impact.ttf"
    outline_color = "black"
    text_color = "white"
    margin = 30

    response = requests.get(gif_url)
    if response.status_code != 200:
        print(f"Failed to fetch GIF, status code: {response.status_code}")
        return None
    
    gif = Image.open(BytesIO(response.content))

    # Load font dynamically based on image height
    frames = []

    for frame in ImageSequence.Iterator(gif):
        frame = frame.convert("RGBA")
        draw = ImageDraw.Draw(frame)

        width, height = frame.size
        font_size = max(min(int(width * 0.12), 50), 30)  # Scale font size with image height
        bottom_margin = height * 0.1
        try:
            font = ImageFont.truetype(font_path, font_size)
        except IOError:
            print(f"Font '{font_path}' not found. Using default font.")
            font = ImageFont.load_default()

        words = text.split()
        lines = []
        current_line = ""

        # Wrap text at words instead of characters
        for word in words:
            test_line = current_line + " " + word if current_line else word
            left, top, right, bottom = draw.textbbox((0, 0), test_line, font=font)
            text_width = right - left
            text_height = bottom - top

            # Wrap when exceeding width
            if text_width > width - (2 * margin):
                lines.append(current_line)
                current_line = word
            else:
                current_line = test_line

        if current_line:
            lines.append(current_line)

        outline_width = max(1, width // 100)
        line_spacing = max(int(font_size), font_size)
        total_text_height = (len(lines) * text_height)
        y_pos = height - total_text_height - bottom_margin   # Positioning at the bottom
        x_center = width // 2  # Centering horizontally


        # Draw text with outline
        for line in lines:
            left, top, right, bottom = draw.textbbox((0, 0), line, font=font)
            text_width = right - left
            x_pos = x_center - text_width // 2  # Centered horizontally

            for dx in range(-outline_width, outline_width + 1):
                for dy in range(-outline_width, outline_width + 1):
                    if dx == 0 and dy == 0:
                        continue
                    draw.text((x_pos + dx, y_pos + dy), line, font=font, fill=outline_color)

            draw.text((x_pos, y_pos), line, font=font, fill=text_color)
            y_pos += line_spacing  # Move downward

        frames.append(frame)

    frames[0].save("generated_memes/output.gif", save_all=True, append_images=frames[1:])
    print(f'width: {width} height:{height}')
    print(f'bottom_margin: {bottom_margin}')
    print(f'font size: {font_size}')
    print("meme generated")

