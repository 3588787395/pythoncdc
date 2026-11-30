# -*- coding: utf-8 -*-
"""Build the stage-3 B1 N23 negative-evidence probe set.

1. Compile the 13 probe sources test_repros/round13_b1/n23_*.py with the fixed
   interpreter discipline of _n22_build_v4.py:

       code = compile(src, "test_repros\\\\round13_b1\\\\<stem>.py", "exec",
                      dont_inherit=True)
       pyc  = MAGIC + flags(0, 4B LE) + mtime(0, 4B LE) + size(4B LE)
              + marshal.dumps(code)

2. Verify every written pyc exactly like _n22_build_v4.py::verify_pyc (magic,
   co_filename, code-object equality vs a fresh compile) plus a header
   round-trip check (flags/mtime/size).

3. Write the mini probe J-space test_repros/stage3_scratch/_n23_probe_jspace.json:
   every top-level metadata field is cloned verbatim from
   test_repros/stage3_scratch/judgment_space_stage3_b1_v4.json (the stage-3 B1
   v4 J-space, _n22_build_v4.py's output); only "entries" is replaced, with the
   13 new probe entries JS-B1-N23A .. JS-B1-N23M.

Run with:  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23_build_probe.py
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
V4_JSPACE = os.path.join(SCRATCH, "judgment_space_stage3_b1_v4.json")
OUT_JSPACE = os.path.join(SCRATCH, "_n23_probe_jspace.json")
MAGIC = b"\xa7\x0d\x0d\x0a"

# (stem, letter, form, host, depth, note)
SHAPES = [
    ("n23_sf_docstring", "A", "Expr", "module-level", "d1",
     "N23 探针 A：纯 docstring 模块（零 store 指令），目标为 STORE_GLOBAL/"
     "STORE_NAME/STORE_SUBSCR 等 store 族规则提供 store-free false-only 负证"),
    ("n23_sf_expr", "B", "Expr", "module-level", "d1",
     "N23 探针 B：store-free 表达式语句（POP_TOP），目标为 store 族规则提供 "
     "false-only 负证"),
    ("n23_sf_boolop", "C", "BoolOp", "module-level", "d1",
     "N23 探针 C：store-free boolop/ternary 语句，目标为 _STORE_CHK/"
     "_STORE_CHK_B56/_store_ops_set（boolop 路径）与 _STORE_OPS_R2P02"
     "（ternary 路径）提供 false-only 负证"),
    ("n23_sf_for", "D", "For", "module-level", "d1",
     "N23 探针 D：模块级 for 循环 pre-stmt 扫描，目标为 _store_ops 提供一次 "
     "FALSE 评估（可能被同 run 的 TRUE 位点抵消）"),
    ("n23_bare_with", "E", "With", "module-level", "d1",
     "N23 探针 E：bare with 语句，目标为 _store_ops（46773 位点）提供负证"),
    ("n23_annot_params", "F", "FunctionDef", "function-body", "d1",
     "N23 探针 F：参数注解而无返回注解，目标为 return 规则提供 false-only 负证"),
    ("n23_subscr_augassign", "G", "AugAssign", "function-body", "d1",
     "N23 探针 G：订阅增赋值（kind='subscr' 而非 'attr'），目标为 attr 规则"
     "提供 false-only 负证"),
    ("n23_b54_selfloop", "H", "While", "function-body", "d1",
     "N23 探针 H：自循环内 DELETE_FAST（非装载类起始），目标为 "
     "_B54_LOADISH_OPS 提供 false-only 负证"),
    ("n23_genexp", "I", "GeneratorExp", "module-level", "d1",
     "N23 探针 I：模块级 genexp（YIELD 后继非异常帧头），目标为 _frame_heads "
     "提供 false-only 负证"),
    ("n23_bind_subscr_slot", "J", "With", "function-body", "d1",
     "N23 探针 J：with as 订阅槽位解包（UNPACK 后槽位是 LOAD_FAST 而非绑定 "
     "store），目标为 _BIND_STORE_OPS 提供 false-only 负证"),
    ("n23_attr_store", "K", "Assign", "module-level", "d1",
     "N23 探针 K：模块级属性赋值流经 v2 dispatch 的 opname == 'STORE_ATTR' "
     "位点，目标为翻转 STORE_ATTR 的 symbol_observed"),
    ("n23_nonlocal", "L", "global_nonlocal", "nested-func-body", "d2",
     "N23 探针 L：nonlocal 写（STORE_DEREF），目标为翻转 STORE_DEREF 的 "
     "symbol_observed"),
    ("n23_local_store", "M", "Assign", "function-body", "d1",
     "N23 探针 M：函数内局部变量存储（STORE_FAST），观察 STORE_FAST 的 "
     "symbol_observed 是否翻转（预期不翻转）"),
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
        raise SystemExit("[n23] %s pyc verification FAILED: bad magic %r"
                         % (stem, got_head[:4]))
    flags, mtime, size = struct.unpack("<III", got_head[4:16])
    if (flags, mtime, size) != (0, 0, len(src_bytes)):
        raise SystemExit("[n23] %s pyc verification FAILED: header %r"
                         % (stem, (flags, mtime, size)))
    if stored.co_filename != bind:
        raise SystemExit("[n23] %s pyc verification FAILED: co_filename "
                         "mismatch: %r" % (stem, stored.co_filename))
    fresh = marshal.loads(marshal.dumps(code))
    got = marshal.loads(marshal.dumps(stored))
    if (fresh.co_code != got.co_code or fresh.co_consts != got.co_consts
            or fresh.co_names != got.co_names
            or fresh.co_varnames != got.co_varnames):
        raise SystemExit("[n23] %s pyc verification FAILED: code object "
                         "mismatch vs fresh compile" % stem)
    return py_rel, pyc_rel, len(src.splitlines())


def main():
    with open(V4_JSPACE, encoding="utf-8-sig") as fh:
        v4 = json.load(fh)
    v4_ids = {e["id"] for e in v4.get("entries") or []}

    entries = []
    for stem, letter, form, host, depth, note in SHAPES:
        py_rel, pyc_rel, p_j_lines = build_and_verify_pyc(stem)
        py_abs = os.path.join(REPO, py_rel.replace("/", os.sep))
        pyc_abs = os.path.join(REPO, pyc_rel.replace("/", os.sep))
        variant = stem[len("n23_"):]
        eid = "JS-B1-N23%s" % letter
        if eid in v4_ids:
            raise SystemExit("[n23] entry id %s already exists in v4 J-space"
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
            "source": "test_repros/stage3_scratch/_n23_build_probe.py",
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
                "note": ("stage-3 B1 N23 probe entry; measured only "
                         "(decompile pipelines), never executed"),
            },
            "entrypoint": "module",
            "host_prelude_reason": None,
        })
        print("[n23] %s ok (%s, p_j_lines=%d, pyc sha16 %s)"
              % (eid, stem, p_j_lines, entries[-1]["pyc_sha256"][:16]))

    doc = {k: v for k, v in v4.items() if k != "entries"}
    doc["entries"] = entries
    doc["n23_probe"] = {
        "note": ("N23 mini probe J-space: every top-level metadata field is "
                 "cloned verbatim from test_repros/stage3_scratch/"
                 "judgment_space_stage3_b1_v4.json (stage-3 B1 v4); only "
                 "'entries' is replaced, with the 13 probe entries "
                 "JS-B1-N23A..N23M.  The cloned historical provenance/count "
                 "fields (jspace_row, rebaseline, stage3_b1, "
                 "task5_restore_note) describe the v4 source document, not "
                 "this probe file."),
        "built_by": "test_repros/stage3_scratch/_n23_build_probe.py",
        "entries_count": len(entries),
        "purpose": ("negative-evidence probe for the 19 neg_missing rules: "
                    "strict false-only runs (4.1(3)) and symbol_observed "
                    "flips are measured per pyc run over this mini set only"),
    }
    with open(OUT_JSPACE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[n23] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT_JSPACE), len(doc["entries"]),
        hashlib.sha256(open(OUT_JSPACE, "rb").read()).hexdigest()[:16]))
    print("[n23] build+verify complete: %d/%d pycs OK"
          % (len(entries), len(SHAPES)))


if __name__ == "__main__":
    main()
