# -*- coding: utf-8 -*-
"""Build the stage-3 B1 R3N negative-evidence probe set.

1. Compile the five probe sources test_repros/round13_b1/r3n_*.py with the
   fixed interpreter discipline of _n22_build_v4.py / _n23_build_probe.py:

        code = compile(src, "test_repros\\\\round13_b1\\\\<stem>.py", "exec",
                       dont_inherit=True)
        pyc  = MAGIC + flags(0, 4B LE) + mtime(0, 4B LE) + size(4B LE)
               + marshal.dumps(code)

2. Verify every written pyc exactly like _n22_build_v4.py::verify_pyc (magic,
   co_filename, code-object equality vs a fresh compile) plus a header
   round-trip check (flags/mtime/size).

3. Write the mini probe J-space test_repros/stage3_scratch/_r3n_probe_jspace.json:
   every top-level metadata field is cloned verbatim from
   test_repros/stage3_scratch/judgment_space_stage3_b1_v5.json (the stage-3 B1
   v5 J-space, _n23_build_v5.py's output); only "entries" is replaced, with the
   five new probe entries JS-B1-R3NA .. JS-B1-R3NE.

Shapes (dis-verified in _r3n_dis_check2.py):

  r3n_zero_store      zero STORE_*/MAKE_CELL in the whole module -> strict
                      false-only for STORE_FAST/STORE_GLOBAL/STORE_NAME
                      (agv2:938 four-member guard)
  r3n_attr_augassign  STORE_ATTR + BINARY_OP 13 + boolop, zero subscr opcodes
                      -> strict false-only for 'subscr'
                      (region_ast_generator.py:53656)
  r3n_await_comp      await-comprehension return; comp CALL block's sole
                      successor is the SEND/YIELD poll block; whole module has
                      zero PUSH_EXC_INFO/CHECK_EXC_MATCH/CHECK_EG_MATCH and an
                      empty outer exception table -> strict false-only for
                      _frame_heads (comprehension_generator.py:840)
  r3n_for_await_comp  a_one-like backup (async-for + if guard + await comp
                      return; only exception entry targets END_ASYNC_FOR)
  r3n_tryfin_comp     evidence shape: finally handler successor starts with
                      PUSH_EXC_INFO (:840 TRUE) - documents why try/finally
                      cannot be the rule-6 negative

Run with:  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_build_probe.py
"""
import hashlib
import json
import marshal
import os
import struct
import sys

REPO = r"F:\Downloads\pythoncdc-main"
N_DIR = "test_repros/round13_b1"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V5_JSPACE = os.path.join(SCRATCH, "judgment_space_stage3_b1_v5.json")
OUT_JSPACE = os.path.join(SCRATCH, "_r3n_probe_jspace.json")
MAGIC = b"\xa7\x0d\x0d\x0a"

# (stem, letter, form, host, depth, note)
SHAPES = [
    ("r3n_zero_store", "A", "Expr", "module-level", "d1",
     "R3N 探针 A：零 store 模块（LOAD_NAME x; POP_TOP；无模块 docstring，"
     "全模块零 STORE_*/MAKE_CELL 指令——首个零-store pyc），目标为 "
     "STORE_FAST/STORE_GLOBAL/STORE_NAME（agv2:938 四成员守卫）提供严格 "
     "false-only 负证"),
    ("r3n_attr_augassign", "B", "AugAssign", "function-body", "d1",
     "R3N 探针 B：属性增赋值 boolop（obj.attr += lhs and rhs；merge 扫描"
     "kind='attr' 而非 'subscr'；dis 验证全模块零 subscr 指令），目标为 "
     "subscr 规则（region_ast_generator.py:53656）提供严格 false-only 负证"),
    ("r3n_await_comp", "C", "ListComp", "async-func-body", "d1 单层",
     "R3N 探针 C：await 推导式 return（comp CALL 块唯一后继为 SEND/YIELD 轮询"
     "块；整模块零 PUSH_EXC_INFO/CHECK_EXC_MATCH/CHECK_EG_MATCH；外层函数空"
     "异常表），目标为 _frame_heads 规则（comprehension_generator.py:840）提供"
     "严格 false-only 负证"),
    ("r3n_for_await_comp", "D", "AsyncFor", "async-func-body", "d1 单层",
     "R3N 探针 D：async-for + if 守卫 + await 推导式 return（a_one 型但无 "
     "async-with；唯一异常表项 28 to 38 -> 92 指向 END_ASYNC_FOR），"
     "_frame_heads 规则的备选严格负证"),
    ("r3n_tryfin_comp", "E", "Try", "function-body", "d1",
     "R3N 探针 E：try/finally 包推导式 return——证据探针：finally 处理器后继以 "
     "PUSH_EXC_INFO 开头（:840 TRUE），记录该形状不可作 _frame_heads 负证的结构"
     "原因"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_and_verify_pyc(stem):
    """Compile, write and verify one probe pyc.  Returns (py_rel, pyc_rel,
    p_j_lines) or raises."""
    py_rel = "%s/%s.py" % (N_DIR, stem)
    pyc_rel = "%s/%s.pyc" % (N_DIR, stem)
    py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
    pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
    with open(py_abs, "r", encoding="utf-8") as fh:
        src = fh.read()
    src_bytes = src.encode("utf-8")
    bind = py_rel.replace("/", "\\")          # co_filename: repo-relative, backslash
    code = compile(src, bind, "exec", dont_inherit=True)
    head = MAGIC + struct.pack("<III", 0, 0, len(src_bytes))
    with open(pyc_abs, "wb") as fh:
        fh.write(head + marshal.dumps(code))

    # ---- verification: equivalent to _n22_build_v4.py::verify_pyc --------- #
    with open(pyc_abs, "rb") as fh:
        got_head = fh.read(16)
        stored = marshal.load(fh)
    if got_head[:4] != MAGIC:
        raise SystemExit("[r3n] %s pyc verification FAILED: bad magic %r"
                         % (stem, got_head[:4]))
    flags, mtime, size = struct.unpack("<III", got_head[4:16])
    if (flags, mtime, size) != (0, 0, len(src_bytes)):
        raise SystemExit("[r3n] %s pyc verification FAILED: header %r"
                         % (stem, (flags, mtime, size)))
    if stored.co_filename != bind:
        raise SystemExit("[r3n] %s pyc verification FAILED: co_filename "
                         "mismatch: %r" % (stem, stored.co_filename))
    fresh = marshal.loads(marshal.dumps(code))
    got = marshal.loads(marshal.dumps(stored))
    if (fresh.co_code != got.co_code or fresh.co_consts != got.co_consts
            or fresh.co_names != got.co_names
            or fresh.co_varnames != got.co_varnames):
        raise SystemExit("[r3n] %s pyc verification FAILED: code object "
                         "mismatch vs fresh compile" % stem)
    return py_rel, pyc_rel, len(src.splitlines())


def main():
    with open(V5_JSPACE, encoding="utf-8-sig") as fh:
        v5 = json.load(fh)
    v5_ids = {e["id"] for e in v5.get("entries") or []}

    entries = []
    for stem, letter, form, host, depth, note in SHAPES:
        py_rel, pyc_rel, p_j_lines = build_and_verify_pyc(stem)
        py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
        pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
        variant = stem[len("r3n_"):]
        eid = "JS-B1-R3N%s" % letter
        if eid in v5_ids:
            raise SystemExit("[r3n] entry id %s already exists in v5 J-space"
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
            "source": "test_repros/stage3_scratch/_r3n_build_probe.py",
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
        "note": ("R3N mini probe J-space: every top-level metadata field is "
                 "cloned verbatim from test_repros/stage3_scratch/"
                 "judgment_space_stage3_b1_v5.json (stage-3 B1 v5); only "
                 "'entries' is replaced, with the 5 probe entries "
                 "JS-B1-R3NA..R3NE.  The cloned historical provenance/count "
                 "fields (jspace_row, rebaseline, stage3_b1, "
                 "task5_restore_note, n23_probe) describe the v5 source "
                 "document, not this probe file."),
        "built_by": "test_repros/stage3_scratch/_r3n_build_probe.py",
        "entries_count": len(entries),
        "purpose": ("negative-evidence probe for the R3N target rules "
                    "(STORE_FAST/STORE_GLOBAL/STORE_NAME at agv2:938, subscr "
                    "at region_ast_generator.py:53656, _frame_heads at "
                    "comprehension_generator.py:840): strict false-only runs "
                    "(4.1(3)) are measured per pyc run over this mini set "
                    "only, before the full v6 build"),
    }
    with open(OUT_JSPACE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[r3n] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT_JSPACE), len(doc["entries"]),
        hashlib.sha256(open(OUT_JSPACE, "rb").read()).hexdigest()[:16]))
    print("[r3n] build+verify complete: %d/%d pycs OK"
          % (len(entries), len(SHAPES)))


if __name__ == "__main__":
    main()
