"""Turn a free-text support message into validated, typed data."""
import os
import sys
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
MAX_ATTEMPTS = 3


# 1. SCHEMA: the shape the output must match
class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    category: Literal["billing", "technical", "account", "other"]
    priority: int = Field(ge=1, le=5, description="1 is low, 5 is urgent")
    summary: str = Field(min_length=5, max_length=150)


def call_gemini(prompt: str) -> str:
    from google import genai

    client = genai.Client()  # reads GEMINI_API_KEY
    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": Ticket.model_json_schema(),
        },
    )
    return interaction.output_text


def extract(message: str, call=call_gemini) -> Ticket:
    base = f"Classify this support message:\n{message}"
    prompt = base
    for attempt in range(1, MAX_ATTEMPTS + 1):
        raw = call(prompt)
        try:
            # 2. VALIDATION: rejects bad JSON, wrong types, extra fields
            return Ticket.model_validate_json(raw)
        except ValidationError as error:
            print(f"Attempt {attempt} rejected", file=sys.stderr)
            # 3. REPAIR: send the bad output and the errors back
            prompt = (
                f"{base}\n\nYour previous reply was invalid:\n{raw}\n"
                f"Errors:\n{error}\nReturn corrected JSON only."
            )
    raise RuntimeError(f"No valid output after {MAX_ATTEMPTS} attempts")


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "I was charged twice and need a refund today!"
    print(extract(text).model_dump_json(indent=2))
