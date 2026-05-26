from __future__ import annotations
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "openai_api_key": "",
    "claude_api_key": "",
    "ollama_url": "http://localhost:11434",
    "elevenlabs_api_keys": "",
    "pexels_api_key": "",
    "pixabay_api_key": "",
    "ffmpeg_path": "ffmpeg",
    "output_folder": "projects",
    "cache_folder": "cache",
    "local_footage_folder": "assets/footage",
    "local_music_folder": "assets/music",
    "default_voice": "Narrator Pro",
    "default_subtitle_style": "cinematic",
    "default_lut": "deep_blue",
    "gpu_acceleration_mode": "nvenc",
    "max_worker_threads": 4,
    "mock_mode": True,
}


class ConfigManager:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict:
        if not self.path.exists():
            self.save(DEFAULT_CONFIG)
        return {**DEFAULT_CONFIG, **json.loads(self.path.read_text(encoding='utf-8'))}

    def save(self, data: dict) -> None:
        self.path.write_text(json.dumps(data, indent=2), encoding='utf-8')
