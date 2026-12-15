# CRYPTOLAB API Contract — v1

## Base URL
`http://localhost:8000/api/v1`

## Endpoints in the foundation release

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | API health check |
| GET | `/algorithms` | List catalog entries |
| GET | `/algorithms?category=classical` | Filter by category |
| GET | `/algorithms?unit=1` | Filter by syllabus unit |
| GET | `/algorithms/{slug}` | Retrieve one catalog entry |
| GET | `/categories` | List categories |

## Success envelope

```json
{
  "success": true,
  "data": {},
  "metadata": {}
}
```

`data` may be an object or an array depending on the endpoint.

## Error envelope

All handled HTTP and request-validation errors use:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "One or more request fields are invalid.",
    "details": []
  }
}
```

The frontend must handle non-2xx responses and must not assume `details` is always present.

## Catalog item

```json
{
  "id": "caesar",
  "name": "Caesar Cipher",
  "slug": "caesar",
  "category": "classical",
  "unit": 1,
  "description": "A substitution cipher...",
  "operations": ["encrypt", "decrypt"],
  "available": false
}
```

`available` remains `false` until the corresponding execution API and tests are implemented. The frontend should display unavailable entries as catalogue/theory items but must not offer a working execution action for them.

## Next contract addition
The next milestone adds:
`POST /algorithms/caesar/execute`

The request and response schema will be documented here before frontend integration.

## Transposition execution

`POST /algorithms/transposition/execute` accepts:

```json
{"operation":"encrypt","inputs":{"text":"ABCD","key":[3,1,4,2]},"options":{"show_steps":true}}
```

The key contains each position from 1 to its length exactly once. Each entry
selects the 1-based input position for the corresponding output position.
Text is normalized to uppercase English letters; encryption pads incomplete
blocks with X. Decryption requires complete blocks and retains padding.
The success envelope contains `output_text` (`CADB` for this example),
`effective_key`, `blocks`, `preparation`, and `execution_steps`.

## RC4 execution (educational)

`POST /algorithms/rc4/execute` accepts:

```json
{"operation":"encrypt","inputs":{"text":"Plaintext","key":"Key"},"options":{"show_steps":true}}
```

`operation` is `encrypt` or `decrypt`. Encryption takes UTF-8 text and returns
uppercase hexadecimal ciphertext in `data.output_text` (`BBF316E8D940AF0AD3`
for this example). Decryption takes hexadecimal ciphertext (whitespace is
allowed) and returns UTF-8 text using the same key. Invalid UTF-8 output produces
a 422 error. RC4 provides no authentication; a wrong key is not guaranteed to
produce an error. Keys contain 1–256 UTF-8 bytes; input is limited to 32,768 bytes
after encoding or hex decoding. No keystream bytes are dropped.

The success envelope also contains `output_hex`, `output_encoding`, `operation`,
`byte_count`, `execution_steps`, `steps_truncated`, and `educational_note`.
Each execution step contains `step`, `input_hex`, `keystream_hex`, and
`output_hex`. At most 256 steps are returned; the full input is always processed.
`options.show_steps` defaults to true; false returns an empty steps list.
Invalid input uses the standard 422 error envelope. RC4 is obsolete and unsafe
for real-world security.

Keystream correctness is tested against [RFC 6229, section 2](https://www.rfc-editor.org/rfc/rfc6229.html#section-2).

## RSA execution (educational textbook RSA)

`POST /algorithms/rsa/execute` accepts decimal strings to preserve integer precision. The default `demo` operation performs key generation, encryption, and decryption in one trace. Use `operation: "encrypt"` for the same key-and-encrypt calculation, or `operation: "decrypt"` with ciphertext blocks to decrypt supplied data:

```json
{"inputs":{"p":"61","q":"53","e":"17","text":"A"},"options":{"show_steps":true}}
```

For decryption, pass `{"operation":"decrypt","inputs":{"p":"61","q":"53","e":"17","ciphertext":["2790"]}}`.

The service validates distinct probable primes `p` and `q`, `1 < e < φ(n)`, and
`gcd(e, φ(n)) = 1`; it calculates `d` using the modular inverse. Python arbitrary-
precision integers handle all key arithmetic and modular exponentiation. Plaintext
is UTF-8 encoded and each byte is encrypted as a separate RSA block, requiring
`n > 255`. For the example above, `n=3233`, `φ(n)=3120`, `d=2753`, and the
ciphertext block is `2790`, which decrypts to byte `65` (`A`). The response includes
all calculated key values, ciphertext blocks, recovered text, and a ten-step trace.
The probable-prime test uses 32 Miller-Rabin rounds; each composite candidate has
at most a `2^-64` false-acceptance bound. This is textbook RSA without padding and
is strictly for education; use RSA-OAEP from a trusted library for real data.

## AES-128 execution

`POST /api/v1/algorithms/aes/execute` encrypts or decrypts one 16-byte block with
a 16-byte key. Both `inputs.text` and `inputs.key` must be strings of exactly
32 ASCII hexadecimal digits. Uppercase and lowercase input are accepted.
Whitespace, prefixes such as `0x`, padding, extra fields, and other key or block
sizes are rejected. On decryption, `inputs.text` contains the ciphertext.

```json
{
  "operation": "encrypt",
  "inputs": {
    "text": "0123456789abcdeffedcba9876543210",
    "key": "0f1571c947d9e8590cb7add6af7f6798"
  },
  "options": {"show_steps": false}
}
```

`options` is optional and `show_steps` defaults to `false`. If supplied,
`show_steps` must be a JSON boolean. The response uses the shared envelope and
always returns the 16 output bytes as 32 lowercase hex digits.

```json
{
  "success": true,
  "data": {
    "operation": "encrypt",
    "output_text": "ff0b844a0853bf7c6934ab4364148fb9",
    "execution_steps": [],
    "educational_note": "Single-block AES-128 for teaching. Use a maintained library and authenticated encryption for real data."
  },
  "metadata": {"algorithm": "AES-128", "version": "1.0", "educational": true}
}
```

### Trace fields

Set `options.show_steps` to `true` to populate `data.execution_steps` and add
`data.initial_state` and `data.key_expansion`. Every traced byte is a
two-digit lowercase hex string. Every State and round-key matrix has four rows
of four bytes. Source bytes are loaded by column, so the first row contains
bytes 0, 4, 8, and 12. Read the matrix down each column from left to right to
recover a contiguous block.

| Field | Shape and meaning |
|---|---|
| `initial_state` | `input_bytes` and `input_key` are 16-byte arrays in transmitted order. `state` and `key_state` are their 4×4 displays. The applied initial key and resulting state are in `execution_steps[0]`. |
| `key_expansion.words` | 44 records in index order. Each has a zero-based `word_index` and four-byte `word`. Entries 4–43 also have `previous_word` and two four-byte `xor_operands`, ordered as the word four positions earlier and the value XORed with it. At indices divisible by four, `rot_word`, `sub_word`, and `rcon` show the operations that produced the second operand. |
| `key_expansion.round_keys` | 11 matrices in forward schedule order. Four consecutive words form the four columns of each key. |
| `execution_steps[]` | One record per round in execution order, including the initial transformation. Each record has `round` (0–10), `round_key_index` (0–10 for encryption and 10–0 for decryption), `starting_state`, `round_key`, and `transformations`. |
| `transformations[]` | Ordered records with stable `id`, human-readable `explanation`, and the 4×4 output `state`. Use the previous transformation's output, or the round's `starting_state`, for the input. |
| `matrix`, `products_by_column` | Only on `mix_columns` and `inv_mix_columns`. `matrix` is the 4×4 coefficient matrix. `products_by_column[c][r]` gives the four finite-field products XORed to produce `state[r][c]`. |

In encryption, round 0 applies `add_round_key`. Rounds 1–9 apply `sub_bytes`,
`shift_rows`, `mix_columns`, and `add_round_key`. Round 10 omits
`mix_columns`. In the standard inverse cipher, round 0 applies the last
round key. Inverse rounds 1–9 apply `inv_shift_rows`, `inv_sub_bytes`,
`add_round_key`, and `inv_mix_columns`, with the original round keys in
reverse order. Inverse round 10 omits `inv_mix_columns`. The last transformation
of each round provides its final state.

Request validation returns HTTP 422 with the shared `VALIDATION_ERROR`
envelope. Each detail contains `loc` (a JSON path array), `msg`, and `type`.
Details exclude submitted values and unknown field names. Engine validation
uses HTTP 422 `INVALID_INPUT` with `details: null`. Successful responses
include `Cache-Control: no-store`.

### Textbook references and verification

The implementation follows William Stallings, *Cryptography and Network
Security: Principles and Practice*, Seventh Edition, Global Edition, Chapter 6,
Sections 6.1–6.6. Figures 6.1–6.4 establish the state layout and round order.
Figures 6.5–6.8 and Equations 6.3–6.5 describe the byte, row, and column
transformations. Figure 6.9 and the pseudocode on page 191 define the 44-word
schedule. The standard inverse cipher follows Figure 6.3.

Each byte encodes a binary polynomial and XOR adds the coefficients.
Multiplication by `02` shifts left one bit. If the high bit was set, the
product contains an `x^8` term. Discarding that bit and XORing `1b` is
equivalent to XORing the full shifted value with the AES modulus `11b`.
For example, `02 × 87 = 15` and `03 × 6e = b2`. The first output byte
of the chapter's MixColumns example is `15 XOR b2 XOR 46 XOR a6 = 47`.
The full column changes from `87 6e 46 a6` to `47 37 94 ed`. The S-box maps
`95` to `2a`, and the inverse maps `2a` back to `95`.

The Stallings vector above passes in both directions. Tests compare the
expanded schedule with Table 6.3, using Table 6.4 and the recurrence where
Table 6.3 has a printing error. They compare the starting states, round keys,
and all available transformation states from Table 6.4.

| Table 6.3 printing discrepancy | Verification |
|---|---|
| `y3` ends in `83`. | Table 6.2 gives S(`e6`) = `8e`. The resulting `z3` and `w12` agree with the printed values. |
| `y7` contains `bf` in byte three. | Table 6.2 gives S(`ef`) = `df`. The resulting `z7` and `w28` agree with the printed values. |
| The fourth auxiliary result is labeled `4`. | Its bytes are correct and `w16` refers to it as `z4`. |
| `w35` cites `w32` and ends in a single hex digit. | The recurrence gives `w34 XOR w31 = 3cbe0b38`. Table 6.4 shows those four bytes as the last column of the round-8 key. |

Section 6.6's optimized derivation on pages 200–201 uses `j-r` as the
input column for forward ShiftRows. With the column indices shown in Figure 6.7
and the worked states in Table 6.4, the output at column `j` takes input
column `(j+r) mod 4`. The implementation follows the figure and worked states.

For independent verification, [NIST FIPS 197 (2001), Appendix C.1](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.197.pdf#page=40)
gives plaintext `00112233445566778899aabbccddeeff`, key
`000102030405060708090a0b0c0d0e0f`, and ciphertext
`69c4e0d86a7b0430d8cdb78070b4c55a`. Tests cover both directions and selected
intermediate states and round keys. The
[current FIPS 197 update](https://csrc.nist.gov/pubs/fips/197/final)
keeps the algorithm unchanged.

This endpoint teaches the AES block transformation. It provides no message
authentication, padding, cipher mode, or production side-channel protection.
Trace output contains the submitted key and expanded keys. Use demonstration
data and enable tracing only when those values can be shown. For real data,
use a maintained cryptographic library and authenticated encryption.

## DES execution (educational)

`POST /api/v1/algorithms/des/execute` encrypts or decrypts exactly one 8-byte
block using a 16-hex-character DES key. The key input is 64 bits including
parity positions; PC-1 discards the parity bits, leaving a 56-bit effective
key. DES uses 16 Feistel rounds. Input accepts uppercase or lowercase
hexadecimal; whitespace, prefixes, padding, additional fields, and malformed
or differently sized blocks and keys are rejected.

```json
{
  "operation": "encrypt",
  "inputs": {
    "text": "0123456789ABCDEF",
    "key": "133457799BBCDFF1"
  },
  "options": {"show_steps": true}
}
```

`operation` is `encrypt` or `decrypt`; for decryption, `inputs.text` contains
the ciphertext block. `options` is optional, and `show_steps` defaults to
`false`. When false, `data.execution_steps` is empty and no key or state trace
is returned. When true, `data.initial_state` and `data.final_state` expose the
permutation boundaries, and `data.execution_steps` contains all 16 rounds:
round key, prior halves, expansion, key XOR, S-box output, P-permutation
output, and new halves. `data.round_key_order` is `forward` for encryption
and `reverse` for decryption. Trace output includes the input key; only enable
it for demonstration data.

The success response follows the standard envelope and returns the output as
16 lowercase hexadecimal characters:

```json
{
  "success": true,
  "data": {
    "operation": "encrypt",
    "output_text": "85e813540f0ab405",
    "execution_steps": [],
    "educational_note": "DES is obsolete for protecting sensitive data because its effective key length is only 56 bits. This implementation processes one block for education."
  },
  "metadata": {"algorithm": "DES", "version": "1.0", "educational": true}
}
```

This implementation has no mode of operation, padding, authentication,
multi-block processing, or production side-channel protections. DES is
historically important but obsolete for protecting real-world sensitive data:
its 56-bit effective key is vulnerable to brute-force search. Use modern
authenticated encryption from a maintained cryptographic library for real
applications.

The classic known-answer vector maps plaintext `0123456789ABCDEF` with key
`133457799BBCDFF1` to ciphertext `85E813540F0AB405`. The Stallings Table 4.2
vector maps plaintext `02468ACEECA86420` with key `0F1571C947D9E859` to
ciphertext `DA02CE3A89ECAC3B`. Automated tests verify encryption and decryption
in both directions.

## Chapters 3 and 4: asymmetric cryptography and integrity labs

The existing RSA encryption lab remains available. The following additional
endpoints are implemented, tested, and marked available in the catalog.
Chapter 3 entries belong to syllabus unit 1; chapter 4 entries belong to unit 2.
Catalog entries expose a separate `chapter` field.

| Chapter | Slug | Operations | Main inputs |
|---|---|---|---|
| 3 | `diffie-hellman` | `demo` | `p, g, alice_private, bob_private` |
| 3 | `elgamal` | `demo, encrypt, decrypt` | `p, g, private_key, message, k`; decrypt: `c1, c2` |
| 3 | `ecc` | `demo, encrypt, decrypt` | `p, a, b, gx, gy, order, private_key, k, mx, my`; decrypt: `c1x, c1y, c2x, c2y` |
| 4 | `sha512` | `hash, verify` | `text, encoding, expected_digest` |
| 4 | `sha3` | `hash, verify` | Same as SHA-512 plus `bits: 224, 256, 384, 512` |
| 4 | `mac` | `generate, verify` | `text, encoding, key, key_encoding, expected_tag` |
| 4 | `hmac` | `generate, verify` | Same as MAC plus `hash_algorithm` |
| 4 | `rsa-signature` | `sign, verify` | `text, encoding, key_size, verification_text, signature, public_key` |
| 4 | `ecdsa` | `sign, verify` | `text, encoding, curve, verification_text, signature, public_key` |

Each path is `POST /algorithms/{slug}/execute`. The request envelope is:

```json
{
  "operation": "demo",
  "inputs": {"p": 23, "g": 5, "alice_private": 6, "bob_private": 15},
  "options": {"show_steps": true}
}
```

This Diffie-Hellman example yields public values 8 and 19 and a shared secret of 2.
ElGamal defaults reproduce the syllabus example: p=23, g=5, x=6, M=10, k=3,
with ciphertext (10,14). ECC defaults use y^2=x^3+2x+2 mod 17, G=(5,1),
order 19, d=5, k=3, and M=(6,3); Q=(9,16) and ciphertext points
C1=(10,6), C2=(6,14). Explicitly set both `c2x` and `c2y` to null when
decrypting a valid C2 at infinity. ECC demonstrates EC ElGamal on message points,
not a text-to-point encoding.

Small-field integers are strictly typed and bounded to 1,000,000. Prime moduli,
primitive roots, nonsingular curves, point membership, and base-point prime
orders are validated. These deliberately small groups and exposed private inputs
are for education.

Messages use `encoding: "utf8"` (default) or `"hex"`, with at most 32,768 decoded
bytes. Empty messages are valid. SHA-3 uses FIPS 202 domain separation, not original
Keccak digests. Hash results include the real digest and processing parameters;
traces explain padding and processing without fabricating internal round states.

MAC is a family of constructions; this lab uses AES-CMAC as a concrete example.
AES keys must be 16, 24, or 32 bytes. HMAC supports `sha256, sha512, sha3_256,
sha3_512`, with keys of 1 to 4096 bytes and a real inner-digest trace. Hash/MAC
verification requires an expected hexadecimal digest/tag and uses constant-time
comparison. Invalid input returns the standard 422 envelope; a validly formatted
but mismatched digest or tag returns `verified: false`.

RSA signatures use RSA-PSS, SHA-256, MGF1-SHA256 and a 32-byte salt.
Signing generates a fresh 2048- or 3072-bit key. ECDSA uses SHA-256 and P-256 or
P-384; signatures are DER-encoded and also expose r and s. Both signing labs return
the public key as PEM and the signature as hex; private key material is not returned.
To verify independently, send `operation: "verify"` with the original `text`,
`public_key` and `signature`. Verification never generates a new key.
An optional `verification_text` lets a signing request demonstrate a tampered
message. A cryptographic mismatch returns `verified: false`; malformed keys or
hex data return 422.

All new results include numbered `steps` with `title, calculation, detail`.
Setting `show_steps: false` returns an empty list. Small ECC curves (p <= 101)
also return `curve_points` for the finite-field visualization.

Implementation references:
[Python hashlib](https://docs.python.org/3/library/hashlib.html),
[PyCA AES-CMAC](https://cryptography.io/en/stable/hazmat/primitives/mac/cmac/),
[PyCA RSA signing](https://cryptography.io/en/stable/hazmat/primitives/asymmetric/rsa/),
[PyCA elliptic-curve signing](https://cryptography.io/en/stable/hazmat/primitives/asymmetric/ec/).

## Chapters 5-8: authentication, protocols, networks and emerging cryptography

Thirty additional labs use the same `POST /algorithms/{slug}/execute` envelope.
Their catalog entries expose `chapter`, `unit`, `operations` and availability.
Typed inputs are listed in the generated `/docs` and `/openapi.json`.

| Chapter | Implemented lab slugs |
|---|---|
| 5 | `password`, `otp`, `mfa`, `sso`, `zero-knowledge`, `access-control`, `rbac`, `firewall`, `ids`, `cloud-iam`, `zero-trust` |
| 6 | `pgp`, `smime`, `ssl`, `tls`, `ssh`, `kerberos`, `bearer-token`, `jwt`, `oauth` |
| 7 | `ipsec`, `ike`, `wpa2`, `wpa3`, `5g-aka`, `distributed` |
| 8 | `ml-kem`, `ml-dsa`, `ascon`, `present` |

Use `generate/verify` for passwords, OTPs and JWTs; `verify` for MFA;
`demo/verify` for Schnorr; `evaluate` for policy/firewall/IDS labs;
`simulate` for protocol models; `encapsulate` for ML-KEM; `sign/verify`
for ML-DSA; and `encrypt/decrypt` for Ascon and PRESENT. `demo` also
runs each lab's default workflow. Unsupported operations return 422.

### Computation and simulation boundaries

Results include `implementation`, a structured `summary`, and numbered
`steps`. Policy decisions use `allowed` and `decision`; cryptographic
verification uses `verified` or `matches`. Rejected valid requests return
200 with a negative verdict. Malformed inputs return the standard 422 envelope.
Protocol models also return `flow` entries with `from, to, message`.

- Passwords use PBKDF2-HMAC-SHA256 with 16-64 byte salts and 10,000-600,000
  iterations. Fixed demo defaults support reproducibility, not production tuning.
- HOTP/TOTP compute actual RFC 4226/6238 HMAC/truncation values with SHA-1,
  SHA-256 or SHA-512, six/eight digits and a bounded TOTP window. OTP replay
  state and rate limiting are not persisted. MFA requires password AND OTP.
- Schnorr uses a validated small prime-order subgroup and real proof equations.
  Supplied nonces/challenges are educational; they are not secure randomness.
- Matrix/RBAC/IAM/zero-trust evaluators enforce default deny and explicit-deny
  precedence. Their JSON models are provider-neutral and bounded.
- Firewall rules use first-match source CIDR, protocol and port evaluation.
  IDS applies supplied signatures and per-source failed-login thresholds.
  No host firewall or real traffic is modified.
- JWT signs/verifies HS256 with a pinned algorithm and required issuer, audience
  and integer iat/nbf/exp claims. Decoded claims remain untrusted unless all
  checks pass. Verify mode requires the supplied token.
- OAuth computes an actual RFC 7636 S256 PKCE challenge. Consent, state,
  exact redirect binding, code expiry/reuse and scope are model inputs.
- SSO and Kerberos are message-flow models with trust/time/replay conditions.
  A sample Kerberos service ticket is really AES-GCM encrypted, but is not
  a Kerberos ASN.1 ticket or a running KDC.
- PGP and S/MIME models use real RSA-PSS signatures, RSA-OAEP key wrapping
  and AES-GCM payload encryption. Their JSON envelopes are NOT OpenPGP packets
  or CMS/S/MIME messages. PGP-key and X.509 trust are scenario conditions.
- TLS/SSH/IKE/distributed-service models compute actual X25519, Ed25519,
  illustrative HKDF and AES-GCM operations. These are NOT wire-compatible
  protocol implementations or their exact key schedules. SSL is intentionally
  demonstrated as a rejected obsolete protocol.
- IPsec AH/ESP models compute HMAC-SHA256-128 or AES-GCM over an illustrative
  SPI/sequence header. Tunnel/transport and a simplified monotonic anti-replay
  policy are available; this does not generate RFC-formatted IP packets.
- WPA2 computes PBKDF2-HMAC-SHA1 PMKs and the PTK PRF with model addresses
  and random nonces. WPA3 SAE is a flow/policy simulation: SAE password-element
  mapping, group arithmetic and EAPOL framing are not implemented.
- 5G computes Milenage f1/f2/f3/f4/f5 and 5G RES*/K_AUSF/K_SEAF derivations.
  USIM/core registration, SUCI and freshness/authentication policy are modelled.
- ML-KEM-512/768/1024 and ML-DSA-44/65/87 use `pqcrypto==1.0.0`.
  Keys are ephemeral. Private keys are not returned. ML-KEM protects message
  bytes using HKDF/AES-GCM and can illustrate an X25519 hybrid combiner;
  this combiner is not a standardized network-protocol encoding.
- Ascon-AEAD128 runs the vendored CC0 reference linked by the Ascon designers.
  A blank nonce generates a random 16-byte nonce. Decrypt mode requires
  the original nonce and ciphertext including its 16-byte tag. This reference
  is for education, not side-channel-hardened deployment.
- PRESENT-80 handles exactly one 64-bit block and exposes all 31 rounds.
  It is historical, unauthenticated and unsuitable for the modern IoT
  confidentiality-and-integrity scenario; use the Ascon lab for that example.

Example OTP request:

```json
{"operation":"generate","inputs":{"kind":"totp","timestamp":59,"digits":8}}
```

The default RFC secret gives `94287082`. For verification pass
`operation: "verify"` and `code`. For ML-DSA verification, pass the original
`parameter_set`, message `text`, hexadecimal `public_key` and `signature`.

Chapter 8 does not prescribe named algorithms. The selected representative
families cover post-quantum key establishment/signatures and lightweight
authenticated encryption/historical block-cipher design. This is not an
exhaustive implementation of every PQC or lightweight candidate.

Primary references:
[RFC 4226](https://www.rfc-editor.org/rfc/rfc4226),
[RFC 6238](https://www.rfc-editor.org/rfc/rfc6238),
[RFC 7636](https://www.rfc-editor.org/rfc/rfc7636),
[FIPS 203 ML-KEM](https://csrc.nist.gov/pubs/fips/203/final),
[FIPS 204 ML-DSA](https://csrc.nist.gov/pubs/fips/204/final),
[NIST SP 800-232](https://csrc.nist.gov/pubs/sp/800/232/final),
[Ascon reference implementations](https://ascon.isec.tugraz.at/implementations.html).

## Audit completion: remaining chapter 1-4 exercises

Fourteen additional labs close the specific gaps found in the detailed lesson
plans and review questions. AES, DES, their deferred block-mode lessons and
the standalone AES-GCM lesson remain out of scope for this change.

| Slug | Operations | Purpose |
|---|---|---|
| `columnar` | encrypt/decrypt | Keyword-sorted columns, stable duplicate letters, ragged final rows |
| `double-transposition` | encrypt/decrypt | The syllabus's separate row and column permutations |
| `caesar-analysis` | analyze | Exhaustive 26-shift enumeration and heuristic English scoring |
| `frequency-analysis` | analyze | Letter histogram, reference frequencies and repeated digraphs |
| `a51` | generate/encrypt/decrypt | Real A5/1 initialization, clocking and both 114-bit bursts |
| `rc4-ksa` | trace | Configurable N-element state, KSA swaps and PRGA outputs |
| `rsa-numeric` | encrypt/decrypt | Single numeric-block textbook RSA with small primes |
| `rsa-signature-numeric` | sign/verify | Textbook small-digest RSA arithmetic |
| `ecc-arithmetic` | add/double/multiply | Freely selected points, infinity and scalar multiplication |
| `ecdh` | exchange | Small-curve public/shared point computations |
| `ecdsa-numeric` | sign/verify | Explicit ephemeral point, r/s and verification scalars |
| `x509` | issue/verify | Real RSA-signed certificates, path validation and local signed CRLs |
| `kdc` | distribute | Symmetric session-key distribution using actual authenticated envelopes |
| `sha512-trace` | trace | Real selected-block schedule expansion and 80 compression rounds |

All use `POST /algorithms/{slug}/execute` with the standard
`inputs, operation, options.show_steps` envelope; `demo` also runs each
default example. Structured values are in `summary`; certificate PEMs and
the SHA-512 digest are also returned in separately named fields. Inputs are
typed, bounded and documented in OpenAPI. Invalid input uses the 422 envelope.

### Classical variants and cryptanalysis

Columnar transposition accepts `text` and `keyword` (1-32 ASCII letters).
It removes nonletters, uses stable alphabetical keyword ordering, and does not
pad the short final row. Encryption/decryption therefore preserve the normalized
length. Double transposition accepts `rows, columns, row_order, column_order`;
orders are one-based source selections. It supports multiple row-major grids,
pads encryption with X, and retains fillers during decryption.

Caesar analysis returns every shift including the identity. Chi-square ranking
against an English reference is a heuristic, not guaranteed plaintext recovery.
Frequency analysis returns 26 observed/reference percentages and common digraphs;
it does not claim to solve arbitrary monoalphabetic substitutions.

### A5/1 and simplified RC4

A5/1 accepts an 8-byte hexadecimal `key` and a 22-bit numeric `frame` COUNT.
Key bytes are loaded in supplied order with each byte's least significant bit
first. This is the pedagogical reference convention; libosmocore uses reversed
key-byte loading and converts absolute GSM frame numbers to COUNT. Both bursts
are packed MSB first; only two bits of the last byte are valid. An optional
message/ciphertext is limited to 14 UTF-8 bytes within the downlink burst.

The default key `1223456789abcdef` and COUNT 308 produce downlink
`534eaa582fe8151ab6e1855a728c00` and uplink
`24fd35a35d5fb6526d32f906df1ac0`. The independent libosmocore regression
vector is also tested with the explicit byte-order/COUNT conversions.

The RC4 teaching lab accepts N from 2 through 256, a key of integers in
[0,N-1], and an optional initial permutation. Every KSA swap and up to 256
PRGA outputs are returned. With N=4 and key [2,1,3,0], scheduled S=[1,2,3,0].
Small-state outputs are symbols modulo N, not RC4 bytes. Both ciphers are obsolete.

### Numerical public-key examples

Numeric RSA permits 0 <= M < n without the byte-based RSA lab's n>255
restriction. Prime inputs are bounded to 1,000,000. Key generation exposes
Euclidean steps and modular inversion; exponentiation exposes the actual binary
square-and-multiply steps. Examples:

```json
{"operation":"encrypt","inputs":{"p":11,"q":17,"e":7,"message":8}}
```

This returns n=187, phi=160, d=23, ciphertext=134, recovered_message=8.

```json
{"operation":"sign","inputs":{"p":5,"q":11,"e":3,"digest":9}}
```

This returns n=55, phi=40, d=27 and signature=4. Verify independently with
`{"operation":"verify","inputs":{"n":55,"e":3,"digest":9,"signature":4}}`.
These operations are textbook arithmetic without hashing/encoding/padding;
the existing RSA-PSS lab remains the real signature-primitive example.

Point arithmetic accepts bounded prime-field parameters and arbitrary valid
P/Q points. Both coordinates null represent infinity. For the model-paper
curve y^2=x^3+x+7 mod 17, P=(2,0), Q=(1,3), P+Q=(6,12) and 2P=O.

ECDH validates a prime-order subgroup and computes both public and shared
points. Numerical ECDSA accepts an already-truncated digest representative z;
it does not silently substitute a new message hash. Its default curve
p=17,a=2,b=2,G=(5,1),n=19 with d=7,k=3,z=9 gives Q=(0,6) and (r,s)=(10,1).
Verify mode needs only the public point and supplied signature. Small curves,
chosen nonces and exposed private values are educational only.

### PKI and key distribution

The certificate lab creates a local root, intermediate and DNS server
certificate signed with RSA/SHA-256. It sets SAN, key usage, extended server
usage, CA constraints and key identifiers. Verify mode accepts the three PEMs
and expected DNS name, uses the PyCA path verifier with a specified UTC time,
and optionally checks a signed intermediate-CA CRL. It verifies the CRL issuer,
signature, freshness and leaf serial. Without a CRL, revocation is explicitly
reported as unchecked. No trust store is modified; no OCSP/network fetching
occurs; private keys are not returned.

The KDC lab uses two supplied 256-bit master keys and a random session key,
with separate ChaCha20-Poly1305 envelopes for Alice and Bob. It tests ticket
authentication, time bounds, modelled replay state, key agreement and actual
message protection. It reports N(N-1)/2 pairwise keys versus N KDC master keys
(4950 versus 100 for the syllabus example). It is an educational protocol model,
not a deployed KDC, and does not persist identities or replay state.

### SHA-512 reference trace

Unlike the earlier workflow-only hash lab, `sha512-trace` computes its own
schedule and compression states. It accepts at most 4096 UTF-8 bytes and a
zero-based `trace_block`. All blocks are computed; the selected block exposes
all 80 schedule words, 64 expansion calculations, 80 actual round register states,
and feed-forward chaining. Exact integer roots derive the FIPS initial values
and round constants. Tests compare the full digest independently with hashlib
for empty, Unicode, multi-block and boundary-length messages.

Primary implementation/test references:
[FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final),
[PyCA X.509 verification](https://cryptography.io/en/stable/x509/verification/),
[libosmocore A5 regression vectors](https://github.com/osmocom/libosmocore/blob/master/tests/a5/a5_test.c).

### Optional visualization state

Individual trace steps may include an additive `visual` object. Existing text
fields and endpoints remain unchanged. The frontend treats this data as a
snapshot of a computed step, never as a new algorithm input.

- A5/1 `lfsr`: previous/current registers, widths, clock taps, clocked register
  indexes, majority bit, output bit and bit index.
- RC4 `permutation`: KSA/PRGA phase, before/after permutation, i/j and the
  actual key or output value.
- ECC `ec-point`: left/right operands, result, curve coefficient and modulus;
  null represents the point at infinity.
- SHA-512 `sha-registers`: round, eight hexadecimal working registers,
  schedule word, constant, T1 and T2.
- PRESENT `present`: round, input, round key, and states after key XOR,
  substitution and permutation.

Metadata is optional. Other views derive labelled movements from the returned
permutation or display actual workflow inputs, outputs and verification results.
