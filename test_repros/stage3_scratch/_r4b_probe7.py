# -*- coding: utf-8 -*-
"""R4b probe7: yf21 (yield-from in f-string SPEC) — dump generated source
for both pipelines, yf15 as the working control, to locate where the raw
YieldFrom dict is lost before reaching cg's dict chain (2981/4742).

Usage: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4b_probe7.py
"""
import marshal
import struct
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from core.cfg.cfg_builder import build_cfg
from core.cfg.ast_generator_v2 import generate_ast_v2
from core.cfg.region_ast_generator import RegionASTGenerator
from core.cfg.ast_converter import CFGASTConverter
from core.cfg.code_generator import CFGCodeGenerator

PYCS = {
    "yf15": "test_repros/stage3_scratch/_r4b_probe6_pyc/yf15_spec_unop.pyc",
    "yf19": "test_repros/stage3_scratch/_r4b_probe6_pyc/yf19_spec_binop.pyc",
    "yf21": "test_repros/stage3_scratch/_r4b_probe6_pyc/yf21_spec_yf.pyc",
    "yf17": "test_repros/stage3_scratch/_r4b_probe6_pyc/yf17_spec_bare.pyc",
}


def load_pyc(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        data = f.read()
    return marshal.loads(data[16:])


def run_region(code):
    cfg = build_cfg(code)
    gen = RegionASTGenerator(cfg, top_level_code=(code if code.co_name == "<module>" else None))
    astree = gen.generate()
    conv = CFGASTConverter()
    node = conv.convert(astree)
    out = CFGCodeGenerator()
    return out.generate(node)


def run_v2(code):
    astree = generate_ast_v2(build_cfg(code))
    conv = CFGASTConverter()
    node = conv.convert(astree)
    out = CFGCodeGenerator()
    return out.generate(node)


def main():
    for name, path in PYCS.items():
        code = load_pyc(path)
        for label, fn in (("region", run_region), ("v2", run_v2)):
            try:
                src = fn(code)
                print("=== %s [%s] ===" % (name, label))
                print(src)
            except Exception as e:
                print("=== %s [%s] === EXCEPTION: %r" % (name, label, e))
        print()


if __name__ == "__main__":
    main()
