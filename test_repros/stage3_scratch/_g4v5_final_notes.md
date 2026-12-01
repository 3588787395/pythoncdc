# G4 traces_v5 重放批——终稿笔记（g4v5-builder，2026-12-02）

工作目录 `F:\Downloads\pythoncdc-main`，HEAD=99ee67a4（=r223，已推送）。
Python `D:/Python/python.exe -X utf8`（3.11.7）。本批**未改动 tools/ 与 core/ 的任何字节**
（git status/diff/cached 三查均空；全仓库无任何 tracked 变更）。

## 0. 结论（先读这个）

**G4 trace 层换新完成，全部验证绿；G4 本身仍 FAIL / mapping_or_proof_gap——本轮按任务
定义即不 PASS，未做任何 PASS 宣称。**

| 指标 | traces_v4（旧） | traces_v5（新） |
|---|---|---|
| empty_cov（264-universe 口径） | 82 | **43** |
| proved-but-uncovered | 38 | **0** |
| 命中规则数（264 内） | 182 | **221** |
| stale entry ids（∉ v8 jspace） | 0 | **0** |
| v8 entries 未回放 | 76 | **0**（1632/1632，100%） |
| G4 判定 | FAIL / mapping_or_proof_gap | FAIL / mapping_or_proof_gap |

43 的构成：**40 open(no_occurrence_in_J)＋3 open(predicate_false_at_site)**，无一 proved。
关闭它们需要语料/锚点工作或新证明，不是再回放能解决的。

## 1. 交付物（相对 HEAD 全为新增）

- `gate_g4/trace_g4_v5.py` — 新回放器（~790 行）：谓词机制全部 `import` 自
  `tools/completeness/rule_proof_check.py`（build_rule_index/_scan_file/Measurer/norm），
  未重实现；判官 `run_measurement`（L1081-1198）双管线逐字对齐（region＋legacy_v2 同一
  begin_run/end_run 窗口、逐管线 try/except、end_run 必调、marshal 失败不 begin/end_run）；
  append-only JSONL checkpoint（签名钉 tool/version/pipelines＋universe/jspace/
  rule_proof_check.py/15 锚点文件 sha256；逐 run 行含 rules_true/false、per-rule eval
  delta、inventory delta、failures、timing；截断尾行自动丢弃；`--restart` 强制重头）；
  `--traces-v4` 对比块；恢复等价经冒烟 B/C 验证（见 §5）。
- `gate_g4/traces_v5.json` — **18.4 MB，sha256[:16]=6e121b4571e61553**；1632 条 records
  （每 v8 entry 一条：entry_id/rules_true/rules_false/rules_evaluated/rule_ids(=rules_true)
  /pyc，形状同 traces_v4 records）。
- `gate_g4/trace_inventory_v5.json` — **0.4 MB，sha256[:16]=3a11372c775155b9**（15 个
  锚点文件哪些 code object 在 import/run 阶段执行过）。
- `gate_g4/traces_v5_checkpoint.jsonl` — 2.1 MB 工作断点，留档作进度核算证据。
- `gate_g4/G4_V5_READINGS.md` — 正式读数文档（命令行全文＋双跑读数＋43 分解＋
  v4→v5 全量 diff＋判官链不重跑论证）。
- `test_repros/stage3_scratch/` 佐证：`_g4v5_progress.md`（全程日志）、
  `_g4v5_check_standalone.py`＋`_g4v5_check_v4_out.json`/`_g4v5_check_v5_out.json`、
  `_g4v5_decompose.py`＋`_g4v5_decompose_out.json`、冒烟脚本
  ` _g4v5_smoke_{build,resume,trunc}.py`＋`_g4v5_smoke_out/`、探针
  `_g4v5_probe*.py/json`、本文件。全部在允许的 scratch 区，父代理可自行取舍清理
  （冒烟产物 `_g4v5_smoke_out/` 可删，脚本建议留作证据）。

## 2. 全量回放（traces_v5）实测数字

命令行（cwd=仓库根）：

```
D:/Python/python.exe -X utf8 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_g4_v5.py --universe .trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json --jspace test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json --traces-v4 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json --out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v5.json --inventory-out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_inventory_v5.json
```

- **runs=207/207、entries=1632/1632、run_failures=0、partial=3**——三条部分失败与
  判官 v8 **逐字一致**：`test_repros/round13_b1/n23_attr_store.pyc`
  legacy_v2 AttributeError 'ASTGeneratorV2' object has no attribute 'stack'；
  `test_repros/round2/m06_module_loops.pyc` legacy_v2 UnboundLocalError chain_assign_state；
  `test_repros/round2/m08_module_stmts.pyc` legacy_v2 AttributeError _get_compare_op。
- **candidates_located=5377、unmapped_source_predicates=519**——与判官 v8 逐字一致
  （候选重建字节级等价）。
- rules_hit_true=**221**/264、rules_false_at_site=222（其中 219 条 true/false 皆有）、
  empty_cov_true=**43**。
- predicate_evaluations=**1,526,074**（true 16,201 / false 1,509,873 / **errors 0**）；
  run_rule_pairs true/false=136,606/223,551。
- 管线运行时 552.3s（判官 350.4s；本批有并发负载＋inventory 记录开销，非正确性因素）。
- stderr 出现 4 条已知非致命告警（`Unknown expression type: Return/ImportFromPending×2/
  Pass`）——CFG 转换阶段对特定语料 pyc 的固有行为，与判官运行同类，不影响谓词测量。
- `inputs`（**文件字节** sha256）：universe=a585187bbf3b1b54...、
  jspace=cd7c5cf53130ecbb...（**与 r223 提交信息所引 jspace 1632 CD7C5CF53130ECBB 一致**）、
  rule_proof_check.py=33f8ef1094ec7d57...。
  口径备注：rule_manifest 侧 universe_sha256=00a235f2.../manifest_sha256=1729e852... 是
  **canonical-JSON** 哈希（digest() 对载入结构规范化），与文件字节哈希是两套口径，各自
  一致，非矛盾。

## 3. standalone G4 check 双跑（rule_manifest.py --check，exit 1=FAIL 预期）

命令（只换 `--traces` 与 `--json` 两个参数）：

```
D:/Python/python.exe -X utf8 tools/completeness/rule_manifest.py --check --universe .trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json --manifest test_repros/stage3_scratch/judgment_manifest_v8.json --jspace test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json --traces <traces_v4.json | traces_v5.json> --json <out.json>
```

- **(a) traces_v4 → 逐键复现银行彩排（g4_check_rehearsal）**：total_rules=264/
  manifest=344/unmapped_anchors=0/orphan_rules=80/anchor_orphans=23/proved=216/
  tested_only=0/open=128/ready_proved=216/not_ready_proved=0/witness_errors=[]/
  domain_errors=[]/coverage_evaluable=true/**empty_cov=82**（银行 empty_cov_rules 82 条
  与独立跑 coverage 空集逐规则一致）/g4=FAIL/reason=mapping_or_proof_gap；universe/
  manifest sha256 与银行逐字同。**standalone 是银行读数的忠实重推导。**
- **(b) traces_v5 → 新读数**：**empty_cov=43**、g4=FAIL、reason=mapping_or_proof_gap、
  exit 1；其余全部键与 (a) 相同（traces 只喂 coverage，不碰证明侧——判官链因此不必重跑，
  论证见 G4_V5_READINGS.md §"Why the v8 judge chain was NOT re-run"）。

## 4. 分解与验证（`_g4v5_decompose.py` → `_g4v5_decompose_out.json`，全部 PASS）

1. **stale ids=0**：1632 条 records 的 entry_id 全∈v8 jspace；v8 未回放 entry=0；
   records 中 264-universe 之外规则 id=0。（traces_v4 携带 29 个 universe 外规则 id、
   76 个 v8 entry 从未回放——已全部消除，29 个 id 清单存档于 READINGS。）
2. **43 分解**：no_occurrence_in_J=40、predicate_false_at_site=3、
   proved_but_uncovered=**0**（traces_v4 时代为 38）。
3. **proved 见证全量核验**：216/216 条 proved 规则的正见证 entry 的 v5 rules_true 均含
   该规则，无一例外。
4. **抽查 20 条（含 R4B 与豁免）**：9 条 R4B 见证规则全部核验——**其中 8 条 proved**
   （RULE-097f2c50ba6b/1dc9e2f98754/1ebd3fdc3786/938087af729e/aca0cb9d01d5/bed4750b6923/
   d0e49b29cc07/e4932ccfc508），**1 条 open 降级**（RULE-0453cb2cf048，
   guard_only_symbol_not_observed，b1 保守计数 b1_downgraded_from_b2_proved——任务简报
   称"9 条 R4b 新证"，实测 8 proved＋1 降级，如实记录）；7 条豁免
   （RULE-2b6f0dcd703d/572fd2eb12b9/a310f7ea600b/ab1d4cc5ec5e/e255ab564575/e7701666d7b5/
   ed5bec7d7a05）全部核验；补足至 20 条全 OK。
5. **entry 覆盖率 1632/1632=100%**（每条 v8 entry 至少命中 1 规则）。
6. **v4→v5 diff**：264 内命中 182→221；**39 条新覆盖**（38 proved＋RULE-0453cb2cf048），
   **0 条新未覆盖**；131 个共享 pyc 上 run-rule pairs gained=1683/lost=0/changed=128
   （无任何回归；per-pyc 差异为诊断性——universe_v6_rebased 锚点重定位＋v5 增跑
   legacy_v2 管线属预期）。

## 5. 冒烟（全量前，3 pyc／28 entries：n23_attr_store.pyc＋v_b46_face.pyc＋v_b50_face.pyc）

- A 全新跑：runs=3 failed=0 partial=1（n23 legacy_v2 失败逐字复现）、rules_hit_true=77/264。
  抓到并修复一个 bug：checkpoint 父目录不存在时 open("w") FileNotFoundError → 补 makedirs。
- B 截断 checkpoint（丢最后一个 run 行）重跑：restored=2 new=1，records/summary/
  comparison/inventory 与 A **逐字节一致** → 恢复等价 OK。
- C 追加半写行（模拟崩溃截尾）重跑：正确丢弃尾行，restored=3 new=0，输出与 A 一致 → OK。

## 6. 门禁汇总

| 门禁 | 结果 |
|---|---|
| 判官链 v8 重跑 | **不重跑（安全成立）**——traces 在判官内仅诊断面（R_TRACE_MISMATCH 标记/trace_hit_entries/trace_runtime 块）＋g4_check_rehearsal 的 coverage；status/proof/witness/豁免/domain 全部 trace 无关（rule_proof_check.py 14 处 traces 用法逐一复核，见 _g4v5_progress.md §1.3） |
| 冻结 pytest 七套件 | **命中**：字面 `2 failed, 282 passed, 2 xpassed`，exit 1，18.84s（失败对=TestDominanceFrontierIf::test_B01_simple_if_then_else_merge＋TestBoundaryConditions::test_BOUNDARY_02_large_function） |
| git 核验 | tools/ 与 core/ status/diff/cached 全空；全仓库无 tracked 变更；新增仅在 gate_g4/ 与 test_repros/stage3_scratch/（及 .trae 文档区读数文件） |
| 诚实性 | G4=FAIL/mapping_or_proof_gap 如实报告；无 G4 PASS / product_complete 宣称；全部数字实测 |

冻结 pytest 命令：

```
D:/Python/python.exe -X utf8 -m pytest -q tests/test_algorithm_correctness.py tests/test_deep_nesting_pressure.py tests/test_control_flow_completeness_matrix.py tests/test_complete_syntax_coverage.py tests/test_boundary_cases.py tests/test_core_functional.py tests/test_repo_tool_hygiene.py -p no:cacheprovider --tb=no
```

## 7. 后续（非本批）

剩余 43 条＝40 no_occurrence_in_J＋3 predicate_false_at_site 的 open 规则。前者需在语料中
真正执行到这些规则声明的锚点（或修锚点声明），后者需谓词为真的执行现场。均属语料/证明侧
工作，trace 层已就位，重放随时可复跑（tracer 幂等可续）。
