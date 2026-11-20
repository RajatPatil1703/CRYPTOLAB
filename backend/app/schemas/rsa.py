from typing import Literal
from pydantic import BaseModel, Field


class RSAInputs(BaseModel):
    p: str = Field(..., min_length=1, max_length=2048)
    q: str = Field(..., min_length=1, max_length=2048)
    e: str = Field(..., min_length=1, max_length=4096)
    text: str = Field(default="", max_length=16384)
    ciphertext: list[str] = Field(default_factory=list, max_length=4096)


class RSARequest(BaseModel):
    operation: Literal["demo", "encrypt", "decrypt"] = "demo"
    inputs: RSAInputs
    options: dict = Field(default_factory=lambda: {"show_steps": True})
