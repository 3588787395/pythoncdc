"""n23r2_f - iter 3: ternary-region chained assigns (subscr/attr first target,
plain-name continuation) targeting _b54_scan_chain_continuation via the
ternary merge path (rag:64822-64847 -> scan @5013, rule anchor @5059).

Shape: `d['k1'] = x = (1 if c else 2)` compiles to
  [ternary..., COPY 1, LOAD d, LOAD_CONST 'k1', STORE_SUBSCR, STORE_FAST x,
   LOAD_CONST None, RETURN_VALUE]  (one merge block)
rag:64822-64826 finds the first STORE_SUBSCR/STORE_ATTR, :64836 slices
_after_store_instrs = [STORE_FAST x, ...]; the scan at :64847:
  @5045 first instr is not COPY 1 -> skip non-last-target branch
  @5059 STORE_FAST not in _B54_LOADISH_OPS -> FALSE eval (rule anchor)
  @5072 else -> return (None, 0)   [chain not recognized; harmless]
One FALSE eval per function, zero TRUE (no loadish continuation head).
"""


def n23r2_f_tsub(d, c):
    d['k1'] = x = (1 if c else 2)


def n23r2_f_tattr(o, c):
    o.a1 = y = (3 if c else 4)
