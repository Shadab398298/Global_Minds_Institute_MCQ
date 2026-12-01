
from pathlib import Path
import qrcode
from PIL import Image, ImageDraw, ImageFont

# Streamlit App URL
BASE_URL = "https://global-minds-mcq.streamlit.app"

# Project folders
ROOT = Path(__file__).resolve().parent.parent
QR_DIR = ROOT / "qr_codes"

# Common QR URL for all three subjects
url = BASE_URL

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
extra_height = 200

final_image = Image.new(
    "RGB",
    (width, height + extra_height),
    "white"
)

final_image.paste(qr_image, (0, 0))

draw = ImageDraw.Draw(final_image)

# Fonts
try:
    font_subject = ImageFont.truetype("arial.ttf", 26)
    font_chapter = ImageFont.truetype("arial.ttf", 22)
    font_title = ImageFont.truetype("arial.ttf", 18)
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

draw_centered("VIGYAN DRISHTI", height + 10, font_subject)
draw_centered("1600 MCQ", height + 55, font_chapter)
draw_centered("PHYSICS | CHEMISTRY | BIOLOGY", height + 100, font_title)
draw_centered("There are 100 MCQs in every chapter", height + 140, font_title)

# Save Common QR Code
QR_DIR.mkdir(parents=True, exist_ok=True)

output_file = QR_DIR / "Vigyan_Drishti_1600_MCQ.png"
final_image.save(output_file)

print("Common QR Code Generated Successfully!")
print(f"QR Image: {output_file}")
print(f"Website URL: {url}")
