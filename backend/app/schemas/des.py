from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from app.algorithms.symmetric.des import BLOCK_HEX_PATTERN, Operation


HexBlock = Annotated[str, Field(strict=True, min_length=16, max_length=16, pattern=BLOCK_HEX_PATTERN)]


class DESInputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: HexBlock = Field(description="One 8-byte plaintext or ciphertext block as 16 hex digits.")
    key: HexBlock = Field(description="One 8-byte DES key as 16 hex digits; PC-1 ignores its parity bits.")


class DESOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    show_steps: StrictBool = Field(
        default=False,
        description="Opt in to returning the DES round trace and key material.",
    )


class DESRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operation: Operation
    inputs: DESInputs
    options: DESOptions = Field(default_factory=DESOptions)
