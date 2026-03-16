import json
from pathlib import Path
from openai import OpenAI

from app.core.config import settings


SCENE_SECTIONS = ["Hook", "Environment", "Threats", "Food", "Shelter", "Tools", "Adaptation", "Reflection"]


def generate_scene_manifest(plan_item_id: int, title: str) -> str:
    out_dir = Path(settings.storage_dir) / str(plan_item_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    scenes = []
    client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
    for idx, section in enumerate(SCENE_SECTIONS, start=1):
        prompt = f"Cinematic paleoanthropology documentary still for {title}, section {section}, dramatic lighting"
        image_path = out_dir / f"scene_{idx:02d}.png"
        if client:
            img = client.images.generate(model=settings.openai_image_model, prompt=prompt, size="1024x1024")
            with open(image_path, "wb") as f:
                f.write(img.data[0].b64_json.encode())
        else:
            image_path.write_text("placeholder")
        scenes.append({"prompt": prompt, "image_path": str(image_path), "duration": 12})

    manifest_path = out_dir / "scene_manifest.json"
    manifest_path.write_text(json.dumps(scenes, indent=2))
    return str(manifest_path)
