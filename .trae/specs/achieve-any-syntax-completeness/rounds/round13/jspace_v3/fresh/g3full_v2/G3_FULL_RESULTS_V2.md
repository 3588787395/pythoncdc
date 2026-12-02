# G3 变异门禁全量复跑 V2 — 结果报告（r226 / 长程项三）

数据源：`g3full_v2_checkpoint.ndjson`（逐案原始，1180 行）→ `g3full_v2_merge.py` 离线四规则再分类 → `g3full_v2_results.json`（1180 行）+ `g3full_v2_summary.json`。运行过程与裁决引用见 `G3_FULL_RUN_V2.md`。银行对比基准：`…/fresh/gate_gap/G3_FULL_RUN.md` + `G3_FULL_RESULTS.md`（2026-11-17，原始数据已删，仅存汇总数字）。

## ① 人口复算

- b275 判定空间（sha256 `1e5b7899…71d6fe`，构建时校验相等）：**1556 总 / 376 excluded / 1180 非排除且有 calls / 124 唯一 pyc**；全部 module 入口、seed 0、无重复 entry_id
- 与银行人口对比：银行 1086 案（131 唯一 pyc）。差异来源：11-17 → b275 之间判定空间演化（calls 回填、exclusion 收敛），**b275 空间中"非排除"与"有 calls"与"covered_5tuple/green"三者恰好同集（1180）**，故 V2 人口即全绿集

## ② 反编译结果

- **124/124 成功，0 失败**，总耗时 86.654s（冻结门禁：pycdc.py sha16 `f36ddadfc8ec6a07`，timeout 20s，rc0 ∧ 产物非空）
- 银行：131 唯一 pyc / 117 反编译成功（14 失败）。V2 与银行的反编译对象集合不同（124≠131）且 V2 在自己的 124 个上零失败；不强行调和（人口演化所致）
- pyc sha 漂移登记：`x01_if_deep_hosts.pyc`（7 条目）、`x04_try_deep_hosts.pyc`（11 条目）磁盘 sha ≠ b275 空间记录，成因 commit e1be7895（2026-11-24，issue 122.20 修复重编译）；**18 条目与银行期不可逐字节比对**，V2 跑当前树 pyc，manifest 逐 pyc 记录双 sha

## ③ 运行统计

- 1180 案全部完成：COMPLETE 1180 / not_run 0 / run_error 0 / no_mutants 0 / aborted_baseline 0
- 生成管线：generated_raw 33092 → 身份跳过 94 → generated 32998 → 每案封顶 25 → **selected/评估 22073**；generator_fixes（identity_no_op）94 全为身份无操作、generation_fail 0
- 逐案时长：均值 24.61s / 最大 80.079s / 串行总和 29040.7s（双分片并行墙钟 2.82h）；总比较 23253（1180 基线 + 22073 变异）
- 全程三段会话（两起 harness 收割事故，resume 零损失）：77 + 267 + 836 = 1180 ✓

## ④ Case 层表

- **1180 judgeable / 0 unjudgeable / 0 不可跑**（银行 912/174 的案级失败类在 V2 人口中不存在——V2 人口即 b275 全绿集）
- 按 syntax-kind（38 类，case_id 前缀）聚合：K=raw KILLED，I=raw INCONCLUSIVE，E=raw ERROR，K′=再分类后 KILLED，MISSED 全表为 0：

| kind | cases | K | I | E | K′ | kind | cases | K | I | E | K′ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ANNASSIGN | 15 | 222 | 0 | 0 | 222 | LISTCOMP | 26 | 243 | 0 | 0 | 243 |
| ASSERT | 46 | 807 | 1 | 3 | 811 | MATCHPAT | 37 | 790 | 0 | 0 | 790 |
| ASYNCFOR | 21 | 355 | 0 | 0 | 355 | MATCHSTMT | 60 | 1287 | 0 | 0 | 1287 |
| ASYNCFUNC | 25 | 402 | 0 | 0 | 402 | NAMEDEXPR | 14 | 350 | 0 | 0 | 350 |
| ASYNCWITH | 24 | 432 | 0 | 0 | 432 | NONLOCAL | 40 | 1000 | 0 | 0 | 1000 |
| AUGASSIGN | 50 | 1077 | 6 | 4 | 1087 | PEP604 | 12 | 67 | 0 | 0 | 67 |
| AUGFORM | 31 | 665 | 4 | 2 | 671 | RAISE | 34 | 695 | 5 | 0 | 700 |
| AWAIT | 23 | 359 | 0 | 0 | 359 | RETURN | 57 | 906 | 8 | 0 | 914 |
| AWAITEXPR | 21 | 437 | 0 | 0 | 437 | SETCOMP | 17 | 345 | 0 | 0 | 345 |
| BOOLOP | 65 | 1199 | 14 | 0 | 1213 | SLICE | 16 | 393 | 0 | 0 | 393 |
| BREAK | 24 | 503 | 0 | 0 | 503 | SLICEFORM | 17 | 418 | 0 | 0 | 418 |
| CONTINUE | 24 | 492 | 14 | 0 | 506 | STARRED | 17 | 425 | 0 | 0 | 425 |
| DELETE | 23 | 316 | 4 | 3 | 323 | TRY | 60 | 1152 | 24 | 0 | 1176 |
| DICTCOMP | 20 | 298 | 0 | 0 | 298 | WHILE | 27 | 429 | 8 | 0 | 437 |
| EXCEPTSTAR | 96 | 2400 | 0 | 0 | 2400 | WITH | 40 | 571 | 0 | 0 | 571 |
| FSTRING | 12 | 300 | 0 | 0 | 300 | YIELD | 18 | 44 | 0 | 0 | 44 |
| GENEXP | 19 | 227 | 0 | 2 | 229 | GLOBAL | 19 | 294 | 3 | 0 | 297 |
| IF | 60 | 968 | 19 | 4 | 991 | IFEXP | 26 | 582 | 5 | 0 | 587 |
| IMPORT | 28 | 280 | 2 | 0 | 282 | LAMBDA | 16 | 208 | 0 | 0 | 208 |

（合计校验：cases 1180、K 21938、K′ 22073、I 117、E 18 与汇总一致；全表 MISSED=0）

## ⑤ Mutant 层 raw vs 再分类

| 分类 | raw | 再分类后 | 变换说明 |
|---|---|---|---|
| KILLED | 21938 | **22073** | 规则① +18（crash）、规则② +117（product timeout） |
| MISSED | **0** | **0** | — |
| EQUIVALENT | 0 | 0 | — |
| FALSE_KILL | 0 | 0 | — |
| INCONCLUSIVE | 117 | 0 | 全部为 `"product execution timed out"`（product_timeout 117 / other 0），规则② ⇒ KILLED |
| ERROR | 18 | 0 | error_split：crash 18（全部 `"product worker/harness error"`）/ generation 0 / original_side 0 / other 0，规则①（变异源编译验证通过）⇒ KILLED |
| GENERATION_ERROR | 0 | 0 | 规则④无适用对象；generator_fixes（identity_no_op 94）为生成期身份跳过，非生成失败，不入分母 |
| residual | — | **0** | — |
| **评估总数** | 22073 | 22073 | — |

- **mutation_score = 22073 / (22073+0) = 1.0000；missed_rate = 0**
- 银行遗留项关闭（G3_FULL_RUN.md §42 之问）：round9 `mut_JS-AUGFORM-031.json` M0005（binop "Mult -> FloorDiv"）当时 ERROR，被问是否生成器故障。V2 重跑同案（G3V2-JS-AUGFORM-031，pyc `test_repros/round2/c02_class_if.pyc`，calls CIf()/CIfShallow()，ts 2026-12-02T10:09:53+08:00，dur 18.437s，baseline EQUAL，18 变异体）：**同一 M0005（binop "Mult -> FloorDiv"，lineno 11 col 27）当前树下仍复现 ERROR**——errors `["product worker/harness error"]`，diff_count 8（R0/R5/R2/R3/R4，$.module_values.CIf/CIfShallow/PY2），inconclusive []，mirror false；其余 17 个变异体 KILLED。**结论：非生成器故障**——变异源为合法可编译 Python，是变异体执行期产品侧崩溃（合理捕获的杀），规则①合法转 KILLED。银行疑问就此以新证据关闭

## ⑥ 银行对比（2026-11-17 bank vs 本次 V2）

| 维度 | 银行（G3_FULL_*，原始已删） | V2（本次，原始在仓） | 差异解释 |
|---|---|---|---|
| 人口案数 | 1086 | 1180 | 空间演化：11-17 → b275 calls 回填/收敛，V2 人口 = b275 非排除∩有 calls（= covered/green 集） |
| judgeable / unjudgeable | 912 / 174（=138 基线 DIFFERENT + 36 装载失败） | **1180 / 0** | V2 人口即全绿集，基线全 EQUAL（银行期的 174 例案级失败在 b275 空间已被修复或移出人口） |
| 唯一 pyc / 反编译成功 | 131 / 117 | 124 / 124 | 人口集合不同；V2 在自己 124 个 pyc 上零反编译失败 |
| raw KILLED | 17185 | 21938 | judgeable 人口更大（912→1180） |
| raw INCONCLUSIVE | 81 | 117 | 同上 + 20s 案超时出现更多 |
| raw ERROR | 18 | 18 | 计数巧合；银行原始已删无法逐 id 对比，且 V2 有 18 条目 pyc 漂移 |
| raw MISSED / EQ / FK | 0 / 0 / 0 | 0 / 0 / 0 | **一致** |
| generator_fixes | 0 | 0 | V2 另有 identity_no_op 94（身份跳过，非失败） |
| 再分类 KILLED | 17284（crash→18 + timeout→81） | **22073**（crash→18 + timeout→117） | 规则①②适用量随人口增长 |
| mutation_score | 1.0000 | **1.0000** | **一致** |
| 工具版本 | mutation_test 1.1.0（同）；semantic_diff 为 1.2.0 前版本；pycdc 同 | mutation_test 1.1.0；semantic_diff **1.2.0**（2f5cd7db MIRRORED_EXCEPTION、f5d95dac 家族白名单后）；pycdc 同 | 判决器存在版本差；V2 全程零 MIRRORED_EXCEPTION 案、零非产品侧 error，版本差未产生口径冲突 |
| 会话事故 | 未知（原始已删） | 两起 harness 收割，resume 零损失 | 已在 RUN 报告登记 |

## ⑦ MISSED 清单

**空**。1180 judgeable 案、22073 评估变异体中 MISSED=0，residual=0，无任何"语义 EQUAL 且无证明"项需要逐条列示。

## ⑧ 冻结 pytest（七套件）

- 命令：见 `G3_FULL_RUN_V2.md` §5（与 REAL_PACKAGE_AUDIT_R224RECHECK.md 冻结行逐字一致，证据日志 `g3full_v2_pytest_evidence.txt` 含命令头）
- **逐字结果行：`2 failed, 282 passed, 2 xpassed in 17.49s`**，exit code **1**，失败恰为冻结对（test_B01_simple_if_then_else_merge + test_BOUNDARY_02_large_function），xpassed=2
- 时长 17.49s（墙钟 20.28s）仅记录——按 lead 更正，秒数非匹配判据

## ⑨ 卫生 + 交付文件清单

- `git status --porcelain -- tools/ core/` 终态**空**（tools/core 全程零改动）；从未 `git add`/commit；判定空间/coverage/p_j/gate_gap 只读未动
- 待提交交付物（`…/round13/jspace_v3/fresh/g3full_v2/`，sha16 = sha256 前 16 位；本表不含 G3_FULL_RESULTS_V2.md 自身——编辑会改变其哈希，其终值 `52965e519880689c`/10027 字节后若有出入以 lead 复核时点实算为准）：

| 文件 | sha16 | bytes |
|---|---|---|
| `g3full_v2_build.py` | `87e7aecbb1aa7cf8` | 15468 |
| `g3full_v2_run.py` | `f4cc8e15b6a040ff` | 11445 |
| `g3full_v2_merge.py` | `9d07d1ae7d8c1e80` | 22517 |
| `g3full_v2_build_manifest.json` | `2422d8ec00726e60` | 518449 |
| `g3full_v2_checkpoint.ndjson` | `cc12c7ba4623bd5c` | 4802697 |
| `g3full_v2_results.json` | `a7137ea2c2264ecf` | 2707308 |
| `g3full_v2_summary.json` | `57bca7e79f13e672` | 1823 |
| `g3full_v2_pytest_evidence.txt` | `856c1c1f28218d99` | 1116 |
| `G3_FULL_RUN_V2.md` | `cd7f826fb9812312` | 9525 |
| `G3_FULL_RESULTS_V2.md` | （自身，见上注） | （见上注） |

- 临时文件处置：`_g3f_smoke.ndjson`、`_g3f_test_results.json`、`_g3f_test_summary.json`、`_g3f_probe_m02.py` 已删；`_g3f_cases/`（1180 case json）、`_g3f_products/`（124）、`_g3f_logs/`（会话 3 分片日志）保留为运行证据/可再生中间物（gitignored scratch）

## 诚实结论

在当前树（HEAD 266f551e）与 b275 判定空间下，本次全量复跑 V2 的 1180 个 judgeable 案、22073 个评估变异体中 **MISSED 为 0**（再分类后 mutation_score=1.0000），与银行 2026-11-17 跑的"MISSED=0"结论一致；但按裁决口径，本报告**不宣称 G3 PASS**——G3 门禁的最终裁决权在 lead 的独立复核。
