COMPLETION_LABS = [
    {
        "id": "columnar",
        "slug": "columnar",
        "name": "Keyword Columnar Transposition",
        "chapter": 1,
        "category": "classical",
        "unit": 1,
        "description": "Encrypt and decrypt ragged grids using a keyword and stable column ordering.",
        "operations": [
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "double-transposition",
        "slug": "double-transposition",
        "name": "Double Transposition · Rows & Columns",
        "chapter": 1,
        "category": "classical",
        "unit": 1,
        "description": "Apply the syllabus row and column permutations to fixed-size grids.",
        "operations": [
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "caesar-analysis",
        "slug": "caesar-analysis",
        "name": "Caesar Brute-Force Analysis",
        "chapter": 1,
        "category": "classical",
        "unit": 1,
        "description": "Enumerate all shifts and rank candidates using an English frequency heuristic.",
        "operations": [
            "analyze"
        ],
        "available": True
    },
    {
        "id": "frequency-analysis",
        "slug": "frequency-analysis",
        "name": "Frequency Analysis",
        "chapter": 1,
        "category": "classical",
        "unit": 1,
        "description": "Inspect letter frequencies and repeated digraphs without assuming an automatic solution.",
        "operations": [
            "analyze"
        ],
        "available": True
    },
    {
        "id": "a51",
        "slug": "a51",
        "name": "A5/1 Stream Cipher",
        "chapter": 2,
        "category": "symmetric",
        "unit": 1,
        "description": "Trace majority-clocked LFSRs and generate both GSM keystream bursts.",
        "operations": [
            "generate",
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "rc4-ksa",
        "slug": "rc4-ksa",
        "name": "RC4 · Configurable KSA & PRGA",
        "chapter": 2,
        "category": "symmetric",
        "unit": 1,
        "description": "Run small-state scheduling exercises and inspect each swap and output.",
        "operations": [
            "trace"
        ],
        "available": True
    },
    {
        "id": "rsa-numeric",
        "slug": "rsa-numeric",
        "name": "RSA · Numerical Arithmetic",
        "chapter": 3,
        "category": "asymmetric",
        "unit": 1,
        "description": "Work through small-prime RSA without UTF-8 byte-block restrictions.",
        "operations": [
            "encrypt",
            "decrypt"
        ],
        "available": True
    },
    {
        "id": "ecc-arithmetic",
        "slug": "ecc-arithmetic",
        "name": "ECC · Point Arithmetic",
        "chapter": 3,
        "category": "asymmetric",
        "unit": 1,
        "description": "Choose curve points for addition, doubling and scalar multiplication.",
        "operations": [
            "add",
            "double",
            "multiply"
        ],
        "available": True
    },
    {
        "id": "ecdh",
        "slug": "ecdh",
        "name": "Elliptic-Curve Diffie-Hellman",
        "chapter": 3,
        "category": "asymmetric",
        "unit": 1,
        "description": "Derive both public points and compare the shared point on a small curve.",
        "operations": [
            "exchange"
        ],
        "available": True
    },
    {
        "id": "x509",
        "slug": "x509",
        "name": "X.509 Certificates & PKI",
        "chapter": 3,
        "category": "asymmetric",
        "unit": 1,
        "description": "Issue and verify a real local certificate chain, DNS identity and signed CRL.",
        "operations": [
            "issue",
            "verify"
        ],
        "available": True
    },
    {
        "id": "kdc",
        "slug": "kdc",
        "name": "Symmetric Key Distribution Center",
        "chapter": 3,
        "category": "asymmetric",
        "unit": 1,
        "description": "Distribute an authenticated session key and compare pairwise/KDC key counts.",
        "operations": [
            "distribute"
        ],
        "available": True
    },
    {
        "id": "rsa-signature-numeric",
        "slug": "rsa-signature-numeric",
        "name": "RSA Signature · Numerical Arithmetic",
        "chapter": 4,
        "category": "integrity",
        "unit": 2,
        "description": "Sign a supplied small digest and verify using public numeric parameters.",
        "operations": [
            "sign",
            "verify"
        ],
        "available": True
    },
    {
        "id": "ecdsa-numeric",
        "slug": "ecdsa-numeric",
        "name": "ECDSA · Numerical Arithmetic",
        "chapter": 4,
        "category": "integrity",
        "unit": 2,
        "description": "Calculate ephemeral points, signature components and verification scalars.",
        "operations": [
            "sign",
            "verify"
        ],
        "available": True
    },
    {
        "id": "sha512-trace",
        "slug": "sha512-trace",
        "name": "SHA-512 · Schedule & Compression Rounds",
        "chapter": 4,
        "category": "integrity",
        "unit": 2,
        "description": "Inspect the actual schedule, round registers and block chaining of SHA-512.",
        "operations": [
            "trace"
        ],
        "available": True
    }
]

