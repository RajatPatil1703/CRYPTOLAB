export const securityDefinitions = [
  {
    "slug": "password",
    "name": "Password Hashing · PBKDF2",
    "chapter": 5,
    "category": "authentication",
    "description": "Derive salted password verifiers and check a candidate password.",
    "operations": [
      "generate",
      "verify"
    ]
  },
  {
    "slug": "otp",
    "name": "HOTP & TOTP",
    "chapter": 5,
    "category": "authentication",
    "description": "Generate and verify counter-based or time-based one-time passwords.",
    "operations": [
      "generate",
      "verify"
    ]
  },
  {
    "slug": "mfa",
    "name": "Two-Factor & Multi-Factor Authentication",
    "chapter": 5,
    "category": "authentication",
    "description": "Require both a password and an OTP factor.",
    "operations": [
      "verify"
    ]
  },
  {
    "slug": "sso",
    "name": "Single Sign-On",
    "chapter": 5,
    "category": "authentication",
    "description": "Trace an identity-provider assertion and audience-bound application access.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "zero-knowledge",
    "name": "Schnorr Zero-Knowledge Identification",
    "chapter": 5,
    "category": "authentication",
    "description": "Compute commitment, challenge, response and the proof equation.",
    "operations": [
      "demo",
      "verify"
    ]
  },
  {
    "slug": "access-control",
    "name": "Access Control Matrix",
    "chapter": 5,
    "category": "authentication",
    "description": "Evaluate subject-resource permissions in an editable matrix.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "rbac",
    "name": "Role-Based Access Control",
    "chapter": 5,
    "category": "authentication",
    "description": "Resolve user-role assignments and least-privilege resource access.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "firewall",
    "name": "Firewall Rule Evaluation",
    "chapter": 5,
    "category": "authentication",
    "description": "Evaluate sample IP packets using ordered first-match rules.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "ids",
    "name": "Intrusion Detection",
    "chapter": 5,
    "category": "authentication",
    "description": "Detect known signatures and repeated failed authentications in a time window.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "cloud-iam",
    "name": "Cloud IAM Policy Evaluation",
    "chapter": 5,
    "category": "authentication",
    "description": "Combine permission grants, MFA conditions, and explicit-deny precedence.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "zero-trust",
    "name": "Zero Trust Access Policy",
    "chapter": 5,
    "category": "authentication",
    "description": "Evaluate identity, device posture, risk and permission for each request.",
    "operations": [
      "evaluate"
    ]
  },
  {
    "slug": "pgp",
    "name": "PGP Secure Email",
    "chapter": 6,
    "category": "protocols",
    "description": "Trace hybrid email encryption and signature verification in a protocol model.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "smime",
    "name": "S/MIME Secure Email",
    "chapter": 6,
    "category": "protocols",
    "description": "Explore certificate-based email trust through a hybrid-envelope model.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "ssl",
    "name": "SSL Legacy Protocol",
    "chapter": 6,
    "category": "protocols",
    "description": "Compare legacy SSL with modern TLS and observe its rejection.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "tls",
    "name": "TLS Handshake",
    "chapter": 6,
    "category": "protocols",
    "description": "Trace peer authentication, ephemeral key agreement and AEAD records.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "ssh",
    "name": "Secure Shell",
    "chapter": 6,
    "category": "protocols",
    "description": "Explore host-key trust, key exchange and authenticated remote channels.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "kerberos",
    "name": "Kerberos Authentication",
    "chapter": 6,
    "category": "protocols",
    "description": "Follow AS, TGS and service-ticket exchanges with freshness checks.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "bearer-token",
    "name": "Bearer Token Authorization",
    "chapter": 6,
    "category": "protocols",
    "description": "Check a presented token, its expiry and required scopes.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "jwt",
    "name": "JSON Web Tokens",
    "chapter": 6,
    "category": "protocols",
    "description": "Issue and verify HS256 tokens with pinned algorithms and claim checks.",
    "operations": [
      "generate",
      "verify"
    ]
  },
  {
    "slug": "oauth",
    "name": "OAuth 2.0 · PKCE",
    "chapter": 6,
    "category": "protocols",
    "description": "Compute S256 challenges and evaluate authorization-code exchange conditions.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "ipsec",
    "name": "IPsec · AH & ESP",
    "chapter": 7,
    "category": "network",
    "description": "Compare integrity and confidentiality with tunnel/transport and anti-replay models.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "ike",
    "name": "Internet Key Exchange",
    "chapter": 7,
    "category": "network",
    "description": "Model IKE_SA_INIT and IKE_AUTH with peer authentication.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "wpa2",
    "name": "IEEE 802.11 · WPA2",
    "chapter": 7,
    "category": "network",
    "description": "Compute the PMK/PTK and follow the four-way handshake.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "wpa3",
    "name": "IEEE 802.11 · WPA3 SAE",
    "chapter": 7,
    "category": "network",
    "description": "Explore the SAE exchange, confirmation and protected management frames.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "5g-aka",
    "name": "5G AKA · Milenage",
    "chapter": 7,
    "category": "network",
    "description": "Compute Milenage authentication vectors and 5G RES*/key derivation.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "distributed",
    "name": "Distributed-System Security",
    "chapter": 7,
    "category": "network",
    "description": "Model mutual workload authentication and protected service communication.",
    "operations": [
      "simulate"
    ]
  },
  {
    "slug": "ml-kem",
    "name": "ML-KEM Post-Quantum Key Exchange",
    "chapter": 8,
    "category": "emerging",
    "description": "Encapsulate a lattice-based shared secret, optionally combine X25519, and protect data.",
    "operations": [
      "encapsulate"
    ]
  },
  {
    "slug": "ml-dsa",
    "name": "ML-DSA Post-Quantum Signatures",
    "chapter": 8,
    "category": "emerging",
    "description": "Generate lattice signatures and independently verify signed messages.",
    "operations": [
      "sign",
      "verify"
    ]
  },
  {
    "slug": "ascon",
    "name": "Ascon-AEAD128",
    "chapter": 8,
    "category": "emerging",
    "description": "Authenticate and encrypt constrained-device messages with lightweight AEAD.",
    "operations": [
      "encrypt",
      "decrypt"
    ]
  },
  {
    "slug": "present",
    "name": "PRESENT-80",
    "chapter": 8,
    "category": "emerging",
    "description": "Inspect all rounds of a historical lightweight single-block cipher.",
    "operations": [
      "encrypt",
      "decrypt"
    ]
  }
]
