import logging
from openai import OpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)


STRUCTURE = ["Hook", "Environment", "Threats", "Food", "Shelter", "Tools", "Adaptation", "Reflection"]


def generate_script(title: str) -> str:
    if not settings.openai_api_key:
        return "\n\n".join([f"{s}: {title} - narrative section placeholder." for s in STRUCTURE])
    client = OpenAI(api_key=settings.openai_api_key)
    prompt = (
        f"Write a cinematic documentary script for US audience titled '{title}'. "
        "Length 1600-2100 words. Use sections: " + ", ".join(STRUCTURE)
    )
    resp = client.responses.create(model=settings.openai_model, input=prompt)
    return resp.output_text
