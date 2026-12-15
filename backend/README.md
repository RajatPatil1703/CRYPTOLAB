# CRYPTOLAB Backend

FastAPI foundation for the CRYPTOLAB educational cryptography platform.

## Requirements
- Python 3.10+
- pip

## Setup

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open:
- API docs: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json
- Health: http://localhost:8000/api/v1/health
- Algorithm catalog: http://localhost:8000/api/v1/algorithms

## Implemented labs

Classical and symmetric labs: Caesar, monoalphabetic substitution, Playfair,
Hill, transposition, RC4, AES-128, and single-block DES. The existing RSA lab
supports byte-wise textbook encryption and decryption.

Chapter 3: RSA, Diffie-Hellman, ElGamal, and elliptic-curve point arithmetic
with EC ElGamal encryption/decryption.

Chapter 4: SHA-512, SHA-3 (224/256/384/512), MAC via AES-CMAC, HMAC,
RSA-PSS signatures, and ECDSA (P-256/P-384). Each lab has a frontend page,
input validation, execution endpoint, and explanatory steps.

Chapters 5-8 add 30 labs covering authentication, authorization, secure email,
transport and network protocol models, wireless/5G security, post-quantum
cryptography and lightweight encryption. Protocol/policy simulations are labelled
in the UI and API; they do not configure real services or network devices.

The full-syllabus audit adds 14 further exercises: keyword/double transposition,
cryptanalysis, A5/1, configurable RC4 KSA, numerical RSA/signatures, selectable
ECC arithmetic, ECDH, numerical ECDSA, real local X.509/CRL verification,
symmetric KDC distribution, and a true SHA-512 compression trace. AES and DES
are available as educational single-block backend labs; their deferred mode
lessons are not implemented. DES is obsolete and must not protect real data.

Install the updated requirements before running. Signature and AES-CMAC
implementations use the cryptography package; ML-KEM and ML-DSA require pqcrypto. Run tests with
`python -m pytest -q`. See docs/API_CONTRACT.md for request examples.

These are learning tools: small-group asymmetric arithmetic is educational;
hashes, MACs and digital signatures use standard cryptographic libraries.
Signing keys are ephemeral and private key material is not returned.

## Contract rules
- API base path: `/api/v1`
- Success envelope: `{"success": true, "data": ..., "metadata": ...}`
- Error envelope: `{"success": false, "error": {"code": "...", "message": "...", "details": ...}}`
- Do not change endpoint names or response shapes without updating `docs/API_CONTRACT.md` and coordinating with the frontend team.

## Interactive visualizations

Run a lab, then use **Play** in its result panel to advance through the trace.
Controls include pause, restart, previous/next, a step slider, and 0.5x-4x speed.
Family-specific views show alphabet mappings, matrix operations, character
movements, XOR bits, register updates, curve points, key exchanges, protocol
messages, and verification decisions. Some diagrams also support selecting a
matrix row, frequency bar, or candidate plaintext for closer inspection.

Views use the executed inputs and returned results. Workflow views are labelled
where a library exposes no internal rounds; SHA-512 compression, A5/1, RC4 KSA,
and PRESENT use computed state metadata. Playback starts only on request,
pauses when the tab is hidden, and respects reduced-motion preferences.

From `frontend`, run `npm run test:visuals` after installing frontend and backend
dependencies. It generates real API fixtures and checks rendering, mappings, and
playback boundaries, including decryption and rejected verification cases.
Set `CRYPTOLAB_PYTHON` to your backend Python executable when needed.
These checks render React on the server; browser interaction requires a separate
manual check.
