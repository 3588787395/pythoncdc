# -*- coding: utf-8 -*-
"""Focused digest of N23-R2 solo records: RUNS line + target/verify rules only.

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23r2_focusdigest.py n23r2a n23r2b ...

Writes per-stem files _n23r2_focus_<stem>.txt plus a combined
_n23r2_focusdigest.txt (all stems, in argument order).
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _n23r2_run as m  # noqa: E402

# Rule-name prefixes whose digest lines are kept (with their indented
# member/pos lines). Canaries keep only the headline line.
FOCUS_KEEP_INDENT = (
    "_STORE_CHK ",
    "_STORE_CHK_B56 ",
    "_STORE_OPS_R2P02 ",
    "_store_ops_set ",
    "_frame_heads ",
    "_B54_LOADISH_OPS ",
    "_store_ops ",
    "STORE_ATTR ",
    "STORE_DEREF ",
)
FOCUS_HEADLINE_ONLY = (
    "RETURN_VALUE(",
    "RESUME(",
    "LOAD_CONST(",
)


def focus_lines(stem):
    rec = os.path.join(HERE, "_n23r2_solo_%s_records.json" % stem)
    if not os.path.exists(rec):
        return ["==== SOLO %s ==== [no records]" % stem]
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    try:
        m.digest(rec)
    finally:
        sys.stdout = old
    lines = ["==== SOLO %s ====" % stem]
    keep = False
    for line in buf.getvalue().splitlines():
        if line.startswith("RUNS:"):
            lines.append(line)
            continue
        if any(line.startswith(p) for p in FOCUS_KEEP_INDENT):
            lines.append(line)
            keep = True
            continue
        if any(line.startswith(p) for p in FOCUS_HEADLINE_ONLY):
            lines.append(line)
            keep = False
            continue
        if line.startswith("    "):
            if keep:
                lines.append(line)
            continue
        keep = False
    return lines


def main():
    chunks = []
    for stem in sys.argv[1:]:
        lines = focus_lines(stem)
        with open(os.path.join(HERE, "_n23r2_focus_%s.txt" % stem), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        chunks.append("\n".join(lines) + "\n")
    outp = os.path.join(HERE, "_n23r2_focusdigest.txt")
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(chunks))
    print("[done] %s (%d lines)" % (os.path.basename(outp),
                                    sum(c.count("\n") for c in chunks)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
