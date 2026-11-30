# -*- coding: utf-8 -*-
"""Build the stage-3 B1 v5 J-space: v4 (1588) + N23 negative-witness family (21).

v5 = the v4 J-space (1588 entries) plus the 21 N23 entries:

  * 13 mini-1 shapes JS-B1-N23A..M lifted from _n23_probe_jspace.json —
    including JS-B1-N23K (n23_attr_store): its module-level attribute store
    both flips STORE_ATTR symbol_observed (rag:71730) and crashes the
    legacy_v2 leg; the crash coupling was confirmed by mini-2's K' probe,
    so K stays in v5 as a deliberate, documented defect probe (expected
    partial_run_failures entry, defect registered for a later fix round).
  * 8 mini-2 shapes JS-B1-N23R2A..R2L lifted from _n23r2_jspace.json.

Every entry is re-verified against the current tree (p_j sha256, pyc sha256,
pyc header discipline, co_filename, code-object equality vs a fresh compile)
before the append; source is repointed to the N23 round report.
"""
import hashlib
import json
import marshal
import os
import struct

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V4 = os.path.join(SCRATCH, "judgment_space_stage3_b1_v4.json")
PROBE1 = os.path.join(SCRATCH, "_n23_probe_jspace.json")
PROBE2 = os.path.join(SCRATCH, "_n23r2_jspace.json")
OUT = os.path.join(SCRATCH, "judgment_space_stage3_b1_v5.json")
MAGIC = b"\xa7\x0d\x0d\x0a"
REPORT = "rows/ROW4_STAGE3_N23.md"  # spec-relative in-spec report path

MINI1_IDS = ["JS-B1-N23%s" % c for c in "ABCDEFGHIJKLM"]
MINI2_IDS = ["JS-B1-N23R2A", "JS-B1-N23R2B", "JS-B1-N23R2C",
             "JS-B1-N23R2D", "JS-B1-N23R2E", "JS-B1-N23R2F",
             "JS-B1-N23R2K", "JS-B1-N23R2L"]
K_ID = "JS-B1-N23K"
K_NOTE_APPEND = (
    "；v5 保留于正式 J-space：模块级属性赋值路径同时翻转 STORE_ATTR "
    "symbol_observed 并触发 legacy_v2 AttributeError('stack') 崩溃"
    "（崩溃耦合已由 mini-2 K' 证实），该 pyc 的 partial_run_failure 为预期记录，"
    "缺陷登记待后续产品轮修复"
)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def verify_entry(entry):
    """Re-verify one N23 entry against the current tree."""
    src_rel, pyc_rel = entry["p_j"], entry["pyc"]
    src_abs = os.path.join(REPO, src_rel.replace("/", os.sep))
    pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
    assert os.path.isfile(src_abs), "missing p_j: %s" % src_rel
    assert os.path.isfile(pyc_abs), "missing pyc: %s" % pyc_rel
    src_sha = sha256_file(src_abs)
    pyc_sha = sha256_file(pyc_abs)
    assert src_sha == entry["p_j_sha256"], "p_j sha drift: %s" % src_rel
    assert pyc_sha == entry["pyc_sha256"], "pyc sha drift: %s" % pyc_rel
    # pyc header discipline + code-object equality (v4 builder template)
    with open(pyc_abs, "rb") as fh:
        raw = fh.read()
    assert raw[:4] == MAGIC, "magic mismatch: %s" % pyc_rel
    with open(src_abs, "rb") as fh:
        src_bytes = fh.read()
    flags, mtime, size = struct.unpack("<III", raw[4:16])
    assert (flags, mtime, size) == (0, 0, len(src_bytes)), \
        "header round-trip mismatch: %s" % pyc_rel
    code = marshal.loads(raw[16:])
    fname_backslash = src_rel.replace("/", "\\")
    assert code.co_filename == fname_backslash, \
        "co_filename mismatch: %s (%r != %r)" % (
            pyc_rel, code.co_filename, fname_backslash)
    code_fresh = compile(src_bytes.decode("utf-8"), fname_backslash,
                         "exec", dont_inherit=True)
    ok = (code == code_fresh) or (
        marshal.dumps(code) == marshal.dumps(code_fresh))
    assert ok, "code-object equality failed: %s" % pyc_rel


def main():
    v4 = load(V4)
    v4_entries = v4["entries"]
    assert len(v4_entries) == 1588, "v4 entries != 1588: %d" % len(v4_entries)
    v4_ids = {e["id"] for e in v4_entries}
    assert not (v4_ids & set(MINI1_IDS + MINI2_IDS)), \
        "N23 id collision with v4"

    p1 = load(PROBE1)
    by_id1 = {e["id"]: e for e in p1["entries"]}
    assert set(by_id1) == set(MINI1_IDS), "mini-1 ids: %s" % sorted(by_id1)
    p2 = load(PROBE2)
    by_id2 = {e["id"]: e for e in p2["entries"]}
    assert set(MINI2_IDS) <= set(by_id2), "mini-2 missing R2 ids"

    lifted = [dict(by_id1[i]) for i in MINI1_IDS] + \
             [dict(by_id2[i]) for i in MINI2_IDS]
    assert len(lifted) == 21
    for e in lifted:
        verify_entry(e)
        e["source"] = REPORT
        e["input_model"]["note"] = (
            "stage-3 B1 v5 N23 negative-witness entry; measured only "
            "(decompile pipelines), never executed")
        if e["id"] == K_ID:
            e["required_evidence"][0]["note"] += K_NOTE_APPEND

    merged = v4_entries + lifted
    ids = [e["id"] for e in merged]
    assert len(ids) == len(set(ids)) == 1609, "merged id uniqueness failed"

    out = dict(v4)
    out["entries"] = merged
    out["stage3_b1"] = "stage-3 B1 round 5: + N23 negative-witness family (1609)"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[v5] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT), len(merged), sha256_file(OUT)[:16]))
    print("[v5] appended ids: %s" % " ".join(e["id"] for e in lifted))
    print("[v5] K (crash-coupled STORE_ATTR flip probe) included: %s" % K_ID)


if __name__ == "__main__":
    main()
