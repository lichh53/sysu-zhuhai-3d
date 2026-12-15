"""Choose an unobstructed frame from each scene, retaining full resolution."""

from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
frames = root / ".work/frames"
for i, n in enumerate([41, 178, 315, 406, 534, 653, 770, 929]):
    src = frames / f"{n:04d}.png"
    if not src.is_file():
        if "--partial" in sys.argv:
            continue
        raise FileNotFoundError(src)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(src),
            "-vf",
            "gblur=sigma=0.32,eq=contrast=1.045:saturation=1.03,vignette=angle=PI/9.4",
            "-q:v",
            "2",
            "-frames:v",
            "1",
            "-update",
            "1",
            str(root / f"docs/assets/atlas-{i}.jpg"),
        ],
        check=True,
    )

    if i == 0:
        shutil.copyfile(root / "docs/assets/atlas-0.jpg", root / "docs/assets/cover.jpg")

    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(root / f"docs/assets/atlas-{i}.jpg"),
            "-vf",
            "scale=420:-2",
            "-q:v",
            "3",
            "-frames:v",
            "1",
            "-update",
            "1",
            str(root / f"docs/assets/f{i}.jpg"),
        ],
        check=True,
    )
