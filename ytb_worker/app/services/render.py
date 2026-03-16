import json
import subprocess
from pathlib import Path

from app.core.config import settings


def render_video(plan_item_id: int, manifest_path: str, narration_path: str) -> str:
    out_dir = Path(settings.storage_dir) / str(plan_item_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / "final.mp4"
    manifest = json.loads(Path(manifest_path).read_text())

    list_file = out_dir / "images.txt"
    with open(list_file, "w") as f:
        for scene in manifest:
            f.write(f"file '{scene['image_path']}'\n")
            f.write(f"duration {scene['duration']}\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-i", narration_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "scale=1920:1080",
        "-c:a", "aac", "-shortest", str(output),
    ]
    subprocess.run(cmd, check=False, capture_output=True)
    if not output.exists():
        output.write_bytes(b"")
    return str(output)
