import re
from functools import reduce
from operator import xor

import pytest
from fastapi.testclient import TestClient

from app.algorithms.symmetric.aes import (
    add_round_key,
    aes_cipher,
    block_to_state,
    expand_key,
    gf_multiply,
    inv_mix_columns,
    inv_shift_rows,
    inv_sub_bytes,
    mix_columns,
    rcon,
    rot_word,
    shift_rows,
    state_to_block,
    sub_bytes,
    sub_word,
    substitute_byte,
    xtime,
)
from app.main import app

client = TestClient(app)
AES_PATH = "/api/v1/algorithms/aes/execute"
STALLINGS = (
    "0123456789abcdeffedcba9876543210",
    "0f1571c947d9e8590cb7add6af7f6798",
    "ff0b844a0853bf7c6934ab4364148fb9",
)
NIST = (
    "00112233445566778899aabbccddeeff",
    "000102030405060708090a0b0c0d0e0f",
    "69c4e0d86a7b0430d8cdb78070b4c55a",
)

# Table 6.3 word column, preserving the truncated w35 as printed.
PRINTED_WORDS = """
    0f1571c9 47d9e859 0cb7add6 af7f6798
    dc9037b0 9b49dfe9 97fe723f 388115a7
    d2c96bb7 4980b45e de7ec661 e6ffd3c6
    c0afdf39 892f6b67 5751ad06 b1ae7ec0
    2c5c65f1 a5730e96 f222a390 438cdd50
    589d36eb fdee387d 0fcc9bed 4c4046bd
    71c74cc2 8c2974bf 83e5ef52 cfa5a9ef
    37149348 bb3de7f7 38d808a5 f77da14a
    48264520 f31ba2d7 cbc3aa72 3cbe0b3
    fd0d42cb 0e16e01c c5d54a6e f96b4156
    b48ef352 ba98134e 7f4d5920 86261876
""".split()

# Table 6.4. Each matrix is written across its displayed rows.
# Columns are round start, SubBytes, ShiftRows, MixColumns, and round key.
# Round 0 and round 10 omit unperformed transformations. The last row
# contains only the final state.
TABLE_6_4 = (
    ("0189fe7623abdc5445cdba3267ef9810", "0f470caf15d9b77f71e8ad67c959d698"),
    (
        "0ecef2d936726b2b34251755aeb64e88",
        "ab8b893505407ff1183ff0fce44e2fc4",
        "ab8b8935407ff105f0fc183fc4e44e2f",
        "b9945775e48e165147209a3fc5d6f53b",
        "dc9b97389049fe8137df7215b0e93fa7",
    ),
    (
        "650fc04d74c7e8d070ffe82a753fca9c",
        "4d76bae392c69b7051169be59d7574de",
        "4d76bae3c69b70929be55116de9d7574",
        "8e22db12b2f2dc92df80f7c12dc51e52",
        "d249dee6c9807eff6bb4c6d3b75e61c6",
    ),
    (
        "5c6b05f47b72a26db43431129a9b7f94",
        "4a7f6bbf21403a3c8d18c7c9b814d222",
        "4a7f6bbf403a3c21c7c98d1822b814d2",
        "b1c10bccbaf38b07f91f6ac31d19245c",
        "c08957b1af2f51aedf6bad7e396706c0",
    ),
    (
        "71485c7d15dcdaa92674c7bd247e229c",
        "a3524aff598657d3f792c67a36f393de",
        "a3524aff8657d359c67af792de36f393",
        "d411fe0f3b440673cbab623719b707ec",
        "2ca5f2435c73228c650ea3ddf1969050",
    ),
    (
        "f8b40c4c673724ffaea5c1eae82197bc",
        "418dfe29859a3616e40678879bfd8865",
        "418dfe299a3616857887e406659bfd88",
        "2a47c44883e818ba84182723eb100af3",
        "58fd0f4c9deecc4036389b46eb7dedbd",
    ),
    (
        "72bacb041e06d4fab220bc65006de74e",
        "40f41ff2726f482d37b7654d633c942f",
        "40f41ff26f482d72654d37b72f633c94",
        "7b05424a1ed020409483185294c443fb",
        "718c83cfc729e5a54c74efa9c2bf52ef",
    ),
    (
        "0a89c185d9f9c5e5d8f7f7fb567b1114",
        "67a778973599a6d96168680fb12182fa",
        "67a7789799a6d935680f6168fab12182",
        "ec1ac0800c5053c73bd700efb72272e0",
        "37bb38f7143dd87d93e708a148f7a54a",
    ),
    (
        "dba1f877186d8bbaa830084effd5d7aa",
        "b93241f5ad3c3df4c204302f16030eac",
        "b93241f53c3df4ad302fc204ac16030e",
        "b11a44173d2fecb60a6b2f429f68f3b1",
        "48f3cb3c261bc3be45a2aa0b20d77238",
    ),
    (
        "f9e98f2b1b342f084fc98549bfbf8189",
        "991e73f1af18153084dd973b08080ca7",
        "991e73f1181530af973b84dda708080c",
        "31303ac2ac718cc4466548eb6a1c3162",
        "fd0ec5f90d16d56b42e04a41cb1c6e56",
    ),
    (
        "cc3eff3ba16759af048502aaa1005f34",
        "4bb216e23285cb79f29777ac3263cf18",
        "4bb216e285cb793277acf297183263cf",
        "b4ba7f868e984d26f3135918524e2076",
    ),
    ("ff0869640b53341484bfab8f4a7c43b9",),
)


def as_rows(hex_rows):
    return tuple(bytes.fromhex(hex_rows[index:index + 8]) for index in range(0, 32, 8))


def as_row_hex(matrix):
    return "".join(value for row in matrix for value in row)


def as_block_hex(matrix):
    return "".join(value for column in zip(*matrix) for value in column)


def polynomial_product(a, b):
    product = reduce(xor, (a << bit for bit in range(8) if b & (1 << bit)), 0)
    while product.bit_length() > 8:
        product ^= 0x11B << (product.bit_length() - 9)
    return product


def test_gf_arithmetic():
    assert 0x57 ^ 0x83 == 0xD4
    assert xtime(0x6E) == 0xDC
    assert xtime(0x87) == 0x15
    assert gf_multiply(0x6E, 0x03) == 0xB2
    assert gf_multiply(0x95, 0x8A) == 1
    assert gf_multiply(0x57, 0x83) == 0xC1
    for coefficient in (0, 1, 2, 3, 9, 11, 13, 14):
        for value in range(256):
            assert gf_multiply(value, coefficient) == polynomial_product(value, coefficient)


def test_state_uses_column_major_block_mapping():
    block = bytes(range(16))
    state = block_to_state(block)
    assert state == as_rows("0004080c0105090d02060a0e03070b0f")
    assert state_to_block(state) == block


def test_forward_and_inverse_s_box_lookup():
    assert substitute_byte(0x95) == 0x2A
    assert substitute_byte(0x2A, inverse=True) == 0x95
    assert substitute_byte(0x95, inverse=True) == 0xAD
    for value in range(256):
        inverse = next((candidate for candidate in range(1, 256) if polynomial_product(value, candidate) == 1), 0)
        # Independently apply Equation 6.1 to the inverse's individual bits.
        affine = 0
        for bit in range(8):
            value_bit = (0x63 >> bit) & 1
            for offset in (0, 4, 5, 6, 7):
                value_bit ^= (inverse >> ((bit + offset) % 8)) & 1
            affine |= value_bit << bit
        assert substitute_byte(value) == affine
        assert substitute_byte(affine, inverse=True) == value


def test_sub_bytes_and_inverse():
    original = as_rows("ea04658583455d965c3398b0f02dadc5")
    substituted = as_rows("87f24d97ec6e4c904ac346e78cd895a6")
    assert sub_bytes(original) == substituted
    assert inv_sub_bytes(substituted) == original


def test_shift_rows_and_inverse():
    original = as_rows("87f24d97ec6e4c904ac346e78cd895a6")
    shifted = as_rows("87f24d976e4c90ec46e74ac3a68cd895")
    assert shift_rows(original) == shifted
    assert inv_shift_rows(shifted) == original


def test_mix_columns_and_inverse():
    original = as_rows("87f24d976e4c90ec46e74ac3a68cd895")
    mixed = as_rows("4740a34c37d4709f94e43a42eda5a6bc")
    trace = {}
    assert mix_columns(original, trace=trace) == mixed
    assert trace["products_by_column"][0][0] == ["15", "b2", "46", "a6"]
    assert inv_mix_columns(mixed) == original


def test_add_round_key_is_its_own_inverse():
    state = as_rows(TABLE_6_4[0][0])
    key = as_rows(TABLE_6_4[0][-1])
    added = as_rows(TABLE_6_4[1][0])
    assert add_round_key(state, key) == added
    assert add_round_key(added, key) == state


def test_rot_word_sub_word_and_rcon():
    word = bytes.fromhex("7f8d292f")
    rotated = bytes.fromhex("8d292f7f")
    assert rot_word(word) == rotated
    assert sub_word(rotated) == bytes.fromhex("5da515d2")
    assert [rcon(index).hex() for index in range(1, 11)] == [
        byte + "000000" for byte in "01 02 04 08 10 20 40 80 1b 36".split()
    ]


def test_all_stallings_key_words_and_table_6_3_discrepancies():
    trace = []
    words = expand_key(bytes.fromhex(STALLINGS[1]), trace=trace)
    expected = PRINTED_WORDS.copy()
    # The fourth column of Table 6.4's round 8 key supplies the missing digit.
    round_8_key = as_rows(TABLE_6_4[8][-1])
    w35 = bytes(row[3] for row in round_8_key)
    assert w35.hex()[:-1] == expected[35]
    expected[35] = w35.hex()
    assert [word.hex() for word in words] == expected
    assert len(b"".join(words)) == 176

    # The fourth byte of y3 and third byte of y7 disagree with Table 6.2.
    assert trace[12]["sub_word"] == ["16", "66", "b4", "8e"]
    assert trace[28]["sub_word"] == ["06", "d3", "df", "8a"]
    assert trace[12]["xor_operands"][1] == ["12", "66", "b4", "8e"]
    assert trace[28]["xor_operands"][1] == ["46", "d3", "df", "8a"]
    # The printed w35 formula cites w32. The recurrence uses w31.
    assert trace[35]["xor_operands"][0] == ["f7", "7d", "a1", "4a"]
    assert bytes(a ^ b for a, b in zip(words[34], words[32])) != w35


@pytest.fixture(scope="module")
def stallings_encryption():
    return aes_cipher(STALLINGS[0], STALLINGS[1], "encrypt", show_steps=True)


@pytest.mark.parametrize("number", range(11))
def test_stallings_table_6_4_round_states(stallings_encryption, number):
    trace = stallings_encryption["execution_steps"][number]
    assert trace["round"] == trace["round_key_index"] == number
    if number == 0:
        expected_order = ["add_round_key"]
    elif number == 10:
        expected_order = ["sub_bytes", "shift_rows", "add_round_key"]
    else:
        expected_order = ["sub_bytes", "shift_rows", "mix_columns", "add_round_key"]
    steps = trace["transformations"]
    assert [step["id"] for step in steps] == expected_order
    actual = [as_row_hex(trace["starting_state"])]
    actual.extend(as_row_hex(step["state"]) for step in steps[:-1])
    actual.append(as_row_hex(trace["round_key"]))
    assert tuple(actual) == TABLE_6_4[number]
    assert as_row_hex(steps[-1]["state"]) == TABLE_6_4[number + 1][0]


@pytest.mark.parametrize("vector", [STALLINGS, NIST], ids=["stallings", "nist"])
@pytest.mark.parametrize("operation", ["encrypt", "decrypt"])
def test_known_answer_in_both_directions(vector, operation):
    plaintext, key, ciphertext = vector
    text, expected = (plaintext, ciphertext) if operation == "encrypt" else (ciphertext, plaintext)
    for show_steps in (False, True):
        result = aes_cipher(text, key, operation, show_steps=show_steps)
        assert result["output_text"] == expected
        assert bool(result["execution_steps"]) is show_steps


def test_nist_appendix_c_selected_intermediate_values():
    data = aes_cipher(NIST[0], NIST[1], "encrypt", show_steps=True)
    first = data["execution_steps"][1]
    assert as_block_hex(first["starting_state"]) == "00102030405060708090a0b0c0d0e0f0"
    assert [as_block_hex(step["state"]) for step in first["transformations"]] == [
        "63cab7040953d051cd60e0e7ba70e18c",
        "6353e08c0960e104cd70b751bacad0e7",
        "5f72641557f5bc92f7be3b291db9f91a",
        "89d810e8855ace682d1843d8cb128fe4",
    ]
    assert as_block_hex(first["round_key"]) == "d6aa74fdd2af72fadaa678f1d6ab76fe"
    assert as_block_hex(data["key_expansion"]["round_keys"][10]) == "13111d7fe3944a17f307a78b4d2b30c5"

    inverse = aes_cipher(NIST[2], NIST[1], "decrypt", show_steps=True)["execution_steps"][1]
    assert as_block_hex(inverse["starting_state"]) == "7ad5fda789ef4e272bca100b3d9ff59f"
    assert as_block_hex(inverse["round_key"]) == "549932d1f08557681093ed9cbe2c974e"
    assert [as_block_hex(step["state"]) for step in inverse["transformations"]] == [
        "7a9f102789d5f50b2beffd9f3dca4ea7",
        "bd6e7c3df2b5779e0b61216e8b10b689",
        "e9f74eec023020f61bf2ccf2353c21c7",
        "54d990a16ba09ab596bbf40ea111702f",
    ]


def test_standard_inverse_reverses_every_forward_state(stallings_encryption):
    plaintext, key, ciphertext = STALLINGS
    trace = aes_cipher(ciphertext, key, "decrypt", show_steps=True)
    assert trace["key_expansion"] == stallings_encryption["key_expansion"]
    inverse = trace["execution_steps"]
    assert [round_step["round"] for round_step in inverse] == list(range(11))
    assert [round_step["round_key_index"] for round_step in inverse] == list(range(10, -1, -1))
    assert [step["id"] for step in inverse[0]["transformations"]] == ["add_round_key"]
    assert as_row_hex(inverse[0]["transformations"][0]["state"]) == TABLE_6_4[10][2]
    for number in range(1, 11):
        transforms = inverse[number]["transformations"]
        forward_number = 11 - number
        expected = [
            ("inv_shift_rows", TABLE_6_4[forward_number][1]),
            ("inv_sub_bytes", TABLE_6_4[forward_number][0]),
        ]
        if number < 10:
            expected.extend([
                ("add_round_key", TABLE_6_4[forward_number - 1][3]),
                ("inv_mix_columns", TABLE_6_4[forward_number - 1][2]),
            ])
        else:
            expected.append(("add_round_key", TABLE_6_4[0][0]))
        assert [(step["id"], as_row_hex(step["state"])) for step in transforms] == expected
    assert trace["output_text"] == plaintext


def test_trace_operands_reproduce_reported_outputs(stallings_encryption):
    data = stallings_encryption
    initial = data["initial_state"]
    assert "".join(initial["input_bytes"]) == STALLINGS[0]
    assert "".join(initial["input_key"]) == STALLINGS[1]
    assert as_block_hex(initial["state"]) == STALLINGS[0]
    assert as_block_hex(initial["key_state"]) == STALLINGS[1]
    schedule = data["key_expansion"]
    words = schedule["words"]
    assert [word["word_index"] for word in words] == list(range(44))
    for index, word in enumerate(words[4:], start=4):
        left, right = word["xor_operands"]
        assert word["previous_word"] == words[index - 1]["word"]
        assert left == words[index - 4]["word"]
        assert [f"{int(a, 16) ^ int(b, 16):02x}" for a, b in zip(left, right)] == word["word"]
        if index % 4 == 0:
            assert word["rot_word"] == word["previous_word"][1:] + word["previous_word"][:1]
            assert [f"{int(a, 16) ^ int(b, 16):02x}" for a, b in zip(word["sub_word"], word["rcon"])] == right
        else:
            assert not {"rot_word", "sub_word", "rcon"} & word.keys()
            assert right == word["previous_word"]
    for round_step in data["execution_steps"]:
        assert round_step["round_key"] == schedule["round_keys"][round_step["round_key_index"]]
        for step in round_step["transformations"]:
            assert step["explanation"]
            assert all(len(row) == 4 and all(re.fullmatch("[0-9a-f]{2}", cell) for cell in row) for row in step["state"])
            assert len(step["state"]) == 4
            if step["id"] == "mix_columns":
                for column, products in enumerate(step["products_by_column"]):
                    for row, terms in enumerate(products):
                        assert reduce(xor, (int(term, 16) for term in terms)) == int(step["state"][row][column], 16)


def request_payload():
    return {"operation": "encrypt", "inputs": {"text": STALLINGS[0], "key": STALLINGS[1]}}


def test_aes_api_accepts_uppercase_and_returns_opt_in_trace(stallings_encryption):
    payload = request_payload()
    payload["inputs"] = {field: value.upper() for field, value in payload["inputs"].items()}
    payload["options"] = {"show_steps": True}
    response = client.post(AES_PATH, json=payload)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "success": True,
        "data": stallings_encryption,
        "metadata": {"algorithm": "AES-128", "version": "1.0", "educational": True},
    }


@pytest.mark.parametrize("options", [None, {}, {"show_steps": False}], ids=["omitted", "empty", "false"])
def test_aes_api_decrypts_without_disclosing_trace(options):
    plaintext, key, ciphertext = NIST
    payload = {"operation": "decrypt", "inputs": {"text": ciphertext, "key": key}}
    if options is not None:
        payload["options"] = options
    response = client.post(AES_PATH, json=payload)
    assert response.status_code == 200
    data = response.json()["data"]
    assert set(data) == {"operation", "output_text", "educational_note", "execution_steps"}
    assert data["output_text"] == plaintext
    assert data["execution_steps"] == []
    assert key not in response.text


@pytest.mark.parametrize("field, value, error_type", [
    ("text", "", "string_too_short"),
    ("text", "ab" * 32, "string_too_long"),
    ("text", "g" * 32, "string_pattern_mismatch"),
    ("text", "0" * 31 + "\n", "string_pattern_mismatch"),
    ("text", "0x" + "00" * 15, "string_pattern_mismatch"),
    ("key", "00" * 15, "string_too_short"),
    ("key", "00" * 24, "string_too_long"),
    ("key", "z" * 32, "string_pattern_mismatch"),
    ("key", 1234, "string_type"),
])
def test_aes_api_rejects_invalid_hex_blocks(field, value, error_type):
    payload = request_payload()
    payload["inputs"][field] = value
    response = client.post(AES_PATH, json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "VALIDATION_ERROR"
    detail, = body["error"]["details"]
    assert set(detail) == {"loc", "msg", "type"}
    assert detail["loc"] == ["body", "inputs", field]
    assert detail["type"] == error_type


@pytest.mark.parametrize("change, error_type", [
    ({"operation": "rotate"}, "literal_error"),
    ({"inputs": {}}, "missing"),
    ({"inputs": None}, "model_attributes_type"),
    ({"options": None}, "model_attributes_type"),
    ({"options": {"show_steps": "true"}}, "bool_type"),
    ({"options": {"show_steps": 1}}, "bool_type"),
    ({"options": {"mode": "CBC"}}, "extra_forbidden"),
])
def test_aes_api_validation_errors(change, error_type):
    payload = request_payload() | change
    response = client.post(AES_PATH, json=payload)
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert all(detail["type"] == error_type for detail in error["details"])
    assert STALLINGS[1] not in response.text


def test_aes_api_validation_does_not_echo_request_data():
    key = STALLINGS[1]
    payload = request_payload()
    payload["inputs"][key] = STALLINGS[0]
    invalid = client.post(AES_PATH, json=payload)
    malformed = client.post(
        AES_PATH, content=f'{{"key":"{key}",', headers={"Content-Type": "application/json"},
    )
    for response in (invalid, malformed):
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
        assert key not in response.text
        assert STALLINGS[0] not in response.text


def test_aes_is_available_in_catalog_and_openapi():
    item = client.get("/api/v1/algorithms/aes").json()["data"]
    assert item["available"] is True
    assert item["operations"] == ["encrypt", "decrypt"]
    schema = client.get("/openapi.json").json()
    route = schema["paths"][AES_PATH]["post"]
    assert route["requestBody"]["content"]["application/json"]["schema"]["$ref"].endswith("/AESRequest")
    assert route["responses"]["422"]["content"]["application/json"]["schema"]["$ref"].endswith("/ErrorResponse")
    assert client.get("/docs").status_code == 200
