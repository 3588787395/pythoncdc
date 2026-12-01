# R4B batch — final notes (r4-builder, persisted)

## Status snapshot
- v8 official chain built & judged: jspace sha16 cd7c5cf53130ecbb (1632 entries = 1622 + JS-B1-R4B01..R4B10),
  proof_records sha16 90d15e27568ff72a, manifest sha16 c0f446bac7f6a710.
- Judge: exit 0, total=264 proved=216 open=48 (v7: 207/57). open_reasons: guard_only_symbol_not_observed=4,
  negative_witness_missing=1, no_occurrence_in_J=40, predicate_false_at_site=3. structural_negative_exemptions=7.
- compare_b1 v7→v8: zero_regression=True, newly_proved=9, other_flips=0.
- ALL lead gates pass (hygiene parse=0/fail=0/partial=known-3; canaries fo 0→0 with_true 197→207 monotone;
  monotonicity 0 violations; witness stability: proved 207→216, intersection=207, diffs=0, lost=0, newly=9).

## 9 proved flips (all so=True, all in v8 proof records)
| rule | id | t/f | corpus |
|---|---|---|---|
| UNARY_INVERT | RULE-097f2c50ba6b | 1/91 | r4b_invert_flip.py |
| Slice | RULE-1dc9e2f98754 | 1/385 | r4b_slice_flip.py |
| _pre_store_ops | RULE-1ebd3fdc3786 | 1/12 | r4b_pre_store_flip.py |
| __NESTED_FUNC__ | RULE-938087af729e | 1/23989 | r4b_nested_func_flip.py |
| EXTENDED_ARG | RULE-9b74da19b3e2 | 201/296 | r4b_extarg_flip.py |
| _kop_names | RULE-aca0cb9d01d5 | 1/209 | r4b_kop_flip.py |
| SETUP_ANNOTATIONS | RULE-bed4750b6923 | 1/730 | r4b_setupann_flip.py |
| _TRUE_POLARITY | RULE-d0e49b29cc07 | 1/3 | r4b_truepol_flip.py |
| _b68_machinery | RULE-e4932ccfc508 | 1/204 | r4b_b68_flip.py |
Corpus pyc sha16s: extarg=85545c0065e9b029 setupann=c71ae0dba8c6d579 slice=3e65a84d26e075ea
invert=fb9ef281f3bb35d4 nested_func=b91ceeddde21af0f kop=11237b9e2e8a9deb pre_store=0b4293fc8fd8d3cf
truepol=aa3a7cd208e33e9f b68=bd1726de8d95d2c9 yieldfrom=8c48d28506c022c4.

## LOAD_CLASSDEREF RULE-b620fe7fb512 — TERMINAL: honest open (guard_only_symbol_not_observed), three-layer proof
Probes: _r4b_probe8.py (shapes lcd1/lcd2), _r4b_probe9.py (routing instrumentation, lcd3-7),
_r4b_probe10.py (official-style per-run measurement + ordering log), _r4b_probe11.py (with-shape variants +
store-statement instrumentation; pycs in _r4b_probe11_pyc/).
- Layer 1 (observed, every shape: lcd1-7, w1 with-const, w2 with-chain, w3 plain): the region run resolves the
  rule before the class body — module def statement [LOAD_CONST, MAKE_FUNCTION] linearly reconstructed → guard
  FALSE at 1121; class statement setup [LOAD_BUILD_CLASS, PUSH_NULL, LOAD_CLOSURE, ...] (via
  _build_store_statement → reconstruct → _process_instruction) → LOAD_CLOSURE guard TRUE → TRUE+FALSE →
  run_resolved (rpc:1027-1028) → all class-body LCD guard evals skipped by local_trace (rpc:956) before the
  symbol projection (rpc:1001-1010) can fire.
- Layer 2 (structural): even absent Layer 1, the class-body synthetic prologue __module__ store
  ([COPY_FREE_VARS, LOAD_NAME, STORE_NAME]) routes through the SAME linear path (probe11 store_stmt logs) —
  COPY_FREE_VARS → guard FALSE + LOAD_NAME → guard TRUE — self-resolving within the prologue. CPython emits
  __module__/__qualname__ before any user statement in every class body.
- Layer 3 (observed, isolated v2 runs): the v2 pipeline observes the symbol cleanly — chain-compare shapes
  (lcd3_chain, w2_with_chain): _generate_entry_sequence → _load_instr_to_ast(LOAD_CLASSDEREF) → 3 guard evals
  at line=3205 with subj='LOAD_CLASSDEREF' TRUE at t=0 f=0 UNRESOLVED → projection_true=3. Simple y=w shapes:
  v2 drops the class body statement (no routing). BUT the official driver measures region FIRST then v2 in ONE
  run per pyc (rpc:1143-1168), so region's resolution blocks v2's clean evals.
- Structural bind: LOAD_CLASSDEREF only occurs in class bodies reading enclosing-function cells; such class
  statement setup necessarily contains LOAD_CLOSURE (guard member); the module necessarily contains a function
  creation (MAKE_FUNCTION → guard FALSE); the class body necessarily starts with the __module__ dunder
  (LOAD_NAME → guard TRUE). All precede the first LOAD_CLASSDEREF eval in reconstruction order in both
  pipelines → so=False for EVERY possible corpus module. Symbol reachability at anchors proven: 16 instrumented
  routed calls (probe9/10/11); 3 actual guard evals with the symbol in isolated v2 runs.
- Guard healthy: v8 t=219 (LOAD_CLOSURE/LOAD_NAME/GLOBAL/FAST/DEREF members observed at 1121/3205).

## Other terminals (characterizations)
- YieldFrom RULE-0453cb2cf048: honest open. Region pipeline HOISTS inline yield-from as statement
  (yf21: `yield from w` hoisted + `return f"{''}"` spec emptied); v2 loses f-string spec entirely (yf15: pass).
  Raw {'type':'YieldFrom'} never reaches cg:2981/4742. v8 t 0→1 (4742 guard witness, matched 'Yield').
  Evidence: _r4b_probe7.py source dumps (yf15/17/19/21), pycs _r4b_probe6_pyc/.
- Lambda RULE-bfbc22d0d1e3: honest open, unobservable. All raw {'type':'Lambda'} producers
  (rag:4209, v2:4998, v2:24232, ac:1077) convert to ASTLambda before cg; linear reconstructor emits
  FunctionObject for lambdas (v2:2789-2905); only raw-dict channel into cg is
  _generate_formatted_value_from_dict:4255 carrying only linear-reconstructor-built dicts.
  → node_type=='Lambda' never reaches cg:2876/4744. v8 t 3→3 so=False.
- <lambda> RULE-4773744d80c4: honest open, dead defensive branch. cg:1419's node is ASTFunctionDef (name CAN be
  '<lambda>'); only '<lambda>'-bearing naming source is co_name via ac:1087-1089, but ac:1017 diverts ALL
  co_name=='<lambda>' FunctionObjects to ASTLambda first; v2 FunctionDef producers use real identifiers.
  1938 v6 evals all FALSE.
- Iter RULE-d46e58a97d98: IMPOSSIBLE. No producer of raw {'type':'Iter'} reaches cg:2775 (probe4: ITER CONSUME
  CHAIN=0 — FOR_ITER consumed inside builder machinery, never materialized as dict).
- GenExpr RULE-014265ded990: IMPOSSIBLE. No producer of {'type':'GenExpr'}; comprehensions materialize as
  ASTGeneratorExp/ASTListComp etc. via ac; raw dicts never reach cg. v8 t 3→3.
- _b113_stop_ops RULE-4743f0da62f0: open, all FALSE (134 v6 evals, subjects=LOAD_FAST; stop-op conditions never
  true at comp_gen:2379 site). Corpus attempt r4b_yieldfrom_flip.py kept as positive-witness/guard-heat entry.
- CACHE RULE-87685c80e83d: characterization pending final verify (cfg instruction lists exclude CACHE opcodes →
  guard at v2:2684 never sees opname=='CACHE').

## Remaining checklist — ALL COMPLETE
- [x] Judge log re-capture: _r4b_judge_v8_log.txt (readable UTF-8, Python-side tee). Rerun to scratch outputs
      (_r4b_judge_v8_rerun_records/_manifest.json); official v8 files untouched. Determinism check via
      compare_b1 official vs rerun: regressions=0 newly_proved=0 other_flips=0 zero_regression=True
      (_r4b_compare_official_vs_rerun.json). Rerun totals identical: 264/216/48, same open_reasons,
      same 7 exemptions, runtime 250.4s vs 364s (timing-only difference).
- [x] EXTENDED_ARG witness provenance: witnesses.positive=["JS-AUGASSIGN-021"] in BOTH v7 and v8 (site owner,
      unchanged — occurrence at rag:69525 _rag_is_pure_exception_protocol_block@36). The so=True OBSERVING RUN
      is NEW in v8: r4b_extarg_flip.py (entry JS-B1-R4B01). Empirically verified (_r4b_witness_run_check.py):
      replaying the official measurement structure (one run per pyc, region then v2) over the 10 new corpus
      files in build order, cumulative projection_true for RULE-9b74da19b3e2 goes 0->1 at r4b_extarg_flip.py
      (first run) and stays 1 through the remaining 9 — projection fired exactly once, in that run. Matches
      judge member_projection: evals_at_true_guard 192->201, true 0->1, false_at_true 200, pyc_runs_with_true
      0->1. Judge evidence line (proof hash_input):
      RULE-9b74da19b3e2|core/cfg/region_analyzer.py:4837|JS-AUGASSIGN-021|core/cfg/region_ast_generator.py:69525|Module.body[45].body[397].body[5].body[0].test|_rag_is_pure_exception_protocol_block@36|opcode_in_set|...
- [x] Cross-process sha16 re-verification: ALL 10 corpus pycs MATCH (fresh double-compile in a separate
      process equals the recorded build-time sha16s; _r4b_extract_final.py).
- [x] Frozen pytest seven-suite (G5_READINGS.md (c) command): python -X utf8 -m pytest -q
      tests/test_algorithm_correctness.py tests/test_deep_nesting_pressure.py
      tests/test_control_flow_completeness_matrix.py tests/test_complete_syntax_coverage.py
      tests/test_boundary_cases.py tests/test_core_functional.py tests/test_repo_tool_hygiene.py
      -p no:cacheprovider --tb=no -> "2 failed, 282 passed, 2 xpassed" (exit 1). Failures = exactly the
      frozen pair: test_algorithm_correctness.py::TestDominanceFrontierIf::test_B01_simple_if_then_else_merge,
      test_deep_nesting_pressure.py::TestBoundaryConditions::test_BOUNDARY_02_large_function.
- [x] Final report -> sent to lead.

## v8 terminal states (16 targets + CACHE) — from proof_records_stage3_b1_v8.json
PROVED (9, all so=True): EXTENDED_ARG proj 1/200; UNARY_INVERT proj 1/0; SETUP_ANNOTATIONS, Slice,
_TRUE_POLARITY, __NESTED_FUNC__, _b68_machinery, _kop_names, _pre_store_ops.
OPEN (8): <lambda> (member-scope, dead branch cg:1419, 1938 evals all FALSE); Iter (IMPOSSIBLE, no raw
{'type':'Iter'} producer); CACHE (guard_only, proj 0/208 — dead defensive branch v2:2684, dis.get_instructions
show_caches=False means CACHE never enters Instruction lists; guard fired 208x on RESUME member);
GenExpr (guard_only, proj 0/3 — IMPOSSIBLE, no producer); LOAD_CLASSDEREF (guard_only, proj 0/219 — three-layer
structural block, probe10/11); Lambda (guard_only, proj 0/3 — unobservable, ASTLambda conversion);
YieldFrom (guard_only, proj 0/1 — hoisting/spec-loss; rule t=1 = 'Yield' guard heat at cg:4742 from
r4b_yieldfrom_flip.py run); _b113_stop_ops (all FALSE, subjects=LOAD_FAST, comp_gen:2379).
Judge aggregate: open_reasons guard_only_symbol_not_observed=4, negative_witness_missing=1,
no_occurrence_in_J=40, predicate_false_at_site=3; guard_only_open=5.

## Deliverable file inventory
- test_repros/round13_b1/r4b_*.py (10 corpus files; pyc sha16s above)
- test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json (cd7c5cf53130ecbb)
- test_repros/stage3_scratch/proof_records_stage3_b1_v8.json (90d15e27568ff72a)
- test_repros/stage3_scratch/judgment_manifest_v8.json (c0f446bac7f6a710)
- test_repros/stage3_scratch/_r4b_judge_v8_log.txt (readable judge log, rerun)
- test_repros/stage3_scratch/_r4b_compare_v7_v8.json (v7->v8 compare)
- test_repros/stage3_scratch/_r4b_compare_official_vs_rerun.json (determinism)
- evidence scripts: _r4b_probe7..11.py, _r4b_witness_run_check.py, _r4b_extract_final.py,
  _r4b_extract_witness.py, _r4b_witness_runs.py, _r4b_target_states.py, _r4b_build_v8.py,
  _r4b_run_mini.py, _r4b_lead_gates.py, _r4b_judge_tee.py
- v7 chain (unchanged): judgment_space_stage3_b1_v7.json (CC6E47806DEC1292),
  proof_records_stage3_b1_v7.json (3E497E73E6B70DDA)
