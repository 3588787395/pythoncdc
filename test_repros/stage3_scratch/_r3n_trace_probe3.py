# -*- coding: utf-8 -*-
"""Block-level trace of the comp-claim path (rag:72508 -> cg:177/178).

For each target pyc, records under sys.settrace:
  - every line event at rag:72508 with frame.f_locals['block'].start_offset
  - every line event at cg:178 with frame.f_locals['block'].start_offset
  - every 'exception' event in region_ast_generator/comprehension_generator
    frames (raised line + exception), to see swallowed failures
Also counts line events at rag:72508/72509 and cg:177/178/179/190/191/281/731/840.

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_trace_probe3.py
"""
import marshal
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_trace_probe3.txt")

TARGETS = [
    "test_repros/round13_b1/r3n_await_comp.pyc",
    "test_repros/round13_b1/r3n_for_await_comp.pyc",
    "test_repros/round3/e09b_g6_async_comps.pyc",
]

WATCHED = {"region_ast_generator.py", "comprehension_generator.py"}
KEY_LINES = {
    ("region_ast_generator.py", 72508),
    ("region_ast_generator.py", 72509),
    ("comprehension_generator.py", 178),
    ("comprehension_generator.py", 179),
    ("comprehension_generator.py", 190),
    ("comprehension_generator.py", 191),
    ("comprehension_generator.py", 281),
    ("comprehension_generator.py", 731),
    ("comprehension_generator.py", 840,
     ),
}


def run_region(pyc_rel, out):
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator

    events = []      # ordered log of 72508/178 events with block offsets
    exceptions = []  # (file, lineno, exc_repr) raised inside watched frames
    counts = {}

    def local_tracer(frame, event, arg):
        base = frame.f_code.co_filename.replace(
            "\\", "/").rsplit("/", 1)[-1]
        if base not in WATCHED:
            return None
        if event == "line":
            key = (base, frame.f_lineno)
            if key in KEY_LINES:
                counts[key] = counts.get(key, 0) + 1
            if (base, frame.f_lineno) in (
                    ("region_ast_generator.py", 72508),
                    ("comprehension_generator.py", 178)):
                blk = frame.f_locals.get("block")
                so = getattr(blk, "start_offset", None)
                fn = frame.f_code.co_name
                events.append("%s:%d %s block.start_offset=%r"
                              % (base[:3], frame.f_lineno, fn, so))
        elif event == "exception":
            exc_type, exc_val, _tb = arg
            if exc_type not in (StopIteration,):
                exceptions.append(
                    "%s:%d raised %s: %s"
                    % (base, frame.f_lineno, exc_type.__name__,
                       str(exc_val)[:120]))
        return local_tracer

    def global_tracer(frame, event, arg):
        if event != "call":
            return None
        base = frame.f_code.co_filename.replace(
            "\\", "/").rsplit("/", 1)[-1]
        if base in WATCHED:
            return local_tracer
        return None

    with open(pyc_rel, "rb") as fh:
        fh.read(16)
        code = marshal.load(fh)
    err = None
    try:
        sys.settrace(global_tracer)
        try:
            cfg = build_cfg(code)
            gen = RegionASTGenerator(
                cfg, top_level_code=code if code.co_name == "<module>"
                else None)
            gen.generate()
        finally:
            sys.settrace(None)
    except BaseException as exc:
        err = "%s: %s" % (type(exc).__name__, exc)
    out.write("%s\n" % ("=" * 74))
    out.write("%s  ERR=%s\n" % (pyc_rel, err))
    for key in sorted(counts, key=lambda k: (k[0], k[1])):
        out.write("  count %-34s %d\n" % ("%s:%d" % key, counts[key]))
    out.write("  events (%d):\n" % len(events))
    for e in events:
        out.write("    %s\n" % e)
    seen = set()
    dedup = [e for e in exceptions
             if not (e in seen or seen.add(e))]
    out.write("  exceptions in watched frames (%d):\n" % len(dedup))
    for e in dedup[:60]:
        out.write("    %s\n" % e)


def main():
    out = open(OUT, "w", encoding="utf-8", newline="\n")
    for t in TARGETS:
        run_region(t, out)
    out.close()
    print("written:", OUT)


if __name__ == "__main__":
    main()
