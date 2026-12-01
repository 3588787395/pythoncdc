# -*- coding: utf-8 -*-
"""R4b build script (round13 stage-3 R4b batch).

Compiles the round13_b1 R4b corpus, builds the pycs, runs a double-build
determinism check on every pyc, and assembles the judgment spaces:

  --mode mini
      build all R4b corpus pycs and write the mini-chain jspace (new entries
      only) for the pre-validation judge run:
      test_repros/stage3_scratch/_r4b_mini1_jspace.json

  --mode v8
      write test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json =
      the v7 judgment space + the R4b entries.

Entry ids are fixed: JS-B1-R4B01, JS-B1-R4B02, ... in MODULE_CORPUS order.

usage (repo root):
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4b_build_v8.py --mode mini
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4b_build_v8.py --mode v8
"""
import argparse
import dis
import hashlib
import importlib.util
import io
import json
import marshal
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

CORPUS_DIR = "test_repros/round13_b1"

V7_JSPACE = os.path.join(HERE, "judgment_space_stage3_b1_v7.json")
V8_JSPACE = os.path.join(HERE, "judgment_space_stage3_b1_v8.json")
MINI_JSPACE = os.path.join(HERE, "_r4b_mini1_jspace.json")
BUILD_REPORT = os.path.join(HERE, "_r4b_build_report.json")

SOURCE_FIELD = "test_repros/stage3_scratch/_r4b_build_v8.py"

# (stem, form, host, depth, variant, required opname in module root, note)
# required opname None = no opcode requirement (module root).
MODULE_CORPUS = [
    ("r4b_extarg_flip", "If", "module-level", "d1", "extarg-flip-then-const",
     "EXTENDED_ARG",
     "R4b 证明位语料（EXTENDED_ARG 正向见证）：walrus-if 头块藏 300 个常量引用"
     "（头块从不被 24 锚扫描——p07 系十探针实测），then 分支块首指令为 "
     "EXTENDED_ARG 前缀 LOAD_CONST（常量索引 301≥256，CPython 3.11 oparg 8 位）；"
     "then 块是全 run 第一个被扫描块（rag:69525 漏斗），run 首评即守真+投影真，"
     "为 RULE-9b74da19b3e2 (EXTENDED_ARG) 提供 guard-true 下 EXTENDED_ARG 成员观测"
     "（判官复刻 3 次实测 projection_true=1；v6/v7 语料无任何 EXTENDED_ARG 指令为"
     " so=False 第一层原因，观测面先关闭为第二层原因）"),
    ("r4b_setupann_flip", "AnnAssign", "module-level", "d1",
     "setup-annotations-ternary-annot", "SETUP_ANNOTATIONS",
     "R4b 证明位语料（SETUP_ANNOTATIONS 正向见证）：模块级 AnnAssign + 三元初值"
     "（x: int = (10 if c else 20)）使模块根出现 SETUP_ANNOTATIONS 指令，"
     "为 RULE-bed4750b6923 关闭指令面缺口；probe2 实测 q11 形状 27 evals/1 true"),
    ("r4b_slice_flip", "Slice", "f-string-format", "d1",
     "fstring-value-tuple-of-slices", None,
     "R4b 证明位语料（Slice 正向见证）：f-string 值位/格式位嵌 Subscript(Tuple("
     "Slice,...)) 电池（s1/s2/s3）；s2 f'{a[1:2, ::3]}' 经 "
     "_generate_formatted_value_from_dict:4255 原始 Subscript 字典入链，"
     "cg:2915（RULE-1dc9e2f98754）Tuple 成员观测为真；probe3 实测翻转（channel 确认）"),
    ("r4b_invert_flip", "UnaryOp", "function-body", "d1",
     "invert-then-ternary-preload", None,
     "R4b 证明位语料（UNARY_INVERT 正向见证）：UNARY_INVERT 位于前导语句"
     "（y = ~x），随后三元 if-exp 的 preload 扫描窗覆盖 ~x 所在块，"
     "rag:60495（RULE-097f2c50ba6b）subj='UNARY_INVERT' 守真；"
     "probe4 实测 u8/u9/u10 三形状均翻"),
    ("r4b_nested_func_flip", "Name", "module-level", "d1",
     "dunder-name-module-load", "LOAD_NAME",
     "R4b 证明位语料（__NESTED_FUNC__ 正向见证）：模块级 dunder 名"
     " __NESTED_FUNC__ 的 STORE_NAME→LOAD_NAME 链；cg:3083（RULE-938087af729e）"
     "node.name == '__NESTED_FUNC__' 在 Name 分支为真；probe2 实测 286 evals/1 true"),
    ("r4b_kop_flip", "BoolOp", "comprehension-scope", "d2",
     "listcomp-and-or-ternary-kop", None,
     "R4b 证明位语料（_kop_names 正向见证）：列表推导元素 (x or y) and "
     "('p' if z else 'q')；comp_gen:3977（RULE-aca0cb9d01d5）_kop_names 成员"
     " LOAD_FAST 进窗观测为真；probe2 实测 6 evals/1 true（k3）"),
    ("r4b_pre_store_flip", "With", "async-func-body", "d2",
     "async-with-await-walrus-ternary-prestore", None,
     "R4b 证明位语料（_pre_store_ops 正向见证）：async 函数 + with ctx as f + "
     "await h() + return sink((f := 1), b if c else 0)：walrus-on-target 落入"
     "调用实参三元 cond 的 preload 扫描窗，rag:59341（RULE-1ebd3fdc3786）"
     "subj='STORE_FAST' 守真；probe4 实测 w5/w6/w7 三形状均翻"),
    ("r4b_truepol_flip", "IfExp", "loop-body", "d2",
     "true-polarity-vdia-not-cond", None,
     "R4b 证明位语料（_TRUE_POLARITY 正向见证）：值菱形 Return 折叠"
     "（_try_build_value_diamond_return，rag:20006 唯一调用点）走 IfRegion 发射"
     "路径；not d 使 cond 尾跳为 POP_JUMP_FORWARD_IF_TRUE（真极性），"
     "rag:56597（RULE-d0e49b29cc07）翻转；probe5 实测 t12/t13 均翻"),
    ("r4b_b68_flip", "Try", "loop-body", "d2",
     "b68-with-in-finally-machinery", None,
     "R4b 证明位语料（_b68_machinery 正向见证）：for+try/finally+finally 内 "
     "with+continue 骨架；_b68_is_tryfin_tail_releasable（rag:5498）扫描的区域"
     "尾随块含 with 异常装配块（PUSH_EXC_INFO），machinery 元组成员观测为真"
     "（RULE-e4932ccfc508）；probe5 实测 1 true（subj='PUSH_EXC_INFO'）"),
    ("r4b_yieldfrom_flip", "Yield", "generator-func-body", "d2",
     "yield-operand-gdep-fstring-spec", None,
     "R4b 证明位语料（YieldFrom 正向见证）：生成器深宿主（for→if→while→return）"
     "+ f-string 格式位嵌套替换域 -(yield w)；UnaryOp(Yield) 字典经 "
     "_generate_formatted_value_from_dict:4255 → _generate_expression → "
     "_get_dict_expr_precedence(Yield)（cg:4742）成员 ('Yield','YieldFrom') "
     "观测为真（RULE-0453cb2cf048 第二锚点；2981 锚点经 SEND 块分割机制证明"
     "不可达）；probe6 实测 yf15/yf19 均翻"),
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


def build_body(src_text, co_filename):
    """Compile and marshal a pyc body; double-compile determinism check."""
    code1 = compile(src_text, co_filename, "exec", dont_inherit=True)
    code2 = compile(src_text, co_filename, "exec", dont_inherit=True)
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


MINI_NOTE = ("R4b corpus entry (round13_b1); measured only (decompile "
             "pipelines), never executed")


def build_module_entry(idx, stem, form, host, depth, variant, required_op,
                       note):
    """Build the module-root pyc + entry for a corpus source."""
    src_rel = "%s/%s.py" % (CORPUS_DIR, stem)
    pyc_rel = "%s/%s.pyc" % (CORPUS_DIR, stem)
    src_text = read_text(src_rel)
    body, code = build_body(src_text, bind_name(src_rel))
    if required_op is not None:
        ops = [i.opname for i in dis.get_instructions(code)]
        if required_op not in ops:
            raise SystemExit("module root %r lacks %s (stem %s)"
                             % (src_rel, required_op, stem))
    pyc_sha = write_pyc(pyc_rel, body)
    entry = make_entry(
        "JS-B1-R4B%02d" % idx, form, host, depth, variant,
        src_rel, sha256_file(repo_path(src_rel)), len(src_text.splitlines()),
        pyc_rel, pyc_sha, note, MINI_NOTE)
    return entry, pyc_sha


def dump_json(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["mini", "v8"], required=True)
    args = parser.parse_args()

    report = {"mode": args.mode, "pycs": [], "entries": []}
    entries = []
    idx = 0
    for (stem, form, host, depth, variant, required_op, note) in MODULE_CORPUS:
        idx += 1
        entry, pyc_sha = build_module_entry(idx, stem, form, host, depth,
                                            variant, required_op, note)
        entries.append(entry)
        report["pycs"].append({"entry": entry["id"], "pyc": entry["pyc"],
                               "pyc_sha16": pyc_sha[:16],
                               "pyc_sha256": pyc_sha,
                               "kind": "module-root", "stem": stem})

    if args.mode == "mini":
        dump_json(MINI_JSPACE, {"entries": entries})
        print("[r4b] mini jspace: %d entries -> %s"
              % (len(entries), os.path.relpath(MINI_JSPACE, REPO)))
    else:
        with io.open(V7_JSPACE, encoding="utf-8-sig") as fh:
            v7 = json.load(fh)
        v8 = dict(v7)
        v8["entries"] = list(v7["entries"]) + entries
        dump_json(V8_JSPACE, v8)
        v8_sha = sha256_file(V8_JSPACE)
        print("[r4b] v8 jspace: %d entries (%d v7 + %d new) -> %s"
              % (len(v8["entries"]), len(v7["entries"]), len(entries),
                 os.path.relpath(V8_JSPACE, REPO)))
        print("[r4b] v8 sha16=%s" % v8_sha[:16])
        print("[r4b] v8 sha256=%s" % v8_sha)
        report["v8"] = {
            "path": os.path.relpath(V8_JSPACE, REPO).replace(os.sep, "/"),
            "entries": len(v8["entries"]),
            "v7_entries": len(v7["entries"]),
            "new_entries": len(entries),
            "sha16": v8_sha[:16], "sha256": v8_sha}

    report["entries"] = [
        {"id": e["id"], "p_j": e["p_j"], "pyc": e["pyc"],
         "form": e["form"], "host": e["host"], "depth": e["depth"],
         "variant": e["variant"]}
        for e in entries]
    dump_json(BUILD_REPORT, report)
    print("[r4b] build report -> %s" % os.path.relpath(BUILD_REPORT, REPO))
    for p in report["pycs"]:
        print("[r4b]   %-12s %-58s sha16=%s" % (
            p["kind"], p["pyc"], p["pyc_sha16"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
