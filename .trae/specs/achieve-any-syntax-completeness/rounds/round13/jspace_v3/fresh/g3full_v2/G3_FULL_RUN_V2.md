# G3 变异门禁全量复跑 V2 — 运行报告（r226 / 长程项三）

- 轮次：r226（2026-12-02）G3 变异门禁全量复跑 V2
- 执行：g3-full-v2-builder（子代理）；lead 独立复核后提交
- 目的：重建已丢失的 `D:/temp/opencode/cl_layout/g3full/` 工装与结果，**原始结果本次全部落仓内**（旧 G3 全量跑的原始数据在 2026-11-17 后被删除，本报告所有银行数字仅引用 `…/fresh/g3_full_RUN.md` / `G3_FULL_RESULTS.md` 中的留存汇总）
- 本报告配套数据文件（均在 `…/round13/jspace_v3/fresh/g3full_v2/`）：`g3full_v2_build_manifest.json`、`g3full_v2_checkpoint.ndjson`（逐案原始）、`g3full_v2_results.json`（逐案合并）、`g3full_v2_summary.json`（汇总）、`g3full_v2_pytest_evidence.txt`（冻结 pytest 证据）；结果数字见 `G3_FULL_RESULTS_V2.md`

## 1. 工装

三脚本（全部新建于 `…/fresh/g3full_v2/`，仓库内可复现）：

| 脚本 | 版本 | 职责 |
|---|---|---|
| `g3full_v2_build.py` | BUILD_VERSION 1.0.0 | 校验 b275 判定空间 sha → 复算人口 → 冻结门禁反编译全部唯一 pyc → 写 1180 份 case json + manifest（wall 90.5s，2026-12-02T06:08:32+08:00） |
| `g3full_v2_run.py` | RUN_VERSION 1.0.0 | 逐案进程内调用 `mutation_test.run_mutations(case, product.source, max_mutants=25)`，每案一行原子追加 NDJSON checkpoint；可断点续跑（last-wins）；`--shard IDX:TOTAL` 按 manifest case_index 序 `i % TOTAL == IDX` 切分 |
| `g3full_v2_merge.py` | MERGE_VERSION 1.0.0 | checkpoint 校验（逐行可解析、重复/缺失/越界/跨分片重叠/run_status 门禁）+ 银行四规则离线再分类（**绝不重跑**）+ 输出 results/summary |

- Python：`D:\Python\python.exe`（3.11.7）`-X utf8`；git HEAD `266f551efb1a259f131aa2daf55cc60dcc10ce26`（r225，运行全程未切换）
- 冻结反编译门禁（与银行同口径）：`tools/completeness/semantic_runner.decompile(pyc, product, decompiler=ROOT/pycdc.py, timeout=20)` ⇒ `[python -X utf8 pycdc.py <pyc> -o <product>]`（cwd=ROOT，ok = rc0 ∧ 产物存在 ∧ 非空）；pycdc.py 自 2026-10-26（aebb67ff）未变
- Case schema V2：`{case_id: "G3V2-<id>", original:{pyc 绝对路径}, product:{source 绝对路径}, entrypoint:"module", call_exprs, seed, timeout_s:20, …}`；case 超时 20s、每案变异上限 25（与银行 round9 case json 一致）

## 2. 人口（b275 空间复算）

- 判定空间：`…/fresh/judgment_space_v3m_b275.json`，sha256 `1e5b789949c679122aa807e95340aeb7a6c59e0f187027e6c003496eaa71d6fe`（构建时校验相等）
- 复算：1556 总 / 376 excluded / **1180 非排除且有 `input_model.calls`**（非排除条目 100% 带 calls）/ **124 唯一 pyc**；全部 module 入口、seed 0、无重复 entry_id
- 反编译：**124/124 成功，0 失败**，总耗时 86.654s；产物落 `test_repros/stage3_scratch/_g3f_products/`（临时、gitignored、可用 build 脚本再生）
- **pyc sha 漂移（诚实登记）**：2 个 pyc 磁盘 sha 与 b275 空间记录不一致——`test_repros/round2/x01_if_deep_hosts.pyc`（7 条目）与 `x04_try_deep_hosts.pyc`（11 条目），两者 mtime 均为 2026-11-24，成因：commit e1be7895（2026-11-24，修 issue 122.20）重新编译了对应 `.py`；**合计 18 条目与银行期不可逐字节比对**；V2 一律运行当前树上的 pyc，manifest 内逐 pyc 记录磁盘/空间双 sha 与漂移旗标
- 与银行人口差异（详见 RESULTS ⑥）：银行 131 唯一 pyc / 117 反编译成功 vs V2 124/124；成因是 11-17 → b275 间 calls 回填与空间演化，不强行调和

## 3. 运行过程

- **Smoke 10 案**（全量前门禁）：10/10 COMPLETE，229s，MISSED 0（IF-001 K21；IF-002 K14 I2；IF-005 K10；TRY-008 K25；TRY-009 K25；WITH-065 K25；MATCHSTMT-002 K25；WHILE-007 K25；WHILE-032 K25；PEP604-001 K9）
- 全量分三段会话完成（两次 harness 后台作业收割事故，逐案原子提交 + resume 语义保证**零数据损失**）：

| 会话 | 起止 (+08:00) | 方式 | 完成案数 | 累计 | 终止原因 |
|---|---|---|---|---|---|
| 1 | ~06:36 → 06:50 | harness 后台双分片 | 77 | 77 | **收割事故①**：回合结束时 harness 清扫全部后台作业（两进程同秒级死亡，job 注册表清空，机器无 python 进程；77 行 checkpoint 干净无撕裂） |
| 2 | 07:10 → 08:08 | harness 后台双分片（续跑） | 267 | 344 | **收割事故②**：shard1 死于回合内"无 pending 读取"窗口（07:58 最后一次成功读取后），shard0 死于其后回合末清扫；checkpoint 344 行止于 08:08:17 |
| 3 | 08:24 → 11:12:31 | **detached 进程**（Start-Process 脱离 harness 作业管理，stdout/stderr 重定向 `_g3f_logs/shard{0,1}.{out,err}.log`），回合内同步轮询监控（~8 分钟/次：PID 存活 + checkpoint 推进） | 836 | **1180** | 正常完成 |

- 事故②后向 lead 即时报告并切换 detached 方案（收割诊断：harness 存在两类后台作业收割——回合结束全量清扫、回合内长时无读取单独收割；`job_output(wait:true)` 阻塞读对被读作业有保护，但串行轮换会留未读窗口）。detached 进程跨调用边界存活验证通过（90s + 独立调用复检均存活）
- 会话 3 收尾（原始 stdout 留 `_g3f_logs/`）：shard0 `[run] finished: processed=419 errors=0 statuses={"COMPLETE": 419} wall=10166.0s`；shard1 `processed=417 errors=0 statuses={"COMPLETE": 417} wall=10017.4s`
- 逐案时长：均值 24.61s / 最大 80.079s / 串行总和 29040.7s（双分片并行，墙钟 ≈ 单分片墙钟 2.82h）；总比较数 23253（1180 基线 + 22073 变异）
- 生成管线：generated_raw 33092 → 身份跳过 94（与原文逐字节相同）→ generated 32998 → 每案封顶 25 → **selected/评估 22073**
- Merge（v1.0.0）校验全过：1180 行、bad 0、dup 0、missing 0、unexpected 0、跨分片重叠 0、run_status 门禁违规 0，`ok=true`；写 results/summary 用时 4.6s

## 4. 裁决引用（口径与证据）

- 三方分类器：`tools/completeness/mutation_test.py` TOOL_VERSION **1.1.0**（sha16 `211943843334e67c`，自 2026-11-17 8b02c941 未变，**与银行同版本**）：DIFFERENT+无证明⇒KILLED；EQUAL+无证明⇒MISSED；DIFFERENT+证明+仅R7⇒EQUIVALENT；DIFFERENT+证明+非R7⇒FALSE_KILL；EQUAL+证明⇒EQUIVALENT；INCONCLUSIVE⇒INCONCLUSIVE；其余（含 MIRRORED_EXCEPTION）⇒ERROR
- 语义比对：`tools/completeness/semantic_diff.py` **1.2.0**（sha16 `2110b7367bb1f479`；银行跑时为 1.2.0 之前的版本——11-23 2f5cd7db 引入 MIRRORED_EXCEPTION、11-24 f5d95dac 家族白名单 + NameError/TypeError 语义化，**V2 与银行存在工具版本差，结果对比时须铭记**）。judge_case 关键串（行号证据）：INCONCLUSIVE `"product execution timed out"`(:1027) 等；ERROR `"product worker/harness error"`(:1032)、`"unregistered R7 tolerance (protected code-object fields)"`(:964) 等。产品侧非 harness 装载失败**不是 ERROR**，走 LOAD diff ⇒ DIFFERENT ⇒ 判定层 KILLED（:1030-1034）
- R7 阻断：co_code/co_consts/co_exceptiontable 恒 DIFFERENT；DEFAULT_METADATA_IGNORE = co_filename/co_firstlineno/co_linetable
- 银行四规则离线再分类（G3_FULL_RUN.md 四规则原文，**永不重跑**）：① baseline==EQUAL ∧ mutant ERROR crash（"product worker/harness error" 且变异源可编译）⇒ KILLED；② baseline==EQUAL ∧ INCONCLUSIVE（"product execution timed out"）⇒ KILLED；③ baseline 本身非 EQUAL ⇒ 案级 unjudgeable；④ GENERATION_ERROR ⇒ generator_fixes，出分母
- 变异得分口径：mutation_score = KILLED / (KILLED + MISSED)，仅 judgeable 案参与

## 5. 冻结 pytest（七套件，变异跑完 CPU 空闲后执行）

命令（与 REAL_PACKAGE_AUDIT_R224RECHECK.md 冻结行逐字一致）：

```
& D:\Python\python.exe -X utf8 -m pytest -q tests/test_algorithm_correctness.py tests/test_deep_nesting_pressure.py tests/test_control_flow_completeness_matrix.py tests/test_complete_syntax_coverage.py tests/test_boundary_cases.py tests/test_core_functional.py tests/test_repo_tool_hygiene.py -p no:cacheprovider --tb=no
```

- 逐字结果行：`2 failed, 282 passed, 2 xpassed in 17.49s`（含冻结子串 `2 failed, 282 passed, 2 xpassed` ✓），exit code **1** ✓
- 失败恰为冻结对：`test_algorithm_correctness.py::TestDominanceFrontierIf::test_B01_simple_if_then_else_merge` + `test_deep_nesting_pressure.py::TestBoundaryConditions::test_BOUNDARY_02_large_function`；xpassed=2 ✓
- 时长：pytest 计 17.49s / 墙钟 20.28s——**按 lead 更正，秒数不是匹配判据**（历史 14.40s/34.99s/32.76s 均合法），仅记录
- 证据日志：`g3full_v2_pytest_evidence.txt`（含命令头 + 全量输出 + exit/时长尾注）

## 6. 卫生

- `tools/` 与 `core/` 全程零改动（只读使用）；判定空间/coverage/p_j/gate_gap 只读；**从未 `git add`/commit**；`git status --porcelain -- tools/ core/` 终态为空（RESULTS ⑨ 有验证记录）
- 临时产物（`test_repros/stage3_scratch/_g3f_*`，gitignored scratch）：case jsons（1180）与 products（124）保留至本报告交付（可由 build 脚本再生）；`_g3f_smoke.ndjson`、`_g3f_test_results.json`、`_g3f_test_summary.json`、`_g3f_probe_m02.py` 已删除；`_g3f_logs/`（会话 3 分片 stdout/stderr）作为运行证据保留
- 交付文件清单（路径 + sha16 + 字节）见 `G3_FULL_RESULTS_V2.md` ⑨
