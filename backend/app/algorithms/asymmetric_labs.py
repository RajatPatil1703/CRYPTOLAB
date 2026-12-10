"""Small-field educational arithmetic, deliberately bounded for interactive labs."""
from math import isqrt

NOTE = "Small parameters and exposed private values are for education only, not real-world security."

def step(title, calculation, detail=""):
    return {"number": 0, "title": title, "calculation": calculation, "detail": detail}

def finish(result, steps, show_steps=True):
    result["steps"] = [dict(s, number=i + 1) for i, s in enumerate(steps)] if show_steps else []
    result.setdefault("educational_note", NOTE)
    return result

def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))

def validate_group(p, g):
    if p < 5 or not is_prime(p):
        raise ValueError("p must be a prime between 5 and 1,000,000.")
    if not 1 < g < p:
        raise ValueError("The generator must satisfy 1 < g < p.")
    remainder, factors = p - 1, set()
    for divisor in range(2, isqrt(p - 1) + 1):
        while remainder % divisor == 0:
            factors.add(divisor)
            remainder //= divisor
    if remainder > 1:
        factors.add(remainder)
    if any(pow(g, (p - 1) // factor, p) == 1 for factor in factors):
        raise ValueError("g must be a primitive root modulo p.")

def diffie_hellman(v, operation, show_steps=True):
    if operation != "demo":
        raise ValueError("Diffie-Hellman supports the demo operation.")
    p, g, a, b = v.p, v.g, v.alice_private, v.bob_private
    validate_group(p, g)
    if not (1 <= a <= p - 2 and 1 <= b <= p - 2):
        raise ValueError("Both private exponents must lie between 1 and p - 2.")
    public_a, public_b = pow(g, a, p), pow(g, b, p)
    secret_a, secret_b = pow(public_b, a, p), pow(public_a, b, p)
    return finish({"public_alice": public_a, "public_bob": public_b,
                   "shared_alice": secret_a, "shared_bob": secret_b, "matches": secret_a == secret_b},
        [step("Choose public parameters", f"p = {p}, g = {g}", "p is prime and g is a primitive root."),
         step("Alice computes a public value", f"A = g^a mod p = {g}^{a} mod {p} = {public_a}"),
         step("Bob computes a public value", f"B = g^b mod p = {g}^{b} mod {p} = {public_b}"),
         step("Exchange public values", f"Alice sends {public_a}; Bob sends {public_b}", "Private exponents are not transmitted."),
         step("Alice derives the secret", f"K_A = B^a mod p = {public_b}^{a} mod {p} = {secret_a}"),
         step("Bob derives the secret", f"K_B = A^b mod p = {public_a}^{b} mod {p} = {secret_b}",
              "Unauthenticated Diffie-Hellman is vulnerable to a man-in-the-middle attack; authenticate the public values.")], show_steps)

def elgamal(v, operation, show_steps=True):
    if operation not in ("demo", "encrypt", "decrypt"):
        raise ValueError("ElGamal supports demo, encrypt, or decrypt.")
    p, g, x = v.p, v.g, v.private_key
    validate_group(p, g)
    if not 1 <= x <= p - 2:
        raise ValueError("The private key must lie between 1 and p - 2.")
    y = pow(g, x, p)
    steps = [step("Generate the public key", f"y = g^x mod p = {g}^{x} mod {p} = {y}")]
    if operation == "decrypt":
        if v.c1 is None or v.c2 is None or not (0 < v.c1 < p and 0 <= v.c2 < p):
            raise ValueError("Supply ciphertext c1 in [1, p-1] and c2 in [0, p-1].")
        c1, c2 = v.c1, v.c2
    else:
        if not 0 <= v.message < p:
            raise ValueError("The numeric message must satisfy 0 <= M < p.")
        if not 1 <= v.k <= p - 2:
            raise ValueError("The ephemeral exponent k must lie between 1 and p - 2.")
        c1, mask = pow(g, v.k, p), pow(y, v.k, p)
        c2 = (v.message * mask) % p
        steps += [step("Choose an ephemeral exponent", f"k = {v.k}", "Use a fresh unpredictable k for every real encryption. This lab exposes k for arithmetic."),
                  step("Compute the first ciphertext component", f"c1 = g^k mod p = {c1}"),
                  step("Mask the message", f"s = y^k mod p = {mask}; c2 = M*s mod p = {c2}")]
    shared = pow(c1, x, p)
    inverse = pow(shared, -1, p)
    recovered = c2 * inverse % p
    steps += [step("Derive the decryption mask", f"s = c1^x mod p = {shared}; inverse(s) = {inverse}"),
              step("Recover the numeric message", f"M = c2 * inverse(s) mod p = {c2} * {inverse} mod {p} = {recovered}")]
    return finish({"public_key": {"p": p, "g": g, "y": y}, "ciphertext": [c1, c2],
                   "recovered_message": recovered, "matches": None if operation == "decrypt" else recovered == v.message}, steps, show_steps)

def point_text(point):
    return "O (infinity)" if point is None else f"({point[0]}, {point[1]})"

def add_points(left, right, a, p, trace=None):
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % p == 0:
        output, formula = None, "P + (-P) = O"
    else:
        slope = ((3*x1*x1 + a) * pow(2*y1, -1, p) if left == right
                 else (y2-y1) * pow(x2-x1, -1, p)) % p
        x3 = (slope*slope-x1-x2) % p
        output = (x3, (slope*(x1-x3)-y1) % p)
        formula = f"lambda = {slope}; x3 = lambda^2-x1-x2 mod p; y3 = lambda*(x1-x3)-y1 mod p"
    if trace is not None:
        trace.append(dict(step("Point doubling" if left == right else "Point addition",
                          f"{point_text(left)} + {point_text(right)} = {point_text(output)}", formula),
                          visual={"kind":"ec-point","left":left,"right":right,"result":output,"a":a,"p":p}))
    return output

def multiply_point(scalar, point, a, p, trace=None):
    output = None
    while scalar:
        if scalar & 1:
            output = add_points(output, point, a, p, trace)
        scalar >>= 1
        if scalar:
            point = add_points(point, point, a, p, trace)
    return output

def ecc(v, operation, show_steps=True):
    if operation not in ("demo", "encrypt", "decrypt"):
        raise ValueError("ECC supports demo, encrypt, or decrypt.")
    p, a, b, n = v.p, v.a, v.b, v.order
    if p < 5 or not is_prime(p):
        raise ValueError("p must be a prime greater than 3.")
    if not (0 <= a < p and 0 <= b < p) or (4*a**3 + 27*b**2) % p == 0:
        raise ValueError("Use curve coefficients in [0, p-1] with a nonzero discriminant.")
    def validate_point(x, y, label):
        if x is None or y is None or not (0 <= x < p and 0 <= y < p) or (y*y-x*x*x-a*x-b) % p:
            raise ValueError(f"{label} must be a finite point on the curve with coordinates in [0, p-1].")
        return (x, y)
    base = validate_point(v.gx, v.gy, "G")
    if not is_prime(n) or multiply_point(n, base, a, p) is not None:
        raise ValueError("The base point must have the supplied prime order n.")
    if not 1 <= v.private_key < n:
        raise ValueError("The private scalar must satisfy 1 <= d < n.")
    steps = [step("Validate the elliptic curve", f"y^2 = x^3 + {a}x + {b} (mod {p}); G = {point_text(base)}, order = {n}",
                  "The curve is nonsingular; G has the stated prime order.")]
    public = multiply_point(v.private_key, base, a, p, steps)
    steps.append(step("Generate the public key", f"Q = dG = {v.private_key}G = {point_text(public)}"))
    if operation == "decrypt":
        c1 = validate_point(v.c1x, v.c1y, "C1")
        if v.c2x is None and v.c2y is None and {"c2x", "c2y"} <= v.model_fields_set:
            c2 = None
        else:
            c2 = validate_point(v.c2x, v.c2y, "C2")
        if multiply_point(n, c1, a, p) is not None:
            raise ValueError("C1 must belong to the base-point subgroup.")
        message = None
    else:
        if not 1 <= v.k < n:
            raise ValueError("The ephemeral scalar must satisfy 1 <= k < n.")
        message = validate_point(v.mx, v.my, "Message point M")
        c1 = multiply_point(v.k, base, a, p, steps)
        mask = multiply_point(v.k, public, a, p, steps)
        c2 = add_points(message, mask, a, p, steps)
        steps.append(step("Encrypt the message point", f"C1 = kG = {point_text(c1)}; C2 = M + kQ = {point_text(c2)}"))
    shared = multiply_point(v.private_key, c1, a, p, steps)
    negative = None if shared is None else (shared[0], (-shared[1]) % p)
    recovered = add_points(c2, negative, a, p, steps)
    steps.append(step("Recover the message point", f"M = C2 - dC1 = {point_text(recovered)}",
                      "Point negation maps (x, y) to (x, -y mod p)."))
    # For small fields include points for a finite-field plot, never enumerate a large field.
    points = []
    if p <= 101:
        points = [[x, y] for x in range(p) for y in range(p) if (y*y-x*x*x-a*x-b) % p == 0]
    return finish({"curve": {"p": p, "a": a, "b": b, "order": n}, "base_point": base,
                   "public_key": public, "ciphertext": {"c1": c1, "c2": c2},
                   "recovered_point": recovered, "matches": recovered == message if message is not None else None,
                   "curve_points": points}, steps, show_steps)

