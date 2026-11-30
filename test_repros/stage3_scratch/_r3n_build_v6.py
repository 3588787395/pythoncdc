# -*- coding: utf-8 -*-
"""Build the stage-3 B1 v6 J-space: v5 (1609) + R3N negative-witness pair (2).

v6 = the v5 J-space (1609 entries) plus 2 R3N entries:

  * JS-B1-R3NA (r3n_zero_store): zero-store module (single expression
    statement `x`, LOAD_NAME; POP_TOP; no module docstring, zero STORE_*/
    MAKE_CELL instructions anywhere) - strict false-only negative for
    STORE_FAST / STORE_GLOBAL / STORE_NAME at ast_generator_v2.py:938
    (the four-member guard); checker-verified on the mini probe
    (_r3n_probe_records.json: rule 3 proved with negative JS-B1-R3NA).
  * JS-B1-R3NC (r3n_asyncforbody_awaitstore): async-for body directly
    assigning an await comprehension (ys = [await r3n_g(x) for x in xs]) -
    strict false-only negative for _frame_heads at
    comprehension_generator.py:840; checker-verified on the mini probe
    (_r3n_probe_records.json: rule 6 proved, negative JS-B1-R3NC,
    negative_selection same_form_host, observed SEND).

Excluded from v6 (probe evidence only; the candidate .py/.pyc files were
removed from test_repros/round13_b1/): r3n_attr_augassign, r3n_tryfin_comp,
r3n_await_comp, r3n_for_await_comp and the six rule-6 candidate losers
(_r3n_cand_report.txt documents why each failed).

The R61 pair (RULE-ab1d4cc5ec5e / RULE-572fd2eb12b9) is closed by the
structural-negative exemption registered in tools/completeness/
rule_proof_check.py 1.3.0 (STRUCTURAL_NEGATIVE_EXEMPTIONS), not by corpus
additions.

Both pycs are rebuilt and verified with the fixed interpreter discipline
(magic, flags/mtime/size header round-trip, co_filename, code-object
equality vs a fresh compile) before the append.
"""
import hashlib
import json
import marshal
import os
import struct

REPO = r"F:\Downloads\pythoncdc-main"
N_DIR = "test_repros/round13_b1"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V5_JSPACE = os.path.join(SCRATCH, "judgment_space_stage3_b1_v5.json")
OUT = os.path.join(SCRATCH, "judgment_space_stage3_b1_v6.json")
MAGIC = b"\xa7\x0d\x0d\x0a"

# (stem, letter, form, host, depth, note)
SHAPES = [
    ("r3n_zero_store", "A", "Expr", "module-level", "d1",
     "R3N 负证 A：零 store 模块（LOAD_NAME x; POP_TOP；无模块 docstring，"
     "全模块零 STORE_*/MAKE_CELL 指令——首个零-store pyc），为 "
     "STORE_FAST/STORE_GLOBAL/STORE_NAME（ast_generator_v2.py:938 四成员"
     "守卫）提供严格 false-only 负证"),
    ("r3n_asyncforbody_awaitstore", "C", "AsyncFor", "async-func-body",
     "d1 单层",
     "R3N 负证 C：async-for 体内直接给 await 推导式赋值（ys = [await "
     "r3n_g(x) for x in xs]）——await 把 comp CALL 块切到以 LOAD_CONST None "
     "结尾（块内无 STORE 目标、末指令非跳转），唯一后继为 SEND/YIELD 轮询"
     "块，:728-:731 挂起值分支调用 _find_returns_pending_value_successor，"
     ":840 处观察到 SEND（不在 _frame_heads）→ 仅 FALSE；全模块无 "
     "with/try/except，无 PUSH_EXC_INFO/CHECK_EXC_MATCH/CHECK_EG_MATCH 头"
     "后继，为 _frame_heads 规则（comprehension_generator.py:840）提供"
     "严格 false-only 负证"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def build_and_verify_pyc(stem):
    py_rel = "%s/%s.py" % (N_DIR, stem)
    pyc_rel = "%s/%s.pyc" % (N_DIR, stem)
    py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
    pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
    with open(py_abs, "rb") as fh:
        src_bytes = fh.read()
    src = src_bytes.decode("utf-8")
    bind = py_rel.replace("/", "\\")
    code = compile(src, bind, "exec", dont_inherit=True)
    head = MAGIC + struct.pack("<III", 0, 0, len(src_bytes))
    with open(pyc_abs, "wb") as fh:
        fh.write(head + marshal.dumps(code))

    with open(pyc_abs, "rb") as fh:
        raw = fh.read()
    assert raw[:4] == MAGIC, "magic mismatch: %s" % pyc_rel
    flags, mtime, size = struct.unpack("<III", raw[4:16])
    assert (flags, mtime, size) == (0, 0, len(src_bytes)), \
        "header round-trip mismatch: %s" % pyc_rel
    stored = marshal.loads(raw[16:])
    assert stored.co_filename == bind, \
        "co_filename mismatch: %s" % pyc_rel
    fresh = compile(src, bind, "exec", dont_inherit=True)
    ok = (stored == fresh) or (
        marshal.dumps(stored) == marshal.dumps(fresh))
    assert ok, "code-object equality failed: %s" % pyc_rel
    return py_rel, pyc_rel, len(src.splitlines())


def main():
    with open(V5_JSPACE, encoding="utf-8-sig") as fh:
        v5 = json.load(fh)
    v5_entries = v5["entries"]
    assert len(v5_entries) == 1609, \
        "v5 entries != 1609: %d" % len(v5_entries)
    v5_ids = {e["id"] for e in v5_entries}

    lifted = []
    for stem, letter, form, host, depth, note in SHAPES:
        py_rel, pyc_rel, p_j_lines = build_and_verify_pyc(stem)
        py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
        pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
        variant = stem[len("r3n_"):]
        eid = "JS-B1-R3N%s" % letter
        assert eid not in v5_ids, "id collision with v5: %s" % eid
        lifted.append({
            "id": eid,
            "form": form,
            "host": host,
            "depth": depth,
            "variant": variant,
            "row": "NEW",
            "required_evidence": [{
                "kind": "probe",
                "pyc": pyc_rel,
                "note": note,
            }],
            "status": "covered",
            "source": "test_repros/stage3_scratch/_r3n_build_v6.py",
            "j_schema_version": "v2",
            "expected_label": {"form": form, "variant": variant,
                               "host": host, "depth": depth},
            "counterexample_hint": None,
            "host_prelude": None,
            "excluded": [],
            "p_j": py_rel,
            "p_j_sha256": sha256_file(py_abs),
            "p_j_lines": p_j_lines,
            "pyc": pyc_rel,
            "pyc_sha256": sha256_file(pyc_abs),
            "pyc_present": True,
            "pyc_loadable": None,
            "input_model": {
                "kind": "module", "calls": [], "seed": 0,
                "note": ("stage-3 B1 v6 R3N negative-witness entry; "
                         "measured only (decompile pipelines), never "
                         "executed"),
            },
            "entrypoint": "module",
            "host_prelude_reason": None,
        })
        print("[v6] %s ok (%s, p_j_lines=%d, pyc sha16 %s)"
              % (eid, stem, p_j_lines, lifted[-1]["pyc_sha256"][:16]))

    merged = v5_entries + lifted
    ids = [e["id"] for e in merged]
    assert len(ids) == len(set(ids)) == 1611, "merged id uniqueness failed"

    out = dict(v5)
    out["entries"] = merged
    out["stage3_b1"] = "stage-3 B1 round 6: + R3N negative-witness pair (1611)"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[v6] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT), len(merged), sha256_file(OUT)[:16]))
    print("[v6] appended ids: %s" % " ".join(e["id"] for e in lifted))


if __name__ == "__main__":
    main()
