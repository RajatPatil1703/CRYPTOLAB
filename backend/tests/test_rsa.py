import pytest

from app.algorithms.rsa import rsa_decrypt, rsa_demo
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_known_rsa_example_and_endpoint():
    result = rsa_demo("61", "53", "17", "A")
    assert (result["n"], result["phi"], result["d"]) == ("3233", "3120", "2753")
    assert result["ciphertext"] == ["2790"]
    assert result["recovered_bytes"] == [65]
    assert result["recovered_text"] == "A" and result["matches"] is True
    response = client.post("/api/v1/algorithms/rsa/execute", json={"inputs": {"p": "61", "q": "53", "e": "17", "text": "A"}})
    assert response.status_code == 200
    assert response.json()["data"]["ciphertext"] == ["2790"]


@pytest.mark.parametrize(("p", "q", "e", "message", "error"), [
    ("15", "53", "17", "A", "prime"),
    ("61", "61", "17", "A", "different"),
    ("61", "53", "3120", "A", "smaller"),
    ("61", "53", "12", "A", "coprime"),
    ("11", "13", "7", "A", "greater than 255"),
    ("61", "53", "17", "", None),
])
def test_invalid_values(p, q, e, message, error):
    if error is None:
        assert rsa_demo(p, q, e, message)["matches"]
        return
    with pytest.raises(ValueError, match=error):
        rsa_demo(p, q, e, message)


def test_unicode_round_trip_and_multiple_blocks():
    result = rsa_demo("61", "53", "17", "Hi 🌍")
    assert len(result["ciphertext"]) == len("Hi 🌍".encode("utf-8"))
    assert result["matches"] is True
    assert result["recovered_text"] == "Hi 🌍"


def test_decrypt_user_supplied_ciphertext():
    result = rsa_decrypt("61", "53", "17", ["2790"])
    assert result["recovered_text"] == "A"
    assert result["matches"] is None
    response = client.post("/api/v1/algorithms/rsa/execute", json={"operation": "decrypt", "inputs": {"p": "61", "q": "53", "e": "17", "ciphertext": ["2790"]}})
    assert response.status_code == 200
    assert response.json()["data"]["recovered_text"] == "A"


@pytest.mark.parametrize("blocks", [[], ["3233"], ["not-a-number"]])
def test_decrypt_rejects_invalid_ciphertext(blocks):
    with pytest.raises(ValueError):
        rsa_decrypt("61", "53", "17", blocks)


def test_decrypt_rejects_values_that_are_not_utf8_bytes():
    ciphertext = str(pow(300, 17, 3233))
    with pytest.raises(ValueError, match="byte range"):
        rsa_decrypt("61", "53", "17", [ciphertext])


def test_arbitrary_precision_integer_arithmetic():
    p, q = "32416190071", "32416187567"
    result = rsa_demo(p, q, "65537", "Big integers")
    assert int(result["n"]) == int(p) * int(q)
    assert int(result["phi"]) == (int(p) - 1) * (int(q) - 1)
    assert result["matches"] is True


def test_api_rejects_missing_fields_and_invalid_primes():
    missing = client.post("/api/v1/algorithms/rsa/execute", json={"inputs": {"p": "61"}})
    invalid = client.post("/api/v1/algorithms/rsa/execute", json={"inputs": {"p": "21", "q": "53", "e": "17", "text": "A"}})
    assert missing.status_code == 422
    assert invalid.status_code == 422


def test_rsa_is_available_in_catalog():
    response = client.get("/api/v1/algorithms")
    rsa = next(item for item in response.json()["data"] if item["slug"] == "rsa")
    assert rsa["available"] is True
