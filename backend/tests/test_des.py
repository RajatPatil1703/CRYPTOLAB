import pytest

from app.algorithms.symmetric.des import (
    circular_left_shift,
    des_cipher,
    des_decrypt,
    des_encrypt,
    expansion_permutation,
    feistel_function,
    generate_des_round_keys,
    generate_shifted_halves,
    hex_key_to_64_bits,
    initial_permutation,
    inverse_initial_permutation,
    p_permutation,
    pc1_process,
    pc2_process,
    permute_bits,
    sbox_substitution,
)


def test_hex_key_to_64_bits_accepts_standard_key():
    assert hex_key_to_64_bits("133457799BBCDFF1") == (
        "0001001100110100010101110111100110011011101111001101111111110001"
    )


def test_hex_key_to_64_bits_preserves_leading_zeroes():
    assert hex_key_to_64_bits("0000000000000001").startswith("000")
    assert len(hex_key_to_64_bits("0000000000000001")) == 64
    assert hex_key_to_64_bits("0000000000000001").endswith("1")


@pytest.mark.parametrize("key", ["123", "133457799BBCDFFF0EXTRA"])
def test_hex_key_to_64_bits_rejects_invalid_length(key):
    with pytest.raises(ValueError, match="exactly 16 hexadecimal characters"):
        hex_key_to_64_bits(key)


@pytest.mark.parametrize("key", [
    "133457799BBCDFF_",
    "133457799BBCD_FF1",
    "133457799BBCDFFG",
    "133457799BBCDF-F",
])
def test_hex_key_to_64_bits_rejects_invalid_hex_characters(key):
    with pytest.raises(ValueError, match="hexadecimal"):
        hex_key_to_64_bits(key)


@pytest.mark.parametrize("key", [None, 123, [], b"133457799BBCDFF1"])
def test_hex_key_to_64_bits_rejects_non_string_input(key):
    with pytest.raises(ValueError, match="hexadecimal string"):
        hex_key_to_64_bits(key)


def test_permute_bits_with_small_known_example():
    assert permute_bits("1011", (1, 3, 2)) == "110"


@pytest.mark.parametrize("bits", ["", "10201", "AB01", None])
def test_permute_bits_rejects_invalid_bit_strings(bits):
    with pytest.raises(ValueError):
        permute_bits(bits, (1, 2))


@pytest.mark.parametrize("permutation", [(0,), (6,), (-1,), (True,)])
def test_permute_bits_rejects_invalid_permutation_positions(permutation):
    with pytest.raises(ValueError, match="outside the input bit range"):
        permute_bits("10101", permutation)


def test_permute_bits_rejects_non_iterable_permutation_input():
    with pytest.raises(ValueError, match="Permutation must be an iterable"):
        permute_bits("10101", 123)


def test_pc1_process_matches_standard_key():
    c0, d0 = pc1_process("133457799BBCDFF1")

    assert c0 == "1111000011001100101010101111"
    assert d0 == "0101010101100110011110001111"
    assert len(c0) == 28
    assert len(d0) == 28


def test_c1_and_d1_match_standard_key():
    c1, d1 = generate_shifted_halves("133457799BBCDFF1")[0]

    assert c1 == "1110000110011001010101011111"
    assert d1 == "1010101011001100111100011110"


def test_circular_left_shift_one_bit():
    assert circular_left_shift("10110", 1) == "01101"


def test_circular_left_shift_two_bits():
    assert circular_left_shift("10110", 2) == "11010"


def test_circular_left_shift_equal_to_string_length():
    assert circular_left_shift("10110", 5) == "10110"


def test_circular_left_shift_greater_than_string_length():
    assert circular_left_shift("10110", 7) == "11010"


@pytest.mark.parametrize(
    ("bits", "amount"),
    [
        ("", 1),
        ("10201", 1),
        (None, 1),
        ("10101", -1),
        ("10101", True),
    ],
)
def test_circular_left_shift_rejects_invalid_input(bits, amount):
    with pytest.raises(ValueError):
        circular_left_shift(bits, amount)


def test_generate_shifted_halves_returns_all_rounds():
    halves = generate_shifted_halves("133457799BBCDFF1")

    assert len(halves) == 16
    assert all(len(c_half) == 28 for c_half, d_half in halves)
    assert all(len(d_half) == 28 for c_half, d_half in halves)


def test_pc2_process_returns_48_bits():
    c1, d1 = generate_shifted_halves("133457799BBCDFF1")[0]

    round_key = pc2_process(c1, d1)

    assert len(round_key) == 48
    assert f"{int(round_key, 2):012X}" == "1B02EFFC7072"


@pytest.mark.parametrize(
    ("c_half", "d_half"),
    [
        ("0" * 27, "0" * 28),
        ("0" * 28, "0" * 27),
        ("0" * 29, "0" * 28),
        ("0" * 28, "0" * 29),
        ("1" * 27 + "x", "0" * 28),
        ("0" * 28, "1" * 27 + "x"),
    ],
)
def test_pc2_process_rejects_invalid_halves(c_half, d_half):
    with pytest.raises(ValueError):
        pc2_process(c_half, d_half)


def test_generate_des_round_keys_returns_16_keys():
    round_keys = generate_des_round_keys("133457799BBCDFF1")

    assert len(round_keys) == 16


def test_generate_des_round_keys_returns_48_bit_keys():
    round_keys = generate_des_round_keys("133457799BBCDFF1")

    assert all(len(round_key) == 48 for round_key in round_keys)


def test_generate_des_round_keys_matches_k1():
    round_keys = generate_des_round_keys("133457799BBCDFF1")

    assert f"{int(round_keys[0], 2):012X}" == "1B02EFFC7072"


def test_generate_des_round_keys_matches_k16():
    round_keys = generate_des_round_keys("133457799BBCDFF1")

    assert f"{int(round_keys[15], 2):012X}" == "CB3D8B0E17F5"


def test_initial_permutation_matches_standard_example():
    plaintext = format(0x0123456789ABCDEF, "064b")

    assert initial_permutation(plaintext) == (
        "11001100000000001100110011111111"
        "11110000101010101111000010101010"
    )
    assert format(int(initial_permutation(plaintext), 2), "016X") == "CC00CCFFF0AAF0AA"


def test_initial_permutation_returns_64_bits():
    assert len(initial_permutation("0" * 64)) == 64


@pytest.mark.parametrize(
    "bits",
    [None, 123, "0" * 63, "0" * 65, "0" * 63 + "x"],
)
def test_initial_permutation_rejects_invalid_input(bits):
    with pytest.raises(ValueError):
        initial_permutation(bits)


def test_inverse_initial_permutation_matches_standard_example():
    permuted = (
        "11001100000000001100110011111111"
        "11110000101010101111000010101010"
    )

    assert inverse_initial_permutation(permuted) == format(
        0x0123456789ABCDEF,
        "064b",
    )
    assert format(int(inverse_initial_permutation(permuted), 2), "016X") == "0123456789ABCDEF"


def test_inverse_initial_permutation_round_trips_ip():
    plaintext = format(0x0123456789ABCDEF, "064b")

    assert inverse_initial_permutation(initial_permutation(plaintext)) == plaintext


@pytest.mark.parametrize(
    "bits",
    [None, 123, "0" * 63, "0" * 65, "0" * 63 + "x"],
)
def test_inverse_initial_permutation_rejects_invalid_input(bits):
    with pytest.raises(ValueError):
        inverse_initial_permutation(bits)


def test_expansion_permutation_matches_known_output():
    right_half = format(0x12345678, "032b")

    assert expansion_permutation(right_half) == (
        "000010100100000110101000001010"
        "101100001111110000"
    )
    assert format(int(expansion_permutation(right_half), 2), "012X") == "0A41A82AC3F0"


@pytest.mark.parametrize(
    "bits",
    [None, 123, "0" * 31, "0" * 33, "0" * 31 + "x"],
)
def test_expansion_permutation_rejects_invalid_input(bits):
    with pytest.raises(ValueError):
        expansion_permutation(bits)


@pytest.mark.parametrize(
    ("sbox_number", "group"),
    [
        (1, "011111"),
        (2, "100000"),
        (3, "101010"),
        (4, "010101"),
        (5, "111111"),
        (6, "100001"),
        (7, "000100"),
        (8, "110011"),
    ],
)
def test_each_sbox_accepts_independent_row_and_column_vectors(sbox_number, group):
    groups = ["000000"] * 8
    groups[sbox_number - 1] = group

    expected = {
        1: "1000",
        2: "0000",
        3: "1111",
        4: "0010",
        5: "0011",
        6: "0100",
        7: "0010",
        8: "1100",
    }
    result = sbox_substitution("".join(groups))

    assert result[(sbox_number - 1) * 4:sbox_number * 4] == expected[sbox_number]


def test_sbox_substitution_matches_complete_zero_input_output():
    assert sbox_substitution("000000" * 8) == (
        "11101111101001110010110001001101"
    )
    assert len(sbox_substitution("000000" * 8)) == 32


@pytest.mark.parametrize(
    "bits",
    [None, 123, "0" * 47, "0" * 49, "0" * 47 + "x"],
)
def test_sbox_substitution_rejects_invalid_input(bits):
    with pytest.raises(ValueError):
        sbox_substitution(bits)


def test_p_permutation_matches_known_output():
    sbox_output = "11101111101001110010110001001101"

    assert p_permutation(sbox_output) == (
        "11011000110110001101101110111100"
    )
    assert format(int(p_permutation(sbox_output), 2), "08X") == "D8D8DBBC"


@pytest.mark.parametrize(
    "bits",
    [None, 123, "0" * 31, "0" * 33, "0" * 31 + "x"],
)
def test_p_permutation_rejects_invalid_input(bits):
    with pytest.raises(ValueError):
        p_permutation(bits)


@pytest.mark.parametrize(
    ("right_half", "round_key"),
    [
        (
            format(0xF0AAF0AA, "032b"),
            format(0x1B02EFFC7072, "048b"),
        ),
    ],
)
def test_feistel_function_matches_classic_des_first_round(right_half, round_key):
    assert feistel_function(right_half, round_key) == format(0x234AA9BB, "032b")


@pytest.mark.parametrize(
    ("right_half", "round_key"),
    [
        ("0" * 31, "0" * 48),
        ("0" * 33, "0" * 48),
        ("0" * 32 + "x", "0" * 48),
        ("0" * 32, "0" * 47),
        ("0" * 32, "0" * 49),
        ("0" * 32, "0" * 47 + "x"),
        (None, "0" * 48),
        ("0" * 32, None),
    ],
)
def test_feistel_function_rejects_invalid_inputs(right_half, round_key):
    with pytest.raises(ValueError):
        feistel_function(right_half, round_key)


@pytest.mark.parametrize(
    ("plaintext", "key", "ciphertext"),
    [
        ("0123456789ABCDEF", "133457799BBCDFF1", "85E813540F0AB405"),
        ("02468ACEECA86420", "0F1571C947D9E859", "DA02CE3A89ECAC3B"),
    ],
)
def test_des_encrypt_matches_known_answer_vectors(plaintext, key, ciphertext):
    assert des_encrypt(plaintext, key)["output_text"] == ciphertext.lower()


@pytest.mark.parametrize(
    ("plaintext", "key", "ciphertext"),
    [
        ("0123456789ABCDEF", "133457799BBCDFF1", "85E813540F0AB405"),
        ("02468ACEECA86420", "0F1571C947D9E859", "DA02CE3A89ECAC3B"),
    ],
)
def test_des_decrypt_matches_known_answer_vectors(plaintext, key, ciphertext):
    assert des_decrypt(ciphertext, key)["output_text"] == plaintext.lower()


def test_des_encrypt_and_decrypt_round_trip():
    plaintext = "0123456789ABCDEF"
    key = "133457799BBCDFF1"

    encrypted = des_cipher(plaintext, key, "encrypt")
    decrypted = des_cipher(encrypted["output_text"], key, "decrypt")

    assert encrypted["output_text"] == "85e813540f0ab405"
    assert decrypted["output_text"] == plaintext.lower()


def test_des_decryption_trace_uses_round_keys_in_reverse_order():
    keys = generate_des_round_keys("133457799BBCDFF1")
    trace = des_decrypt("85E813540F0AB405", "133457799BBCDFF1", show_steps=True)

    assert trace["round_key_order"] == "reverse"
    assert len(trace["execution_steps"]) == 16
    assert trace["execution_steps"][0]["round_key"] == keys[-1]
    assert trace["execution_steps"][-1]["round_key"] == keys[0]


def test_des_encryption_trace_contains_all_round_intermediates():
    trace = des_encrypt("0123456789ABCDEF", "133457799BBCDFF1", show_steps=True)

    assert trace["round_key_order"] == "forward"
    assert trace["input_text"] == "0123456789ABCDEF"
    assert trace["input_key"] == "133457799BBCDFF1"
    assert trace["initial_state"] == {
        "permuted_block": format(0xCC00CCFFF0AAF0AA, "064b"),
        "left": format(0xCC00CCFF, "032b"),
        "right": format(0xF0AAF0AA, "032b"),
    }
    assert len(trace["execution_steps"]) == 16

    first_round = trace["execution_steps"][0]
    assert first_round == {
        "round": 1,
        "round_key": format(0x1B02EFFC7072, "048b"),
        "previous_left": format(0xCC00CCFF, "032b"),
        "previous_right": format(0xF0AAF0AA, "032b"),
        "expansion_output": "011110100001010101010101011110100001010101010101",
        "xor_output": "011000010001011110111010100001100110010100100111",
        "sbox_output": "01011100100000101011010110010111",
        "p_permutation_output": format(0x234AA9BB, "032b"),
        "new_left": format(0xF0AAF0AA, "032b"),
        "new_right": format(0xEF4A6544, "032b"),
    }
    assert trace["final_state"] == {
        "swapped_block": format(0x0A4CD99543423234, "064b"),
        "inverse_permutation_result": format(0x85E813540F0AB405, "064b"),
        "output_text": "85e813540f0ab405",
    }


def test_des_without_trace_returns_no_intermediate_round_data():
    result = des_encrypt("0123456789ABCDEF", "133457799BBCDFF1")

    assert result["output_text"] == "85e813540f0ab405"
    assert result["execution_steps"] == []
    assert "initial_state" not in result
    assert "input_key" not in result


@pytest.mark.parametrize(
    ("text", "key", "operation"),
    [
        ("0123456789ABCDE", "133457799BBCDFF1", "encrypt"),
        ("0123456789ABCDEFF", "133457799BBCDFF1", "encrypt"),
        ("0123456789ABCDEG", "133457799BBCDFF1", "encrypt"),
        ("0123456789ABCDEF", "133457799BBCDFF", "encrypt"),
        ("0123456789ABCDEF", "133457799BBCDFF11", "encrypt"),
        ("0123456789ABCDEF", "133457799BBCDFFG", "encrypt"),
        (None, "133457799BBCDFF1", "encrypt"),
        ("0123456789ABCDEF", None, "encrypt"),
        ("0123456789ABCDEF", "133457799BBCDFF1", "invalid"),
    ],
)
def test_des_cipher_rejects_invalid_inputs(text, key, operation):
    with pytest.raises(ValueError):
        des_cipher(text, key, operation)
