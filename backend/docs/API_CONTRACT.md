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
