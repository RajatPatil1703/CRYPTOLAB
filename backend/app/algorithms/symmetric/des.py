"""Educational single-block DES with permutation, substitution, and key schedule."""

import re
from typing import Iterable, Literal


PC1_TABLE = (
    57, 49, 41, 33, 25, 17, 9,
    1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27,
    19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29,
    21, 13, 5, 28, 20, 12, 4,
)

PC2_TABLE = (
    14, 17, 11, 24, 1, 5,
    3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8,
    16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32,
)

ROUND_SHIFT_SCHEDULE = (1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1)

IP_TABLE = (
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7,
)

IP_INVERSE_TABLE = (
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9, 49, 17, 57, 25,
)

EXPANSION_TABLE = (
    32, 1, 2, 3, 4, 5,
    4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1,
)

P_TABLE = (
    16, 7, 20, 21,
    29, 12, 28, 17,
    1, 15, 23, 26,
    5, 18, 31, 10,
    2, 8, 24, 14,
    32, 27, 3, 9,
    19, 13, 30, 6,
    22, 11, 4, 25,
)

S_BOXES = (
    (
        (14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7),
        (0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8),
        (4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0),
        (15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13),
    ),
    (
        (15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10),
        (3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5),
        (0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15),
        (13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9),
    ),
    (
        (10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8),
        (13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1),
        (13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7),
        (1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12),
    ),
    (
        (7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15),
        (13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9),
        (10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4),
        (3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14),
    ),
    (
        (2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9),
        (14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6),
        (4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14),
        (11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3),
    ),
    (
        (12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11),
        (10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8),
        (9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6),
        (4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13),
    ),
    (
        (4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1),
        (13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6),
        (1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2),
        (6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12),
    ),
    (
        (13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7),
        (1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2),
        (7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8),
        (2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11),
    ),
)

HEX_KEY_PATTERN = 16
KEY_BITS = 64
C_D_HALF_BITS = 28
PC2_BITS = 48
BLOCK_BITS = 64
HALF_BLOCK_BITS = 32
BLOCK_HEX_PATTERN = r"^[0-9a-fA-F]{16}$"
Operation = Literal["encrypt", "decrypt"]


def permute_bits(bits: str, permutation: Iterable[int]) -> str:
    """Apply a one-based bit-permutation table to a bit string."""
    if not isinstance(bits, str):
        raise ValueError("Bits must be provided as a string.")
    if not bits or any(bit not in "01" for bit in bits):
        raise ValueError("Bits must contain only '0' and '1'.")

    try:
        permutation = tuple(permutation)
    except TypeError:
        raise ValueError("Permutation must be an iterable of one-based positions.") from None
    invalid_positions = [
        position
        for position in permutation
        if not isinstance(position, int)
        or isinstance(position, bool)
        or position < 1
        or position > len(bits)
    ]
    if invalid_positions:
        raise ValueError("The permutation contains a position outside the input bit range.")

    return "".join(bits[position - 1] for position in permutation)


def _validate_binary_string(bits: str, length: int, field_name: str) -> str:
    if not isinstance(bits, str):
        raise ValueError(f"{field_name} must be a binary string.")
    if len(bits) != length:
        raise ValueError(f"{field_name} must contain exactly {length} binary bits.")
    if any(bit not in "01" for bit in bits):
        raise ValueError(f"{field_name} must contain only '0' and '1'.")
    return bits


def initial_permutation(bits: str) -> str:
    """Apply the DES Initial Permutation to an exactly 64-bit block."""
    validated = _validate_binary_string(bits, 64, "Initial Permutation input")
    return permute_bits(validated, IP_TABLE)


def inverse_initial_permutation(bits: str) -> str:
    """Apply the DES inverse Initial Permutation to an exactly 64-bit block."""
    validated = _validate_binary_string(bits, 64, "Inverse Initial Permutation input")
    return permute_bits(validated, IP_INVERSE_TABLE)


def expansion_permutation(right_half: str) -> str:
    """Expand an exactly 32-bit DES right half to 48 bits."""
    validated = _validate_binary_string(right_half, 32, "Expansion Permutation input")
    return permute_bits(validated, EXPANSION_TABLE)


def sbox_substitution(bits: str) -> str:
    """Substitute eight six-bit groups using the eight standard DES S-boxes."""
    validated = _validate_binary_string(bits, 48, "S-box input")
    substituted = []

    for sbox_index, sbox in enumerate(S_BOXES):
        group = validated[sbox_index * 6:(sbox_index + 1) * 6]
        row = int(group[0] + group[-1], 2)
        column = int(group[1:5], 2)
        substituted.append(format(sbox[row][column], "04b"))

    return "".join(substituted)


def p_permutation(bits: str) -> str:
    """Apply the DES P permutation to an exactly 32-bit value."""
    validated = _validate_binary_string(bits, 32, "P Permutation input")
    return permute_bits(validated, P_TABLE)


def hex_key_to_64_bits(hex_key: str) -> str:
    """Convert a 16-character hexadecimal DES key to exactly 64 binary digits."""
    if not isinstance(hex_key, str):
        raise ValueError("DES key must be a hexadecimal string.")
    if len(hex_key) != HEX_KEY_PATTERN:
        raise ValueError("DES key must contain exactly 16 hexadecimal characters.")
    if any(character not in "0123456789abcdefABCDEF" for character in hex_key):
        raise ValueError("DES key must contain only hexadecimal characters.")

    try:
        key_value = int(hex_key, 16)
    except ValueError:
        raise ValueError("DES key must contain only hexadecimal characters.") from None

    return format(key_value, f"0{KEY_BITS}b")


def pc1_process(hex_key: str) -> tuple[str, str]:
    """Return C0 and D0 after applying PC-1 to a 64-bit DES key."""
    key_bits = hex_key_to_64_bits(hex_key)
    pc1_result = permute_bits(key_bits, PC1_TABLE)
    if len(pc1_result) != C_D_HALF_BITS * 2:
        raise ValueError("PC-1 must produce exactly 56 bits.")
    return pc1_result[:C_D_HALF_BITS], pc1_result[C_D_HALF_BITS:]


def circular_left_shift(bits: str, amount: int) -> str:
    """Return a circular left shift of a bit string."""
    if not isinstance(bits, str) or not bits:
        raise ValueError("The bit string to shift must be a non-empty string.")
    if any(bit not in "01" for bit in bits):
        raise ValueError("The bit string to shift must contain only '0' and '1'.")
    if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
        raise ValueError("The shift amount must be a non-negative integer.")

    shift = amount % len(bits)
    return bits[shift:] + bits[:shift]


def generate_shifted_halves(hex_key: str) -> list[tuple[str, str]]:
    """Generate the C and D halves for all 16 DES rounds."""
    c_half, d_half = pc1_process(hex_key)
    shifted_halves = []

    for shift_count in ROUND_SHIFT_SCHEDULE:
        c_half = circular_left_shift(c_half, shift_count)
        d_half = circular_left_shift(d_half, shift_count)
        shifted_halves.append((c_half, d_half))

    return shifted_halves


def pc2_process(c_half: str, d_half: str) -> str:
    """Apply PC-2 to 28-bit C and D halves to produce a 48-bit round key."""
    if not isinstance(c_half, str) or len(c_half) != C_D_HALF_BITS:
        raise ValueError("C half must contain exactly 28 bits.")
    if not isinstance(d_half, str) or len(d_half) != C_D_HALF_BITS:
        raise ValueError("D half must contain exactly 28 bits.")
    if any(bit not in "01" for bit in c_half + d_half):
        raise ValueError("C and D halves must contain only '0' and '1'.")

    combined = c_half + d_half
    round_key = permute_bits(combined, PC2_TABLE)
    if len(round_key) != PC2_BITS:
        raise ValueError("PC-2 must produce exactly 48 bits.")
    return round_key


def generate_des_round_keys(hex_key: str) -> list[str]:
    """Generate the sixteen 48-bit DES subkeys as binary strings."""
    return [
        pc2_process(c_half, d_half)
        for c_half, d_half in generate_shifted_halves(hex_key)
    ]


def _validate_hex_block(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a hexadecimal string.")
    if not re.fullmatch(BLOCK_HEX_PATTERN, value):
        raise ValueError(f"{field_name} must contain exactly 16 hexadecimal characters.")
    return value


def _xor_bit_strings(left: str, right: str) -> str:
    if len(left) != len(right):
        raise ValueError("XOR inputs must have equal lengths.")
    return "".join(
        "0" if left_bit == right_bit else "1"
        for left_bit, right_bit in zip(left, right)
    )


def _feistel_components(right_half: str, round_key: str) -> tuple[str, str, str, str]:
    _validate_binary_string(right_half, HALF_BLOCK_BITS, "Feistel right half")
    _validate_binary_string(round_key, PC2_BITS, "DES round key")
    expanded = expansion_permutation(right_half)
    mixed = _xor_bit_strings(expanded, round_key)
    substituted = sbox_substitution(mixed)
    permuted = p_permutation(substituted)
    return expanded, mixed, substituted, permuted


def feistel_function(right_half: str, round_key: str) -> str:
    """Apply DES expansion, key XOR, S-box substitution, and P permutation."""
    return _feistel_components(right_half, round_key)[-1]


def _process_block(text: str, key: str, operation: Operation, show_steps: bool) -> dict:
    if operation not in ("encrypt", "decrypt"):
        raise ValueError("Operation must be 'encrypt' or 'decrypt'.")
    text = _validate_hex_block(text, "Input block")
    key = _validate_hex_block(key, "Key")

    block_bits = format(int(text, 16), f"0{BLOCK_BITS}b")
    round_keys = generate_des_round_keys(key)
    reverse_keys = operation == "decrypt"
    if reverse_keys:
        round_keys.reverse()

    permuted_block = initial_permutation(block_bits)
    left = permuted_block[:HALF_BLOCK_BITS]
    right = permuted_block[HALF_BLOCK_BITS:]
    execution_steps = [] if show_steps else None

    for round_index, round_key in enumerate(round_keys, start=1):
        previous_left = left
        previous_right = right
        if show_steps:
            expanded, mixed, substituted, function_output = _feistel_components(
                previous_right, round_key
            )
        else:
            function_output = feistel_function(previous_right, round_key)

        left = previous_right
        right = _xor_bit_strings(previous_left, function_output)

        if show_steps:
            execution_steps.append({
                "round": round_index,
                "round_key": round_key,
                "previous_left": previous_left,
                "previous_right": previous_right,
                "expansion_output": expanded,
                "xor_output": mixed,
                "sbox_output": substituted,
                "p_permutation_output": function_output,
                "new_left": left,
                "new_right": right,
            })

    swapped_block = right + left
    final_bits = inverse_initial_permutation(swapped_block)
    output_text = f"{int(final_bits, 2):0{BLOCK_BITS // 4}x}"

    result = {
        "operation": operation,
        "output_text": output_text,
        "execution_steps": execution_steps if show_steps else [],
        "educational_note": (
            "DES is obsolete for protecting sensitive data because its effective key "
            "length is only 56 bits. This implementation processes one block for education."
        ),
    }
    if show_steps:
        result.update({
            "input_text": text,
            "input_key": key,
            "round_key_order": "reverse" if reverse_keys else "forward",
            "initial_state": {
                "permuted_block": permuted_block,
                "left": permuted_block[:HALF_BLOCK_BITS],
                "right": permuted_block[HALF_BLOCK_BITS:],
            },
            "final_state": {
                "swapped_block": swapped_block,
                "inverse_permutation_result": final_bits,
                "output_text": output_text,
            },
        })
    return result


def des_encrypt(plaintext: str, key: str, show_steps: bool = False) -> dict:
    """Encrypt one 64-bit hexadecimal plaintext block."""
    return _process_block(plaintext, key, "encrypt", show_steps)


def des_decrypt(ciphertext: str, key: str, show_steps: bool = False) -> dict:
    """Decrypt one 64-bit hexadecimal ciphertext block."""
    return _process_block(ciphertext, key, "decrypt", show_steps)


def des_cipher(text: str, key: str, operation: Operation, show_steps: bool = False) -> dict:
    """Encrypt or decrypt one 64-bit hexadecimal block."""
    if operation == "encrypt":
        return des_encrypt(text, key, show_steps)
    if operation == "decrypt":
        return des_decrypt(text, key, show_steps)
    raise ValueError("Operation must be 'encrypt' or 'decrypt'.")
