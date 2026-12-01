# G4 traces_v5 谓词感知重放批——进度笔记（g4v5-builder）

工作目录：`F:\Downloads\pythoncdc-main`（HEAD=99ee67a4=r223 已推送）。
Python：`D:/Python/python.exe -X utf8`（3.11.7）。pwsh 5.1（无 `&&`；`>` 产 UTF-16，长输出用 Python 侧落盘）。

## 0. 任务

G4 长程项第一项：把 G4 trace 层从 traces_v4（旧 344-universe／round2 pyc 的 131 次回放）换成
traces_v5（当前全量语料 v8 链的谓词感知重放）。**本轮 G4 不会 PASS**；成功标准＝trace 层换新
（全量当前语料、零陈旧 id、proved-uncovered=0、分解完备、v4 复现验证通过），不是 G4 PASS。
禁止宣称 G4 PASS / product_complete。

## 1. 已完成的阅读（结论先行）

### 1.1 rule_manifest.py（tools/completeness/，278 行全文已读）
- `check()`（L137-229）：`_trace_map`（L79-103）从 traces 记录取 entry_id→rule_ids；
  `_witness_ok`（L106-125）正负见证齐备或 structural_negative_exemption；`_domain_ok`
  （L128-134）proved 规则 semantic_domain.hosts+depths 非空；coverage 按 universe 每条规则在
  trace 记录中出现计覆盖；empty_cov＝无覆盖的 universe 规则数；G4=PASS 需
  unmapped/orphan/anchor_orphans/not_ready/empty_cov 全零且 ready==total。
- CLI `main()`（L243-278）：`--universe`（必填）`--manifest`（默认 tools/completeness/rule_manifest.json）
  `--jspace` `--traces` `--json` `--generate` `--check`；stdout 一行汇总；exit 0=PASS/1=FAIL/2=INCONCLUSIVE。

### 1.2 trace_g4_v3.py（gate_g4/，461 行全文已读）
- 谓词重建+求值全部 import 自 `tools/completeness/rule_proof_check.py`
  （`build_rule_index`/`_scan_file`/`Measurer`），不重实现；InventoryMeasurer 子类补
  executed-code-object inventory（import phase + runs）；每 entry 记录
  `rules_true/rules_false/rules_evaluated/rule_ids(=rules_true)/pyc`；`rule_ids` 即下游读的命中表。
- v3 无断点续跑；v5 需加。

### 1.3 rule_proof_check.py（判官，关键段已读：常量 L102-181、豁免注册 L187-511、
helpers L511-562、Candidate/_scan_file L737-869、Measurer L875-1052、build_rule_index L1057-1078、
run_measurement L1081-1198、build_records L1240-1655、summarise L1658-1773、main L1879-2127）
- **--traces 全部用法复核（grep 14 处）**：
  1. L1884/L1916/L1930：加载；L1964-1966：仅写 input_meta（path/sha256/records）。
  2. L1932-1947：`trace_hits`（rid→eids）与 `trace_by_pyc`（pyc→rids）。
  3. build_records L1307-1309：`trace_entries` 非空且 evals==0 → 追加 reason
     `R_TRACE_MISMATCH`（"trace_runtime_disagreement"）——**仅诊断**；L1643
     `measurement.trace_hit_entries` 计数——仅诊断。
  4. status 判定（L1553-1594）只依赖 proof/negative/structural_negative_exemption/domain_hosts
     /domain_depths 与 b1 counting（symbol_observed）；**traces 不参与**。
  5. summarise L1683-1695：`trace_by_pyc` 仅喂 `trace_runtime` 诊断块
     （注释原文 "diagnostic only, never a decision"）；primary open reason 分类
     （L1669-1681）不含 R_TRACE_MISMATCH。
  6. L1991：`g4_check_rehearsal` = 进程内 `rule_manifest.check(universe, candidate_manifest,
     jspace, traces)`——这是 traces 唯一实质消费处（coverage 计算）。
  - **结论：论断成立**——traces 不影响规则证明（status/proof_id/witnesses/composition/
    semantic_domain/proved 计数/open_reasons 主分类全部 trace 无关）；例外是三个纯诊断面
    （R_TRACE_MISMATCH reason 标记、trace_hit_entries、counts.trace_runtime 与
    open_reason_flags 计数）。判官链 v8 不重跑是安全的。**不停手，继续。**

### 1.4 v8 链头部实测（_g4v5_probe_v8.py → _g4v5_probe_v8_out.json）
- `proof_records_stage3_b1_v8.json`：file_sha16=**90d15e27568ff72a**，tool=rule_proof_check
  **1.4.0**，rules_len=**264**，statuses {proved:216, open:48}，豁免 7 条
  （RULE-ed5bec7d7a05/a310f7ea600b/e7701666d7b5/2b6f0dcd703d/ab1d4cc5ec5e/572fd2eb12b9/e255ab564575）。
- **options（v5 tracer 必须逐项对齐）**：`also_legacy=true`、`structural_negative=true`、
  `counting=b1`、`pipelines=["region","legacy_v2"]`、豁免注册 7。
- runs：distinct_pyc_runs=**207**、distinct_j_entries=**1632**、candidates_located=5377、
  unmapped_source_predicates=519、run_failures={}、partial_run_failures 3 条
  （n23_attr_store.pyc legacy_v2 AttributeError 'ASTGeneratorV2' object has no attribute 'stack'；
  m06_module_loops.pyc legacy_v2 UnboundLocalError chain_assign_state；
  m08_module_stmts.pyc legacy_v2 AttributeError _get_compare_op）、runtime 350.4s。
- inputs：jspace=judgment_space_stage3_b1_v8.json（1632 entries，sha256 cd7c5cf53130ecbb...）；
  manifest=gate_g4/manifest_v3.json（344 规则旧 manifest，8e0a0301...）；
  traces=traces_v4.json（1556 records，6e6d0c42...）；
  universe=rows/universe_v6_rebased.json（**total_rules=264**，a585187b...）。
- **doc['g4_check_rehearsal'] 全部键值已逐字提取**（见 §1.5）。
- `judgment_manifest_v8.json`：file_sha16=**c0f446bac7f6a710**，total_rules=344，
  universe_sha256=53df98e5d0fc8198...，statuses {open:128, proved:216}。
- `universe_v6_rebased.json`：rule_universe 1.1.1，**total_rules=264**（distinct 264），
  canonical digest16=00a235f224eb0679，含 excluded_count/excluded_rules/rebase_meta 键。
- `judgment_space_stage3_b1_v8.json`：file_sha16=**cd7c5cf53130ecbb**，entries=1632（distinct
  ids 1632），distinct_pyc=**207**，missing_pyc_files=0。

### 1.5 银行彩排 g4_check_rehearsal 精确字段（traces_v4 输入）
universe_sha256=00a235f224eb0679...（264）、manifest_sha256=1729e8525bc1e889...、
total_rules=264、manifest_rules=344、unmapped_anchors=[]（0）、orphan_rules=**80**、
anchor_orphans=**23**、proved=216、tested_only=0、open=128、ready_proved=216、
not_ready_proved=0、witness_errors=[]、domain_errors=[]、coverage_evaluable=true、
**empty_cov=82**（empty_cov_rules 82 条已提取）、**g4=FAIL、reason=mapping_or_proof_gap**。

**对账（修正任务简报的两个预设）**：
- universe_v6_rebased 是 **264** 条规则，不是 344；344 是 manifest 侧（judgment_manifest_v8
  基于旧 344-universe 生成，其 universe_sha256=53df98e5... 与 rebased 的 00a235f2... 不同属正常——
  manifest 未重定基）。264/344 差=80=彩排 orphan_rules（80）——待验证 excluded_count=80。
- 彩排 total_rules=264 与 manifest_rules=344 并存是因为 check() 的分母是 universe（264），
  manifest 只是映射表。

### 1.6 git 状态
- HEAD=99ee67a44e578460f9e45b420967de27b88bc164（r223）。
- tools/ 与 core/ 零改动（status 与 diff vs HEAD 均空）。
- 工作树有大量预存未跟踪文件（非本轮产物）。

## 2. 计划

1. [x] 通读 rule_manifest.py／trace_g4_v3.py／G4_REVIEW_PACKET.md／G4_GUARDFIX_READINGS.md
       ／rule_proof_check.py 关键段；提取 v8 彩排精确字段。
2. [x] 写本进度文件。
3. [x] 探针补充：universe excluded_count、judgment_manifest_v8 canonical digest 是否
       ==1729e8525bc1e889（判断 standalone --check 能否逐键复现银行彩排的 manifest_sha256）。
4. [x] 实现 gate_g4/trace_g4_v5.py：
       - universe=rows/universe_v6_rebased.json（264）；jspace=v8（1632/207）。
       - 判官方程逐项对齐：import rpc；build_rule_index→_scan_file→Measurer（含守卫口径
         修复语义，1.4.0）；每 pyc：marshal.load → begin_run → region 管线（settrace）
         → legacy_v2 管线（settrace）→ end_run；partial failure 同判官逐字记录。
       - 输出 gate_g4/traces_v5.json（records：entry_id/rules_true/rules_false/
         rules_evaluated/rule_ids/pyc）＋gate_g4/trace_inventory_v5.json。
       - 断点可续：append-only JSONL checkpoint（逐 pyc run 落盘：rules 集＋per-rule eval
         delta＋inventory delta＋failures＋timing）；重跑按 pyc 跳过；签名=universe/jspace/
         rule_proof_check.py 三 sha256＋pipelines，不匹配则重头。
       - import 阶段照 v3 traced（inventory "import" phase），run 阶段记 "run" phase。
5. [x] 跑全量 207 runs（预计 6-12 分钟；后台任务＋长 timeout）。
6. [x] standalone G4 check 双跑（tools/completeness/rule_manifest.py --check）：
       a. universe_v6_rebased + judgment_manifest_v8 + v8 jspace + traces_v4 → 对齐银行彩排
          （逐键）。
       b. 同上但 traces_v5 → 新读数。
7. [x] 分解 empty_cov_v5（按 v8 证明记录开放理由分组）＋验证：proved-uncovered=0（每条
       proved 规则的正见证 entry 的 rules_true 含该规则；抽查≥20 含 9 R4b 新证＋7 豁免）；
       陈旧 id=0（traces_v5 entry_id 全∈v8 jspace）；1632 entries 覆盖率。
8. [x] G4_V5_READINGS.md（新读数、empty_cov 新值、v4→v5 全量 diff）。
9. [x] 门禁：判官链 v8 不重跑（§1.3 已论证安全）；冻结 pytest 七套件
       （期望逐字 "2 failed, 282 passed, 2 xpassed"，exit 1）；git status 核验
       tools/＋core/ 零改动。
10. [x] _g4v5_final_notes.md（全部数字、命令行全文、diff 摘要）＋报告父代理。

## 3. 执行日志（追加）

- 2026-12-02 02:13 会话开始；读 §1 全部材料。
- 2026-12-02 02:23 git 核验完成（§1.6）。
- 2026-12-02 02:3x trace_g4_v5.py 写入 gate_g4/（约 640 行）：v3 模板＋判官 run_measurement
  双管线失败语义（region+legacy_v2 同一 begin_run/end_run 窗口、逐管线 try/except、
  end_run 必调、marshal 失败不 begin/end_run）＋append-only JSONL checkpoint
  （header 签名=tool/version/pipelines/universe/jspace/rule_proof_check.py/15 个 anchor 文件
  全部 sha256；逐 run 行：class ok/partial/failed/marshal_failed/missing、rules_true/false、
  per-rule eval delta [e,t,f,x]、inventory delta、failures、timing）＋恢复时先重建累计计数器
  再跑 import（import 求值只计最终进程一次）＋--traces-v4 对比块＋--restart/--quiet。
- 冒烟（3 pyc／28 entries，含已知 legacy_v2 部分失败的 n23_attr_store.pyc）：
  - A 全新跑：runs=3 failed=0 partial=1（n23 的 legacy_v2 AttributeError 精确复现）、
    rules_hit_true=77/264、inventory 12 anchor files 执行。首跑抓到 bug：checkpoint 父目录
    不存在时 open("w") 失败 → 已补 makedirs。
  - B 截断 checkpoint（丢最后一个 run 行）重跑：restored=2 new=1，records/summary/
    comparison/inventory 与 A 逐字节一致 → 恢复等价 OK。
  - C 追加半写行（模拟崩溃截尾）重跑：truncated_last 路径正确丢弃尾巴，restored=3 new=0，
    输出与 A 一致 → OK。
- 2026-12-02 02:5x 全量 207-pyc 回放启动（后台 job pwsh-b505b618e0c9447e）。
- 2026-12-02 03:0x standalone check (a)（traces_v4）**逐键复现银行彩排**：universe_sha256=
  00a235f2...、manifest_sha256=1729e852...、total_rules=264/manifest=344/unmapped=0/
  orphan=80/anchor_orphans=23/proved=216/open=128/ready=216/not_ready=0/witness_errors=[]/
  domain_errors=[]/coverage_evaluable=True/**empty_cov=82**（empty_cov_rules 与 coverage
  空集逐规则一致）/g4=FAIL/mapping_or_proof_gap，exit 1。脚本：
  `_g4v5_check_standalone.py`（支持 argv 传 traces 路径＋tag）。
- 2026-12-02 03:1x 全量回放完成（job exit 0，约 17 分钟）：**entries=1632 runs=207 failed=0
  partial=3**（与判官逐字一致的三条 legacy_v2 部分失败）、**rules_hit_true=221/264、
  empty_cov_true=43**、vs traces_v4：rules_hit 182→221、empty_cov 82→43、
  stale_rule_ids=29（v4 的 264-universe 外规则 id，已存档）、stale_entry_ids=0。
  candidates_located=5377、unmapped_source_predicates=519——均与判官 v8 逐字一致。
  traces_v5.json 18.4MB sha16=6e121b4571e61553；trace_inventory_v5.json 0.4MB
  sha16=3a11372c775155b9；checkpoint 2.1MB 留档。
- 2026-12-02 03:1x standalone check (b)（traces_v5）：**empty_cov=43**、g4=FAIL、
  reason=mapping_or_proof_gap、exit 1；除 coverage 外全部键与 (a) 相同（证明侧未动）。
- 2026-12-02 03:1x 分解（`_g4v5_decompose.py` → `_g4v5_decompose_out.json`，全过）：
  43＝**40 no_occurrence_in_J＋3 predicate_false_at_site**，proved_but_uncovered=0（原 38）；
  216/216 proved 规则正见证核验通过；抽查 20 条＝9 R4B 见证（**8 proved＋1 open 降级**
  RULE-0453cb2cf048 guard_only_symbol_not_observed，b1 保守计数 b1_downgraded_from_b2_proved）
  ＋7 豁免＋4 补足，全 OK；stale entry ids=0；v8 entries 未 traced=0；
  **1632/1632 entry 覆盖率 100%**；v4→v5：39 新覆盖（38 proved＋RULE-0453cb2cf048）、
  0 新未覆盖；131 共享 pyc 上 run-rule pairs gained=1683/lost=0/changed=128（无回归）；
  v8_entries_never_traced_by_v4=76。
- 哈希口径备注：traces_v5 `inputs.*` 是**文件字节** sha256（universe a585187b...＝
  r223 提交信息所引）；rule_manifest 的 universe_sha256=00a235f2... 是 canonical-JSON
  哈希（digest() 对载入结构 canonical 化）。两种口径各自一致，非矛盾。
- 2026-12-02 03:2x G4_V5_READINGS.md 写入 gate_g4/（命令行全文＋(a)/(b) 双读数＋
  43 分解＋v4→v5 全量 diff＋判官链不重跑论证＋stderr 告警说明）。
- 2026-12-02 03:2x 门禁：冻结 pytest 七套件命中字面 **"2 failed, 282 passed, 2 xpassed"
  exit 1**（18.84s，失败对＝test_algorithm_correctness B01＋test_deep_nesting_pressure
  BOUNDARY_02）；git：`git status --porcelain -- tools core` 空、`git diff --stat --
  tools core` 空、cached 空、全仓无任何 tracked 变更（仅预存未跟踪 scratch）。
- 2026-12-02 03:2x `_g4v5_final_notes.md` 写入＋send_message 报告 lead。任务完成：
  trace 层换新全绿，G4 仍 FAIL/mapping_or_proof_gap（本轮目标即如此，无宣称 PASS）。

