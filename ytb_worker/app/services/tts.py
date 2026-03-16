from pathlib import Path
from elevenlabs.client import ElevenLabs

from app.core.config import settings


def synthesize_narration(plan_item_id: int, text: str) -> str:
    out_dir = Path(settings.storage_dir) / str(plan_item_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "narration.mp3"

    if not settings.elevenlabs_api_key:
        out_path.write_bytes(b"")
        return str(out_path)

    client = ElevenLabs(api_key=settings.elevenlabs_api_key)
    audio = client.text_to_speech.convert(
        voice_id=settings.elevenlabs_voice_id,
        model_id="eleven_multilingual_v2",
        text=text,
    )
    with open(out_path, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    return str(out_path)
