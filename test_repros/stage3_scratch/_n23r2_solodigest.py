# -*- coding: utf-8 -*-
"""Digest one or more N23-R2 solo records JSONs into one combined text file.

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23r2_solodigest.py n23r2a n23r2b ...

Writes test_repros/stage3_scratch/_n23r2_solodigest_<stems>.txt and prints
one [ok]/[skip] line per stem.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _n23r2_run as m  # noqa: E402


def main():
    chunks = []
    for stem in sys.argv[1:]:
        rec = os.path.join(HERE, "_n23r2_solo_%s_records.json" % stem)
        if not os.path.exists(rec):
            print("[skip] no records for %s" % stem)
            continue
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            print("==== SOLO %s ====" % stem)
            m.digest(rec)
        finally:
            sys.stdout = old
        chunks.append(buf.getvalue())
        print("[ok] %s (%d lines)" % (stem, buf.getvalue().count("\n")))
    if not chunks:
        print("[done] nothing digested")
        return 0
    outp = os.path.join(HERE, "_n23r2_solodigest_%s.txt" % "-".join(sys.argv[1:]))
    with open(outp, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(chunks))
    print("[done] %s" % os.path.basename(outp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
