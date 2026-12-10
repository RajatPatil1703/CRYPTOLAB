"""Known-answer and end-to-end coverage for every chapter 3/4 lab."""
import hashlib
import pytest
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding
from app.main import app
from app.algorithms.asymmetric_labs import add_points, multiply_point

client = TestClient(app)

def execute(slug, inputs, operation="demo", **extra):
    return client.post(f"/api/v1/algorithms/{slug}/execute", json={"inputs": inputs, "operation": operation, **extra})

def data(slug, inputs, operation="demo"):
    response = execute(slug, inputs, operation)
    assert response.status_code == 200, response.text
    return response.json()["data"]

def test_syllabus_diffie_hellman_example():
    result = data("diffie-hellman", {"p": 23, "g": 5, "alice_private": 6, "bob_private": 15})
    assert (result["public_alice"], result["public_bob"]) == (8, 19)
    assert result["shared_alice"] == result["shared_bob"] == 2
    assert result["matches"] is True

def test_syllabus_elgamal_example_and_external_decrypt():
    result = data("elgamal", {"p": 23, "g": 5, "private_key": 6, "message": 10, "k": 3})
    assert result["public_key"]["y"] == 8
    assert result["ciphertext"] == [10, 14]
    assert result["recovered_message"] == 10
    external = data("elgamal", {"p": 23, "g": 5, "private_key": 6, "c1": 10, "c2": 14}, "decrypt")
    assert external["recovered_message"] == 10
    assert external["matches"] is None

def test_elgamal_zero_message():
    assert data("elgamal", {"message": 0})["recovered_message"] == 0

def test_ecc_known_point_vectors_and_encryption():
    assert add_points((5, 1), (5, 1), 2, 17) == (6, 3)
    assert multiply_point(5, (5, 1), 2, 17) == (9, 16)
    assert multiply_point(19, (5, 1), 2, 17) is None
    assert add_points((5, 1), (5, 16), 2, 17) is None
    result = data("ecc", {})
    assert result["public_key"] == [9, 16]
    assert result["ciphertext"] == {"c1": [10, 6], "c2": [6, 14]}
    assert result["recovered_point"] == [6, 3]
    assert result["matches"] is True
    assert [5, 1] in result["curve_points"]

def test_ecc_supplied_ciphertext_and_infinity():
    result = data("ecc", {"c1x": 10, "c1y": 6, "c2x": 6, "c2y": 14}, "decrypt")
    assert result["recovered_point"] == [6, 3]
    infinity = data("ecc", {"mx": 3, "my": 1})
    assert infinity["ciphertext"]["c2"] is None
    recovered = data("ecc", {"c1x": 10, "c1y": 6, "c2x": None, "c2y": None}, "decrypt")
    assert recovered["recovered_point"] == [3, 1]

@pytest.mark.parametrize("slug,inputs", [
    ("diffie-hellman", {"p": 21}), ("diffie-hellman", {"g": 4}), ("diffie-hellman", {"alice_private": 22}),
    ("elgamal", {"message": 23}), ("elgamal", {"k": 22}), ("elgamal", {"private_key": 0}),
    ("ecc", {"p": 15}), ("ecc", {"a": 0, "b": 0}), ("ecc", {"gx": 1, "gy": 1}),
    ("ecc", {"order": 17}), ("ecc", {"mx": 1, "my": 1}), ("ecc", {"private_key": 19}),
    ("diffie-hellman", {"p": 1000001}), ("diffie-hellman", {"p": True}),
])
def test_reject_invalid_math_parameters(slug, inputs):
    assert execute(slug, inputs).status_code == 422

def test_sha512_published_abc_vector_and_padding():
    result = data("sha512", {"text": "abc"}, "hash")
    assert result["digest"] == (
        "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
        "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f")
    assert result["digest_bits"] == 512
    assert result["parameters"]["blocks"] == 1
    assert data("sha512", {"text": "a"*112}, "hash")["parameters"]["blocks"] == 2

def test_sha3_256_published_abc_vector():
    result = data("sha3", {"text": "abc", "bits": 256}, "hash")
    assert result["digest"] == "3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532"
    assert result["parameters"]["rate_bits"] == 1088
    assert result["parameters"]["capacity_bits"] == 512

@pytest.mark.parametrize("bits", [224, 256, 384, 512])
def test_sha3_all_output_sizes_with_empty_and_unicode(bits):
    for text in ("", "Hello \u2603"):
        result = data("sha3", {"text": text, "bits": bits}, "hash")
        assert result["digest"] == getattr(hashlib, f"sha3_{bits}")(text.encode()).hexdigest()

def test_hash_verification_and_hex_encoding():
    expected = data("sha512", {"text": "abc"}, "hash")["digest"]
    assert data("sha512", {"text": "616263", "encoding": "hex", "expected_digest": expected.upper()}, "verify")["verified"] is True
    assert data("sha512", {"text": "abd", "expected_digest": expected}, "verify")["verified"] is False

def test_rfc4231_hmac_sha512_vector():
    result = data("hmac", {"text": "Hi There", "key": "0b"*20, "key_encoding": "hex", "hash_algorithm": "sha512"}, "generate")
    assert result["tag"] == (
        "87aa7cdea5ef619d4ff0b4241a1d6cb02379f4e2ce4ec2787ad0b30545e17cde"
        "daa833b7d6b8a702038b274eaea3f4e4be9d914eeb61f1702e696c203a126854")
    assert result["block_bytes"] == 128

@pytest.mark.parametrize("algorithm", ["sha256", "sha512", "sha3_256", "sha3_512"])
def test_hmac_long_key_matches_standard_library(algorithm):
    import hmac
    key = "k"*300
    result = data("hmac", {"text": "message", "key": key, "hash_algorithm": algorithm}, "generate")
    assert result["tag"] == hmac.new(key.encode(), b"message", algorithm).hexdigest()

@pytest.mark.parametrize("message,expected", [
    ("", "bb1d6929e95937287fa37d129b756746"),
    ("6bc1bee22e409f96e93d7e117393172a", "070a16b46b4d4144f79bdd9dd04a287c"),
    ("6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e5130c81c46a35ce411", "dfa66747de9ae63030ca32611497c827"),
])
def test_rfc4493_cmac_vectors(message, expected):
    result = data("mac", {"text": message, "encoding": "hex", "key": "2b7e151628aed2a6abf7158809cf4f3c", "key_encoding": "hex"}, "generate")
    assert result["tag"] == expected

@pytest.mark.parametrize("slug,key", [("mac", "0123456789abcdef"), ("hmac", "secret")])
def test_mac_detects_wrong_message_and_key(slug, key):
    tag = data(slug, {"text": "original", "key": key}, "generate")["tag"]
    assert data(slug, {"text": "original", "key": key, "expected_tag": tag}, "verify")["verified"] is True
    assert data(slug, {"text": "tampered", "key": key, "expected_tag": tag}, "verify")["verified"] is False
    assert data(slug, {"text": "original", "key": "x"*len(key), "expected_tag": tag}, "verify")["verified"] is False

@pytest.mark.parametrize("slug", ["rsa-signature", "ecdsa"])
def test_signatures_independent_public_verification_and_tampering(slug):
    result = data(slug, {"text": "signed message"}, "sign")
    assert result["verified"] is True
    assert "private_key" not in result
    public = serialization.load_pem_public_key(result["public_key"].encode())
    signature = bytes.fromhex(result["signature"])
    if slug == "rsa-signature":
        public.verify(signature, b"signed message", padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32), hashes.SHA256())
    else:
        public.verify(signature, b"signed message", ec.ECDSA(hashes.SHA256()))
        assert int(result["r"]) > 0 and int(result["s"]) > 0
    inputs = {"text": "signed message", "signature": result["signature"], "public_key": result["public_key"]}
    assert data(slug, inputs, "verify")["verified"] is True
    assert data(slug, {**inputs, "text": "tampered"}, "verify")["verified"] is False
    assert data(slug, {"text": "original", "verification_text": "changed"}, "sign")["verified"] is False

def test_ecdsa_p384_and_empty_verification_message():
    result = data("ecdsa", {"text": "original", "verification_text": "", "curve": "P-384"}, "sign")
    assert result["curve"] == "secp384r1"
    assert result["verified"] is False

@pytest.mark.parametrize("slug,inputs,operation", [
    ("sha512", {"text": "zz", "encoding": "hex"}, "hash"),
    ("sha3", {"bits": 128}, "hash"),
    ("sha512", {}, "verify"),
    ("hmac", {"key": "secret"}, "verify"),
    ("mac", {"key": "short"}, "generate"),
    ("hmac", {"key": ""}, "generate"),
    ("ecdsa", {"public_key": "bad", "signature": "zz"}, "verify"),
    ("rsa-signature", {}, "verify"),
    ("ecc", {"c1x": 10, "c1y": 6}, "decrypt"),
    ("diffie-hellman", {}, "encrypt"),
])
def test_api_validation_returns_structured_error(slug, inputs, operation):
    response = execute(slug, inputs, operation)
    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["message"]

@pytest.mark.parametrize("slug,inputs", [
    ("diffie-hellman", {}), ("elgamal", {}), ("ecc", {}), ("sha512", {}), ("sha3", {}),
    ("mac", {"key": "0123456789abcdef"}), ("hmac", {"key": "secret"}), ("rsa-signature", {}), ("ecdsa", {}),
])
def test_registered_available_and_can_suppress_steps(slug, inputs):
    catalog = client.get(f"/api/v1/algorithms/{slug}").json()["data"]
    assert catalog["available"] is True
    assert catalog["chapter"] in (3, 4)
    response = execute(slug, inputs, options={"show_steps": False})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["steps"] == []

