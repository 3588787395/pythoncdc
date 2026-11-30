"""N23 probe pyc opcode inventory.

For each of the 13 N23 probe pycs: load it, walk every code object (recursively),
and print the opcode-name sequence. Also print a per-pyc presence matrix for the
opcodes that matter to the N23 targets (store family, unpack, attr, resume, etc.).

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23_probe_dis.py
"""

import dis
import marshal
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "test_repros", "round13_b1")

PYCS = [
    ("A", "n23_sf_docstring.pyc"),
    ("B", "n23_sf_expr.pyc"),
    ("C", "n23_sf_boolop.pyc"),
    ("D", "n23_sf_for.pyc"),
    ("E", "n23_bare_with.pyc"),
    ("F", "n23_annot_params.pyc"),
    ("G", "n23_subscr_augassign.pyc"),
    ("H", "n23_b54_selfloop.pyc"),
    ("I", "n23_genexp.pyc"),
    ("J", "n23_bind_subscr_slot.pyc"),
    ("K", "n23_attr_store.pyc"),
    ("L", "n23_nonlocal.pyc"),
    ("M", "n23_local_store.pyc"),
]

WATCH = [
    "STORE_NAME", "STORE_FAST", "STORE_GLOBAL", "STORE_DEREF",
    "STORE_SUBSCR", "STORE_ATTR", "STORE_SLICE",
    "UNPACK_SEQUENCE", "RETURN_VALUE", "RETURN_CONST", "RESUME",
    "LOAD_CONST", "DELETE_FAST", "YIELD_VALUE", "YIELD_FROM",
    "SETUP_WITH", "BEFORE_WITH", "IMPORT_NAME", "MAKE_FUNCTION", "COPY_FREE_VARS",
]


def load_pyc(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"\xa7\x0d\x0d\x0a", "magic mismatch"
    return marshal.loads(data[16:])


def walk(code, depth=0):
    yield code, depth
    for const in code.co_consts:
        if hasattr(const, "co_code"):
            yield from walk(const, depth + 1)


def main():
    matrix = {}
    for letter, name in PYCS:
        path = os.path.join(DIR, name)
        code = load_pyc(path)
        ops_seen = set()
        print("=" * 90)
        print(f"[{letter}] {name}")
        for co, depth in walk(code):
            names = [ins.opname for ins in dis.get_instructions(co)
                     if ins.opname not in ("RESUME", "CACHE")]
            ops_seen.update(names)
            indent = "  " * depth
            consts_note = ""
            print(f"{indent}code {co.co_name!r} varnames={co.co_varnames} "
                  f"freevars={co.co_freevars} names={co.co_names}{consts_note}")
            print(f"{indent}  ops: {' '.join(names)}")
        matrix[letter] = ops_seen

    print("=" * 90)
    print("PRESENCE MATRIX (x = opcode present somewhere in pyc)")
    hdr = "pyc  " + " ".join(f"{w[:9]:>9}" for w in WATCH)
    print(hdr)
    for letter, _name in PYCS:
        row = [matrix[letter]]
        cells = []
        for w in WATCH:
            # match RETURN_CONST as RETURN_VALUE-family via exact name only
            cells.append("x" if w in matrix[letter] else ".")
        print(f"{letter:>3}  " + " ".join(f"{c:>9}" for c in cells))
    print()
    print("legend: " + ", ".join(WATCH))


if __name__ == "__main__":
    main()
