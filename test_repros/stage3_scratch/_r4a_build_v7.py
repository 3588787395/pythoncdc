# -*- coding: utf-8 -*-
"""R4a build script (round13 stage-3 R4a batch).

Compiles the round13_b1 R4a corpus, builds the pycs (nine module roots and
two promoted roots), runs a double-build determinism check on every pyc, and
assembles the judgment spaces:

  --mode mini
      build all pycs (11 corpus + 10 src2 trial variants) and write the
      mini-chain jspace (new entries only) for the pre-validation judge run:
      test_repros/stage3_scratch/_r4a_mini1_jspace.json

  --mode v7
      write test_repros/stage3_scratch/judgment_space_stage3_b1_v7.json =
      the v6 judgment space + the 11 R4a entries.  With
      --merge-variants p05b,p07c,... the listed flipped variants are landed
      as round13_b1 corpus files (verbatim source copy -> r4_*.py), their
      pycs built, and their entries (fixed ids R4A12..R4A21) appended.

Entry ids are fixed: JS-B1-R4A01..R4A09 (module corpus), JS-B1-R4A10 /
JS-B1-R4A11 (promoted roots), JS-B1-R4A12..R4A21 (trial variants, stable
per stem, only merged ones ever appear in v7).

usage (repo root):
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4a_build_v7.py --mode mini
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4a_build_v7.py --mode v7 [--merge-variants p05b,...]
"""
import argparse
import dis
import hashlib
import importlib.util
import io
import json
import marshal
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

CORPUS_DIR = "test_repros/round13_b1"
SRC2_DIR = "test_repros/stage3_scratch/_r4_probe_src2"
MINI_PYC_DIR = "test_repros/stage3_scratch/_r4a_mini_pyc"

V6_JSPACE = os.path.join(HERE, "judgment_space_stage3_b1_v6.json")
V7_JSPACE = os.path.join(HERE, "judgment_space_stage3_b1_v7.json")
MINI_JSPACE = os.path.join(HERE, "_r4a_mini1_jspace.json")
BUILD_REPORT = os.path.join(HERE, "_r4a_build_report.json")

SOURCE_FIELD = "test_repros/stage3_scratch/_r4a_build_v7.py"

# (stem, form, host, depth, variant, evidence note)
MODULE_CORPUS = [
    ("r4_delete_global", "Delete", "function-body", "d1", "del-global",
     "R4a 证明位语料：四类 del-global 形态，为 RULE-8a6101820c9d (DELETE_GLOBAL) "
     "提供 guard-true 下 DELETE_GLOBAL 成员观测（probe23 链已证 so=Y）"),
    ("r4_unary", "If", "function-body", "d1", "unary-neg-if",
     "R4a 证明位语料：`if -x:` IfStructure 入口形态，为 RULE-da070a431a90 "
     "(UNARY_NEGATIVE) 提供 agv2:6589 guard-true 下 UNARY_NEGATIVE 成员观测"),
    ("r4_unary_pos", "If", "function-body", "d1", "unary-pos-if",
     "R4a 证明位语料：`if +x:` 伴生形态（run_resolved 使 -x/+x 不能同文件），为 "
     "RULE-b85ddfe6b1a8 (UNARY_POSITIVE) 提供 agv2:6589 guard-true 下 "
     "UNARY_POSITIVE 成员观测"),
    ("r4_literal_build", "Assign", "function-body", "d1", "literal-build-walrus",
     "R4a 证明位语料：字面量内 walrus 形态，为 RULE-b6cb0f6833d9 "
     "(_LITERAL_BUILD_OPS) 提供成员观测（probe23 链已证 so=Y）"),
    ("r4_lit_skip", "Assign", "function-body", "d1", "lit-skip-walrus",
     "R4a 证明位语料：walrus + 调用链形态，为 RULE-8b54bff8cdbb "
     "(_lit_skip_ops) 提供成员观测（probe23 链已证 so=Y）"),
    ("r4_bind_unpack", "With", "function-body", "d1", "with-unpack",
     "R4a 证明位语料：with-as 元组/列表/星号解包形态，为 RULE-a6c5590d7e93 "
     "(_BIND_UNPACK_OPS) 提供 rag:16990 guard-true 下成员观测"),
    ("r4_store_chk_p21", "Expr", "function-body", "d1", "store-chk-p21",
     "R4a 证明位语料：t=1 后 boolop sink 形态，为 RULE-4982a763071c "
     "(_STORE_CHK_P21) 提供成员观测"),
    ("r4_pad", "DictComp", "function-body", "d1", "pad-cond-key",
     "R4a 证明位语料：字典推导条件/or 键形态，为 RULE-51cc986d9724 (_pad) "
     "提供成员观测"),
    ("r4_v105_sub_attr", "Assign", "function-body", "d1", "v105-sub-attr",
     "R4a 证明位语料：下标/属性存储后三元形态，为 RULE-048e69dc7408 "
     "(_v105_sub_attr) 提供成员观测"),
]

# (stem, nested co_name, pyc name suffix, required opcode, form, host, depth,
#  variant, evidence note)
PROMOTED_CORPUS = [
    ("r4_store_deref", "f", "f", "STORE_DEREF", "NamedExpr",
     "function-body", "d1", "store-deref-func-root",
     "R4a 根提升语料（新形态）：r4_store_deref.py 的嵌套 code object 'f'（CPython "
     "3.11 编译产物，按 co_name 确定性选取）提升为 r4_store_deref__f.pyc 的根；"
     "为 RULE-5949b5021f68 (STORE_DEREF) 提供 agv2:938 guard-true 下 "
     "STORE_DEREF 成员观测（模块根结构性不可达：3.11 模块层无 cellvar）"),
    ("r4_load_classderef", "C", "C", "LOAD_CLASSDEREF", "ClassDef",
     "function-body", "d1", "load-classderef-class-root",
     "R4a 根提升语料（新形态）：r4_load_classderef.py 的嵌套类体 code object "
     "'C'（CPython 3.11 编译产物，按 co_name 确定性选取）提升为 "
     "r4_load_classderef__C.pyc 的根；为 RULE-b620fe7fb512 (LOAD_CLASSDEREF) "
     "提供 agv2:1121 guard-true 下 LOAD_CLASSDEREF 成员观测（该 opcode 仅存在"
     "于类体 code object，模块根结构性不可达）"),
]

# trial variants (src2), fixed entry ids R4A12..R4A21
# (src2 stem, merged corpus stem, form, host, depth, variant, target rule)
TRIAL_VARIANTS = [
    ("p05b_lambda_expr", "r4_lambda_expr", "Lambda", "module-level", "d1",
     "lambda-expr", "RULE-4773744d80c4 <lambda> / RULE-bfbc22d0d1e3 Lambda"),
    ("p05c_lambda_default", "r4_lambda_default", "Lambda", "module-level", "d1",
     "lambda-default", "RULE-4773744d80c4 <lambda> / RULE-bfbc22d0d1e3 Lambda"),
    ("p07b_while_true", "r4_while_true", "While", "module-level", "d1",
     "while-true", "RULE-d46e58a97d98 Iter"),
    ("p07c_walrus_while", "r4_walrus_while", "While", "module-level", "d1",
     "walrus-while", "RULE-d46e58a97d98 Iter"),
    ("p07d_head_consts", "r4_head_consts", "If", "module-level", "d1",
     "head-consts", "RULE-d46e58a97d98 Iter"),
    ("p07e_tuple_if", "r4_tuple_if", "If", "module-level", "d1",
     "tuple-if", "RULE-d46e58a97d98 Iter"),
    ("p07f_walrus_tuple_if", "r4_walrus_tuple_if", "If", "module-level", "d1",
     "walrus-tuple-if", "RULE-d46e58a97d98 Iter"),
    ("p07g_walrus_if_while", "r4_walrus_if_while", "If", "module-level", "d1",
     "walrus-if-while", "RULE-d46e58a97d98 Iter"),
    ("p07h_walrus_while_inside", "r4_walrus_while_inside", "If",
     "module-level", "d1", "walrus-while-inside", "RULE-d46e58a97d98 Iter"),
    ("p07i_walrus_pass_then", "r4_walrus_pass_then", "If", "module-level",
     "d1", "walrus-pass-then", "RULE-d46e58a97d98 Iter"),
]


def repo_path(rel):
    return os.path.join(REPO, rel.replace("/", os.sep))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text(rel):
    with io.open(repo_path(rel), "r", encoding="utf-8-sig") as fh:
        return fh.read()


def bind_name(rel):
    """co_filename convention: repo-relative path with backslashes."""
    return rel.replace("/", "\\")


def find_nested(module_code, name):
    """Deterministic breadth-first selection of a nested code object by name."""
    queue = [module_code]
    while queue:
        code = queue.pop(0)
        for const in code.co_consts:
            if hasattr(const, "co_name"):
                if const.co_name == name:
                    return const
                queue.append(const)
    raise LookupError("nested code object %r not found" % name)


def build_body(src_text, co_filename, root_name=None):
    """Compile and marshal a pyc body; double-compile determinism check.

    Returns (body_bytes, code).  The body is the standard 16-byte 3.11 pyc
    header (magic, flags 0, mtime 0, source size) + marshal.dumps(code).
    When root_name is given the nested code object with that co_name is
    promoted to the marshaled root (root-promotion entry).
    """
    code1 = compile(src_text, co_filename, "exec", dont_inherit=True)
    code2 = compile(src_text, co_filename, "exec", dont_inherit=True)
    if root_name is not None:
        code1 = find_nested(code1, root_name)
        code2 = find_nested(code2, root_name)
    body1 = (importlib.util.MAGIC_NUMBER
             + struct.pack("<III", 0, 0, len(src_text.encode("utf-8")))
             + marshal.dumps(code1))
    body2 = (importlib.util.MAGIC_NUMBER
             + struct.pack("<III", 0, 0, len(src_text.encode("utf-8")))
             + marshal.dumps(code2))
    if body1 != body2:
        raise SystemExit("determinism failure: double build differs for %r"
                         % co_filename)
    return body1, code1


def write_pyc(rel_pyc, body):
    abs_pyc = repo_path(rel_pyc)
    os.makedirs(os.path.dirname(abs_pyc), exist_ok=True)
    with open(abs_pyc, "wb") as fh:
        fh.write(body)
    # verify on-disk bytes match the built body (write-integrity check)
    with open(abs_pyc, "rb") as fh:
        if fh.read() != body:
            raise SystemExit("write integrity failure: %s" % rel_pyc)
    return sha256_file(abs_pyc)


def make_entry(eid, form, host, depth, variant, p_j, p_j_sha, p_j_lines,
               pyc, pyc_sha, note, input_note):
    return {
        "id": eid,
        "form": form,
        "host": host,
        "depth": depth,
        "variant": variant,
        "row": "NEW",
        "required_evidence": [{
            "kind": "probe",
            "pyc": pyc,
            "note": note,
        }],
        "status": "covered",
        "source": SOURCE_FIELD,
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
        "p_j": p_j,
        "p_j_sha256": p_j_sha,
        "p_j_lines": p_j_lines,
        "pyc": pyc,
        "pyc_sha256": pyc_sha,
        "pyc_present": True,
        "pyc_loadable": None,
        "input_model": {
            "kind": "module",
            "calls": [],
            "seed": 0,
            "note": input_note,
        },
        "entrypoint": "module",
        "host_prelude_reason":
            "host prelude is not derived from the probe source in J v2",
    }


MINI_NOTE = ("R4a corpus entry (round13_b1); measured only (decompile "
             "pipelines), never executed")


def build_module_entry(idx, stem, form, host, depth, variant, note,
                       src_dir=CORPUS_DIR):
    """Build the module-root pyc + entry for a corpus source."""
    src_rel = "%s/%s.py" % (src_dir, stem)
    pyc_rel = "%s/%s.pyc" % (src_dir, stem)
    src_text = read_text(src_rel)
    body, _code = build_body(src_text, bind_name(src_rel))
    pyc_sha = write_pyc(pyc_rel, body)
    entry = make_entry(
        "JS-B1-R4A%02d" % idx, form, host, depth, variant,
        src_rel, sha256_file(repo_path(src_rel)), len(src_text.splitlines()),
        pyc_rel, pyc_sha, note, MINI_NOTE)
    return entry, pyc_sha


def build_promoted_entry(idx, stem, root_name, suffix, required_opcode,
                         form, host, depth, variant, note):
    """Build the promoted-root pyc + entry (root-promotion corpus)."""
    src_rel = "%s/%s.py" % (CORPUS_DIR, stem)
    pyc_rel = "%s/%s__%s.pyc" % (CORPUS_DIR, stem, suffix)
    src_text = read_text(src_rel)
    body, code = build_body(src_text, bind_name(src_rel), root_name=root_name)
    ops = [i.opname for i in dis.get_instructions(code)]
    if required_opcode not in ops:
        raise SystemExit("promoted root %r lacks %s" % (root_name,
                                                        required_opcode))
    if code.co_name == "<module>":
        raise SystemExit("promoted root selection returned the module")
    pyc_sha = write_pyc(pyc_rel, body)
    input_note = (
        "R4a promoted-root entry: nested code object %r of %s (CPython 3.11 "
        "compile product, selected by co_name) promoted to the pyc root of "
        "%s; judge co_name branch runs top_level_code=None (product default "
        "path); measured only (decompile pipelines), never executed"
        % (root_name, src_rel, pyc_rel))
    entry = make_entry(
        "JS-B1-R4A%02d" % idx, form, host, depth, variant,
        src_rel, sha256_file(repo_path(src_rel)), len(src_text.splitlines()),
        pyc_rel, pyc_sha, note, input_note)
    return entry, pyc_sha, code


def build_trial_variant_entry(idx, src2_stem, form, host, depth, variant,
                              note):
    """Mini-chain trial entry for a src2 variant (scratch pyc, not corpus)."""
    src_rel = "%s/%s.py" % (SRC2_DIR, src2_stem)
    pyc_rel = "%s/%s.pyc" % (MINI_PYC_DIR, src2_stem)
    src_text = read_text(src_rel)
    body, _code = build_body(src_text, bind_name(src_rel))
    pyc_sha = write_pyc(pyc_rel, body)
    entry = make_entry(
        "JS-B1-R4A%02d" % idx, form, host, depth, variant,
        src_rel, sha256_file(repo_path(src_rel)), len(src_text.splitlines()),
        pyc_rel, pyc_sha,
        "R4a src2 试链变体（小链验证，未落地语料；目标：%s）" % note,
        "R4a src2 trial variant (mini-chain only); measured only "
        "(decompile pipelines), never executed")
    return entry, pyc_sha


def land_variant(src2_stem, corpus_stem):
    """Verbatim source copy of a flipped variant into the round13_b1 corpus."""
    src_rel = "%s/%s.py" % (SRC2_DIR, src2_stem)
    dst_rel = "%s/%s.py" % (CORPUS_DIR, corpus_stem)
    src_bytes = open(repo_path(src_rel), "rb").read()
    with open(repo_path(dst_rel), "wb") as fh:
        fh.write(src_bytes)
    if open(repo_path(dst_rel), "rb").read() != src_bytes:
        raise SystemExit("variant landing failed: %s" % dst_rel)
    return dst_rel


def dump_json(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["mini", "v7"], required=True)
    parser.add_argument("--merge-variants", default="",
                        help="comma list of flipped src2 stems to land in v7")
    args = parser.parse_args()

    report = {"mode": args.mode, "pycs": [], "entries": []}
    entries = []
    idx = 0
    for stem, form, host, depth, variant, note in MODULE_CORPUS:
        idx += 1
        entry, pyc_sha = build_module_entry(idx, stem, form, host, depth,
                                            variant, note)
        entries.append(entry)
        report["pycs"].append({"entry": entry["id"], "pyc": entry["pyc"],
                               "pyc_sha16": pyc_sha[:16],
                               "pyc_sha256": pyc_sha,
                               "kind": "module-root"})
    for (stem, root_name, suffix, required_opcode, form, host, depth,
         variant, note) in PROMOTED_CORPUS:
        idx += 1
        entry, pyc_sha, code = build_promoted_entry(
            idx, stem, root_name, suffix, required_opcode, form, host,
            depth, variant, note)
        entries.append(entry)
        report["pycs"].append({
            "entry": entry["id"], "pyc": entry["pyc"],
            "pyc_sha16": pyc_sha[:16], "pyc_sha256": pyc_sha,
            "kind": "promoted-root", "root_co_name": code.co_name,
            "root_firstlineno": code.co_firstlineno,
            "root_cellvars": list(code.co_cellvars),
            "root_freevars": list(code.co_freevars)})
    corpus_entries = list(entries)

    merged = [s.strip() for s in args.merge_variants.split(",") if s.strip()]
    if args.mode == "mini":
        for (src2_stem, _cs, form, host, depth, variant, note) \
                in TRIAL_VARIANTS:
            idx += 1
            entry, pyc_sha = build_trial_variant_entry(
                idx, src2_stem, form, host, depth, variant, note)
            entries.append(entry)
            report["pycs"].append({
                "entry": entry["id"], "pyc": entry["pyc"],
                "pyc_sha16": pyc_sha[:16], "pyc_sha256": pyc_sha,
                "kind": "trial-variant"})
        dump_json(MINI_JSPACE, {"entries": entries})
        print("[r4a] mini jspace: %d entries -> %s"
              % (len(entries), os.path.relpath(MINI_JSPACE, REPO)))
    else:
        # v7: land flipped variants as corpus, then extend the v6 jspace
        by_src2 = {v[0]: v for v in TRIAL_VARIANTS}
        for src2_stem in merged:
            if src2_stem not in by_src2:
                raise SystemExit("unknown variant stem: %s" % src2_stem)
            (_s, corpus_stem, form, host, depth, variant, note) = \
                by_src2[src2_stem]
            land_variant(src2_stem, corpus_stem)
            vidx = 12 + [v[0] for v in TRIAL_VARIANTS].index(src2_stem)
            entry, pyc_sha = build_module_entry(
                vidx, corpus_stem, form, host, depth, variant,
                "R4a 落地变体（src2 %s.py 试链翻转后并入；目标：%s）"
                % (src2_stem, note))
            corpus_entries.append(entry)
            report["pycs"].append({
                "entry": entry["id"], "pyc": entry["pyc"],
                "pyc_sha16": pyc_sha[:16], "pyc_sha256": pyc_sha,
                "kind": "landed-variant", "src2_stem": src2_stem})

        with io.open(V6_JSPACE, encoding="utf-8-sig") as fh:
            v6 = json.load(fh)
        v7 = dict(v6)
        v7["entries"] = list(v6["entries"]) + corpus_entries
        dump_json(V7_JSPACE, v7)
        v7_sha = sha256_file(V7_JSPACE)
        print("[r4a] v7 jspace: %d entries (%d v6 + %d new) -> %s"
              % (len(v7["entries"]), len(v6["entries"]), len(corpus_entries),
                 os.path.relpath(V7_JSPACE, REPO)))
        print("[r4a] v7 sha16=%s" % v7_sha[:16])
        print("[r4a] v7 sha256=%s" % v7_sha)
        report["v7"] = {
            "path": os.path.relpath(V7_JSPACE, REPO).replace(os.sep, "/"),
            "entries": len(v7["entries"]),
            "v6_entries": len(v6["entries"]),
            "new_entries": len(corpus_entries),
            "sha16": v7_sha[:16], "sha256": v7_sha}

    report["entries"] = [
        {"id": e["id"], "p_j": e["p_j"], "pyc": e["pyc"],
         "form": e["form"], "host": e["host"], "depth": e["depth"],
         "variant": e["variant"]}
        for e in (entries if args.mode == "mini" else corpus_entries)]
    dump_json(BUILD_REPORT, report)
    print("[r4a] build report -> %s" % os.path.relpath(BUILD_REPORT, REPO))
    for p in report["pycs"]:
        print("[r4a]   %-12s %-58s sha16=%s" % (
            p["kind"], p["pyc"], p["pyc_sha16"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
