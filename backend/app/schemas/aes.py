from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from app.algorithms.symmetric.aes import BLOCK_HEX_PATTERN, Operation


HexBlock = Annotated[str, Field(strict=True, min_length=32, max_length=32, pattern=BLOCK_HEX_PATTERN)]


class AESInputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: HexBlock = Field(description="One 16-byte plaintext or ciphertext block as 32 hex digits.")
    key: HexBlock = Field(description="A 16-byte AES-128 key as 32 hex digits.")


class AESOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    show_steps: StrictBool = Field(
        default=False,
        description="Explicitly opt in to returning the input key, expanded keys, and round states.",
    )


class AESRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation: Operation
    inputs: AESInputs
    options: AESOptions = Field(default_factory=AESOptions)
