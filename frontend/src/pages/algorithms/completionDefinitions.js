export const completionDefinitions = [
  {
    "slug": "columnar",
    "name": "Keyword Columnar Transposition",
    "chapter": 1,
    "category": "classical",
    "description": "Encrypt and decrypt ragged grids using a keyword and stable column ordering.",
    "operations": [
      "encrypt",
      "decrypt"
    ]
  },
  {
    "slug": "double-transposition",
    "name": "Double Transposition · Rows & Columns",
    "chapter": 1,
    "category": "classical",
    "description": "Apply the syllabus row and column permutations to fixed-size grids.",
    "operations": [
      "encrypt",
      "decrypt"
    ]
  },
  {
    "slug": "caesar-analysis",
    "name": "Caesar Brute-Force Analysis",
    "chapter": 1,
    "category": "classical",
    "description": "Enumerate all shifts and rank candidates using an English frequency heuristic.",
    "operations": [
      "analyze"
    ]
  },
  {
    "slug": "frequency-analysis",
    "name": "Frequency Analysis",
    "chapter": 1,
    "category": "classical",
    "description": "Inspect letter frequencies and repeated digraphs without assuming an automatic solution.",
    "operations": [
      "analyze"
    ]
  },
  {
    "slug": "a51",
    "name": "A5/1 Stream Cipher",
    "chapter": 2,
    "category": "symmetric",
    "description": "Trace majority-clocked LFSRs and generate both GSM keystream bursts.",
    "operations": [
      "generate",
      "encrypt",
      "decrypt"
    ]
  },
  {
    "slug": "rc4-ksa",
    "name": "RC4 · Configurable KSA & PRGA",
    "chapter": 2,
    "category": "symmetric",
    "description": "Run small-state scheduling exercises and inspect each swap and output.",
    "operations": [
      "trace"
    ]
  },
  {
    "slug": "rsa-numeric",
    "name": "RSA · Numerical Arithmetic",
    "chapter": 3,
    "category": "asymmetric",
    "description": "Work through small-prime RSA without UTF-8 byte-block restrictions.",
    "operations": [
      "encrypt",
      "decrypt"
    ]
  },
  {
    "slug": "ecc-arithmetic",
    "name": "ECC · Point Arithmetic",
    "chapter": 3,
    "category": "asymmetric",
    "description": "Choose curve points for addition, doubling and scalar multiplication.",
    "operations": [
      "add",
      "double",
      "multiply"
    ]
  },
  {
    "slug": "ecdh",
    "name": "Elliptic-Curve Diffie-Hellman",
    "chapter": 3,
    "category": "asymmetric",
    "description": "Derive both public points and compare the shared point on a small curve.",
    "operations": [
      "exchange"
    ]
  },
  {
    "slug": "x509",
    "name": "X.509 Certificates & PKI",
    "chapter": 3,
    "category": "asymmetric",
    "description": "Issue and verify a real local certificate chain, DNS identity and signed CRL.",
    "operations": [
      "issue",
      "verify"
    ]
  },
  {
    "slug": "kdc",
    "name": "Symmetric Key Distribution Center",
    "chapter": 3,
    "category": "asymmetric",
    "description": "Distribute an authenticated session key and compare pairwise/KDC key counts.",
    "operations": [
      "distribute"
    ]
  },
  {
    "slug": "rsa-signature-numeric",
    "name": "RSA Signature · Numerical Arithmetic",
    "chapter": 4,
    "category": "integrity",
    "description": "Sign a supplied small digest and verify using public numeric parameters.",
    "operations": [
      "sign",
      "verify"
    ]
  },
  {
    "slug": "ecdsa-numeric",
    "name": "ECDSA · Numerical Arithmetic",
    "chapter": 4,
    "category": "integrity",
    "description": "Calculate ephemeral points, signature components and verification scalars.",
    "operations": [
      "sign",
      "verify"
    ]
  },
  {
    "slug": "sha512-trace",
    "name": "SHA-512 · Schedule & Compression Rounds",
    "chapter": 4,
    "category": "integrity",
    "description": "Inspect the actual schedule, round registers and block chaining of SHA-512.",
    "operations": [
      "trace"
    ]
  }
]
