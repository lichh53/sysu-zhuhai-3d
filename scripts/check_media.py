"""Check the presentation files and decode both audio and video of each cut."""

import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]
assets = root / "docs/assets"


def verify(path, seconds):
    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
        )
    )
    v, a = meta["streams"]
    n = seconds * 24
    assert (v["codec_name"], v["width"], v["height"], v["avg_frame_rate"], int(v["nb_frames"])) == (
        "h264",
        1920,
        1080,
        "24/1",
        n,
    )
    assert abs(float(meta["format"]["duration"]) - seconds) < 0.05
    assert (
        a["codec_name"] == "aac"
        and a["channels"] == 2
        and abs(float(a["duration"]) - seconds) < 0.06
    )

    def decode(*args):
        return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path, *args, "-"])

    pcm = np.frombuffer(decode("-vn", "-f", "f32le", "-ar", "24000"), dtype="<f4")
    assert 0.025 < np.sqrt(np.mean(pcm**2)) < 0.25
    assert np.abs(pcm).max() < 1
    frames = np.frombuffer(
        decode("-an", "-vf", "scale=160:90", "-pix_fmt", "gray", "-f", "rawvideo"), dtype=np.uint8
    ).reshape(n, 90, 160)
    assert frames[8:-16].std((1, 2)).min() > 8
    assert (frames[8:-16] < 8).mean((1, 2)).max() < 0.15
    motion = np.abs(np.diff(frames.astype(float), axis=0)).mean((1, 2))
    assert (motion > 0.005).all()
    cuts = sorted((np.argsort(motion)[-(7 if seconds == 40 else 3) :] + 1).tolist())
    expected = list(range(120, 960, 120)) if seconds == 40 else [60, 120, 180]
    assert all(motion[i - 1] > 12 for i in expected), cuts
    print(
        path.name,
        "frames",
        n,
        "duration",
        seconds,
        "high-contrast transitions",
        cuts,
        "peak",
        float(abs(pcm).max()),
    )


if __name__ == "__main__":
    if "web" not in sys.argv:
        verify(root / ".work/Zhuhai-40s.mp4", 40)
        verify(root / ".work/Zhuhai-10s.mp4", 10)
    verify(assets / "zhuhai.mp4", 40)
    assert (assets / "zhuhai.mp4").stat().st_size < 90 * 1024 * 1024
    for i in range(8):
        with Image.open(assets / f"atlas-{i}.jpg") as im:
            assert im.size == (1920, 1080)
            im.verify()
    print("All eight atlas images present")
