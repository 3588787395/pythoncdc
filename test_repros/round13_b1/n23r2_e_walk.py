"""n23r2_e - iter 4 (iteration cap exceeded by one; flagged for lead review):
comp block ending in a non-jump instruction at a REAL jump-target boundary.

`x = [v for v in xs]; while d: pass; return x` compiles to
  B1: [comp-call instrs..., STORE_FAST x]   <- ends at L_head boundary;
      last instr non-jump (STORE_FAST), boundary is a genuine jump target
  B2: L_head: [LOAD d, POP_JUMP_FORWARD_IF_FALSE L_exit, JUMP_BACKWARD L_head]
  B3: L_exit: [LOAD x, RETURN_VALUE]
cg:728-731 gate: last comp block, last instr not JUMP* -> passes;
_ret_succ scan: B2 is not a trivial single-RETURN block -> None;
walker called: B2 user instrs non-empty, head LOAD d not in _frame_heads
{PUSH_EXC_INFO, CHECK_EXC_MATCH, CHECK_EG_MATCH} -> @840 FALSE eval;
B2 ends JUMP_BACKWARD != RETURN_VALUE -> filtered @846; walker returns None.
Expected: _frame_heads evals=1 true=0 false=1, runs(reach/true/false_only)=1/0/1
- false-only. (Prior iters: (1) if-wrapper ended JUMP_FORWARD -> gate fail;
(2) try/finally return-comp -> no block boundary after CALL, no successors ->
0 evals.)
"""


def n23r2_e_walk(xs, d):
    x = [v for v in xs]
    while d:
        pass
    return x
