from pydantic import BaseModel
from typing import Literal

TextDensity = Literal["low", "medium", "high"]

class SlideBlock(BaseModel):
    slide_index: int
    title: str | None = None
    body: list[str]
    images: int
    text_density: TextDensity
