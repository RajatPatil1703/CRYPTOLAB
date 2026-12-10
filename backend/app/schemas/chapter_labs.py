"""Bounded, documented inputs for chapter 3 and 4 learning labs."""
from typing import Annotated, Generic, Literal, TypeVar
from pydantic import BaseModel, ConfigDict, Field

SmallInt = Annotated[int, Field(strict=True, ge=0, le=1_000_000)]
PositiveInt = Annotated[int, Field(strict=True, ge=1, le=1_000_000)]
T = TypeVar("T")

class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

class LabOptions(Inputs):
    show_steps: bool = True

class LabRequest(BaseModel, Generic[T]):
    inputs: T
    operation: Literal["demo", "encrypt", "decrypt", "hash", "generate", "verify", "sign"] = "demo"
    options: LabOptions = Field(default_factory=LabOptions)

class DHInputs(Inputs):
    p: PositiveInt = 23
    g: PositiveInt = 5
    alice_private: PositiveInt = 6
    bob_private: PositiveInt = 15

class ElGamalInputs(Inputs):
    p: PositiveInt = 23
    g: PositiveInt = 5
    private_key: PositiveInt = 6
    message: SmallInt = 10
    k: PositiveInt = 3
    c1: SmallInt | None = None
    c2: SmallInt | None = None

class ECCInputs(Inputs):
    p: PositiveInt = 17
    a: SmallInt = 2
    b: SmallInt = 2
    gx: SmallInt = 5
    gy: SmallInt = 1
    order: PositiveInt = 19
    private_key: PositiveInt = 5
    k: PositiveInt = 3
    mx: SmallInt = 6
    my: SmallInt = 3
    c1x: SmallInt | None = None
    c1y: SmallInt | None = None
    c2x: SmallInt | None = None
    c2y: SmallInt | None = None

class MessageInputs(Inputs):
    text: str = Field(default="", max_length=65536)
    encoding: Literal["utf8", "hex"] = "utf8"

class HashInputs(MessageInputs):
    bits: Literal[224, 256, 384, 512] = 256
    expected_digest: str | None = Field(default=None, max_length=256)

class MACInputs(MessageInputs):
    key: str = Field(min_length=1, max_length=8192)
    key_encoding: Literal["utf8", "hex"] = "utf8"
    hash_algorithm: Literal["sha256", "sha512", "sha3_256", "sha3_512"] = "sha512"
    expected_tag: str | None = Field(default=None, max_length=256)

class SignatureInputs(MessageInputs):
    verification_text: str | None = Field(default=None, max_length=65536)
    signature: str = Field(default="", max_length=2048)
    public_key: str = Field(default="", max_length=8192)
    curve: Literal["P-256", "P-384"] = "P-256"
    key_size: Literal[2048, 3072] = 2048

