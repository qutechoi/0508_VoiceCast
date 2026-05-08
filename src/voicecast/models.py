from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


Tone = Literal["friendly", "calm", "energetic", "news", "storytelling"]


class VoiceCastRequest(BaseModel):
    title: str = Field(default="Untitled VoiceCast", max_length=120)
    text: str = Field(..., min_length=10, max_length=20_000)
    tone: Tone = "friendly"
    hosts: tuple[str, str] = ("민준", "서연")

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        return cleaned or "Untitled VoiceCast"

    @field_validator("hosts")
    @classmethod
    def require_two_hosts(cls, value: tuple[str, str]) -> tuple[str, str]:
        if len(value) != 2:
            raise ValueError("VoiceCast needs exactly two host names")
        return tuple(host.strip() or fallback for host, fallback in zip(value, ("민준", "서연")))


class VoiceCastResponse(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    title: str
    script: str
    audio_url: str
    audio_path: Path
