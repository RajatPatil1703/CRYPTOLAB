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
        "id": "rsa",
        "name": "RSA",
        "slug": "rsa",
        "category": "asymmetric",
        "unit": 1,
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
        "description": "A method for establishing a shared secret over a public channel.",
        "operations": ["generate_public_values", "derive_shared_secret"],
        "available": False,
    },
    {
        "id": "sha512",
        "name": "SHA-512",
        "slug": "sha512",
        "category": "integrity",
        "unit": 2,
        "description": "A cryptographic hash function producing a 512-bit digest.",
        "operations": ["hash"],
        "available": False,
    },
    {
        "id": "sha3",
        "name": "SHA-3",
        "slug": "sha3",
        "category": "integrity",
        "unit": 2,
        "description": "A family of hash functions based on the Keccak sponge construction.",
        "operations": ["hash"],
        "available": False,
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
]
