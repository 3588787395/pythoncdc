# -*- coding: utf-8 -*-
"""Build the stage-3 B1 R3N rule-6 verification probe set (probe 2).

Replaces the earlier _r3n_build_probe.py probe set.  The block-level tracer
(_r3n_cand_test.py, report _r3n_cand_report.txt) proved that these two
shapes are the only candidates that evaluate the rule-6 predicate at
comprehension_generator.py:840 at all, and every evaluation is FALSE
(observed successor head SEND, not in _frame_heads):

    r3n_asyncforbody_awaitstore   ys = [await r3n_g(x) for x in xs] directly
                                  in the async-for body (no if guard)
    r3n_asyncfor_awaitstore       same assign wrapped in `if i:` inside the
                                  async-for body

The await splits the comp CALL block so it ends LOAD_CONST None (no STORE
target inside the block, last instr non-jump); its only successor is the
SEND/YIELD poll block -> the :728-:731 pending-value elif calls
_find_returns_pending_value_successor, whose successor head check at :840
evaluates `SEND in {PUSH_EXC_INFO, CHECK_EXC_MATCH, CHECK_EG_MATCH}` ->
FALSE.  No with/try/except anywhere in the module, so no PUSH_EXC_INFO /
CHECK_EXC_MATCH / CHECK_EG_MATCH-headed successor exists -> false-only.

This probe J-space adds the v5 positive entry JS-ASYNCFOR-001 verbatim
(e09b_g6_async_comps, the only v5 pyc that measured the rule TRUE: ev=2
t=1 f=1, PUSH_EXC_INFO TRUE + SEND FALSE in one run) so the checker sees
positive + raise_pyc + strict negative for rule 6 on this mini set before
the full v6 build.

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_build_probe2.py
"""
import copy
import hashlib
import json
import marshal
import os
import struct

REPO = r"F:\Downloads\pythoncdc-main"
N_DIR = "test_repros/round13_b1"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V5_JSPACE = os.path.join(SCRATCH, "judgment_space_stage3_b1_v5.json")
OUT_JSPACE = os.path.join(SCRATCH, "_r3n_probe_jspace.json")
MAGIC = b"\xa7\x0d\x0d\x0a"

POSITIVE_ID = "JS-ASYNCFOR-001"

# (stem, letter, form, host, depth, note)
SHAPES = [
    ("r3n_zero_store", "A", "Expr", "module-level", "d1",
     "R3N 探针 A：零 store 模块（LOAD_NAME x; POP_TOP；无模块 docstring，"
     "全模块零 STORE_*/MAKE_CELL 指令——首个零-store pyc），目标为 "
     "STORE_FAST/STORE_GLOBAL/STORE_NAME（agv2:938 四成员守卫）提供严格 "
     "false-only 负证"),
    ("r3n_asyncforbody_awaitstore", "C", "AsyncFor", "async-func-body",
     "d1 单层",
     "R3N 探针 C：async-for 体内直接给 await 推导式赋值（ys = [await "
     "r3n_g(x) for x in xs]）——await 把 comp CALL 块切到以 LOAD_CONST None "
     "结尾（块内无 STORE 目标、末指令非跳转），唯一后继为 SEND/YIELD 轮询"
     "块，:728-:731 挂起值分支调用 _find_returns_pending_value_successor，"
     ":840 处观察到 SEND（不在 _frame_heads）→ 仅 FALSE；全模块无 "
     "with/try/except，无 PUSH_EXC_INFO/CHECK_EXC_MATCH/CHECK_EG_MATCH 头"
     "后继，目标为 _frame_heads 规则（comprehension_generator.py:840）提供"
     "严格 false-only 负证"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_and_verify_pyc(stem):
    py_rel = "%s/%s.py" % (N_DIR, stem)
    pyc_rel = "%s/%s.pyc" % (N_DIR, stem)
    py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
    pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
    with open(py_abs, "r", encoding="utf-8") as fh:
        src = fh.read()
    src_bytes = src.encode("utf-8")
    bind = py_rel.replace("/", "\\")
    code = compile(src, bind, "exec", dont_inherit=True)
    head = MAGIC + struct.pack("<III", 0, 0, len(src_bytes))
    with open(pyc_abs, "wb") as fh:
        fh.write(head + marshal.dumps(code))

    with open(pyc_abs, "rb") as fh:
        got_head = fh.read(16)
        stored = marshal.load(fh)
    if got_head[:4] != MAGIC:
        raise SystemExit("[r3n] %s pyc verification FAILED: bad magic"
                         % stem)
    flags, mtime, size = struct.unpack("<III", got_head[4:16])
    if (flags, mtime, size) != (0, 0, len(src_bytes)):
        raise SystemExit("[r3n] %s pyc verification FAILED: header"
                         % stem)
    if stored.co_filename != bind:
        raise SystemExit("[r3n] %s pyc verification FAILED: co_filename"
                         % stem)
    fresh = marshal.loads(marshal.dumps(code))
    got = marshal.loads(marshal.dumps(stored))
    if (fresh.co_code != got.co_code or fresh.co_consts != got.co_consts
            or fresh.co_names != got.co_names
            or fresh.co_varnames != got.co_varnames):
        raise SystemExit("[r3n] %s pyc verification FAILED: code object"
                         % stem)
    return py_rel, pyc_rel, len(src.splitlines())


def main():
    with open(V5_JSPACE, encoding="utf-8-sig") as fh:
        v5 = json.load(fh)
    v5_ids = {e["id"] for e in v5.get("entries") or []}

    pos = None
    for e in v5["entries"]:
        if e["id"] == POSITIVE_ID:
            pos = copy.deepcopy(e)
            break
    if pos is None:
        raise SystemExit("[r3n] positive %s not found in v5 J-space"
                         % POSITIVE_ID)

    entries = [pos]
    for stem, letter, form, host, depth, note in SHAPES:
        py_rel, pyc_rel, p_j_lines = build_and_verify_pyc(stem)
        py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
        pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
        variant = stem[len("r3n_"):]
        eid = "JS-B1-R3N%s" % letter
        if eid in v5_ids:
            raise SystemExit("[r3n] entry id %s already exists in v5"
                             % eid)
        entries.append({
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
            "source": "test_repros/stage3_scratch/_r3n_build_probe2.py",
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
                "note": ("stage-3 B1 R3N probe entry; measured only "
                         "(decompile pipelines), never executed"),
            },
            "entrypoint": "module",
            "host_prelude_reason": None,
        })
        print("[r3n] %s ok (%s, p_j_lines=%d, pyc sha16 %s)"
              % (eid, stem, p_j_lines, entries[-1]["pyc_sha256"][:16]))

    doc = {k: v for k, v in v5.items() if k != "entries"}
    doc["entries"] = entries
    doc["r3n_probe"] = {
        "note": ("R3N rule-6 verification probe J-space: top-level metadata "
                 "cloned verbatim from judgment_space_stage3_b1_v5.json; "
                 "entries = the v5 positive JS-ASYNCFOR-001 verbatim + the "
                 "new R3N probe entries.  The cloned historical provenance "
                 "fields describe the v5 source document, not this probe."),
        "built_by": "test_repros/stage3_scratch/_r3n_build_probe2.py",
        "entries_count": len(entries),
        "purpose": ("rule-6 (_frame_heads, comprehension_generator.py:840) "
                    "strict false-only verification on a mini set before "
                    "the full v6 build: positive e09b (TRUE, PUSH_EXC_INFO) "
                    "+ false-only candidates r3n_asyncforbody_awaitstore / "
                    "r3n_asyncfor_awaitstore (FALSE, SEND head)"),
    }
    with open(OUT_JSPACE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[r3n] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT_JSPACE), len(doc["entries"]),
        hashlib.sha256(open(OUT_JSPACE, "rb").read()).hexdigest()[:16]))
    print("[r3n] probe 2 build+verify complete: %d/%d r3n pycs OK"
          % (len(entries) - 1, len(SHAPES)))


if __name__ == "__main__":
    main()
