# G4 traces_v5 readings — predicate-aware replay of the full v8 corpus

Date: 2026-12-02. Author: g4v5-builder (G4 long-horizon item 1: renew the trace
layer). Repo state during measurement: HEAD 99ee67a4 (= r223), clean tree.

**Honesty up front: G4 does NOT pass with these readings.** The standalone check
still returns `G4=FAIL, reason=mapping_or_proof_gap` because 128 rules remain
open. What changed is the *trace layer*: `empty_cov` drops 82 → 43 because the
old `traces_v4.json` replayed only the old 131-pyc corpus (and 29 of its rule
ids fall outside the rebased 264-rule universe). This document is a renewal of
the measurement layer, not a G4 verdict.

## What was measured

`traces_v5.json` replays the same per-pyc measurement the banked v8 judge run
drove (`test_repros/stage3_scratch/proof_records_stage3_b1_v8.json`,
rule_proof_check 1.4.0, `also_legacy=true`): every one of the 207 distinct pycs
of `judgment_space_stage3_b1_v8.json` (1632 J entries) runs through BOTH shipped
pipelines — region and legacy_v2 — inside one `begin_run/end_run` window, with
the judge's per-pipeline failure semantics. A rule is recorded as hit for an
entry only when its predicate (rebuilt from `universe_v6_rebased.json` kind+symbol
at the declared anchor, evaluated on the live frame by
`tools/completeness/rule_proof_check.py`) measured TRUE.

Producing script: `gate_g4/trace_g4_v5.py` (new; `trace_g4_v3.py` untouched).
Predicate logic is imported from `tools/completeness/rule_proof_check.py`; the
tracer only drives the runs, keeps an executed-code-object inventory, and writes
the outputs. Checkpoint/resumable: `gate_g4/traces_v5_checkpoint.jsonl`
(append-only JSONL; one line per pyc run; signature pins tool version,
pipelines, and sha256 of universe, jspace, rule_proof_check.py and all 15 anchor
files). Resume equivalence was verified by smoke tests before the full run
(truncated-checkpoint rerun reproduces records/summary/inventory identically).

Command (cwd = repo root):

```
D:/Python/python.exe -X utf8 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_g4_v5.py --universe .trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json --jspace test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json --traces-v4 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json --out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v5.json --inventory-out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_inventory_v5.json
```

### traces_v5 measurement summary (measured, not inferred)

| field | value |
|---|---|
| runs / distinct pycs | 207 / 207 (all pycs present; `run_failures: {}`) |
| J entries traced | 1632 / 1632 (100.0% of the v8 space) |
| partial run failures | 3 — exactly the banked v8 judge's three, verbatim: `n23_attr_store.pyc` legacy_v2 AttributeError `'ASTGeneratorV2' object has no attribute 'stack'`; `m06_module_loops.pyc` legacy_v2 UnboundLocalError `chain_assign_state`; `m08_module_stmts.pyc` legacy_v2 AttributeError `_get_compare_op` |
| candidates located / unmapped source predicates | 5377 / 519 — identical to the v8 judge run (5377 / 519) |
| anchor files | 15 (parse_errors: none) |
| predicate evaluations (true/false/error) | 1,526,074 (16,201 true / 1,509,873 false / 0 errors) |
| rules hit true | 221 / 264 |
| rules measured false at site | 222 (219 rules both true and false) |
| empty coverage | 43 |
| run-rule pairs (true/false) | 136,606 / 223,551 |
| pipelines | region + legacy_v2 |
| pipeline runtime | 552.3 s (banked v8 judge: 350.4 s; same work, this replay ran with concurrent load — timing is not a gate) |

Files (kept in `gate_g4/`):

- `traces_v5.json` — 18.4 MB, sha256[:16] `6e121b4571e61553`; 1632 records, one
  per J entry, keys `entry_id / rules_true / rules_false / rules_evaluated /
  rule_ids (= rules_true) / pyc` (same shape as traces_v4 records).
- `trace_inventory_v5.json` — 0.4 MB, sha256[:16] `3a11372c775155b9`; which code
  objects of the 15 anchor files executed, per phase (import / run).
- `traces_v5_checkpoint.jsonl` — 2.1 MB working checkpoint, kept as evidence of
  the run's progress accounting.

## Standalone G4 check, double run

`tools/completeness/rule_manifest.py --check`, same inputs both times, only the
`--traces` argument differs:

```
D:/Python/python.exe -X utf8 tools/completeness/rule_manifest.py --check --universe .trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json --manifest test_repros/stage3_scratch/judgment_manifest_v8.json --jspace test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json --traces <traces_v4.json|traces_v5.json> --json <out.json>
```

### (a) Reproduction with traces_v4 — reproduces the banked rehearsal

Every key of the banked `g4_check_rehearsal`
(`proof_records_stage3_b1_v8.json`) matches the standalone `--check` output
key-by-key: `universe_sha256=00a235f2…a3ec7`, `manifest_sha256=1729e852…334ca`,
`total_rules=264`, `manifest_rules=344`, `unmapped_anchors=[]`,
`orphan_rules=80`, `anchor_orphans=23`, `proved=216`, `tested_only=0`,
`open=128`, `ready_proved=216`, `not_ready_proved=0`, `witness_errors=[]`,
`domain_errors=[]`, `coverage_evaluable=true`, **`empty_cov=82`**,
`g4=FAIL`, `reason=mapping_or_proof_gap`; the banked `empty_cov_rules` list
equals, rule-for-rule, the 82 rules with empty coverage in the standalone
`coverage` map. Exit code 1. So the standalone check is a faithful re-derivation
of the banked reading, and the 82 was real *for traces_v4*.

### (b) New reading with traces_v5

| field | traces_v4 (a) | traces_v5 (b) |
|---|---|---|
| empty_cov | **82** | **43** |
| g4 | FAIL | FAIL |
| reason | mapping_or_proof_gap | mapping_or_proof_gap |
| total_rules / manifest_rules | 264 / 344 | 264 / 344 |
| unmapped_anchors | 0 | 0 |
| orphan_rules / anchor_orphans | 80 / 23 | 80 / 23 |
| proved / ready_proved | 216 / 216 | 216 / 216 |
| open / tested_only | 128 / 0 | 128 / 0 |
| witness_errors / domain_errors | 0 / 0 | 0 / 0 |
| exit code | 1 | 1 |

Everything except coverage is unchanged — as expected: traces feed only the
coverage computation of the G4 check, never the proof statuses.

## Decomposition of the 43 empty-coverage rules

Grouped by v8 proof state (`proof_records_stage3_b1_v8.json`):

| v8 state / open reason | rules |
|---|---|
| proved_but_uncovered | **0** (was 38 under traces_v4) |
| open — no_occurrence_in_J | 40 |
| open — predicate_false_at_site | 3 |
| open — guard_only_symbol_not_observed | 0 (was 1 under traces_v4) |
| **total** | **43** |

- The 40 `no_occurrence_in_J` rules stay empty because no J entry executes any
  anchor of the rule — a corpus fact, not a replay defect.
- The 3 `predicate_false_at_site` rules have anchors that J entries do execute,
  but the predicate itself measured false at every evaluation.
- All 216 proved rules are now covered (their positive witnesses hold), so
  **proved-but-uncovered = 0**.

Verification performed (all measured):

1. **Stale ids = 0.** All 1632 `traces_v5` entry_ids are v8 jspace entry ids;
   no v8 entry is untraced; no rule id outside the 264-rule rebased universe
   appears in the records. (traces_v4 carried 29 rule ids outside the rebased
   universe and never traced 76 of the 1632 v8 entries.)
2. **Proved-uncovered = 0, witness-verified for every proved rule.** For each
   of the 216 proved rules, every positive-witness entry's v5 record contains
   the rule in `rules_true`: 216/216 OK.
3. **Sample ≥ 20 incl. R4B and exemptions: OK.** The 9 rules whose positive
   witness is a `JS-B1-R4B*` entry were checked (all 9 witnesses covered in
   traces_v5). Of these 9, **8 are proved** and 1 — `RULE-0453cb2cf048` — is
   **open** under b1 conservative counting (`guard_only_symbol_not_observed`,
   `b1_downgraded_from_b2_proved`): its predicate measured true only as the
   whole guard with the rule's own symbol never observed. All 7
   structural-negative exemptions (`RULE-2b6f0dcd703d`, `RULE-572fd2eb12b9`,
   `RULE-a310f7ea600b`, `RULE-ab1d4cc5ec5e`, `RULE-e255ab564575`,
   `RULE-e7701666d7b5`, `RULE-ed5bec7d7a05`) verified covered; sample rounded
   out to 20 proved rules, all OK.
4. **Entry coverage: 1632/1632 (100.0%)** of v8 entries have ≥1 rule_true.

## Full v4 → v5 diff

| metric | traces_v4 | traces_v5 |
|---|---|---|
| corpus replayed | 131 pycs / 1556 entries (old space) | 207 pycs / 1632 entries (v8 space) |
| universe used | universe_v4 (344 rules, pre-rebase anchors) | universe_v6_rebased (264 rules) |
| rule ids hit within rebased universe | 182 | 221 (+39) |
| effective empty_cov (264-space) | 82 | 43 (−39) |
| newly covered vs v4 | — | 39 rules (38 proved + 1 open, `RULE-0453cb2cf048`) |
| newly uncovered vs v4 | — | 0 |
| rule ids outside rebased universe | 29 (stale) | 0 |
| v8 entries never traced | 76 | 0 |
| stale entry ids vs v8 jspace | 0 | 0 |
| shared pycs (131) run-rule pairs | — | gained 1683, lost 0 (128 of 131 pycs gained hits) |
| rule_id pairs per entry | 128,744 over 1556 records (344-space) | 136,606 over 1632 records (264-space) |

The 39 newly covered rules (each now measured TRUE by at least one v8 entry
whose run evaluates its predicate at a located anchor):

`RULE-0453cb2cf048` (open, guard_only_symbol_not_observed) and 38 proved rules:
`RULE-048e69dc7408`, `RULE-097f2c50ba6b`, `RULE-09e890625a53`,
`RULE-0bc203be8823`, `RULE-0c6da108567a`, `RULE-137de19b1304`,
`RULE-1576dfcf29af`, `RULE-1dc9e2f98754`, `RULE-1ebd3fdc3786`,
`RULE-1fbb15a6c511`, `RULE-3114624d4364`, `RULE-31256e3fd90e`,
`RULE-42045b244e8a`, `RULE-4982a763071c`, `RULE-4f466f58c93b`,
`RULE-51cc986d9724`, `RULE-762ec4ca09c6`, `RULE-7ccfdf2f5d77`,
`RULE-84fd5ec5ec83`, `RULE-8b54bff8cdbb`, `RULE-938087af729e`,
`RULE-a310f7ea600b`, `RULE-a6c5590d7e93`, `RULE-a8dffc095ffd`,
`RULE-aca0cb9d01d5`, `RULE-b0bb824910b4`, `RULE-b6cb0f6833d9`,
`RULE-b85ddfe6b1a8`, `RULE-bed4750b6923`, `RULE-d0e49b29cc07`,
`RULE-d2b392e7ea86`, `RULE-da070a431a90`, `RULE-e255ab564575`,
`RULE-e4932ccfc508`, `RULE-e950c889b956`, `RULE-e9cd9be060c0`,
`RULE-eb09655713ec`, `RULE-f6348059bc55`.

The 29 traces_v4 rule ids outside the rebased universe (kept for the record;
none appear in traces_v5): `RULE-086b849c411a`, `RULE-1e9aca2acbea`,
`RULE-2337ddef1650`, `RULE-2397bb5fce28`, `RULE-262a0b01fd5d`,
`RULE-2c47b54ee0ba`, `RULE-2f8806fa6f9b`, `RULE-3df67251fb10`,
`RULE-4cc164c4afcf`, `RULE-69b3129c2626`, `RULE-6a468a10f3b9`,
`RULE-71f00ab8caf0`, `RULE-72af8df090f5`, `RULE-744e7a962f6d`,
`RULE-8604910886cb`, `RULE-8a04c17a40dc`, `RULE-8e5acd465385`,
`RULE-90db7684358f`, `RULE-9432988e535a`, `RULE-9a035d7e40e7`,
`RULE-9d6678631130`, `RULE-9e2d764f0456`, `RULE-a6868eb8975c`,
`RULE-bf1c204659ed`, `RULE-c911864da8dd`, `RULE-cb3db139681a`,
`RULE-d88c60f60f49`, `RULE-f9489f4c34b4`, `RULE-f986afd96757`.

Per-pyc true-set diffs on the 131 shared pycs are diagnostic only (gained 1683 /
lost 0): universe_v6_rebased moved anchor lines relative to universe_v4 and the
v5 replay adds the legacy_v2 pipeline, so shared-pyc hit sets legitimately grow.

## Why the v8 judge chain was NOT re-run

Traces are consumed by the judge only as (1) provenance metadata, (2) a
diagnostic `trace_runtime` block and `R_TRACE_MISMATCH` reason code, (3) the
`trace_hit_entries` diagnostic count, and (4) the `g4_check_rehearsal` coverage
calculation. Rule statuses, witnesses, exemptions and domain evidence never
depend on the traces, so renewing the trace layer cannot change the v8 proof
records. The standalone `rule_manifest.py --check` (above) is the correct — and
sufficient — way to read the gate against the new traces; it shows the proof
side unchanged (216 proved / 128 open) and coverage renewed (82 → 43).

Residual instrumentation notes: during the replay the decompiler printed four
known non-fatal warnings to stderr (`Unknown expression type: Return /
ImportFromPending ×2 / Pass`) — these come from the CFG conversion stage of
specific corpus pycs and are identical in kind to the banked judge run's
behavior; they do not affect predicate measurements (0 evaluation errors).

## Bottom line

- Trace layer renewed end-to-end: full 207-pyc / 1632-entry v8 corpus, both
  pipelines, predicate-aware, resumable, zero stale ids, 100% entry coverage.
- `empty_cov` 82 → **43**; **proved-but-uncovered 38 → 0**; no coverage
  regressions (lost = 0 on all 131 shared pycs).
- G4 remains **FAIL / mapping_or_proof_gap** — the remaining 43 are 40
  `no_occurrence_in_J` and 3 `predicate_false_at_site` open rules; closing them
  needs corpus/anchor work or new proofs, not a re-replay.
