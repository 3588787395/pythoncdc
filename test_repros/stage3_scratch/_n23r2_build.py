# -*- coding: utf-8 -*-
"""Build the stage-3 B1 N23-R2 (mini-2) probe set.

1. Compile the 8 new probe sources test_repros/round13_b1/n23r2_*.py with the
   fixed interpreter discipline of _n22_build_v4.py / _n23_build_probe.py:

       code = compile(src, "test_repros\\\\round13_b1\\\\<stem>.py", "exec",
                      dont_inherit=True)
       pyc  = MAGIC + flags(0, 4B LE) + mtime(0, 4B LE) + size(4B LE)
              + marshal.dumps(code)

   then verify every written pyc (magic, header round-trip, co_filename,
   code-object equality vs a fresh compile).

2. Load the mini-1 probe J-space (_n23_probe_jspace.json), keep the 12
   original entries verbatim (all except JS-B1-N23K) and append the 8 new
   entries JS-B1-N23R2A/R2B/R2C/R2D/R2E/R2F/R2K/R2L on the same entry schema.

3. Write test_repros/stage3_scratch/_n23r2_jspace.json.

Run with:  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23r2_build.py
"""
import hashlib
import json
import marshal
import os
import struct

REPO = r"F:\Downloads\pythoncdc-main"
N_DIR = "test_repros/round13_b1"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
PROBE_JSPACE = os.path.join(SCRATCH, "_n23_probe_jspace.json")
OUT_JSPACE = os.path.join(SCRATCH, "_n23r2_jspace.json")
MAGIC = b"\xa7\x0d\x0d\x0a"

# (stem, entry_id, form, host, depth, variant, note)
NEWSHAPES = [
    ("n23r2_a_subexpr", "JS-B1-N23R2A", "BoolOp", "assign-rhs", "d1", "r2_store_chk_subexpr",
     "N23-R2 探针 A：BoolOp 作为更大赋值 rhs 的子表达式，首链块前缀无 store 族指令，"
     "目标为 _STORE_CHK (RULE-60c852acef19) 提供 false-only 负证"),
    ("n23r2_b56_retval", "JS-B1-N23R2B", "Return", "return-value-expr", "d1", "r2_b56_retval",
     "N23-R2 探针 B：B56 merge 值延续 + RETURN，首链块前缀 store-free，"
     "目标为 _STORE_CHK_B56 (RULE-1dd012303932) 提供 false-only 负证"),
    ("n23r2_c_ternchain", "JS-B1-N23R2C", "IfExp", "assign-rhs", "d1", "r2_r2p02_chain",
     "N23-R2 探针 C：ternary 条件链 (and/or)，链块无简单名 store，"
     "目标为 _STORE_OPS_R2P02 (RULE-31256e3fd90e) 提供 false-only 负证"),
    ("n23r2_d_subscr", "JS-B1-N23R2D", "BoolOp", "assign-rhs", "d1", "r2_store_ops_set_subscr",
     "N23-R2 探针 D：BoolOp 子表达式被容器/属性 store 消费（merge 无简单名 store），"
     "目标为 _store_ops_set (RULE-e4ed34fb8c7f) 提供 false-only 负证"),
    ("n23r2_e_walk", "JS-B1-N23R2E", "ListComp", "if-arm", "d1", "r2_frame_heads_walk",
     "N23-R2 探针 E：if 体内推导式 CALL 由 STORE_FAST 消费，块末非跳转、前向后继块"
     "首条非帧头指令，目标为 _frame_heads (RULE-103bb62f62c8) 提供 false-only 负证"),
    ("n23r2_f_selfloop", "JS-B1-N23R2F", "While", "function-body", "d1", "r2_b54_selfloop_store",
     "N23-R2 探针 F：单块自循环 STORE_SUBSCR/STORE_ATTR 后随 JUMP_BACKWARD 回边"
     "（非 COPY、非装载类扫描起点），目标为 _B54_LOADISH_OPS (RULE-bfc679b49338) "
     "提供 false-only 负证"),
    ("n23r2_k_attr_wrap", "JS-B1-N23R2K", "Assign", "function-body", "d1", "r2_attr_wrap",
     "N23-R2 探针 K'：函数内属性赋值（K 的模块级形状 crash legacy_v2），"
     "目标为翻转 STORE_ATTR (RULE-db3c378f2dad) 的 symbol_observed 且无 v2 crash"),
    ("n23r2_l_walrus", "JS-B1-N23R2L", "NamedExpr", "comprehension-if", "d1", "r2_walrus_store_deref",
     "N23-R2 探针 L'：推导式内海象（3.11.7 推导式 code object 对海象目标 STORE_DEREF），"
     "目标为翻转 STORE_DEREF (RULE-5949b5021f68) 的 symbol_observed"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def build_pyc(stem):
    src_path = os.path.join(REPO, N_DIR, stem + ".py")
    pyc_path = os.path.join(REPO, N_DIR, stem + ".pyc")
    with open(src_path, "rb") as fh:
        src_bytes = fh.read()
    src = src_bytes.decode("utf-8")
    fname = "test_repros\\round13_b1\\" + stem + ".py"
    code = compile(src, fname, "exec", dont_inherit=True)
    body = marshal.dumps(code)
    pyc = MAGIC + struct.pack("<III", 0, 0, len(src_bytes)) + body
    with open(pyc_path, "wb") as fh:
        fh.write(pyc)
    # verify: magic, header round-trip, co_filename, code equality
    with open(pyc_path, "rb") as fh:
        raw = fh.read()
    assert raw[:4] == MAGIC, "magic mismatch for %s" % stem
    flags, mtime, size = struct.unpack("<III", raw[4:16])
    assert (flags, mtime, size) == (0, 0, len(src_bytes)), \
        "header round-trip mismatch for %s" % stem
    code2 = marshal.loads(raw[16:])
    assert code2.co_filename == fname, "co_filename mismatch for %s" % stem
    code3 = compile(src, fname, "exec", dont_inherit=True)
    ok = (code2 == code3) or (marshal.dumps(code2) == marshal.dumps(code3))
    assert ok, "code-object equality failed for %s" % stem
    return pyc_path


def main():
    new_entries = []
    for (stem, eid, form, host, depth, variant, note) in NEWSHAPES:
        pyc_abs = build_pyc(stem)
        src_rel = "test_repros/round13_b1/%s.py" % stem
        pyc_rel = "test_repros/round13_b1/%s.pyc" % stem
        with open(os.path.join(REPO, src_rel), "rb") as fh:
            src_bytes = fh.read()
        n_lines = src_bytes.decode("utf-8").count("\n")
        entry = {
            "id": eid,
            "form": form,
            "host": host,
            "depth": depth,
            "variant": variant,
            "row": "NEW",
            "required_evidence": [
                {
                    "kind": "probe",
                    "pyc": pyc_rel,
                    "note": note,
                }
            ],
            "status": "covered",
            "source": "test_repros/stage3_scratch/_n23r2_build.py",
            "j_schema_version": "v2",
            "expected_label": {
                "form": form,
                "variant": variant,
                "host": host,
                "depth": depth,
            },
            "counterexample_hint": None,
            "host_prelude": None,
            "excluded": [],
            "p_j": src_rel,
            "p_j_sha256": sha256_file(os.path.join(REPO, src_rel)),
            "p_j_lines": n_lines,
            "pyc": pyc_rel,
            "pyc_sha256": sha256_file(pyc_abs),
            "pyc_present": True,
            "pyc_loadable": None,
            "input_model": {
                "kind": "module",
                "calls": [],
                "seed": 0,
                "note": "stage-3 B1 N23-R2 probe entry; measured only (decompile pipelines), never executed",
            },
            "entrypoint": "module",
            "host_prelude_reason": None,
        }
        new_entries.append(entry)
        print("[n23r2] built %s (pyc sha16 %s)" % (
            stem, entry["pyc_sha256"][:16]))

    with open(PROBE_JSPACE, "r", encoding="utf-8") as fh:
        doc = json.load(fh)
    originals = [e for e in doc["entries"] if e["id"] != "JS-B1-N23K"]
    assert len(originals) == 12, "expected 12 originals, got %d" % len(originals)
    entries = originals + new_entries

    out = dict(doc)
    out["entries"] = entries
    out["n23r2_probe"] = {
        "inherits": "test_repros/stage3_scratch/_n23_probe_jspace.json",
        "original_entries_kept": [e["id"] for e in originals],
        "dropped": ["JS-B1-N23K (module-level STORE_ATTR crashes legacy_v2; "
                    "source/pyc kept on disk for defect reproduction, not in v5)"],
        "added": [s[1] for s in NEWSHAPES],
        "built_by": "test_repros/stage3_scratch/_n23r2_build.py",
        "entries_count": len(entries),
        "purpose": ("N23 round-2 (mini-2): false-only negative evidence for the "
                    "6 zero-eval named-set rules + K'/L' replacements; strict "
                    "false-only runs and symbol_observed flips are measured per "
                    "pyc run over this mini set only"),
    }
    with open(OUT_JSPACE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("[n23r2] %s -> %d entries (sha16 %s)" % (
        os.path.basename(OUT_JSPACE), len(entries),
        sha256_file(OUT_JSPACE)[:16]))
    print("[n23r2] build+verify complete: %d/%d new pycs OK" % (
        len(new_entries), len(NEWSHAPES)))


if __name__ == "__main__":
    main()
