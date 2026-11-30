# -*- coding: utf-8 -*-
"""R3N shape dis-verification: zero-store, attr-augassign-boolop, try/finally+comp.

Writes UTF-8 report to test_repros/stage3_scratch/_r3n_dis_check.txt.
"""
import dis
import io
import os
import sys
import types

REPO = r"F:\Downloads\pythoncdc-main"
OUT = os.path.join(REPO, "test_repros", "stage3_scratch", "_r3n_dis_check.txt")

ZERO_STORE = "1\n"

ATTR_AUG = (
    "def r3n_attr_target(obj, lhs, rhs):\n"
    "    obj.attr += lhs and rhs\n"
)

TRYFIN_LISTCOMP = (
    "def r3n_tryfin_comp(xs, cleanup):\n"
    "    try:\n"
    "        return [x + 1 for x in xs]\n"
    "    finally:\n"
    "        cleanup()\n"
)

TRYFIN_DICTCOMP = (
    "def r3n_tryfin_dictcomp(d, cleanup):\n"
    "    try:\n"
    "        return {k: v for k, v in d.items()}\n"
    "    finally:\n"
    "        cleanup()\n"
)

E09B_PYC = os.path.join(REPO, "test_repros", "round3", "e09b_g6_async_comps.pyc")


def dis_code(code):
    buf = io.StringIO()
    dis.dis(code, file=buf, depth=0)
    return buf.getvalue()


def exc_table_lines(code):
    buf = io.StringIO()
    try:
        dis.dis(code, file=buf, depth=0)
        full = buf.getvalue()
    except Exception as exc:  # pragma: no cover
        return "exc-table dump failed: %r" % exc
    lines = []
    grab = False
    for ln in full.splitlines():
        if "ExceptionTable" in ln:
            grab = True
        if grab:
            lines.append(ln)
    return "\n".join(lines) if lines else "(no ExceptionTable section)"


def nested_codes(code):
    found = []
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            found.append(c)
            found.extend(nested_codes(c))
    return found


def opcode_names(code):
    return [i.opname for i in dis.get_instructions(code)]


def main():
    report = []

    def w(s=""):
        report.append(s)

    # ---- 1. zero-store module ----
    code = compile(ZERO_STORE, "test_repros\\round13_b1\\r3n_zero_store.py",
                   "exec", dont_inherit=True)
    ops = opcode_names(code)
    nested = nested_codes(code)
    w("=" * 72)
    w("[1] ZERO-STORE module: '1' (no docstring)")
    w("=" * 72)
    w(dis_code(code))
    w("module opnames: %s" % ops)
    w("nested code objects: %d" % len(nested))
    stores = [o for o in ops if o.startswith("STORE") or o == "MAKE_CELL"]
    w("STORE*/MAKE_CELL in module code: %r  -> %s"
      % (stores, "PASS (none)" if not stores else "FAIL"))
    all_ops = list(ops)
    for nc in nested:
        all_ops.extend(opcode_names(nc))
    any_store = [o for o in all_ops if o.startswith("STORE") or o == "MAKE_CELL"]
    w("STORE*/MAKE_CELL anywhere (incl. nested): %r -> %s"
      % (any_store, "PASS (none)" if not any_store else "FAIL"))

    # ---- 2. attr augassign + boolop ----
    code = compile(ATTR_AUG, "test_repros\\round13_b1\\r3n_attr_augassign.py",
                   "exec", dont_inherit=True)
    w("")
    w("=" * 72)
    w("[2] ATTR-AUGASSIGN-BOOLOP module")
    w("=" * 72)
    w(dis_code(code))
    fcode = [c for c in code.co_consts if isinstance(c, types.CodeType)][0]
    w("-- function body dis --")
    w(dis_code(fcode))
    fops = opcode_names(fcode)
    checks = {
        "STORE_ATTR present": "STORE_ATTR" in fops,
        "BINARY_OP present": "BINARY_OP" in fops,
        "boolop JUMP_IF_FALSE_OR_POP present": "JUMP_IF_FALSE_OR_POP" in fops,
        "no STORE_SUBSCR": "STORE_SUBSCR" not in fops,
        "no BINARY_SUBSCR": "BINARY_SUBSCR" not in fops,
    }
    for k, v in checks.items():
        w("  %-42s %s" % (k, "PASS" if v else "FAIL"))
    binop_args = [(i.opname, i.argval) for i in dis.get_instructions(fcode)
                  if i.opname == "BINARY_OP"]
    w("  BINARY_OP args (need >=13 for inplace): %r" % binop_args)

    # ---- 3. try/finally + return listcomp ----
    for title, src, fname in (
            ("[3] TRY/FINALLY + RETURN LISTCOMP", TRYFIN_LISTCOMP,
             "test_repros\\round13_b1\\r3n_tryfin_comp.py"),
            ("[4] TRY/FINALLY + RETURN DICTCOMP", TRYFIN_DICTCOMP,
             "test_repros\\round13_b1\\r3n_tryfin_dictcomp.py")):
        code = compile(src, fname, "exec", dont_inherit=True)
        w("")
        w("=" * 72)
        w("%s module dis" % title)
        w("=" * 72)
        w(dis_code(code))
        fcode = [c for c in code.co_consts if isinstance(c, types.CodeType)][0]
        w("-- function body dis --")
        w(dis_code(fcode))
        w("-- function exception table --")
        w(exc_table_lines(fcode))
        fops = opcode_names(fcode)
        w("  PUSH_EXC_INFO in function: %s" % ("PUSH_EXC_INFO" in fops))
        w("  RESUME positions: %r"
          % [i.offset for i in dis.get_instructions(fcode) if i.opname == "RESUME"])

    # ---- 5. e09b comparison (known TRUE run for rule 6) ----
    w("")
    w("=" * 72)
    w("[5] e09b_g6_async_comps.pyc (known positive run) - a_one")
    w("=" * 72)
    if os.path.exists(E09B_PYC):
        with open(E09B_PYC, "rb") as fh:
            data = fh.read()
        mod = marshal.loads(data[16:])
        a_one = None
        for c in nested_codes(mod):
            if c.co_name == "a_one":
                a_one = c
                break
        if a_one is not None:
            w(dis_code(a_one))
            w("-- a_one exception table --")
            w(exc_table_lines(a_one))
        else:
            w("a_one not found; nested names: %r" % [c.co_name for c in nested_codes(mod)])
    else:
        w("pyc missing: %s" % E09B_PYC)

    text = "\n".join(report) + "\n"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("[ok] wrote %s (%d bytes)" % (OUT, len(text)))
    return 0


if __name__ == "__main__":
    import marshal  # noqa: F401  (used in section 5)
    sys.exit(main())
