"""Bounded input contracts for chapters 5 through 8."""
from typing import Annotated, Literal
from pydantic import Field
from app.schemas.chapter_labs import Inputs

Time = Annotated[int, Field(strict=True, ge=0, le=2**40)]
Small = Annotated[int, Field(strict=True, ge=0, le=1_000_000)]

class PasswordInputs(Inputs):
    password: str = Field(default="correct horse battery staple", min_length=1, max_length=1024)
    candidate: str = Field(default="correct horse battery staple", max_length=1024)
    salt: str = Field(default="000102030405060708090a0b0c0d0e0f", max_length=128)
    iterations: int = Field(default=100000, ge=10000, le=600000, strict=True)

class OTPInputs(Inputs):
    secret: str = Field(default="GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ", min_length=1, max_length=256)
    kind: Literal["totp", "hotp"] = "totp"
    timestamp: Time = 59
    counter: Time = 0
    period: int = Field(default=30, ge=15, le=120, strict=True)
    digits: Literal[6, 8] = 6
    hash_algorithm: Literal["sha1", "sha256", "sha512"] = "sha1"
    code: str = Field(default="", max_length=8)
    window: int = Field(default=0, ge=0, le=2, strict=True)

class MFAInputs(OTPInputs):
    password: str = Field(default="correct horse", min_length=1, max_length=1024)
    candidate: str = Field(default="correct horse", max_length=1024)
    code: str = Field(default="287082", max_length=8)

class ZKPInputs(Inputs):
    p: Small = 23
    q: Small = 11
    g: Small = 2
    secret: Small = 3
    nonce: Small = 4
    challenge: Small = 7
    response: Small | None = None
    tamper: bool = False

def default_roles():
    return {"Administrator": {"Student Records": ["read", "write"], "Course Materials": ["read", "write"], "Examination System": ["read", "write"]},
            "Faculty": {"Student Records": ["read"], "Course Materials": ["read", "write"], "Examination System": ["read", "write"]},
            "Student": {"Course Materials": ["read"], "Examination System": ["read"]}}

class AuthorizationInputs(Inputs):
    user: str = Field(default="alice", min_length=1, max_length=128)
    role: str = Field(default="Student", min_length=1, max_length=128)
    resource: str = Field(default="Course Materials", min_length=1, max_length=128)
    action: str = Field(default="read", min_length=1, max_length=32)
    matrix: dict[str, dict[str, list[str]]] = Field(default_factory=default_roles, max_length=32)
    assignments: dict[str, list[str]] = Field(default_factory=lambda: {"alice": ["Student"], "bob": ["Faculty"]}, max_length=64)
    explicit_deny: bool = False
    authenticated: bool = True
    mfa: bool = True
    device_compliant: bool = True
    risk: int = Field(default=10, ge=0, le=100, strict=True)
    risk_limit: int = Field(default=50, ge=0, le=100, strict=True)

class FirewallRule(Inputs):
    source: str = Field(default="0.0.0.0/0", max_length=64)
    port: int | None = Field(default=None, ge=0, le=65535, strict=True)
    protocol: Literal["tcp", "udp", "any"] = "any"
    action: Literal["allow", "deny"] = "deny"

class FirewallInputs(Inputs):
    source: str = Field(default="198.51.100.10", max_length=64)
    port: int = Field(default=443, ge=0, le=65535, strict=True)
    protocol: Literal["tcp", "udp"] = "tcp"
    rules: list[FirewallRule] = Field(default_factory=lambda: [FirewallRule(source="198.51.100.0/24", action="deny"), FirewallRule(port=443, protocol="tcp", action="allow")], max_length=64)
    default_action: Literal["allow", "deny"] = "deny"

class Event(Inputs):
    source: str = Field(default="198.51.100.10", max_length=64)
    timestamp: Time = 50
    failed: bool = True
    signature: str = Field(default="", max_length=128)

class IDSInputs(Inputs):
    events: list[Event] = Field(default_factory=lambda: [Event(timestamp=t) for t in (40, 45, 50, 55, 59)], max_length=256)
    now: Time = 60
    window: int = Field(default=60, ge=1, le=3600, strict=True)
    threshold: int = Field(default=5, ge=1, le=256, strict=True)
    signatures: list[str] = Field(default_factory=lambda: ["known-malware"], max_length=32)

class JWTInputs(Inputs):
    text: str = Field(default="", max_length=32768)
    subject: str = Field(default="alice", min_length=1, max_length=128)
    issuer: str = Field(default="https://issuer.example", min_length=1, max_length=256)
    audience: str = Field(default="cryptolab", min_length=1, max_length=256)
    key: str = Field(default="cryptolab-demo-key-at-least-32-bytes", min_length=32, max_length=4096)
    now: Time = 60
    issued_at: Time = 0
    lifetime: int = Field(default=300, ge=1, le=86400, strict=True)
    token: str = Field(default="", max_length=32768)
    tamper: bool = False

class OAuthInputs(Inputs):
    verifier: str = Field(default="dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk", min_length=43, max_length=128)
    submitted_verifier: str = Field(default="dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk", min_length=43, max_length=128)
    state: str = Field(default="demo-csrf-state", min_length=1, max_length=256)
    returned_state: str = Field(default="demo-csrf-state", max_length=256)
    redirect_uri: str = Field(default="https://client.example/callback", max_length=512)
    registered_redirect_uri: str = Field(default="https://client.example/callback", max_length=512)
    scope: str = Field(default="profile.read", min_length=1, max_length=256)
    granted_scope: str = Field(default="profile.read", max_length=256)
    consent: bool = True
    code_used: bool = False
    expired: bool = False

class FlowInputs(Inputs):
    text: str = Field(default="Hello from CryptoLab", max_length=8192)
    principal: str = Field(default="alice", min_length=1, max_length=128)
    service: str = Field(default="files.example", min_length=1, max_length=128)
    authenticated: bool = True
    trusted_peer: bool = True
    tamper: bool = False
    replay: bool = False
    now: Time = 60
    issued_at: Time = 0
    lifetime: int = Field(default=300, ge=1, le=86400, strict=True)
    clock_skew: int = Field(default=0, ge=-3600, le=3600, strict=True)
    version: Literal["TLS1.3", "TLS1.2", "SSL3.0"] = "TLS1.3"
    psk: str = Field(default="demonstration-shared-secret", min_length=1, max_length=256)
    peer_psk: str = Field(default="demonstration-shared-secret", min_length=1, max_length=256)
    audience: str = Field(default="files.example", max_length=128)
    required_scope: str = Field(default="read", max_length=128)
    token_scope: str = Field(default="read", max_length=128)

class IPsecInputs(Inputs):
    text: str = Field(default="branch office payload", max_length=8192)
    protection: Literal["esp", "ah"] = "esp"
    mode: Literal["tunnel", "transport"] = "tunnel"
    spi: int = Field(default=256, ge=1, le=2**32-1, strict=True)
    sequence: int = Field(default=1, ge=1, le=2**32-1, strict=True)
    highest_sequence: int = Field(default=0, ge=0, le=2**32-1, strict=True)
    tamper: bool = False
    key: str = Field(default="000102030405060708090a0b0c0d0e0f", max_length=64)

class WiFiInputs(Inputs):
    ssid: str = Field(default="IEEE", min_length=1, max_length=32)
    passphrase: str = Field(default="password", min_length=8, max_length=63)
    peer_passphrase: str = Field(default="password", min_length=8, max_length=63)
    replay: bool = False
    protected_management: bool = True

class AKAInputs(Inputs):
    key: str = Field(default="465b5ce8b199b49faa5f0a2ee238a6bc", max_length=32)
    opc: str = Field(default="cd63cb71954a9f4e48a5994e37a02baf", max_length=32)
    rand: str = Field(default="23553cbe9637a89d218ae64dae47bf35", max_length=32)
    sqn: str = Field(default="ff9bb4d0b607", max_length=12)
    minimum_sqn: str = Field(default="000000000000", max_length=12)
    amf: str = Field(default="b9b9", max_length=4)
    serving_network: str = Field(default="5G:mnc001.mcc001.3gppnetwork.org", min_length=1, max_length=128)
    tamper: bool = False

class PQInputs(Inputs):
    text: str = Field(default="sensor reading: 23 C", max_length=8192)
    parameter_set: Literal["512", "768", "1024", "44", "65", "87"] = "768"
    hybrid: bool = False
    tamper: bool = False
    public_key: str = Field(default="", max_length=6000)
    signature: str = Field(default="", max_length=12000)
    verification_text: str | None = Field(default=None, max_length=8192)

class AsconInputs(Inputs):
    text: str = Field(default="soil moisture: 42%", max_length=8192)
    key: str = Field(default="000102030405060708090a0b0c0d0e0f", max_length=32)
    nonce: str = Field(default="", max_length=32)
    associated_data: str = Field(default="sensor-01", max_length=8192)
    ciphertext: str = Field(default="", max_length=20000)
    tamper: bool = False

class PresentInputs(Inputs):
    block: str = Field(default="0000000000000000", max_length=16)
    key: str = Field(default="00000000000000000000", max_length=20)


class PQSignatureInputs(PQInputs):
    parameter_set: Literal["44", "65", "87"] = "65"
