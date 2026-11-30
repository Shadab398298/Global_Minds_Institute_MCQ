import json
from pathlib import Path
from urllib.parse import urlencode
import qrcode

# Deployment ke baad yahan apna asli Streamlit app URL likhein
BASE_URL = "https://YOUR-APP-NAME.streamlit.app"

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
QR_DIR = ROOT / "qr_codes"

for subject_dir in DATA_DIR.iterdir():
    if not subject_dir.is_dir():
        continue
    for json_file in sorted(subject_dir.glob("chapter_*.json")):
        with json_file.open(encoding="utf-8") as f:
            chapter = json.load(f)

        query = urlencode({
            "subject": chapter["subject"],
            "chapter": chapter["chapter_id"]
        })
        url = f"{BASE_URL}/?{query}"

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=12,
            border=4
        )
        qr.add_data(url)
        qr.make(fit=True)
        image = qr.make_image(fill_color="black", back_color="white")

        output_dir = QR_DIR / chapter["subject"]
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / f"{chapter['chapter_id']}.png"
        image.save(output_file)

        print(f"QR created: {output_file}")
        print(f"URL: {url}")
