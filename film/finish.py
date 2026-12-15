"""Burn in the bilingual lower thirds and encode master, web, or short cut."""

from pathlib import Path
import sys, subprocess, os, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np

root = Path(__file__).resolve().parents[1]
dest = root / ".work"
mode = sys.argv[1] if len(sys.argv) > 1 else "web"
if mode not in ["web", "master", "short", "check"]:
    raise SystemExit("web | master | short | check")
os.chdir(dest)
shots = json.loads((root / "film/shots.json").read_text())
zh = os.getenv("TITLE_FONT", "/System/Library/Fonts/Supplemental/Songti.ttc")
en = os.getenv("LABEL_FONT", "/System/Library/Fonts/Supplemental/Arial Bold.ttf")


def text(draw, x, y, content, font, space, fill):
    for char in content:
        draw.text((x, y), char, anchor="lm", font=font, fill=fill)
        x += font.getlength(char) + space


def typeset(i):
    title, subtitle = shots[i][:2]
    if i == 0:
        title, subtitle = "中山大学珠海校区", "SUN YAT-SEN UNIVERSITY    /    ZHUHAI"
    if i == 1:
        subtitle = "CAMPUS GATE"
    if i == 7:
        subtitle = "FROM THE HILLS TO THE SEA"
    y, x = np.ogrid[:480, :1080]
    a = np.clip((1 - (x / 1080) ** 1.6) * np.minimum(y / 300, 1) ** 2, 0, 1)
    bg = np.zeros((480, 1080, 4), dtype="uint8")
    bg[:, :, :3] = [4, 25, 32]
    bg[:, :, 3] = a * 188
    im = Image.fromarray(bg)
    ink = ImageDraw.Draw(im)
    white = "#fffcf3"
    gold = "#ffd893"
    caps = ImageFont.truetype(en, 20)
    titlefont = ImageFont.truetype(
        zh, 74 if i in (0, 7) else 60, index=1 if zh.endswith(".ttc") else 0
    )
    ink.rounded_rectangle((91, 252, 157, 255), radius=1, fill=gold)
    text(ink, 180, 254, subtitle, caps, 3, white)
    text(ink, 87, 333, title, titlefont, 8, white)
    im.save("title%d.png" % i)


for i in range(8):
    typeset(i)
short = mode == "short"
test = mode == "check"
total = 240 if short else 360 if test else 960
# In the 10 s cut, follow four uninterrupted sections at the master frame rate.
if short:
    frames = [i + j for i in [24, 165, 393, 894] for j in range(60)]
    Path("edl.txt").write_text(
        "".join(f"file 'frames/{i:04}.png'\nduration 0.041666667\n" for i in frames)
    )
    src = ["-r", "24", "-f", "concat", "-safe", "0", "-i", "edl.txt"]
else:
    src = ["-framerate", "24", "-start_number", "1", "-i", "frames/%04d.png"]
titles = [0] if short else range(3 if test else 8)
args = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-filter_complex_threads", "4"] + src
args += ["-i", "short.wav" if short else "score.wav"]
fx = [
    "[0:v]setsar=1,format=gbrp,gblur=sigma=.32:steps=2,curves=r='0/.021 .23/.2 .51/.525 .83/.875 1/.999':g='0/.033 .23/.202 .52/.516 .82/.84 1/.99':b='0/.063 .23/.24 .49/.495 .81/.812 1/.954',vignette=angle=PI/8.2:eval=init,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,eq=saturation=0.98[s0]"
]
for j, i in enumerate(titles):
    args += ["-loop", "1", "-framerate", "24", "-t", "5", "-i", "title%d.png" % i]
    start = 5 * i
    end = 1.7 if short else 3.93 if i == 0 else 3.18 if i != 7 else 4.31
    fx.append(
        f"[{2+j}:v]format=yuva420p,fade=t=in:st=0.12:d=.48:alpha=1,fade=t=out:st={end}:d=.50:alpha=1,setpts=PTS+{start}/TB[txt{j}]".replace(
            "d=.", "d=0."
        )
    )
    fx.append(
        f"[s{j}][txt{j}]overlay=x=0:y='600+12*max(0,1-(t-{start})/0.72)':eof_action=pass:enable='between(t,{start},{start+4.99})'[s{j+1}]"
    )
fx.append(f"[s{len(titles)}]fade=t=in:d=0.28,fade=t=out:st={total/24-.65}:d=0.64[out]")
fn = {
    "master": "Zhuhai-40s.mp4",
    "short": "Zhuhai-10s.mp4",
    "web": str(root / "docs/assets/zhuhai.mp4"),
    "check": "test.mp4",
}[mode]
args += [
    "-filter_complex",
    ";".join(fx),
    "-map",
    "[out]",
    "-map",
    "1:a",
    "-t",
    str(total / 24),
    "-c:v",
    "libx264",
    "-threads",
    "5",
    "-crf",
    "19" if mode == "web" else "16",
    "-preset",
    "medium",
    "-pix_fmt",
    "yuv420p",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-colorspace",
    "bt709",
    "-c:a",
    "aac",
    "-b:a",
    "192k",
    "-metadata",
    "title=山海之间 · 中山大学珠海校区",
    "-movflags",
    "+faststart",
]
if mode == "web":
    args += ["-maxrate", "9500k", "-bufsize", "14500k"]
args.append(fn)
subprocess.run(args, check=True)
print(fn, Path(fn).stat().st_size)
