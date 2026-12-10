"""Educational AES-128 block cipher, following Stallings Chapter 6."""

import re
from functools import reduce
from operator import xor
from typing import Literal

BLOCK_BYTES = 16
ROUNDS = 10
BLOCK_HEX_PATTERN = r"^[0-9a-fA-F]{32}$"
Operation = Literal["encrypt", "decrypt"]
State = tuple[bytes, ...]

# Each row corresponds to a high nibble; the low nibble selects its column.
S_BOX = tuple(bytes.fromhex(row) for row in (
    "637c777bf26b6fc53001672bfed7ab76",
    "ca82c97dfa5947f0add4a2af9ca472c0",
    "b7fd9326363ff7cc34a5e5f171d83115",
    "04c723c31896059a071280e2eb27b275",
    "09832c1a1b6e5aa0523bd6b329e32f84",
    "53d100ed20fcb15b6acbbe394a4c58cf",
    "d0efaafb434d338545f9027f503c9fa8",
    "51a3408f929d38f5bcb6da2110fff3d2",
    "cd0c13ec5f974417c4a77e3d645d1973",
    "60814fdc222a908846eeb814de5e0bdb",
    "e0323a0a4906245cc2d3ac629195e479",
    "e7c8376d8dd54ea96c56f4ea657aae08",
    "ba78252e1ca6b4c6e8dd741f4bbd8b8a",
    "703eb5664803f60e613557b986c11d9e",
    "e1f8981169d98e949b1e87e9ce5528df",
    "8ca1890dbfe6426841992d0fb054bb16",
))


def _invert_s_box(table: tuple[bytes, ...]) -> tuple[bytes, ...]:
    inverse = bytearray(256)
    for original, replacement in enumerate(b"".join(table)):
        inverse[replacement] = original
    return tuple(bytes(inverse[index:index + 16]) for index in range(0, 256, 16))


INV_S_BOX = _invert_s_box(S_BOX)
MIX_MATRIX = (
    (0x02, 0x03, 0x01, 0x01),
    (0x01, 0x02, 0x03, 0x01),
    (0x01, 0x01, 0x02, 0x03),
    (0x03, 0x01, 0x01, 0x02),
)
INV_MIX_MATRIX = (
    (0x0E, 0x0B, 0x0D, 0x09),
    (0x09, 0x0E, 0x0B, 0x0D),
    (0x0D, 0x09, 0x0E, 0x0B),
    (0x0B, 0x0D, 0x09, 0x0E),
)
EXPLANATIONS = {
    "sub_bytes": "Replace each byte using its high nibble as the S-box row and its low nibble as the column.",
    "shift_rows": "Rotate each row left by its zero-based row index.",
    "mix_columns": "Multiply each column by the forward matrix in GF(2^8) and XOR the products for each output byte.",
    "add_round_key": "XOR each state byte with the corresponding byte of the round key.",
    "inv_shift_rows": "Rotate each row right by its zero-based row index.",
    "inv_sub_bytes": "Replace each byte using the inverse S-box, indexed by its high and low nibbles.",
    "inv_mix_columns": "Multiply each column by the inverse matrix in GF(2^8) and XOR the products for each output byte.",
}


def xtime(value: int) -> int:
    """Multiply the binary polynomial encoded by a byte by x in GF(2^8)."""
    # A set high bit creates x^8. After dropping it, XOR the low part of 0x11B.
    shifted = (value << 1) & 0xFF
    return shifted ^ 0x1B if value & 0x80 else shifted


def gf_multiply(value: int, multiplier: int) -> int:
    """XOR the shifted polynomial terms selected by the multiplier's bits."""
    product = 0
    while multiplier:
        if multiplier & 1:
            product ^= value
        value = xtime(value)
        multiplier >>= 1
    return product


def block_to_state(block: bytes) -> State:
    """Put consecutive groups of four source bytes into state columns."""
    if len(block) != BLOCK_BYTES:
        raise ValueError("An AES-128 block must contain exactly 16 bytes.")
    return tuple(block[row::4] for row in range(4))


def state_to_block(state: State) -> bytes:
    return b"".join(bytes(column) for column in zip(*state))


def substitute_byte(value: int, *, inverse: bool = False) -> int:
    table = INV_S_BOX if inverse else S_BOX
    return table[value >> 4][value & 0x0F]


def sub_bytes(state: State) -> State:
    return tuple(bytes(substitute_byte(value) for value in row) for row in state)


def inv_sub_bytes(state: State) -> State:
    return tuple(bytes(substitute_byte(value, inverse=True) for value in row) for row in state)


def shift_rows(state: State) -> State:
    return tuple(row[index:] + row[:index] for index, row in enumerate(state))


def inv_shift_rows(state: State) -> State:
    return tuple(row[-index:] + row[:-index] for index, row in enumerate(state))


def _mix_columns(state: State, matrix: tuple[tuple[int, ...], ...], trace: dict | None) -> State:
    columns = []
    products_by_column = []
    for column in zip(*state):
        products = [
            bytes(gf_multiply(value, factor) for value, factor in zip(column, coefficients))
            for coefficients in matrix
        ]
        columns.append(bytes(reduce(xor, terms) for terms in products))
        if trace is not None:
            products_by_column.append([_hex_bytes(terms) for terms in products])
    if trace is not None:
        trace["matrix"] = [_hex_bytes(row) for row in matrix]
        trace["products_by_column"] = products_by_column
    return tuple(bytes(row) for row in zip(*columns))


def mix_columns(state: State, *, trace: dict | None = None) -> State:
    return _mix_columns(state, MIX_MATRIX, trace)


def inv_mix_columns(state: State, *, trace: dict | None = None) -> State:
    return _mix_columns(state, INV_MIX_MATRIX, trace)


def _xor_bytes(left: bytes, right: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(left, right, strict=True))


def add_round_key(state: State, round_key: State) -> State:
    return tuple(_xor_bytes(row, key_row) for row, key_row in zip(state, round_key, strict=True))


def rot_word(word: bytes) -> bytes:
    return word[1:] + word[:1]


def sub_word(word: bytes) -> bytes:
    return bytes(substitute_byte(value) for value in word)


def rcon(round_index: int) -> bytes:
    if not 1 <= round_index <= ROUNDS:
        raise ValueError("An AES-128 round constant index must be between 1 and 10.")
    value = 0x01
    for _ in range(1, round_index):
        value = xtime(value)
    return bytes((value, 0, 0, 0))


def _hex_bytes(values: bytes | tuple[int, ...]) -> list[str]:
    return [f"{value:02x}" for value in values]


def _hex_state(state: State) -> list[list[str]]:
    return [_hex_bytes(row) for row in state]


def expand_key(key: bytes, *, trace: list[dict] | None = None) -> list[bytes]:
    """Expand the original key into 44 words, in specification order."""
    if len(key) != BLOCK_BYTES:
        raise ValueError("An AES-128 key must contain exactly 16 bytes.")
    words = [key[index:index + 4] for index in range(0, BLOCK_BYTES, 4)]
    if trace is not None:
        trace.extend({"word_index": index, "word": _hex_bytes(word)} for index, word in enumerate(words))

    for index in range(4, 4 * (ROUNDS + 1)):
        previous = words[index - 1]
        left = words[index - 4]
        right = previous
        details = {}
        if index % 4 == 0:
            rotated = rot_word(previous)
            substituted = sub_word(rotated)
            constant = rcon(index // 4)
            right = _xor_bytes(substituted, constant)
            if trace is not None:
                details = {
                    "rot_word": _hex_bytes(rotated),
                    "sub_word": _hex_bytes(substituted),
                    "rcon": _hex_bytes(constant),
                }
        word = _xor_bytes(left, right)
        words.append(word)
        if trace is not None:
            trace.append({
                "word_index": index,
                "previous_word": _hex_bytes(previous),
                **details,
                "xor_operands": [_hex_bytes(left), _hex_bytes(right)],
                "word": _hex_bytes(word),
            })
    return words


def _record(steps: list[dict] | None, step_id: str, state: State, details: dict | None = None) -> State:
    if steps is not None:
        steps.append({
            "id": step_id,
            "explanation": EXPLANATIONS[step_id],
            "state": _hex_state(state),
            **(details or {}),
        })
    return state


def _run_round(state: State, key: State, number: int, decrypt: bool, steps: list[dict] | None) -> State:
    if number == 0:
        return _record(steps, "add_round_key", add_round_key(state, key))

    mix_details = {} if steps is not None else None
    if decrypt:
        state = _record(steps, "inv_shift_rows", inv_shift_rows(state))
        state = _record(steps, "inv_sub_bytes", inv_sub_bytes(state))
        state = _record(steps, "add_round_key", add_round_key(state, key))
        if number < ROUNDS:
            state = _record(steps, "inv_mix_columns", inv_mix_columns(state, trace=mix_details), mix_details)
        return state

    state = _record(steps, "sub_bytes", sub_bytes(state))
    state = _record(steps, "shift_rows", shift_rows(state))
    if number < ROUNDS:
        state = _record(steps, "mix_columns", mix_columns(state, trace=mix_details), mix_details)
    return _record(steps, "add_round_key", add_round_key(state, key))


def _parse_hex_block(value: str, field: str) -> bytes:
    if not isinstance(value, str) or not re.fullmatch(BLOCK_HEX_PATTERN, value):
        raise ValueError(f"{field} must be exactly 32 hexadecimal digits (16 bytes).")
    return bytes.fromhex(value)


def aes_cipher(text: str, key: str, operation: Operation, show_steps: bool = False) -> dict:
    """Execute one AES-128 block and optionally capture textbook-order traces."""
    if operation not in ("encrypt", "decrypt"):
        raise ValueError("Operation must be encrypt or decrypt.")
    block = _parse_hex_block(text, "Input block")
    key_bytes = _parse_hex_block(key, "Key")
    state = block_to_state(block)
    word_steps = [] if show_steps else None
    words = expand_key(key_bytes, trace=word_steps)
    round_keys = [block_to_state(b"".join(words[index:index + 4])) for index in range(0, len(words), 4)]
    decrypt = operation == "decrypt"
    rounds = []
    result = {
        "operation": operation,
        "execution_steps": rounds,
        "educational_note": "Single-block AES-128 for teaching. Use a maintained library and authenticated encryption for real data.",
    }
    if show_steps:
        result["initial_state"] = {
            "input_bytes": _hex_bytes(block),
            "state": _hex_state(state),
            "input_key": _hex_bytes(key_bytes),
            "key_state": _hex_state(round_keys[0]),
        }
        result["key_expansion"] = {
            "words": word_steps,
            "round_keys": [_hex_state(round_key) for round_key in round_keys],
        }

    for number in range(ROUNDS + 1):
        key_index = ROUNDS - number if decrypt else number
        round_key = round_keys[key_index]
        starting_state = state
        steps = [] if show_steps else None
        state = _run_round(state, round_key, number, decrypt, steps)
        if show_steps:
            rounds.append({
                "round": number,
                "round_key_index": key_index,
                "starting_state": _hex_state(starting_state),
                "round_key": _hex_state(round_key),
                "transformations": steps,
            })
    result["output_text"] = state_to_block(state).hex()
    return result
