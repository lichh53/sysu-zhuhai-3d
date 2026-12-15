"""Typeset the four-character sign with an installed Chinese typeface."""

from pathlib import Path
import sys
from PIL import Image, ImageFont, ImageDraw

font = ImageFont.truetype(
    sys.argv[1] if len(sys.argv) > 1 else "/System/Library/Fonts/Supplemental/Songti.ttc", 174
)
im = Image.new("RGB", (1152, 208), "#134439")
d = ImageDraw.Draw(im)
d.rectangle((10, 10, 1142, 198), outline="#d6b06d", width=4)
for i, ch in enumerate("中山大学"):
    box = d.textbbox((0, 0), ch, font=font)
    d.text(
        (216 + 240 * i - (box[0] + box[2]) / 2, 102 - (box[1] + box[3]) / 2),
        ch,
        font=font,
        fill="#ffe2a0",
        stroke_width=2,
    )
im.save(Path(__file__).resolve().parents[1] / "docs/assets/sign.png")
