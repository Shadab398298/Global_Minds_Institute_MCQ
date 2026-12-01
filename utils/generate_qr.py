
import json
from pathlib import Path
from urllib.parse import urlencode
import qrcode
from PIL import Image, ImageDraw, ImageFont

# Streamlit App URL
BASE_URL = "https://global-minds-mcq.streamlit.app"

# Project folders
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
QR_DIR = ROOT / "qr_codes"

# Selected Subject and Chapter
SUBJECT = "Chemistry"
CHAPTER_ID = "chapter_05"

# Chapter title
CHAPTER_TITLE = "Periodic Classification of Elements"

# JSON file path
json_file = DATA_DIR / SUBJECT / f"{CHAPTER_ID}.json"
if not json_file.exists():
    print(f"Error: {json_file} not found!")

else:
    with json_file.open(encoding="utf-8") as f:
        chapter = json.load(f)

    query = urlencode({
        "subject": SUBJECT,
        "chapter": CHAPTER_ID
    })

    url = f"{BASE_URL}/?{query}"

    # Generate QR Code
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4
    )

    qr.add_data(url)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    # Create space for title below QR
    width, height = qr_image.size
    extra_height = 180

    final_image = Image.new(
        "RGB",
        (width, height + extra_height),
        "white"
    )

    final_image.paste(qr_image, (0, 0))

    draw = ImageDraw.Draw(final_image)

    # Fonts
    try:
        font_subject = ImageFont.truetype("arial.ttf", 24)
        font_chapter = ImageFont.truetype("arial.ttf", 22)
        font_title = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        font_subject = ImageFont.load_default()
        font_chapter = ImageFont.load_default()
        font_title = ImageFont.load_default()

    # Centered text
    def draw_centered(text, y, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        draw.text((x, y), text, fill="black", font=font)

    draw_centered("GLOBAL MINDS INSTITUTE", height + 10, font_subject)
    draw_centered("CHEMISTRY - CHAPTER 05", height + 55, font_chapter)
    draw_centered(CHAPTER_TITLE, height + 100, font_title)

    # Save QR Code
    output_dir = QR_DIR / SUBJECT
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{CHAPTER_ID}.png"
    final_image.save(output_file)

    print("QR Code Generated Successfully!")
    print(f"QR Image: {output_file}")
    print(f"URL: {url}")
