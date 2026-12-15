"""Inspect Blender frames before encoding. Cuts at 120-frame intervals are intentional."""

from pathlib import Path
import sys
from PIL import Image
import numpy as np

root = Path(__file__).resolve().parents[1]
frames = root / ".work/frames"
errors = []
for chapter in [int(a) for a in sys.argv[1:]] or range(1, 9):
    first = 120 * (chapter - 1) + 1
    last = first + 119
    prev = None
    changes = []
    for i in range(first, last + 1):
        with Image.open(frames / f"{i:04d}.png") as im:
            assert im.size == (1920, 1080), i
            arr = np.array(
                im.convert("L").resize((240, 135), Image.Resampling.BOX), dtype="f"
            )
        if arr.std() < 8 or np.mean(arr < 8) > 0.12:
            errors.append((i, "black/flat frame"))
        if prev is not None:
            diff = np.abs(arr - prev).mean()
            if diff <= 0.005 or diff > 22 or abs(arr.mean() - prev.mean()) > 6:
                errors.append((i, "unexpected transition"))
            changes.append(diff)
        prev = arr
    print(
        "Scene",
        chapter,
        "motion min/max",
        np.round([min(changes), max(changes)], 2),
        flush=True,
    )
if errors:
    raise ValueError(errors)
