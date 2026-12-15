from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)
DES_PATH = "/api/v1/algorithms/des/execute"
PLAINTEXT = "0123456789ABCDEF"
KEY = "133457799BBCDFF1"
CIPHERTEXT = "85E813540F0AB405"


def request_payload(operation="encrypt", text=PLAINTEXT, key=KEY, show_steps=False):
    return {
        "operation": operation,
        "inputs": {"text": text, "key": key},
        "options": {"show_steps": show_steps},
    }


def test_des_api_encrypts_with_standard_success_envelope():
    response = client.post(DES_PATH, json=request_payload())

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "success": True,
        "data": {
            "operation": "encrypt",
            "output_text": CIPHERTEXT.lower(),
            "execution_steps": [],
            "educational_note": (
                "DES is obsolete for protecting sensitive data because its effective key "
                "length is only 56 bits. This implementation processes one block for education."
            ),
        },
        "metadata": {"algorithm": "DES", "version": "1.0", "educational": True},
    }


def test_des_api_decrypts_known_ciphertext():
    response = client.post(
        DES_PATH,
        json=request_payload(operation="decrypt", text=CIPHERTEXT),
    )

    assert response.status_code == 200
    assert response.json()["data"]["output_text"] == PLAINTEXT.lower()


def test_des_api_encryption_trace_is_opt_in():
    response = client.post(
        DES_PATH,
        json=request_payload(show_steps=True),
    )

    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["execution_steps"]) == 16
    assert data["round_key_order"] == "forward"
    assert data["initial_state"]["left"] == "11001100000000001100110011111111"
    assert data["final_state"]["output_text"] == CIPHERTEXT.lower()


def test_des_api_omitted_options_default_to_no_trace():
    payload = request_payload()
    payload.pop("options")

    response = client.post(DES_PATH, json=payload)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["execution_steps"] == []
    assert "input_key" not in data
    assert "initial_state" not in data


def test_des_api_rejects_malformed_and_invalid_inputs_without_echoing_key():
    invalid_requests = [
        {"operation": "encrypt", "inputs": {"text": "bad", "key": KEY}},
        {"operation": "invalid", "inputs": {"text": PLAINTEXT, "key": KEY}},
        {"operation": "encrypt", "inputs": {"text": PLAINTEXT}},
        {"operation": "encrypt", "inputs": {"text": PLAINTEXT, "key": KEY, "extra": KEY}},
    ]

    for payload in invalid_requests:
        response = client.post(DES_PATH, json=payload)
        assert response.status_code == 422
        assert response.json()["success"] is False
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
        assert KEY not in response.text


def test_des_api_rejects_malformed_json_without_echoing_request_data():
    response = client.post(
        DES_PATH,
        content=f'{{"operation":"encrypt","key":"{KEY}",',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert KEY not in response.text


def test_des_is_registered_in_catalog_and_openapi():
    item = client.get("/api/v1/algorithms/des").json()["data"]
    assert item["available"] is True
    assert item["operations"] == ["encrypt", "decrypt"]

    schema = client.get("/openapi.json").json()
    route = schema["paths"][DES_PATH]["post"]
    assert route["requestBody"]["content"]["application/json"]["schema"]["$ref"].endswith(
        "/DESRequest"
    )
