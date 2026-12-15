# Catalog metadata only. An algorithm is marked available only after its
# execution endpoint and tests have been implemented.
CATEGORIES = [
    {"id": "classical", "name": "Classical Cryptography", "unit": 1},
    {"id": "symmetric", "name": "Symmetric Cryptography", "unit": 1},
    {"id": "asymmetric", "name": "Asymmetric Cryptography", "unit": 1},
    {"id": "integrity", "name": "Data Integrity", "unit": 2},
    {"id": "authentication", "name": "Authentication & Authorization", "unit": 2},
    {"id": "protocols", "name": "Application & Transport Security", "unit": 2},
    {"id": "network", "name": "Network & Wireless Security", "unit": 3},
    {"id": "emerging", "name": "Emerging Cryptography", "unit": 3},
]

ALGORITHMS = [
    {
        "id": "caesar",
        "name": "Caesar Cipher",
        "slug": "caesar",
        "category": "classical",
        "unit": 1,
        "description": "A substitution cipher that shifts letters by a fixed number of positions.",
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "monoalphabetic",
        "name": "Monoalphabetic Substitution Cipher",
        "slug": "monoalphabetic",
        "category": "classical",
        "unit": 1,
        "description": "A substitution cipher that replaces each plaintext letter using a fixed substitution alphabet.",
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "playfair",
        "name": "Playfair Cipher",
        "slug": "playfair",
        "category": "classical",
        "unit": 1,
        "description": (
            "A digraph substitution cipher that encrypts pairs "
            "of letters using a 5x5 key matrix."
        ),
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "hill",
        "name": "Hill Cipher",
        "slug": "hill",
        "category": "classical",
        "unit": 1,
        "description": (
            "A polygraphic substitution cipher using matrix "
            "multiplication and modular arithmetic."
        ),
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "transposition",
        "name": "Transposition Cipher",
        "slug": "transposition",
        "category": "classical",
        "unit": 1,
        "description": (
            "A block-based transposition cipher that rearranges "
            "character positions using a permutation key."
        ),
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "rc4",
        "name": "RC4",
        "slug": "rc4",
        "category": "symmetric",
        "unit": 1,
        "description": "An obsolete stream cipher retained here for educational study.",
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "aes",
        "name": "AES",
        "slug": "aes",
        "category": "symmetric",
        "unit": 1,
        "description": "An AES-128 single-block lab with optional key-expansion and round traces.",
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "des",
        "name": "DES",
        "slug": "des",
        "category": "symmetric",
        "unit": 1,
        "description": "A historically important 64-bit block cipher with a 56-bit effective key, for educational study only.",
        "operations": ["encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "rsa",
        "name": "RSA",
        "slug": "rsa",
        "category": "asymmetric",
        "unit": 1,
        "chapter": 3,
        "description": "A public-key cryptosystem based on modular arithmetic and integer factorization.",
        "operations": ["key_generation", "encrypt", "decrypt"],
        "available": True,
    },
    {
        "id": "diffie-hellman",
        "name": "Diffie-Hellman Key Exchange",
        "slug": "diffie-hellman",
        "category": "asymmetric",
        "unit": 1,
        "chapter": 3,
        "description": "A method for establishing a shared secret over a public channel.",
        "operations": ["demo"],
        "available": True,
    },
    {
        "id": "sha512",
        "name": "SHA-512",
        "slug": "sha512",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "A cryptographic hash function producing a 512-bit digest.",
        "operations": ["hash", "verify"],
        "available": True,
    },
    {
        "id": "sha3",
        "name": "SHA-3",
        "slug": "sha3",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "A family of hash functions based on the Keccak sponge construction.",
        "operations": ["hash", "verify"],
        "available": True,
    },
    {
        "id": "tls",
        "name": "TLS Handshake",
        "slug": "tls",
        "category": "protocols",
        "unit": 2,
        "description": "An interactive educational walkthrough of the TLS handshake.",
        "operations": ["simulate"],
        "available": False,
    },
    {
        "id": "elgamal",
        "slug": "elgamal",
        "name": "ElGamal Cryptosystem",
        "category": "asymmetric",
        "unit": 1,
        "chapter": 3,
        "description": "Generate a public key, encrypt a numeric message, and recover it.",
        "operations": [
            "demo",
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "ecc",
        "slug": "ecc",
        "name": "Elliptic Curve Cryptography",
        "category": "asymmetric",
        "unit": 1,
        "chapter": 3,
        "description": "Explore point addition, doubling, key generation, and EC ElGamal encryption.",
        "operations": [
            "demo",
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "mac",
        "slug": "mac",
        "name": "MAC (AES-CMAC)",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "Generate and verify a block-cipher message authentication code.",
        "operations": [
            "generate",
            "verify"
        ],
        "available": True
    },
    {
        "id": "hmac",
        "slug": "hmac",
        "name": "HMAC",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "Follow the inner and outer hashes of a keyed message authentication code.",
        "operations": [
            "generate",
            "verify"
        ],
        "available": True
    },
    {
        "id": "rsa-signature",
        "slug": "rsa-signature",
        "name": "RSA Digital Signature",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "Sign with RSA-PSS and independently verify signed messages.",
        "operations": [
            "sign",
            "verify"
        ],
        "available": True
    },
    {
        "id": "ecdsa",
        "slug": "ecdsa",
        "name": "ECDSA",
        "category": "integrity",
        "unit": 2,
        "chapter": 4,
        "description": "Create elliptic-curve signatures and detect message tampering.",
        "operations": [
            "sign",
            "verify"
        ],
        "available": True
    },
]

# The chapter 5-8 descriptors are shared by catalog queries and coverage tests.
from app.registry.security_catalog import SECURITY_LABS
for _entry in SECURITY_LABS:
    _existing = next((item for item in ALGORITHMS if item["slug"] == _entry["slug"]), None)
    if _existing is None:
        ALGORITHMS.append(_entry)
    else:
        _existing.update(_entry)

from app.registry.completion_catalog import COMPLETION_LABS
ALGORITHMS.extend(COMPLETION_LABS)
