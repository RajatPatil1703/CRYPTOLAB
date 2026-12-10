"""Real digest, MAC and signature computations with an explanatory workflow trace."""
import hashlib
import hmac
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import cmac, hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa, utils
from cryptography.hazmat.primitives.ciphers import algorithms
from app.algorithms.asymmetric_labs import finish, step

def decode(value, encoding, name="Message"):
    try:
        output = value.encode("utf-8") if encoding == "utf8" else bytes.fromhex(value)
    except (ValueError, UnicodeError) as error:
        raise ValueError(f"{name} must be valid {encoding} data.") from error
    if len(output) > 32768:
        raise ValueError(f"{name} must contain at most 32,768 bytes.")
    return output

def compare_hex(expected, actual, name):
    if expected is None:
        return None
    try:
        supplied = bytes.fromhex(expected)
    except ValueError as error:
        raise ValueError(f"{name} must be hexadecimal.") from error
    return hmac.compare_digest(supplied, actual)

def digest_lab(v, operation, family, show_steps=True):
    if operation not in ("demo", "hash", "verify"):
        raise ValueError("Hash labs support hash or verify.")
    if operation == "verify" and v.expected_digest is None:
        raise ValueError("Supply an expected digest for verification.")
    message = decode(v.text, v.encoding)
    name = "sha512" if family == "sha512" else f"sha3_{v.bits}"
    digest = hashlib.new(name, message).digest()
    bits = len(digest)*8
    steps = [step("Encode the input", f"{len(message)} bytes = {len(message)*8} bits", f"Input encoding: {v.encoding}.")]
    if family == "sha512":
        zeros = (112 - (len(message)+1) % 128) % 128
        padded_length = len(message) + 1 + zeros + 16
        steps += [step("Pad the message", f"Append 0x80, {zeros} zero bytes, and the 128-bit big-endian bit length",
                       f"Padded length: {padded_length} bytes."),
                  step("Process 1024-bit blocks", f"{padded_length//128} blocks; 80 rounds per block",
                       "SHA-512 expands 16 input words into 80 schedule words and updates eight 64-bit chaining words. Hashlib performs the compression; this is a workflow trace, not a round-state trace.")]
        parameters = {"block_bits": 1024, "blocks": padded_length//128, "rounds_per_block": 80}
    else:
        rate = 1600 - 2*bits
        blocks = len(message)//(rate//8) + 1
        steps += [step("Initialize the sponge", f"State = 1600 bits; rate = {rate}; capacity = {2*bits}"),
                  step("Apply SHA-3 domain padding and absorb", f"Suffix 0x06 and final 0x80 padding bit; {blocks} rate blocks",
                       "SHA-3 uses the Keccak-f[1600] permutation with 24 rounds. Standardized SHA-3 domain separation differs from original Keccak."),
                  step("Squeeze the digest", f"Read {bits} output bits from the sponge", "Hashlib performs the permutation; no internal round states are fabricated.")]
        parameters = {"rate_bits": rate, "capacity_bits": 2*bits, "absorb_blocks": blocks, "permutation_rounds": 24}
    verified = compare_hex(v.expected_digest, digest, "Expected digest")
    steps.append(step("Produce the hexadecimal digest", digest.hex()))
    if verified is not None:
        steps.append(step("Compare the expected digest", f"Match = {verified}", "A digest detects changes only when the reference digest is trusted."))
    return finish({"algorithm": name, "digest": digest.hex(), "digest_bits": bits, "input_bytes": len(message),
                   "verified": verified, "parameters": parameters, "educational_note": "A plain hash provides no sender authentication. Use a MAC or digital signature when authenticity is needed."}, steps, show_steps)

def mac_lab(v, operation, family, show_steps=True):
    if operation not in ("demo", "generate", "verify"):
        raise ValueError("MAC labs support generate or verify.")
    if operation == "verify" and v.expected_tag is None:
        raise ValueError("Supply an expected tag for verification.")
    message = decode(v.text, v.encoding)
    key = decode(v.key, v.key_encoding, "Key")
    if not key or len(key) > 4096:
        raise ValueError("The key must contain between 1 and 4,096 bytes.")
    steps = [step("Encode message and key", f"Message: {len(message)} bytes; key: {len(key)} bytes")]
    details = {}
    if family == "hmac":
        constructor = getattr(hashlib, v.hash_algorithm)
        size = constructor().block_size
        normalized = constructor(key).digest() if len(key) > size else key
        normalized = normalized.ljust(size, b"\0")
        ipad = bytes(value ^ 0x36 for value in normalized)
        opad = bytes(value ^ 0x5c for value in normalized)
        inner = constructor(ipad + message).digest()
        tag = constructor(opad + inner).digest()
        details = {"hash_algorithm": v.hash_algorithm, "block_bytes": size, "inner_digest": inner.hex()}
        steps += [step("Normalize the key", f"Hash keys longer than {size} bytes; zero-pad to {size} bytes"),
                  step("Compute the inner digest", f"H((K0 XOR ipad) || M) = {inner.hex()}"),
                  step("Compute the outer digest", f"H((K0 XOR opad) || inner) = {tag.hex()}")]
    else:
        if len(key) not in (16, 24, 32):
            raise ValueError("AES-CMAC requires a 16-, 24-, or 32-byte key.")
        context = cmac.CMAC(algorithms.AES(key))
        context.update(message)
        tag = context.finalize()
        details = {"cipher": f"AES-{len(key)*8}", "block_bytes": 16}
        steps += [step("Derive AES-CMAC subkeys", "L = AES_K(0^128); K1 = double(L); K2 = double(K1)",
                       "Subkeys are derived by the cryptography library in GF(2^128)."),
                  step("Process the message blocks", f"{max(1, (len(message)+15)//16)} blocks",
                       "A nonempty complete final block is XORed with K1. An incomplete or empty final block gets 10* padding and K2."),
                  step("Finalize the authentication tag", tag.hex(), "CMAC is a concrete block-cipher MAC; MAC itself is a family of constructions.")]
    verified = compare_hex(v.expected_tag, tag, "Expected tag")
    if verified is not None:
        steps.append(step("Verify the supplied tag", f"Authenticated = {verified}", "Compared in constant time; changing the message or key invalidates the tag."))
    return finish({"algorithm": "HMAC" if family == "hmac" else "AES-CMAC", "tag": tag.hex(), "tag_bits": len(tag)*8,
                   "verified": verified, **details, "educational_note": "MACs use a shared secret and do not provide public verifiability or non-repudiation."}, steps, show_steps)

def signature_lab(v, operation, family, show_steps=True):
    if operation not in ("demo", "sign", "verify"):
        raise ValueError("Signature labs support sign or verify.")
    message = decode(v.text, v.encoding)
    verification_message = message if v.verification_text is None else decode(v.verification_text, v.encoding)
    is_rsa = family == "rsa-signature"
    chosen_hash = hashes.SHA256()
    scheme = padding.PSS(mgf=padding.MGF1(chosen_hash), salt_length=padding.PSS.DIGEST_LENGTH) if is_rsa else ec.ECDSA(chosen_hash)
    steps = [step("Hash the message", f"SHA-256(M) = {hashlib.sha256(message).hexdigest()}")]
    if operation == "verify":
        if not v.signature or not v.public_key:
            raise ValueError("Verification requires a hexadecimal signature and a PEM public key.")
        try:
            public = serialization.load_pem_public_key(v.public_key.encode("ascii"))
            signature = bytes.fromhex(v.signature)
        except (ValueError, TypeError, UnicodeError, UnsupportedAlgorithm) as error:
            raise ValueError("Supply a valid PEM public key and hexadecimal signature.") from error
        if is_rsa and (not isinstance(public, rsa.RSAPublicKey) or public.key_size not in (2048, 3072, 4096)):
            raise ValueError("RSA verification requires a 2048-, 3072-, or 4096-bit RSA public key.")
        if not is_rsa and (not isinstance(public, ec.EllipticCurvePublicKey) or public.curve.name not in ("secp256r1", "secp384r1")):
            raise ValueError("ECDSA verification requires a P-256 or P-384 public key.")
        steps.append(step("Load the public key", "Use the supplied public key and signature; no private key is required."))
    else:
        private = (rsa.generate_private_key(public_exponent=65537, key_size=v.key_size) if is_rsa
                   else ec.generate_private_key(ec.SECP256R1() if v.curve == "P-256" else ec.SECP384R1()))
        public = private.public_key()
        signature = private.sign(message, scheme, chosen_hash) if is_rsa else private.sign(message, scheme)
        steps += [step("Generate a fresh signing key", f"RSA-{public.key_size}" if is_rsa else public.curve.name,
                       "A new ephemeral key is created for each signing request. Private key material is never returned."),
                  step("Sign the message", signature.hex(), "RSA-PSS uses SHA-256, MGF1-SHA256 and a 32-byte salt." if is_rsa else "ECDSA-SHA256 returns a DER-encoded (r, s) pair.")]
    try:
        if is_rsa:
            public.verify(signature, verification_message, scheme, chosen_hash)
        else:
            public.verify(signature, verification_message, scheme)
        verified = True
    except InvalidSignature:
        verified = False
    pem = public.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode("ascii")
    details = {}
    if is_rsa:
        numbers = public.public_numbers()
        details = {"modulus": str(numbers.n), "public_exponent": numbers.e, "key_bits": public.key_size}
    else:
        try:
            r, s = utils.decode_dss_signature(signature)
        except ValueError:
            r, s = None, None
        numbers = public.public_numbers()
        details = {"curve": public.curve.name, "r": None if r is None else str(r), "s": None if s is None else str(s),
                   "public_point": [str(numbers.x), str(numbers.y)]}
    steps.append(step("Verify with the public key", f"Signature valid = {verified}",
                      "Verification authenticates the signed bytes only if the public key is trusted. X.509 certificates bind identities to public keys."))
    return finish({"algorithm": "RSA-PSS / SHA-256" if is_rsa else "ECDSA / SHA-256", "signature": signature.hex(),
                   "public_key": pem, "digest": hashlib.sha256(message).hexdigest(), "verified": verified, **details,
                   "educational_note": "Signing keys are ephemeral in this lab. Keep the returned public key and signature to test independent verification."}, steps, show_steps)

