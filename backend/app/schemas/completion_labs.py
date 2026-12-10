"""Inputs for syllabus gaps identified by the full chapter audit."""
from typing import Annotated, Literal
from pydantic import Field
from app.schemas.chapter_labs import Inputs
Int = Annotated[int, Field(strict=True, ge=0, le=1_000_000)]
Large = Annotated[int, Field(strict=True, ge=0, le=1_000_000_000_000)]

class ColumnarInputs(Inputs):
    text: str = Field(default="CRYPTOGRAPHY", max_length=4096)
    keyword: str = Field(default="SECURITY", min_length=1, max_length=32)

class DoubleInputs(Inputs):
    text: str = Field(default="WE ARE ALL TOGETHER", max_length=4096)
    rows: int = Field(default=4, ge=1, le=12, strict=True)
    columns: int = Field(default=4, ge=1, le=12, strict=True)
    row_order: list[Int] = Field(default_factory=lambda:[2,4,1,3], max_length=12)
    column_order: list[Int] = Field(default_factory=lambda:[3,1,2,4], max_length=12)

class AnalysisInputs(Inputs):
    text: str = Field(default="CSYEVIXIVQMREXIH", max_length=32768)

class A51Inputs(Inputs):
    key: str = Field(default="1223456789abcdef", max_length=16)
    frame: int = Field(default=308, ge=0, le=4194303, strict=True)
    text: str = Field(default="Hello, GSM!", max_length=14)
    ciphertext: str = Field(default="", max_length=28)

class RC4KSAInputs(Inputs):
    size: int = Field(default=4, ge=2, le=256, strict=True)
    key: list[Int] = Field(default_factory=lambda:[2,1,3,0], min_length=1, max_length=256)
    initial_state: list[Int] | None = Field(default=None, max_length=256)
    output_count: int = Field(default=8, ge=0, le=256, strict=True)

class NumericRSAInputs(Inputs):
    p: Int = 5
    q: Int = 11
    e: Large = 3
    message: Large = 9
    ciphertext: Large | None = None
    digest: Large = 9
    signature: Large | None = None
    n: Large | None = None

class PointInputs(Inputs):
    p: Int = 17
    a: Int = 1
    b: Int = 7
    px: Int | None = 2
    py: Int | None = 0
    qx: Int | None = 1
    qy: Int | None = 3
    scalar: Int = 2

class ECDHInputs(Inputs):
    p: Int = 17
    a: Int = 2
    b: Int = 2
    gx: Int = 5
    gy: Int = 1
    order: Int = 19
    alice_private: Int = 5
    bob_private: Int = 7

class NumericECDSAInputs(ECDHInputs):
    private_key: Int = 7
    nonce: Int = 3
    digest: Int = 9
    qx: Int = 0
    qy: Int = 6
    r: Int | None = None
    s: Int | None = None

class CertificateInputs(Inputs):
    hostname: str = Field(default="server.example", min_length=1, max_length=253)
    expected_hostname: str = Field(default="server.example", min_length=1, max_length=253)
    now: int = Field(default=1735689600, ge=0, le=4102444800, strict=True)
    expired: bool = False
    trusted: bool = True
    root_pem: str = Field(default="", max_length=8192)
    intermediate_pem: str = Field(default="", max_length=8192)
    leaf_pem: str = Field(default="", max_length=8192)

class KDCInputs(Inputs):
    alice: str = Field(default="alice", min_length=1, max_length=128)
    bob: str = Field(default="bob", min_length=1, max_length=128)
    master_alice: str = Field(default="000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f", max_length=64)
    master_bob: str = Field(default="202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f", max_length=64)
    text: str = Field(default="Private employee message", max_length=8192)
    issued_at: int = Field(default=0, ge=0, le=4102444800, strict=True)
    now: int = Field(default=60, ge=0, le=4102444800, strict=True)
    lifetime: int = Field(default=300, ge=1, le=86400, strict=True)
    request_nonce: str = Field(default="example-request-01", min_length=1, max_length=128)
    replay: bool = False
    tamper: bool = False

class SHA512TraceInputs(Inputs):
    text: str = Field(default="abc", max_length=4096)
    trace_block: int = Field(default=0, ge=0, le=32, strict=True)


# Extra certificate/KDC scenario inputs are separate subclasses for clear OpenAPI.
class CertificateLabInputs(CertificateInputs):
    revoked: bool = False
    crl_pem: str = Field(default="", max_length=16384)

class KDCLabInputs(KDCInputs):
    employees: int = Field(default=100, ge=2, le=1000000, strict=True)
