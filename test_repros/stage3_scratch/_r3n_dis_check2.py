# -*- coding: utf-8 -*-
"""R3N probe shape dis-verification (round 2).

Verifies the bytecode layout of the five R3N probe sources in
test_repros/round13_b1/ against the structural requirements of the target
rules:

  r3n_zero_store      zero STORE_*/MAKE_CELL instructions anywhere (rules
                      STORE_FAST/STORE_GLOBAL/STORE_NAME at agv2:938 strict
                      false-only negative)
  r3n_attr_augassign  STORE_ATTR + BINARY_OP 13 + boolop, zero subscr opcodes
                      (rule 'subscr' at region_ast_generator.py:53656)
  r3n_await_comp      await-comprehension return; whole module has zero
                      PUSH_EXC_INFO/CHECK_EXC_MATCH/CHECK_EG_MATCH, so every
                      comprehension_generator.py:840 evaluation is FALSE by
                      construction (rule _frame_heads negative)
  r3n_for_await_comp  a_one-like backup (async-for + if guard), whole module
                      zero frame-head opcodes
  r3n_tryfin_comp     evidence shape: the finally handler successor starts
                      with PUSH_EXC_INFO (:840 TRUE) - documents why
                      try/finally cannot be the rule-6 negative

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_dis_check2.py
"""
import dis
import io
import os

REPO = r"F:\Downloads\pythoncdc-main"
N_DIR = os.path.join(REPO, "test_repros", "round13_b1")
OUT = os.path.join(REPO, "test_repros", "stage3_scratch", "_r3n_dis_check2.txt")

FRAME_HEADS = ("PUSH_EXC_INFO", "CHECK_EXC_MATCH", "CHECK_EG_MATCH")
STEMS = ("r3n_zero_store", "r3n_attr_augassign", "r3n_await_comp",
         "r3n_for_await_comp", "r3n_tryfin_comp")


def load(stem):
    path = os.path.join(N_DIR, stem + ".py")
    with open(path, "r", encoding="utf-8") as fh:
        src = fh.read()
    return compile(src, "test_repros\\round13_b1\\%s.py" % stem, "exec",
                   dont_inherit=True)


def walk_codes(code):
    out = [code]
    for c in code.co_consts:
        if hasattr(c, "co_code"):
            out.extend(walk_codes(c))
    return out


def instrs(code):
    return list(dis.get_instructions(code))


def dump_code(out, code, label):
    out.write("=" * 78 + "\n")
    out.write("%s co_name=%r firstlineno=%d flags=0x%x exc_table=%r\n"
              % (label, code.co_name, code.co_firstlineno, code.co_flags,
                 code.co_exceptiontable))
    buf = io.StringIO()
    dis.dis(code, file=buf, depth=0)
    out.write(buf.getvalue())


def check_zero_store(out, ok):
    code = load("r3n_zero_store")
    codes = walk_codes(code)
    all_ops = [i.opname for c in codes for i in instrs(c)]
    bad = sorted({o for o in all_ops
                  if o.startswith("STORE_") or o == "MAKE_CELL"})
    mods = [i.opname for i in instrs(code)]
    out.write("[1] r3n_zero_store: module opnames=%r\n" % (mods,))
    out.write("    nested code objects=%d; store/make_cell anywhere=%r\n"
              % (len(codes) - 1, bad))
    passed = (not bad and len(codes) == 1 and mods[0] == "RESUME"
              and "LOAD_NAME" in mods and "POP_TOP" in mods
              and mods[-1] == "RETURN_VALUE")
    out.write("    [%s]\n" % ("PASS" if passed else "FAIL"))
    return ok and passed


def check_attr(out, ok):
    code = load("r3n_attr_augassign")
    codes = walk_codes(code)
    fn = [c for c in codes if c.co_name == "r3n_attr_target"][0]
    fn_ops = [(i.opname, i.arg) for i in instrs(fn)]
    all_ops = [i.opname for c in codes for i in instrs(c)]
    subs = sorted({o for o in all_ops if "SUBSCR" in o})
    passed = ("STORE_ATTR" in [o for o, _ in fn_ops]
              and ("BINARY_OP", 13) in fn_ops
              and "JUMP_IF_FALSE_OR_POP" in [o for o, _ in fn_ops]
              and not subs)
    out.write("[2] r3n_attr_augassign: fn (opname,arg)=%r\n" % (fn_ops,))
    out.write("    subscr opcodes anywhere=%r\n" % (subs,))
    out.write("    [%s]\n" % ("PASS" if passed else "FAIL"))
    return ok and passed


def check_frame_head_free(out, ok, stem, tag, fn_name):
    code = load(stem)
    codes = walk_codes(code)
    heads = [(c.co_name, i.opname, i.offset)
             for c in codes for i in instrs(c)
             if i.opname in FRAME_HEADS]
    fn = [c for c in codes if c.co_name == fn_name][0]
    fn_ops = [i.opname for i in instrs(fn)]
    has_comp_call = ("MAKE_FUNCTION" in fn_ops and "GET_ITER" in fn_ops
                     and "CALL" in fn_ops and "GET_AWAITABLE" in fn_ops
                     and "SEND" in fn_ops)
    out.write("[%s] %s: frame-head opcodes in whole module=%r\n"
              % (tag, stem, heads))
    out.write("    outer fn opnames=%r\n" % (fn_ops,))
    out.write("    outer fn exception table=%r\n" % (fn.co_exceptiontable,))
    out.write("    comp-call trigger prerequisites (MAKE_FUNCTION/GET_ITER/"
              "CALL/GET_AWAITABLE/SEND): %r\n" % (has_comp_call,))
    passed = (not heads and has_comp_call)
    out.write("    [%s]\n" % ("PASS" if passed else "FAIL"))
    return ok and passed


def check_tryfin(out, ok):
    code = load("r3n_tryfin_comp")
    codes = walk_codes(code)
    heads = [(c.co_name, i.opname, i.offset)
             for c in codes for i in instrs(c)
             if i.opname in FRAME_HEADS]
    fn = [c for c in codes if c.co_name == "r3n_tryfin_comp"][0]
    out.write("[5] r3n_tryfin_comp: frame-head opcodes=%r\n" % (heads,))
    out.write("    outer fn exception table=%r\n" % (fn.co_exceptiontable,))
    out.write("    (evidence shape: finally handler successor starts with "
              "PUSH_EXC_INFO => comprehension_generator.py:840 TRUE; this "
              "shape cannot be the rule-6 negative)\n")
    out.write("    [%s]\n" % ("EVIDENCE" if heads else "UNEXPECTED"))
    return ok  # evidence only


def main():
    out = open(OUT, "w", encoding="utf-8", newline="\n")
    ok = True
    ok = check_zero_store(out, ok)
    ok = check_attr(out, ok)
    ok = check_frame_head_free(out, ok, "r3n_await_comp", "3",
                               "r3n_await_comp")
    ok = check_frame_head_free(out, ok, "r3n_for_await_comp", "4",
                               "r3n_for_await_comp")
    ok = check_tryfin(out, ok)
    out.write("\nSUMMARY: %s\n" % ("ALL STRUCTURAL CHECKS PASS" if ok
                                   else "SOME CHECKS FAILED"))
    for stem in STEMS:
        code = load(stem)
        for c in walk_codes(code):
            dump_code(out, c, "[%s]" % stem)
    out.close()
    print("written:", OUT)
    print("SUMMARY:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
