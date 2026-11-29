"""Write the QR code of the project page to docs/paper/figures/qr.png and docs/site/qr.png.

    python docs/site/make_qr.py URL        (needs the `qrcode` package; documentation only)
"""

import sys
from pathlib import Path

import qrcode

ROOT = Path(__file__).resolve().parents[2]
url = sys.argv[1]
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=2)
qr.add_data(url)
qr.make(fit=True)
image = qr.make_image(fill_color="black", back_color="white")
for path in (ROOT / "docs/paper/figures/qr.png", ROOT / "docs/site/qr.png"):
    image.save(path)
print("QR for", url, "version", qr.version)
