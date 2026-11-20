"""Educational textbook RSA with UTF-8 byte blocks and arbitrary precision integers."""

from __future__ import annotations

import secrets


MAX_INTEGER_DIGITS = 4096
MAX_PRIME_DIGITS = 2048
MAX_MESSAGE_BYTES = 4096


def parse_integer(value: str, field: str) -> int:
    raw = value.strip()
    if not raw or not raw.isascii() or not raw.isdecimal():
        raise ValueError(f"{field} must be a positive base-10 integer.")
    if len(raw) > MAX_INTEGER_DIGITS:
        raise ValueError(f"{field} exceeds the {MAX_INTEGER_DIGITS}-digit limit.")
    result = int(raw)
    if result < 2:
        raise ValueError(f"{field} must be at least 2.")
    return result


def is_probable_prime(n: int, rounds: int = 32) -> bool:
    """Miller-Rabin probable-prime check (error bound <= 2**-64 for composites)."""
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small_primes:
        if n == prime:
            return True
        if n % prime == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = extended_gcd(b, a % b)
    return gcd, y1, x1 - (a // b) * y1


def rsa_demo(p_text: str, q_text: str, e_text: str, message: str, show_steps: bool = True) -> dict:
    p = parse_integer(p_text, "p")
    q = parse_integer(q_text, "q")
    e = parse_integer(e_text, "e")
    if len(p_text.strip()) > MAX_PRIME_DIGITS or len(q_text.strip()) > MAX_PRIME_DIGITS:
        raise ValueError(f"p and q are limited to {MAX_PRIME_DIGITS} decimal digits each.")
    if p == q:
        raise ValueError("p and q must be different primes.")
    if not is_probable_prime(p) or not is_probable_prime(q):
        raise ValueError("p and q must each be prime (checked with Miller-Rabin).")
    if len(message.encode("utf-8")) > MAX_MESSAGE_BYTES:
        raise ValueError(f"Message must be at most {MAX_MESSAGE_BYTES} UTF-8 bytes.")

    n = p * q
    phi = (p - 1) * (q - 1)
    if n <= 255:
        raise ValueError("n must be greater than 255 to encode each UTF-8 byte as an RSA block.")
    if e >= phi:
        raise ValueError("e must be smaller than φ(n).")
    gcd, inverse, _ = extended_gcd(e, phi)
    if gcd != 1:
        raise ValueError("e must be coprime to φ(n), so the modular inverse exists.")
    d = inverse % phi

    message_bytes = list(message.encode("utf-8"))
    if any(byte >= n for byte in message_bytes):
        raise ValueError("Each encoded message byte must be smaller than n.")
    ciphertext = [pow(byte, e, n) for byte in message_bytes]
    decrypted_values = [pow(block, d, n) for block in ciphertext]
    if any(value > 255 for value in decrypted_values):
        raise ValueError("The decrypted blocks are outside the UTF-8 byte range. Check the ciphertext and key.")
    recovered_bytes = bytes(decrypted_values)
    recovered = recovered_bytes.decode("utf-8")
    steps = [
        {"number": 1, "title": "Choose distinct primes", "calculation": f"p = {p}, q = {q}", "detail": "Both values passed the Miller-Rabin probable-prime check."},
        {"number": 2, "title": "Calculate n", "calculation": f"n = p × q = {p} × {q} = {n}", "detail": "n is part of both the public and private key."},
        {"number": 3, "title": "Calculate Euler's totient", "calculation": f"φ(n) = (p − 1)(q − 1) = {p - 1} × {q - 1} = {phi}", "detail": "This formula applies because p and q are distinct primes."},
        {"number": 4, "title": "Choose public exponent", "calculation": f"e = {e}; 1 < e < φ(n), gcd({e}, {phi}) = {gcd}", "detail": "The exponent is in range and coprime to φ(n)."},
        {"number": 5, "title": "Calculate private exponent", "calculation": f"d = e⁻¹ mod φ(n) = {e}⁻¹ mod {phi} = {d}", "detail": f"Verification: ({e} × {d}) mod {phi} = {(e * d) % phi}."},
        {"number": 6, "title": "Generate key pair", "calculation": f"Public key = ({e}, {n}); Private key = ({d}, {n})", "detail": "The private exponent is shown for this local educational demonstration."},
        {"number": 7, "title": "Encode plaintext", "calculation": f"UTF-8 bytes = {message_bytes}", "detail": "Each byte is encrypted as its own textbook RSA block; every byte is less than n."},
        {"number": 8, "title": "Encrypt", "calculation": f"Cᵢ = Mᵢᵉ mod n; ciphertext = {ciphertext}", "detail": f"Computed {len(ciphertext)} block(s) with Python's arbitrary-precision modular exponentiation."},
        {"number": 9, "title": "Decrypt", "calculation": f"Mᵢ = Cᵢᵈ mod n; recovered bytes = {list(recovered_bytes)}", "detail": "Each ciphertext block was decrypted using the private exponent."},
        {"number": 10, "title": "Recover plaintext", "calculation": f"Decoded UTF-8 = {recovered!r}", "detail": "The recovered UTF-8 text matches the input."},
    ]
    if not show_steps:
        steps = []
    return {
        "p": str(p), "q": str(q), "n": str(n), "phi": str(phi), "e": str(e), "d": str(d),
        "public_key": {"e": str(e), "n": str(n)},
        "private_key": {"d": str(d), "n": str(n)},
        "plaintext": message,
        "plaintext_bytes": message_bytes,
        "ciphertext": [str(value) for value in ciphertext],
        "recovered_bytes": list(recovered_bytes),
        "recovered_text": recovered,
        "matches": recovered == message,
        "steps": steps,
        "educational_note": "Textbook RSA without padding is deterministic and insecure for real data. This byte-wise demonstration is educational only; use RSA-OAEP from a trusted library for real cryptography.",
    }


def rsa_decrypt(p_text: str, q_text: str, e_text: str, ciphertext_text: list[str], show_steps: bool = True) -> dict:
    if not ciphertext_text:
        raise ValueError("Enter at least one ciphertext block to decrypt.")
    keys = rsa_demo(p_text, q_text, e_text, "", show_steps=False)
    n, d = int(keys["n"]), int(keys["d"])
    ciphertext = []
    for index, raw in enumerate(ciphertext_text, start=1):
        if not isinstance(raw, str) or not raw.isascii() or not raw.isdecimal() or len(raw) > MAX_INTEGER_DIGITS:
            raise ValueError(f"Ciphertext block {index} must be a non-negative base-10 integer.")
        block = int(raw)
        if block >= n:
            raise ValueError(f"Ciphertext block {index} must be smaller than n ({n}).")
        ciphertext.append(block)
    decrypted_values = [pow(block, d, n) for block in ciphertext]
    if any(value > 255 for value in decrypted_values):
        raise ValueError("The decrypted blocks are outside the UTF-8 byte range. Check the ciphertext and key.")
    recovered_bytes = bytes(decrypted_values)
    try:
        recovered = recovered_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Decrypted blocks are not valid UTF-8. Check the ciphertext and key.") from error
    steps = [
        {"number": 1, "title": "Validate prime inputs", "calculation": f"p = {keys['p']}, q = {keys['q']}", "detail": "Both values passed the Miller-Rabin probable-prime check."},
        {"number": 2, "title": "Derive private key", "calculation": f"n = {n}; φ(n) = {keys['phi']}; d = {d}", "detail": f"Public exponent e = {e_text}; private key = ({d}, {n})."},
        {"number": 3, "title": "Validate ciphertext blocks", "calculation": f"C = {ciphertext}; each block satisfies 0 ≤ Cᵢ < n", "detail": "Ciphertext blocks are interpreted as textbook RSA integers."},
        {"number": 4, "title": "Decrypt", "calculation": f"Mᵢ = Cᵢᵈ mod n; recovered bytes = {list(recovered_bytes)}", "detail": "Decryption used Python arbitrary-precision modular exponentiation."},
        {"number": 5, "title": "Decode UTF-8", "calculation": f"Recovered plaintext = {recovered!r}", "detail": "The byte sequence decoded successfully as UTF-8."},
    ] if show_steps else []
    keys.update({
        "plaintext": recovered,
        "plaintext_bytes": list(recovered_bytes),
        "ciphertext": [str(value) for value in ciphertext],
        "recovered_bytes": list(recovered_bytes),
        "recovered_text": recovered,
        "matches": None,
        "steps": steps,
    })
    return keys
