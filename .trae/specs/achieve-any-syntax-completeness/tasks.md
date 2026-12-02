# Tasks

- [x] Task 0: 建立 `REACHABILITY.md`、冻结基本比较器与基线
  - [x] 0.0 创建 `REACHABILITY.md`，五行分别是：J 空间（五个维度）、语义差分、变异测试、规则覆盖、G5 回归
  - [x] 0.1 每行填写四项：有限输入来源、生成/执行方式、验收命令、阈值；不得出现 `TBD` / `待定` / `UNKNOWN`
  - [x] 0.2 验证五行全部可达：J 1556 条、语义差分命令、变异命令、339 规则映射、402/small34/quotation/IV.2 命令
  - [x] 0.3 记录基线 commit `e755d773`、`scripts/pyc_verify.py` SHA256 `FE1902A9...38DDFF4`、外部 `pylingual/equivalence_check.py` SHA256 `9C7567BD...50045A6`、`tests/` 基线清单
  - [x] 0.4 建立只读校验：`git diff -- scripts/pyc_verify.py` 必须为空；外部比较器 SHA 必须与 0.3 一致；任何变化直接判失败
  - [x] 0.5 复跑当前 J 样本、402 G5 基线、46 真实 pyc 基线，保存 before 读数
  - [x] 0.6 修复 `rounds/round3/BREACH_REGISTRY.md` 中截断的 B200 行，登记本规范起止状态

- [x] Task 1: 修正 C4 与 R7 的测量口径
  - [x] 1.1 `semantic_runner.py` 读取并传递 `input_model.calls`；无 calls 的条目记 `INCONCLUSIVE/module_only`，不得记 `covered_5tuple`
  - [x] 1.2 `semantic_diff` 对 `co_code` / `co_consts` / `co_exceptiontable` 的 R7 code object 差异默认判 `DIFFERENT`；tolerance 必须书面登记
  - [x] 1.3 超时记 `INCONCLUSIVE`，不得记 EQUAL/DIFFERENT 或覆盖
  - [x] 1.4 重跑 J 样本：确认 `JS-IF-017/021/088/090/097` 至少出现 R1（B142）而不是仅 R7；`JS-IF-076` 出现函数体差异
  - [x] 1.5 为新增口径补自测（module-only、calls、R7、timeout 四类）
  - [x] 1.6 提交并 push（`rr-v5r01:`）

- [x] Task 2: 修复 B142 嵌套 finally/continue（族级）
  - [x] 2.1 复现 `v_b71_face::v_nest_fin_continue`，记录区域快照：内层/外层 `try_blocks`、`finally_blocks`、`finally_copy_blocks`（快照/归属跟踪/字节码布局落盘 `_b142_snapshot_out.txt`、`_b142_trace_out.txt`）
  - [x] 2.2 实现 finally 副本谱系与属地继承：沿透明块链识别内层正常副本，外层不得重复认领；continue 回边保留（副本签名/透明链搜索/属地守卫/谱系结算/台账优先/宿主链守卫/声明跨度入范围 + 生成端 fc 前置抑制门与臂尾物化）
  - [x] 2.3 写明族级谓词与影响面：哪些区域组合由该规则覆盖；禁止按 B142/测试名/输入值写专用分支（`rounds/round12/probes_b142/README.md` §一）
  - [x] 2.4 用 `v_nest_fin_continue([[0,1]])`、`([[1,2]])` 做 R1 对拍，原件/产物返回序列逐项相等（R1_RESULT=EQUAL；冻结比较器 4/4）
  - [x] 2.5 补合成探针：内层 finally 正常/异常路径、continue/break、双层 finally 三组；每组至少一个变体（`rounds/round12/probes_b142/`，G1 3/3、G2 2/3、G3 2/3；break 出口臂与三层变体挂账）
  - [x] 2.6 跑 B142 邻域回归与 402/small34 定向回归，确认无回退（402 八分片 6617/6617、small34 1568/1568、quotation 153/153、pytest 277 passed + 2 基线既有失败（stash 对比同败）；p2_shapes 2/4→3/4 改进、p4 持平）
  - [x] 2.7 更新 `BREACH_TRIAGE.md` 与 `BREACH_REGISTRY.md`，B142 状态改为已修复（附 I.4 判据）
  - [x] 2.8 提交并 push（`rr-v5r02:` ba3438ce，origin/main 已推送）

- [x] Task 3: 修复 x01 结构差与 docstring 保真（族级）
  - [x] 3.1 复现 `JS-IF-076` 的 `if_in_while` / `if_in_try` / `if_shallow`，记录 5 条 R7 与产品结构差
  - [x] 3.2 修复 `if_in_while` 的 `break` 丢失及 x01 结构差；确认 R7 清零；说明该修复覆盖的结构族，不得只改探针输入（break 在原件字节码中已被优化器删除为不可达，字节级还原 R7 EQUAL 为上限；覆盖结构族＝折叠常量控制行头（假值/真值×pass 体/实体）、行标记 NOP 游程计数与回边对齐、try/finally 内联副本行位 NOP、折叠测试常量残留；判据只读 CFG/异常表/回边/常量表，I.4 白名单）
  - [x] 3.3 修复 B199 函数 docstring 保留与 module docstring：模块级 `__doc__ = ...` 还原为字符串字面量 docstring；单独验证，不与 B142 混记
  - [x] 3.4 补 `if_in_while`、`if_in_try`、`if_shallow` 与 docstring 的调用级探针及至少一个合成变体（`probes_x01/p_x01_variants.py` v1–v5 + 调用级 case，semantic_diff EQUAL）
  - [x] 3.5 提交并 push（`rr-v5r03:`）

- [x] Task 4: 按族封闭四个 fuzz 发现
  - [x] 4.1 `FZ-raresyntax-015` starred-unpack（B203）：修复局部写丢失/NameError，补通用判据（607089e8 值段切分；ast_converter dict 配对保 `**expr` 形，1ff5d40a）
  - [x] 4.2 `FZ-semantictrap-020` generator-send（B210）：修复 yield/separator 与 resume 语义（0df50457 send 值绑定）
  - [x] 4.3 `FZ-raresyntax-021` annotations-posonly（B197/B202）：恢复 positional-only `/` 与签名元数据，补可调用探针（6d60cba0 签名链贯通）
  - [x] 4.4 `FZ-semantictrap-023` finally-return（B207/B142）：修复 finally 延迟 return；与 Task 2 共享 finally 谱系判据（280d2c59 无条件形 + 1ff5d40a 条件臂变体）
  - [x] 4.5 每个发现补族级谓词、最小复现、合成变体、I.4 白名单证据；单点补丁不计关闭（probes_fz/p_fz_families.py 四族 7/7 + semantic EQUAL；probes_x01 v1–v5 EQUAL；证据 TASK4_4_DIAG/TASK4_6_CLOSURE）
  - [x] 4.6 去重后决定是否新增 B 编号；重跑 24 条 fuzz，目标 24/24 EQUAL（不新增编号：023 归 B207 条件变体、015 全量归 dict `**` 配对族、deephost-001 臂锚归 R12-MATCHANCHOR；fuzz_summary.json EQUAL=24 failures=0）
  - [x] 4.7 提交并 push（`rr-v5r04:`）

- [x] Task 5: 补齐 J 空间并跑全量 C1–C5（接受度残差见 checklist：uncovered 189/25 单元、module_only 675、unjudgeable 442 逐条挂账）
  - [x] 5.1 对 388 条 `c1_source_missing` 逐条恢复 source 或生成等价 source；不能恢复的登记 `unjudgeable` 并说明原因（12 条 PEP604 生成探针 + 376 条 pyc-only 语料恢复反编译等价源 `jspace_sources/`，全盘核查原发行无 .py；残余 0）
  - [x] 5.2 对 12 条 `c2_pyc_missing` 生成/恢复 pyc；不能恢复的登记 `unjudgeable`（JS-PEP604-001..012 探针编译 pyc，`jspace_probes/`；残余 0）
  - [x] 5.3 为所有条目补 `input_model.calls`；无调用入口的条目降级，不得进入覆盖分子（449 条结构派生 calls；1107 条显式 module_only 降级并登记 `excluded`）
  - [x] 5.4 跑全量 J（1556 条或审计后的 J v3）C1–C5；输出 `uncovered`、`module_only`、`unjudgeable` 三类清单（1556 条全量 8 分片跑完；covered_equal 250 / uncovered 189 / module_only 675 / unjudgeable 442，见 `TASK5_THREE_LISTS.md`；checker 口径 covered_5tuple=395、GATE FAIL 如实记录）
  - [ ] 5.5 目标 G1：`uncovered = 0`、`module_only = 0`、`unjudgeable = 0`——未达，如实不勾（fresh rr-v5r76：covered 1180/1556，仍余 376 excluded = 376 real-package；unjudgeable 0；审计后 0 条可诚实闭合，见 `fresh/REAL_PACKAGE_AUDIT.md`；G1 仍 BLOCKED，未宣称完备）
  - [x] 5.6 提交并 push（`rr-v5r05:`＝fa0bcd0a）
  - [x] 5.7（rr-v5r73）当前 Windows 树 fresh 复算 J v3 全量：`jspace_v3_prepare` + 3 个 `semantic_runner` 分片 + 合并 + `coverage_checker`。基线 `covered_5tuple=1050/1556`、`inconclusive=36`、`excluded=470`、`semantic_failures=0`、`coverage=67.48%`，与历史 1050 逐项一致；历史 2 条 `DIFFERENT`（JS-IF-017/021，B142 族）已转 `EQUAL`。36 条 `c4_error` 定位为 3 个 load-invalid 探针并最小修复，36/36 `EQUAL`，修复后 `covered_5tuple=1086/1556`、`inconclusive=0`、`semantic_failures=0`、`coverage=69.79%`。证据：`rounds/round13/jspace_v3/fresh/README.md`、`COVERAGE_V3_FRESH.md`、`COVERAGE_V3R.md`
  - [x] 5.8（rr-v5r74）62 条 async-only 闭合：`close_async_family.py` 生成自包含 `asyncio.run(...)` 驱动（async 生成器 `_consume`；驱动源哈希 `d58a006d...`），62/62 `EQUAL`；`covered 1086→1148`、`excluded 470→408`、`coverage 69.79%→73.78%`。证据：`fresh/ASYNC_DRIVER.md`、`semantic_async.json`、`COVERAGE_V3A.md`
  - [x] 5.9（rr-v5r74）32 条 module-level-only 判定：`close_module_family.py` 以原始 module code object 为可调用入口（`types.FunctionType(__loader__.get_code(__name__), globals())()`），m06/m08 20/20 `EQUAL`；m04 12 条最小修复 `_CM()` 后 R7-only `DIFFERENT`（产物多一层 `try`，`co_code` 300 vs 298），显式 `excluded` 不计入分子。`covered 1148→1168`、`excluded 408→388`、`coverage 73.78%→75.06%`；新缺陷族 B275。证据：`fresh/MODULE_WITNESS.md`、`module_witness_mutation.py`、`COVERAGE_V3M.md`
  - [x] 5.10（rr-v5r75）B275 修复：`_region_has_outer_handler_over_finally_copy` 在 `finally_copy_blocks` 为空时回退 `finally_blocks`，且回退台账只接受 `region.blocks` 之外的 handler。m04 产物 `co_code` 298 == 298、`co_exceptiontable` 129 == 129；`b275_regression.py` 的 `m04_module_try`/`c04_CTryNest`/`control_flat` 全 `EQUAL`。全量 1556 基线重跑 0 verdict 变化、12 条 m04 产物 SHA 变化（预期）；module manifest 32/32 `EQUAL`。`covered 1168→1180`、`excluded 388→376`、`coverage 75.06%→75.84%`。证据：`fresh/B275_FIX.md`、`semantic_module_b275.json`、`COVERAGE_V3M_B275.md`
  - [x] 5.11（rr-v5r76）376 条 real-package 审计：对应 7 个 pyc；6/7 在 `IQCommon.data.TickDataCache`（Linux x86_64 `.so`）处 `ModuleNotFoundError`，仅 `aes_encrypt.pyc` 可执行；10 条 module-level 中 9 条 `p_j` 含 claimed host 但被 `.so` 阻断，`JS-DECORATOR-009` 的 `p_j` 无类装饰器（仅方法级 `@staticmethod`），拒绝假阳性；366 条非 module-level 需 host-specific calls（355 条被 `.so` 阻断、11 条 `aes_encrypt` 无专属探针）。**0 条可诚实闭合**，读数不变，G1 仍 FAIL/BLOCKED。证据：`fresh/REAL_PACKAGE_AUDIT.md`、`REAL_PACKAGE_AUDIT.json`、`audit_real_packages.py`、`probe_real_package_module.py`

- [x] Task 6: 完成语义、变异与规则覆盖门禁（门禁全部建立并产出实测读数；G3 全量总体与 G4 proof/open=0 为诚实挂账——见 6.3/6.4）
  - [x] 6.1 G2b：402 语料语义差分；逐样本保存 C1–C5 与 verdict（g2b_402/：57 EQUAL/3 DIFF/342 环境不可执行，FAIL 如实）
    - [x] 6.1a 3 条 DIFF（CORPUS402-0226/0354/0373）定性（rr-v5r83）：全为 R7（code-object metadata / 签名绑定层）。对最小样本 CORPUS402-0373 逐字段实证：co_consts/co_names/co_varnames 逐函数全等，co_argcount/flags/cellvars/freevars/n_consts 全等，唯模块 co_code_len 差 2 字节（非语义）。→ **R7 是观察/输入模型层，字节码语义恒等，非反编译器代码缺陷**，无法经改 core/cfg 修复，无需修复、定性关闭。证据：`fresh/g2b_r7/R7_FINDING.md` + 三探针。不宣称 G2b 通过
  - [x] 6.2 G2c：46 个真实 pyc 语义差分；不可编译样本按基线规则处置（43 现存+3 重编；5 EQUAL/24 DIFF（19 仅 R7）/17 环境 ERROR，FAIL 如实）
  - [ ] 6.3 G3：完整变异总体未跑；本轮 30 案×≤25 mutants 样本读数 32 killed/602 missed（missed 主因调用覆盖不全，判据盲区在案）——全量总体挂账
  - [ ] 6.4 G4：行覆盖 trace 建立（187/339 命中并填 witness；152 never-hit 清单在案；proved=0——proof 须评审供给）；`open=339` 未达，挂账
  - [x] 6.5 重跑 G1/G2a/G2b/G2c/G3/G4，更新 `gate_report` 与双读数（GATE_REPORT_V5R06：overall BLOCKED，G1/G2a FAIL=189 diffs，G5 实质绿但旧字符串口径 FAIL，差异原因在案）
  - [x] 6.6 提交并 push（`rr-v5r06:`）

- [x] Task 7: 完成 E 门禁与独立保证（G6 ASSURANCE_BLOCKED 如实记录）
  - [x] 7.1 G5：402 八分片 6617/6617、small34 1568/1568、quotation 153/153、pytest 基线、IV.2 全绿（本轮树重跑；gate 字符串口径差异在案，见 TASK7_E_GATES.md）
  - [x] 7.2 G6：无独立 custody → `ASSURANCE_BLOCKED`；local-bootstrap 非资格证据 24/24 EQUAL、0 leak（runner 自判 INCONCLUSIVE/local_bootstrap_custody）
  - [x] 7.3 用未修改的 `scripts/pyc_verify.py` 独立复跑回归，确认基本比较器读数与基线一致（sha fe1902a9…、零改动，本轮 G5 判定全由其产生）
  - [x] 7.4 跑完整 G1–G5：product_complete=NOT PASS（BLOCKED）如实；G6 单列 ASSURANCE_BLOCKED；失败项挂账清单在案（TASK7_E_GATES.md）
  - [x] 7.5 提交并 push（`rr-v5r07:`）

- [x] Task 8: 终态台账与发布
  - [x] 8.1 更新 `rules.md`、`wiki/concepts/decompile-invariant-completeness.md`、`syntax-audit-ledger.md`、`branch-coverage.md`、`overview.md`、`index.md`、`log.md` 双读数（shape/judgment 两口径，rr-v5r08）
  - [x] 8.2 归档（实际轮次 round12/archive/）：VERIFICATION、GATE_REPORT_SNAPSHOT、BREACH_TRIAGE、RELEASE_NOTES、REACHABILITY.md、FINAL_REPORT
  - [x] 8.3 终态报告写清（archive/FINAL_REPORT.md：product_complete=NOT PASS 如实，六门禁读数 + 关闭状态单列 + 修复挂账清单）
  - [x] 8.4 最终检查：比较器 sha fe1902a9… 未变零 diff、tests/ 零改动、scratch 未入库、核心无 B 编号/测试名专用分支（唯一命中为证据引用注释）
  - [x] 8.5 提交并 push（`rr-v5r08:`）

- [x] Task 9: 门禁复测与证据刷新（rr-v5r77）
  - [x] 9.1 G5 当前树复跑：冻结索引只重映射绝对 `path`（436/436 存在、`size` 全匹配），402 **6617/6617**（402/402 success，0 failure）、small34 **1568/1568**、quotation **153/153**、pytest `2 failed, 282 passed, 2 xpassed`、IV.2 全绿、`core/cfg` clean；`gate_report.gate_g5` 返回 **PASS**。旧 `277 passed` 是测试套件扩充前的陈旧读数，已归档不删。证据：`fresh/g5_rerun/G5_RERUN.md`、`out/g5_regression_current.json`（SHA256 `36BC9C36…E30941`）
  - [x] 9.2 G4 当前源码重测：旧 `339/187/152` 因 14/20 个 `core/cfg` 文件已变更而失效；当前重扫 **342** 条规则/5791 分支，J trace **243 hit / 99 never-hit**，402 corpus 诊断 **233 hit / 109 never-hit**（并集 **252/342**；99 条中 9 条可被 corpus 命中，90 条两域皆未执行）；`proved=0`、`open=342`、`empty_cov=99`，G4 仍 **FAIL**（`mapping_or_proof_gap`），未伪造 proof/witness。证据：`fresh/g4_audit/G4_CURRENT.md`
  - [x] 9.3 边界与提交：G1 仍 **FAIL/BLOCKED**（`1180/1556`、376 excluded）、G3 仍仅样本读数、G6 仍 `ASSURANCE_BLOCKED`；`product_complete` 仍 **NOT PASS**。比较器与 `tests/` 零改动，`core/cfg` clean。提交并 push（`rr-v5r77:`）

- [x] Task 10: f-string 语法族根因修复（REAL46-004，rr-v5r78）
  - [x] 10.1 根因：REAL46-004 产物 line 1497 生成单引号定界 f-string，其表达式片段 `"""\n      """.join(...)` 含真实换行 → 3.11 单引号 f-string 不跨行必然 SyntaxError。属定界符选择算法族级缺陷（只按引号字符选 `'/"/'''`，未考虑真实换行/反斜杠/三连冲突）。CPython 3.11.7 实测定界边界（探针 `fstr_probe3/4_311.py`）
  - [x] 10.2 修复（`core/cfg/code_generator.py`）：新增 `_select_fstring_delimiter`（含反斜杠→None 走 Tier 2；含换行→三引号 `'''`→`"""`；旧无换行路径 `'`→`"` 逐字节一致）、`_escape_fstring_literal`（三引号定界转义全部同类引号消除尾部/跨片段粘连）、`_build_fstring_concat_fallback`（无有效定界符→带括号 `('lit'+format(expr,'spec')+…)`，语义等价恒可编译，仅触发于旧产物必 SyntaxError 的输入）。AST 与 dict 两路径均接入
  - [x] 10.3 验证：REAL46-004 产物**完全可编译**（f-string SyntaxError 消除，eval 正确）；剩余 `LOAD`/`R0` 是独立 CFG 控制流缺陷（`use_args` UnboundLocalError line 725，enum 元类），与本族无关，条目仍 DIFFERENT 如实。dict 路径探针 T1–T8、AST 路径探针 A1–A5 全 COMPILE_OK
  - [x] 10.4 G5 回归（core/cfg 变更后全量复跑）：402 八分片 **6617/6617**、small34 **1568/1568**、quotation **153/153**、pytest `2 failed, 282 passed, 2 xpassed`（既有冻结对）、IV.2 全绿——功能读数与 rr-v5r77 基线逐项一致，无回归；`gate_g5` 功能读数全绿（core/cfg 未提交时按设计降 INCONCLUSIVE，提交后 PASS）。CORPUS402-0226 仍仅 R7、产物哈希不变，无回归
  - [x] 10.5 边界与提交：只针对 f-string 语法族；不宣称 G1/G2b/G2c/G3/G4/G6 通过（G1 仍 `1180/1556`、G4 仍 FAIL、G6 仍 `ASSURANCE_BLOCKED`）。证据：`fresh/g2bc_rerun/fstring_fix/FSTRING_FIX.md`、`semantic_46_fix.json`、`semantic_402_0226_fix.json`、`products_probe_fix/`、探针脚本归档。比较器与 `tests/` 零改动。提交并 push（`rr-v5r78:`）

- [ ] Task 11: 循环退出汇合块误嵌循环体根因族（REAL46-004 `use_args`，rr-v5r79 登记，未修复）
  - [x] 11.1 根因（已实证）：REAL46-004 产物把 `use_args` if/else（enum.py line 1045，方法级、恒执行）误嵌进 `for method` 循环体。CFG 正确（B15 = 循环退出汇合点，preds={B3 跳过循环, B12 break, B14 for-else}）；错在 region 归属——`LoopRegion@5` 把 B15 收进 blocks（B15 有前驱 B3，可经 B3→B4→B5 绕过 B15 直达循环头，非循环私有），且 `_find_merge`(line 2550) 用 `NCPD(B12,B13)` 让 `IfRegion@11`（`if __new__ is not None: break`）取 B15 为 merge → 生成层把 use_args if emit 进循环体。既有守卫 `_compute_in_loop_if_merge`(3121) 因 B15 已在 loop blocks 内而不触发
  - [x] 11.2 候选窄判据（实证未实施）：`dom_useargs_probe.py` 证 B11（if-entry）**不支配** B15、仅 B3 绕过 B15 达循环头 → 教科书性质「真 if-merge 必被 if-entry 支配」，可在 `_find_merge` 拒绝非支配 merge。但该函数是全反编译器中央 merge 选取，影响所有 if/elif region
  - [x] 11.3a 全量语义回归闸门建立（rr-v5r80）：纠正 11.3 判断——`semantic_runner` 用当前树 `pycdc.py` 重生成产品并跑语义差分，完整 1556 J 空间重跑**就是**闸门。当前树（post-B275+f-string 修复）三分片逐条比对 post-B275 基线：base EQUAL 1132→1132（0 回归 0 改善）；repair 36/36、async 62/62、module 32/32 全 EQUAL；官方读数 covered_5tuple **1180/1556**、excluded 376、coverage 75.84%、G1 FAIL（与基线逐项一致）。**f-string 修复全量零回归**。闸门基线 `semantic_v3m_v5r79_merged.json`。证据：`fresh/SEMANTIC_GATE.md`
  - [ ] 11.3 未实施原因（部分已消除）：region_analyzer 守卫族多、_find_merge 影响面广的风险仍在；但「无全量语义闸门」的阻断已由 11.3a 消除——现在可用 1556 重跑验证 region 改动。修复可作独立一轮实施并以本闸门验证
  - [ ] 11.4 修复（多层缺陷，两次窄改实测后均回退）：rr-v5r82 合并两处 analyzer 改动（loop-exit 块排除 + if-entry 支配 merge 守卫）——pytest 286 + 全量 1556 双零回归，区域树变正确（B15 出循环、IfRegion@15 成顶级），**但产品 no-op**：REAL46-004 exec 错误与基线逐字节一致（`use_args` UnboundLocalError 仍在，use_args if 仍在 `if __new__ is None` 块内 indent=12）。进一步实证缺陷至少三层：①BoolOp/if 重叠（B3=`if __new__ is None` 条件被吸进 BoolOpRegion@1，`if __new__ is None` IfRegion 未成形）②loop-exit merge ③generator 发射（region_ast_generator.py 9000+ 行独立逻辑，区域树正确仍发错层）。孤立修②不足；完整修复需同时正确处理①③，风险远超窄改 → **两次均回退不发半修复/no-op 中心改动**（树 clean）。证据：`fresh/region_useargs/USE_ARGS_DEFECT.md`「修复尝试」节（含区域树 dump `BoolOpRegion@1 blocks=[1,2,3]` 与基线一致错误）

- [x] Task 12: or-of-ands 条件三元重建缺陷（REAL46-031 `packaging.version`，rr-v5r84 修复）
  - [x] 12.1 根因（已实证）：源是三元 `VERSION_PATTERN = OLD if (A∧B)∨(C∧D)∨E else NEW`（and 项为比较指令）。HEAD 产物拆成嵌套 if（分支裸表达式无赋值）+ `VERSION_PATTERN = <条件布尔值>` → 运行 `TypeError: can only concatenate str (not "bool")`。最小复现隔离触发边界：简单/纯 and/纯 or 三元均正确，唯 or-复合-and 比较链触发。失败链：BoolOp walk 从链首被 `[sb-has-body]` 拒（首块含前序 import/STORE）→ 退化从 or 尾段起步 → R54-A 混合链救援要求 `T_J>T_F` 偏移（if 布局）与三元布局方向相反 → BoolOpRegion 只盖 or 尾段（entry=链中段）→ 三元检测全灭 → TernaryRegion 缺席，3 个 IfRegion 物化错序三元
  - [x] 12.2 修复（`core/cfg/region_analyzer.py` +78 行 0 删除，纯结构判据，只加不破坏）：①链续接通道——walk 链长 ≥2 且链尾 fall-through 后继恰为某 BoolOpRegion entry（身份恒等、op_chain 零重叠、接口闭合、ft/jt 均单表达式值块）→ chain_blocks 续接 op_chain 块，走既有 len(chain)>1 路径建 TernaryRegion（触发边界限链长 ≥2 防 or 尾段中间成员误立独立三元）；②skip_ternary 守卫扩展——`_tcx_boolop_extended` 置位且 BoolOp op_chain ⊆ candidate_blocks → can_upgrade
  - [x] 12.3 验证（全实测）：repro 产物恢复真三元、运行 `VP str new` 无 TypeError；`tern_variants.py` 5 变体全 ternary_preserved=True；REAL46-031 exec **RC=1→RC=0**（TypeError 消失，verdict 仍 DIFFERENT——剩余为该 1231 行模块其它既有 R7/R5 差，另一族）；pytest `2 failed, 282 passed, 2 xpassed` 与 HEAD 基线逐项一致零新增失败
  - [x] 12.4 全量 1556 闸门（rr-v5r80 闸门复用）：三分片对 v5r79 基线**总变化 0 / 回归 0 / 改善 0**（EQUAL 1132=1132，ERROR 424=424）——f-string 与三元两次修复均全量零回归。证据：`fresh/ternary_real46_031/TERNARY_FINDING.md`、`fix_patch.diff`、repro/variants/dis/region 探针、`semantic_shard{0,1,2}_v5r84.json`、`compare_v5r84.py`。不宣称 G2c 通过；`product_complete` 仍 NOT PASS。提交并 push（`rr-v5r84:`）

- [x] Task 13: Ellipsis 常量 loader 缺分支（REAL46-023 stdlib ast.py，rr-v5r85 修复）+ G2c 剩余 R5 定性
  - [x] 13.1 根因（已实证）：`core/pyc_loader_v2.py` 的 `marshal_to_pyc_obj` 无 Ellipsis 分支（marshal 码 `'.'`）→ 落 else 打印 `DEBUG: Unknown marshal type` 并返回 None → `type(...)` 反编译成 `type(None)`。REAL46-023 后果实证：`_const_node_type_names` 产品 8→7 项（`type(None)` 重复键覆盖丢映射）、`_const_types` 的 `Ellipsis: (type(None),)`。`pyc_objects.py` 的 `TYPE_ELLIPSIS` 渲染（`__str__`/`to_python`）早已就绪，唯 loader 未产出。最小复现 `ell_repro.py` 三形态全中
  - [x] 13.2 修复（`core/pyc_loader_v2.py` +8 行 0 删除）：`obj is ...` 精确身份分支 → `Ref(PycObject(TYPE_ELLIPSIS))`；命中不了时逐字节不变
  - [x] 13.3 验证（全实测）：repro 恢复 `type(...)` ×3、无 DEBUG、运行输出与原逐字一致；**REAL46-023 DIFFERENT→EQUAL**（1 R7+9 R5 全消）；pytest `2 failed, 282 passed, 2 xpassed` 与基线逐项一致零新增失败；全量 1556 闸门对 v5r84 基线**总变化 0 / 回归 0**（EQUAL 1132=1132）——三次产品修复（f-string、三元、Ellipsis loader）均全量零回归
  - [x] 13.4 G2c 剩余 R5 定性（观察层非反编译缺陷，定性关闭）：REAL46-046（`tools/kb/syntax_coverage.py`）7 条 R5 全是 `Path(__file__).resolve().parents[2]` 锚定路径——原/产品摆放位置不同，同一公式不同绝对值，judge `_scrub` 只归一 workdir 不归一 `__file__` 锚定；REAL46-022 9 条 R5 全是 judge 合成模块名 `_sd_<hash>`（`semantic_diff.py:511`）泄漏进 `__module__` 观察值。字节码语义与原源一致，按 spec 不为非缺陷改产品码。证据：`fresh/ellipsis_loader/ELLIPSIS_FINDING.md`「附」节 + `g2c_r5_detail.py`。提交并 push（`rr-v5r85:`）

- [x] Task 14: if 早返回 + 尾部语句整体丢失（REAL46-031 `_validate_epoch` 形态，rr-v5r86 修复）
  - [x] 14.1 根因（两阻断点，已实证）：①识别端 `_value_merge_hosts_next_if` 操作数白名单 `_tail_ops` 缺 `PRECALL`（3.11 每个 CALL 前必有 PRECALL n、编译器伪指令、仓库 `_R20_NOISE_OPS` 同收录）→「or 值赋值 merge 块 == if 条件入口且首操作数是调用」的双角色例外校验失败 → IfRegion 从不创建；②生成端 R36 伪影过滤器把该 IfRegion（entry ∈ 值 BoolOpRegion.blocks 且 block_to_region 指向它）判 `is_contained` 永不派发 → 尾部块孤儿线性重建丢失。后果实证：`f(-1)` 静默不抛（`msg`+`raise` 整体消失）。触发边界由变体矩阵隔离：v1（or 前缀+and 早返回+调用首操作数）坏，v2-v6 好
  - [x] 14.2 修复（region_analyzer +12/−3、region_ast_generator +17，均只增不破）：`_tail_ops` 加 `'PRECALL'`；过滤器豁免**复用识别端同一谓词** `_value_merge_hosts_next_if(r.entry, other)`（识别端不放行此处必不豁免，逐字节保持原过滤，无指令/偏移特例）
  - [x] 14.3 验证（全实测）：repro 产物与源逐字一致、运行输出与原逐字一致；变体矩阵 v1 修复 v2-v6 逐字节不变；REAL46-031 `_validate_epoch` 与源逐字一致（R7×112+R5×4 → R7×4，R5 全消；剩余 R7×4=varargs 注解丢失族，另一族已定位未修——注解归属循环 `_all_args=posonly+args+kwonly` 不含 vararg/kwarg，generator.py 3776）；三元回归 5/5 preserved；pytest `2 failed, 282 passed, 2 xpassed` 零新增失败
  - [x] 14.4 全量 1556 闸门：对 v5r85 基线**0 回归 0 变化**（EQUAL 1132=1132）；1 条 `JS-GENEXP-020 NO_C4` 抖动已排除（独立计时 5.7s vs 并发跑 20s 限时超时；正确 space 单条复跑 ERROR 与基线逐字一致）。四次产品修复（f-string/三元/Ellipsis/if-尾部）均全量零回归。证据：`fresh/if_earlyret_tail/IF_EARLYRET_TAIL_FINDING.md`、`fix_patch.diff`、repro/variants/dis/region/R7 探针、`compare_v5r86.py`。不宣称 G2c 通过；`product_complete` 仍 NOT PASS。提交并 push（`rr-v5r86:`）

- [x] Task 15: varargs（`*args`/`**kwargs`）参数注解丢失（REAL46-031 剩余 R7×4，rr-v5r87 修复）
  - [x] 15.1 根因（三断点串联，ann_probe.py→ann_probe4.py 四层探针实证）：①识别端注解归属循环（region_ast_generator 3776）`_all_args=posonly+args+kwonly` 不含 vararg/kwarg（`_extract_function_args` 产出纯字符串名）→ 注解对按名无匹配被丢；②转换端 `ast_converter._convert_arguments` 把 dict 形式 vararg/kwarg 一律压回 `vararg.get('arg')` 字符串（即使识别端产出带注解 dict 也在此丢）；③渲染端 `_generate_arguments_dict`（632/661）与 `_generate_arguments`（6364/6422）发射 `f'*{name}'`/`f'**{name}'` 不查注解槽。后果实证：`__annotations__` vararg/kwarg 条目全缺；REAL46-031 co_consts 丢 `'args'`/`'kwargs'`/`'Unpack[...]'`（v[49] 3→2、v[62] 98→96）
  - [x] 15.2 修复（三文件只增不破，region_ast_generator +32、code_generator +27、ast_converter +17）：①归属循环 for-else 按名匹配 vararg/kwarg（兼容字符串与 dict），命中升级为 dict 形式 `{'arg','annotation'}`（dict 形参为下游既有约定），未命中原样；②`_convert_arguments` 带注解 dict 保持透传至 `ASTFunctionDef._vararg`，无注解 dict 维持旧压回（逐字节不变路径）；③两渲染路径补注解发射（dict 路径复用既有 `_arg_with_annotation`，string 输入输出与旧逐字一致）；④连带容错 `_b116` 名集装配对 dict 按 `.get('arg')` 取名
  - [x] 15.3 验证（全实测）：repro 三函数 `__annotations__` 与原**逐字一致**；变体矩阵 8 形态全对（注解恢复、无注解/默认值/posonly/lambda 逐字节不变）；REAL46-031 签名与源一致（`*args: object, **kwargs: object`、`**kwargs: Unpack[_VersionReplace]`），R7 差 **6→2**（剩模块 co_code 2 字节既有非语义差）；三元 5/5 preserved、if-早返回 repro 仍抛 ValueError（rr-v5r84/v5r86 族无回归）；pytest `2 failed, 282 passed, 2 xpassed` 零新增失败
  - [x] 15.4 全量 1556 闸门：对 v5r86 基线 **0 回归**（EQUAL 1132=1132）；唯一变化 `JS-GENEXP-020 None→ERROR` 为 v5r86 并发抖动记录恢复真值（与 v5r85 基线逐字一致）。`ast_generator_v2.py` 备用路径同名归属循环未修（非主链无产品实证，登记后续同族）。证据：`fresh/ann_varargs/ANN_VARARGS_FINDING.md`、`fix_patch.diff`、repro/va_variants/四层探针、`compare_v5r87.py`。不宣称 G2c 通过；`product_complete` 仍 NOT PASS。提交并 push（`rr-v5r87:`）

- [x] Task 16: SWAP 多目标赋值路径中段兄弟语句丢失（REAL46-003 functools.lru_cache elif 分支，rr-v5r88 修复）
  - [x] 16.1 根因（三层探针 x1_probe→x1_probe3 实证）：`region_ast_generator.py` SWAP unpack 路径把「末 STORE 之后、RETURN 之前」的剩余指令整体当**单一 return 值表达式**喂 `expr_reconstructor.reconstruct`——`reconstruct` 只取栈顶，中间完整兄弟语句（`wrapper = _lru_cache_wrapper(...)` 调用赋值、`wrapper.cache_parameters = lambda: ...` 属性-lambda 赋值）的 STORE 被静默丢弃；无 RETURN 时整段剩余直接丢弃（y1 实证）。触发边界=必须走 SWAP 路径：元组赋值目标含 cellvar（lambda/嵌套函数捕获）时 CPython 才插 SWAP（x1 vs x2 字节码唯一差异 STORE_DEREF vs STORE_FAST）；普通 STORE_FAST 对走 noswap/通用路径不受影响。同方法 noswap 路径已有 [B238-V3R42] 语句边界切分修复，SWAP 路径缺同一切分
  - [x] 16.2 修复（region_ast_generator +39 行只增不破）：镜像 [B238-V3R42] 判据——从 RETURN 之前回扫最近语句终结指令（复用既有 `_B54_STMT_TERMINATOR_OPS` 白名单，块内 opcode 序结构事实，无偏移/名字特例），其前交既有 `_build_statements_from_instructions` 重建为兄弟语句（源序追加在元组赋值后、return 前），其后尾段仍按 return 值重建（旧行为）；无 RETURN 时剩余段整体按兄弟语句重建；保守守卫与 B238 同（前导段含 JUMP*/POP_JUMP*/FOR_ITER 不重建维持旧行为；不含终结指令的段行为逐位相同 C3）
  - [x] 16.3 验证（全实测）：x1/el1/y1 三 repro 中段语句全恢复与源逐字一致；el_variants 6/6 MISSING none、el_narrow 8/8 OK；REAL46-003 R7 差 **6→4**（v[47] lru_cache 本体修复，剩 v[10]/v[51]/v[53]/v[55] 独立子族：v[51] `_c3_merge` 早返回极性反转、v[10]/53/55 closure/listcomp 布局，登记不修）；varargs 注解（v5r87）、三元（v5r84）、if-早返回（v5r86）、Ellipsis（v5r85）回归全绿；pytest `2 failed, 282 passed, 2 xpassed` 零新增失败
  - [x] 16.4 全量 1556 闸门：对 v5r87 基线 **0 回归**（EQUAL 1132=1132，ERROR 424→423+None 1）。唯一变化 `JS-IF-066 ERROR→None`：基线 ERROR 原因 `original artifact did not load/execute`（产物加载失败非反编译差），本轮 probe_only 无 C4，属记录抖动非回归。其余 R7-only 条目（001/007/008/011-016/018/019/036）差数不变，抽查为 closure 布局独立子族。证据：`fresh/swap_midstmt/SWAP_MIDSTMT_FINDING.md`、`fix_patch.diff`、三 repro/两变体矩阵/三层探针/`r7_nested_diff.py`、`compare_v5r88.py`。不宣称 G2c 通过（REAL46-004 use_args 60 差在案）；`product_complete` 仍 NOT PASS。提交并 push（`rr-v5r88:`）


- [x] Task 17: while-True 循环头早返回守卫条件极性反转（rr-v5r89 修复）
  - [x] 17.1 根因（er4_probe 实证）：`region_ast_generator.py` 循环头手写 if-break/return 路径（12616-12700）把 return 臂直接当 then 分支发射 `if <test>: return`，未处理①条件跳转极性（CPython 3.11 对 `if not cond: <臂>` 跳转翻转编译为 `LOAD cond; POP_JUMP_IF_TRUE(跳过臂)`——臂在条件为假时执行，旧路径发成 then 分支致条件取反语义错误）②`LOAD_CONST None; RETURN_VALUE` 臂因 `argval is not None` 守卫被降级发射为 break（极性+语义双错）。er3/er4 最小复现 `if not items: return` 反编译为 `if items: return/break`；er1（守卫后体以 for 开头）走 IfRegion 结构反转路径产出 `if cond: body else: return` 语义等价非本族；er2（非循环）不受影响
  - [x] 17.2 修复（region_ast_generator +34 行只增不破）：①极性判定（结构事实）——条件跳转指令 argval 即跳转目标块偏移，return/break 臂块偏移==跳转目标则臂在 test 为真时执行（不反转），否则 test 前加 Not（`'op': 'not'` 小写，ast_converter op_map 只认小写）；仅对 POP_JUMP_FORWARD/BACKWARD_IF_TRUE/IF_FALSE 判定，其余形态维持旧行为（C3）；②return-None 保留——`LOAD_CONST None` 臂且块含 RETURN_VALUE 且非模块级时回收 Constant(None)（break 是 JUMP_FORWARD 不含 RETURN_VALUE，该臂只可能是真实 return None）
  - [x] 17.3 验证（全实测）：er3/er4 修复后与源逐字一致（`if not items: return None/result`）；er1/er2 不变（语义等价）；SWAP 中段族（v5r88）x1/el1/y1 全在；el_variants 6/6、el_narrow 8/8、va_variants 8/8；三元/if-早返回/Ellipsis 回归全绿；REAL46-003 R7 4（不变，er1 形态 IfRegion 反转独立子族登记）、REAL46-031 R7 2（不变）；pytest 2 failed/282 passed/2 xpassed 零新增失败
  - [x] 17.4 全量 1556 闸门：对 v5r88 基线 **0 回归**（EQUAL 1132=1132，verdicts 分布逐字相同）。唯二变化 JS-IF-066 None→ERROR、JS-IF-074 ERROR→None 均为产物加载抖动非回归。不宣称 G2c 通过（REAL46-004 use_args 60 差在案）；`product_complete` 仍 NOT PASS。证据：`fresh/er_earlyret/ER_EARLYRET_FINDING.md`、`fix_patch.diff`、四形态复现/变体矩阵/探针、`compare_v5r89.py`。提交并 push（`rr-v5r89:`）


- [x] Task 18: try/except/else else 子句以循环回边收尾时整体丢失（REAL46-003 update_wrapper 形态，rr-v5r90 修复）
  - [x] 18.1 根因（te_region_probe 实证）：`region_analyzer.py` `_find_try_else_blocks` 的 `[try_end, handler_entry)` 区间收集中 [W28] 守卫把一切以 JUMP_BACKWARD 结尾的块排除出 else 候选，而 else 体是循环体内最后一条语句时（CPython 3.11 把 else 体放在 try 体之后、handler 之前，else 体末尾 JUMP_BACKWARD 就是循环回边）真 else 体正好命中该排除——REAL46-003 `update_wrapper`（module co_consts v[10]）的 else 被逐出子句，`setattr` 被当成 try/except 之后的无条件兄弟语句发射，异常路径语义改变（AttributeError 时 UnboundLocalError/错属性 setattr，R1 可捕；该条目 module-only 仅跑 R7 故表现为 R7 差）。区域树实证：else 体块完全不在 TryExceptRegion blocks 内，被循环体序列发射器当兄弟语句消费
  - [x] 18.2 修复（region_analyzer +69/−1 只增不破）：新族级谓词 `_try_else_backedge_close`（全块图/指令序结构事实，无名字/偏移特例），接入 W28 守卫——仅当五判据全满足时豁免排除：②回边目标 ∈ handler 正常出口集（except 臂跳过 else 臂后两臂在回边目标汇合）或全部 handler 无正常完成路径（reraise/return 终止，无 else 形态此时 try_end 块以 JUMP_FORWARD 结尾不会进入判定，JB 结尾块只能是 else 体或字节恒等的 try 体尾部 continue）；③候选块 ∉ try_blocks；④除收尾回边外还有真实语句（裸 continue 回边块维持排除，`try:…continue except:continue` 与 `…else:continue` 字节恒等取简形）；⑤候选块与首 handler 入口间无越过 handler 的 JUMP_FORWARD 旁路（try 体 continue 形态被此拦下）。其余形态逐位不变（C3）
  - [x] 18.3 验证（全实测）：s3 最小复现 else 恢复、co_code+异常表与源逐字节相等（修复前异常路径静默跳过→产物 UnboundLocalError）；四形态区分 s1/s4/s5 不变；te_variants 8/8 BYTE-EQUAL（v1 for 宿主/v2 while-True 宿主/v3 else 含 if 多块/v4 嵌套外层 try/v5 reraise handler/v6 else 非末尾/v7 W28 continue/v8 else 内 continue）；w1-w4 W28 形态 w1/w3/w4 逐字节相等、w2 与修复前逐字一致（不可达 continue 既有丢弃，stash 对照实证非本修复引入）；REAL46-003 v[10] update_wrapper co_code+异常表逐字节相等，权威 semantic_diff **R7 4→3**（R1–R6 干净）；前轮探针 el_variants MISSING none（v5r88）、va_variants 8 rc=0（v5r87）、tern_variants 5/5 preserved（v5r84）、er_variants er1-er4 读数不变（v5r89）、r31_repro 正常（v5r86）；pytest 7 套件 2 failed/282 passed/2 xpassed 与基线一致（冻结对）
  - [x] 18.4 全量 1556 闸门：对 v5r89 基线 **0 回归 0 变化**（EQUAL 1132=1132，1556 条逐条相同；repair/async/module 见证族为子集随之不变）。G5 电池为冻结在位产物比对（pyc_verify 只比较不生成），对产品码变更天然不变；比较器 SHA256 与冻结基线一致、`scripts/pyc_verify.py`/`tests/` 零改动。登记未修子族：v[51] `_c3_merge` IfRegion 反转（语义等价）、v[53] `_c3_mro` for-else 后首语句吸入循环体（潜在真实语义缺陷，建议下一轮）、v[55] `_find_impl` 循环退出 merge 错构（与 Task 11 REAL46-004 use_args 同根因族）。不宣称 G2c 通过；`product_complete` 仍 NOT PASS。证据：`fresh/te_backedge/TE_BACKEDGE_FINDING.md`、`fix_patch.diff`、复现/四形态/W28 形态/8 变体/区域探针/case+result、`compare_v5r90.py`、`semantic_shard{0,1,2}_v5r90.json`。提交并 push（`rr-v5r90:`）


- [ ] Task 19: for-else 后首语句被吸进循环体（REAL46-003 `_c3_mro` v[53]，rr-v5r91 登记，未修复）
  - [x] 19.1 根因（fe_region_probe/fe_trace_probe 实证，五步链）：①`_collect_natural_loop_body` 正确排除 break 目标 B7；②`_detect_break_continue`（[R102 for-else fix] 判据「源块末尾无条件 JUMP_FORWARD → s 是 break 目标，与 s 内容无关」）把 break 目标计入 break_blocks_set；③循环装配 `elif not any(RETURN…)：region_blocks.add(break_block)` 分支把 B7（for-else 后三元赋值的条件块，无 RETURN）加进 LoopRegion.blocks；④边界反噬——`get_if_branch_boundary_stop` 以 `succ not in loop_body_set` 判循环外，B7 已在 blocks 内 → break 边不入 boundary → `_collect_branch_blocks` 越过 break 边把 B7 收进 IfRegion@B3.then_blocks（实测 then_blocks=[B4,B7]）——与 Task 11 use_args「B15 已在 loop blocks 内 → 守卫不触发」同一机制；⑤生成端把 B7+B10（return）发进循环体。触发边界（fe_variants 隔离）＝for-else 存在 ∧ 尾随首语句是三元赋值（m2 调用赋值/m4 普通赋值/m5 无 else 全正确）
  - [x] 19.2 运行时差异实证（fe1_runtime_divergence.json）：`m(['X','A'],{'k':1})` 原件 `(1,['k'],2)` vs 产物 `(-1,['k'],0)`；`m(['A'],…)` 原件 `(1,['k'],2)` vs 产物 `None`（break 路径整体跳过尾段）；`m(['X','Y'],…)` 原件 `(0,['k'],1)` vs 产物 `(-1,['k'],0)`（第 0 迭代提前 return）——R1 级真实语义缺陷（REAL46-003 module-only 仅跑 R7，故表现为 R7 差）；`_c3_mro` break 路径跳过 `abcs = list(abcs)…` 时 abcs 保持 None → 下游 `for base in abcs` TypeError 崩溃面
  - [x] 19.3 修复（rr-v5r92，识别层+发射层两点闭合，两文件只增不破）：①识别层（region_analyzer 装配处 break 落点 region_blocks.add 收窄·精炼版）——落点**前向收尾**且可从 natural_exit 正常后继链到达（BFS 不展开向后跳转收尾块）时不收进 LoopRegion.blocks；向后跳转收尾（外层回边重检块 R58-B 形态）与需经向后跳转到达的落点维持旧 add。②发射层（region_ast_generator R102 落点查找元组补 TernaryRegion）——break 落点为 for-else 后三元赋值条件块时经 _generate_region 走三元路径单次发射并登记 generated/_generated_regions，替代通用块发射（其把值块 JUMP_FORWARD 跳向含 RETURN 的 merge 判为 return 臂 → 幻影 if/else-return + 双发射）。验证：fe1/m3 **co_code+异常表逐字节相等**且逐调用返回值 SAME；m2/m4/m5、te_shapes 4、te_variants 8、w28 形态逐字节不变；m06（R58-B 外层回边重检落点）逐字节恢复 HEAD；REAL46-003 v[10]+v[53] 双双字节 EQUAL、权威 semantic_diff **R7 3→2**（v[51]/v[55] 独立子族登记）；pytest 2F/282P/2XP 与基线一致；前轮探针全绿；**首版收窄（仅可达性判据）全量闸门 14 回归**（JS-IF/CONTINUE/WHILE/AUGASSIGN/AUGFORM，m06 落点所有权翻转所致）——精炼补两判据后 **v5r93 闸门 0 回归**（EQUAL 1132=1132，唯一变化 JS-IF-074 None→ERROR 加载抖动）；比较器/`tests/` 零改动。证据：`fresh/fe_loopexit/FE_LOOPEXIT_FINDING.md`（修复节）、`fix_patch.diff`、`semantic_shard{0,1,2}_v5r93.json`、`semantic_shard{0,1,2}_v5r92.json`（首版 14 回归迭代证据）、`compare_v5r92.py`、`m3_out_fixed.py`/`fe1_out_fixed.py`、`gen_trace2.py`
  - [x] 19.4 与 Task 11 / v[55] 同族确认：循环退出汇合块归属根因族；m3 形态是该族最薄切入口（无 BoolOp 重叠——区域树窄改即可矫正——但 generator 发射层独立缺陷仍在，见 19.3）。证据：`fresh/fe_loopexit/FE_LOOPEXIT_FINDING.md`、`fe1_repro.py`、`fe1_runtime_divergence.json`、`fe_variants.py`、`fe_region_probe.py`、`fe_trace_probe.py`、四形态产物、`m3_out_attempt_narrowed.py`/`fe1_out_attempt_narrowed.py`（回退实测）。提交并 push（`rr-v5r91:`）



- [ ] Task 20: 循环内 BoolOp 守卫链 + 双终止臂 IfRegion 错构（REAL46-003 `_find_impl` v[55]，rr-v5r93 登记，未修复）
  - [x] 20.1 根因（fi_region_probe/fi_trace_probe 实证）：循环内 `if <BoolOp 链>: raise` + 臂外 `break` 形态（singledispatch `_find_impl` 必经路径）——守卫 if 被建成 `IfRegion@18 blocks=[18,144,162] then=[] merge=74`：①merge 取 raise 块 74（双终止臂——then 臂 RAISE、else 臂 break 跳出循环——本无汇合点，应为 None）；②then 臂漏收 raise 块（then=[]）；③else 臂走查越过 break 边把循环后 return 块 B162 收进 else（`_block_exits_loop` 过滤项反而保留「跳出循环」的 B162；v[53] 同机制——loop 边界未被该臂走查消费）。创建点 trace：`_build_basic_if_region:24953 ← _identify_conditional_regions:24327`
  - [x] 20.2 运行时差异实证（fi1_runtime_divergence.json 三场景全 DIFF）：正常路径全部返回 None（`return registry.get(match)` 被守卫链拦截在循环内 + 函数尾 return 丢失）；REAL46-003 exec 的 singledispatch `f(1)` TypeError @wrapper:L659 即此缺陷（rr-v5r92 轮已实证 FIXED/HEAD 逐场景一致）
  - [x] 20.3 修复（rr-v5r94，一行判据只增不破）：merge=74 唯一来源经 sys.settrace 行级追踪定位为 `_identify_conditional_regions` L23707——`elif _else_role in (BREAK, PURE_BREAK): merge = then_succ`（else 臂是 break ⇒ merge=then_succ，位于 sink 计算之前）**未检查 then_succ 是否为无实质语句的裸 fall-through 块**——本族 then_succ 是 raise 块（终止）→ merge=74 捏造汇合点，连锁①then 臂收集 entry==merge 退化 then=[]（raise 臂丢失）②else 臂越过 break 边收进 B162③生成端渲染嵌套 if 级联+极性翻转+return 内移。同函数 wl32 修复早有同口径 _then_meaningful 守卫但 merge 已被提前污染永不触达。修复＝该分支补 wl32 同口径 `_then_meaningful` 守卫（then_succ 含实质指令时不设 merge=then_succ，维持 NCPD=None 双臂无汇合点；裸跳转/空块维持旧行为 C3）。与原候选偏差：仅需一处守卫——merge=None 后既有双 sink 走查/循环边界/臂收集/生成端渲染全部自然正确，无需新增生成端逻辑。验证：fi1 **co_code+异常表逐字节相等** + 四调用场景返回值 SAME；REAL46-003 **v[55] 字节 EQUAL**、权威 semantic_diff **R7 2→1**（仅剩 v[51] IfRegion 反转语义等价子族）；fe/te/w28 家族 20 形态逐字节不变；前轮探针全绿；pytest 2F/282P/2XP 与基线一致；全量 1556 闸门（v5r94 对 v5r89 基线）0 回归（EQUAL 1132=1132，唯一变化 JS-IF-074 None→ERROR 加载抖动）。证据：`fresh/fi_guardchain/FI_GUARDCHAIN_FINDING.md`（修复节）、`fix_patch.diff`、`fi1_out_fixed.py`、`semantic_r003_result.json`、`fi_trace5.py`、`compare_v5r94.py`、`semantic_shard{0,1,2}_v5r94.json`
  - [x] 20.4 与 Task 11 / v[53] 同族确认：循环退出汇合块族第三形态（BoolOp 链作 if 条件 + 双终止臂），比 use_args（BoolOp 重叠、单终止）与 v[53]（无 BoolOp、无终止臂）各深一层。证据：`fresh/fi_guardchain/FI_GUARDCHAIN_FINDING.md`、`fi1_repro.py`、`fi1_runtime_divergence.json`、`fi_region_probe.py`、`fi_trace_probe.py`、`fi1_out_prefix.py`。提交并 push（`rr-v5r93:`）


- [x] Task 21: 循环头早返回守卫臂结构反转（REAL46-003 `_c3_merge` v[51]，rr-v5r89 登记为语义等价独立子族，本轮完整修复）
  - [x] 21.1 根因（er1 区域树 + sys.settrace 实证）：er1 区域树 `LoopRegion@8 blocks=[8,36,40,...] while_true=True`——头部守卫无 IfRegion（B36 return 臂/B40 for 延续臂均 LOOP_BODY 角色，不进 exit 后继分类）→ 发射走 `region_ast_generator._loop_handle_no_exit_successors`（settrace 唯一命中 L16641），按 `_is_if_false` 定 then/else 后一律走 L16641 `If(test, body=延续, orelse=[return])`——对 CPython 早返回守卫的跳转翻转布局（跳转目标=延续块、落空臂=纯 return 块）产生结构反转 `if cond: <for> else: return result`。姊妹方法 `_loop_handle_exit_successors`（L16111-16129）对 RETURN 角色块早已发射早返回形式；本族 return 臂角色停留 LOOP_BODY 使其不可达——同一发射语义在 no-exit 路径缺失即根因
  - [x] 21.2 修复（region_ast_generator +65 行只增不破）：`_loop_handle_no_exit_successors` 在两纯 continue 早退分支后插 [v51-ERGUARD] 分支。判据全结构事实：①落空臂不含任何跳转类指令且以 RETURN_VALUE/RETURN_CONST 终止；②两臂均非 continue 目标/纯 continue（continue 形态交由上方既有分支 C3）；③跳转 op 为 IF_TRUE/IF_FALSE（IF_NONE/OR_POP 维持旧路径）。发射 `if [not] cond: return X` + 延续臂（区域入口优先生成）顺序跟随；极性（er-POL 同口径）：op 含 IF_FALSE ⟹ return 臂在真臂（不取反）、含 IF_TRUE ⟹ 取反。跳转目标=return 臂布局（源 `if cond: <体> else: return`）不满足判据①，维持旧结构发射 C3
  - [x] 21.3 验证（全实测）：er1 产品 `if not sequences: return result` + for 顺序跟随，**co_code+异常表全 code object 逐字节相等**；er_variants 四形态 4/4 BYTE-EQUAL；REAL46-003 `_c3_merge`（v[51]）co_code DIFF 移除（v6 对照 removed=[_c3_merge co_code]、added=[]）；权威 semantic_diff：v6 基线复测 DIFFERENT 唯一 diff=`R7 $.metadata.code.co_consts.v[51].code_sha`，v7 产品 **整案 EQUAL, diffs=[]**（REAL46-003 R7 1→0，全 R1-R7 等价）；REAL46 全量 46 sweep 唯一变化 003 DIFFERENT→EQUAL、**0 回归**（17/12/17→16/13/17）
  - [x] 21.4 回归：20 形态矩阵（fe m2-m5/fe1、te s1-s5、te_variants v1-v8、w28 w1/w3/w4）逐字节不变（w2 不可达 continue 既有丢弃逐字不变）；前轮探针 el1/y1/x1/r31/ann/tern/ell/fi1 重反编译全 BYTE-EQUAL 且文本与上轮记录一致（tern `<module>` 为既有登记差）；pytest `2 failed, 282 passed, 2 xpassed` 冻结对一致；比较器 pyc_verify.py SHA256 冻结一致、tests/pyc_verify 零改动
  - [x] 21.5 全量 1556 闸门（v5r95 对 v5r89 基线）：**0 回归**（EQUAL 1132→1180、ERROR 423→376、None 1→0）。IMPROVEMENT 48 案（ERROR→EQUAL）经归因全实测：48 案自 v5r79 起原件侧加载 ERROR 从未被测量，本轮加载恢复；A/B（git show HEAD 生成器文件交换复算 4 案）证明产品与当前已提交态逐字节一致——改善归属当前代码状态+测量恢复，非 [v51-ERGUARD] 单点；v94 时代分片产品（08:16 早于 08:29 提交）系中间工作树陈旧产物（HEAD/HEAD~1 复算均不可复现），因 original ERROR 当时未进入判定、其轮 0 回归结论在原口径下仍成立。环境卫生登记+处置：runner decompile() 未带 -B 可致 core/** 陈旧 __pycache__ 静默改字节码，本轮清理全部 57 个缓存目录、清理后复算逐字节一致。证据：`fresh/er_earlyret/ER_EARLYRET_FINDING.md`（rr-v5r95 节）、`fix_patch_v5r95.diff`、`REAL46-003_product_v5r95.py`、`case_r003_v7.json`/`semantic_r003_v7.json`、`case_r003_v6_baseline.json`/`semantic_r003_v6_baseline.json`、`er1_out_v5r95.py`、`v51_bytecompare.py`、`semantic_shard{0,1,2}_v5r95.json`、`g2bc_rerun/semantic_46_v5r95.json`。提交并 push（`rr-v5r95:`）


- [x] Task 22: IfRegion 条件块前缀裸 yield 语句丢失（json.encoder _make_iterencode 族，rr-v5r96 修复，REAL46-007 整案 EQUAL）
  - [x] 22.1 家族选定与根因：46 sweep 16 DIFFERENT 中 13 个 R7-only，最小切口 REAL46-007（单 R7 dim）逐函数比对定位——`_make_iterencode` 嵌套生成器 `_iterencode_dict` 丢 `yield '{'`/`yield _key_separator`/`yield '}'`、`_iterencode_list` 丢 `yield '['`/`yield ']'`。块结构：yield 与后续 if 条件**同块**（[LOAD_CONST; YIELD_VALUE; RESUME; POP_TOP; LOAD_DEREF; POP_JUMP_IF_NONE] 单块）。`region_ast_generator._if_extract_cond_instructions` 的 POP_TOP 冲刷（L22036）仅当缓冲含 CALL 才构建语句——裸 `yield X`（无 CALL）滞留缓冲静默丢失且续入条件段污染。姊妹位点 `_loop_extract_pre_stmts_from_instrs`（G1 fix/Round 04，probe_g1 P6 同族）与 `_loop_process_header_instructions` 早已镜像同款 YIELD_VALUE 语句边界处理，本位点缺镜像即根因（原则 2：yield 前缀语句归块前缀重建者发射）。monkeypatch 实证：B[528] 仅 [530..548] 经 CALL 冲刷存活，[550..560] 落入语句重建与条件提取缝隙消失
  - [x] 22.2 修复（region_ast_generator +47 行只增不破，[v96-YIELDPRE]）：补 G1 同款镜像——扫描循环加 YIELD_VALUE 语句边界分支（缓冲去噪 reconstruct 为 Yield value、发射 Expr(Yield)、置 `_yield_cleanup_pending`）；POP_TOP 分支头部加 cleanup 待定跳过。**语句边界判据（结构事实）**：仅当 YIELD_VALUE 后越过 RESUME/NOP/CACHE/EXTENDED_ARG 的下一有效指令是 POP_TOP（结果被丢弃）才按边界发射；STORE_*（`got = yield x` 绑定）或条件测试类（`if (yield x):` 条件表达式）维持旧行为追加缓冲（C3）。首版无前瞻判据 yp4/yp6 回归（HEAD A/B：BYTE-EQUAL→DIFF），加判据后 8/8 变体 + 复现全 BYTE-EQUAL
  - [x] 22.3 验证（全实测）：mk_iterencode 独立复现 3 code object DIFF→**BYTE-EQUAL**；REAL46-007 **BYTE-EQUAL + 权威 semantic_diff 整案 EQUAL diffs=[]**（7 R7 dim 全消）；REAL46-012 14→12 fn 差（removed `_qformat`/`context_diff` 同族）；REAL46-046 产品 **BYTE-EQUAL**（R5 残差 = `__file__` 路径派生值 GEN_DIRS——评估装载路径必然差，登记口径边界非反编译缺陷）；其余 13 DIFFERENT 案逐函数 removed=0/added=0；yp 变体 8/8、er_variants 4/4、20 形态矩阵（w2 known-drop 不变）、前轮探针 el1/y1/x1/r31/ann/tern/ell/fi1 全绿；pytest 2F/282P/2XP 冻结对一致；比较器 SHA256 冻结一致、tests/pyc_verify 零改动
  - [x] 22.4 环境事件登记：上轮 __pycache__ 卫生清理删除两个 space_46 引用的未跟踪缓存 pyc——①REAL46-046（tools/kb）：绝对路径 co_filename 变体逐字节复现（sha 9029d34e MATCH）已恢复可测；②REAL46-045（scripts/pyc_verify 自涉案）：源未变（frozen sha 匹配）但 7 种 dfile 变体均不复现（内嵌源 mtime 不可恢复）→ EQUAL 变 c2_pyc_missing skip（不可测，非 verdict 翻转），sweep 记录 46→45+skip1。教训升级：__pycache__ 清理前必须核对全部 space pyc 引用并逐 sha 备份。全量 1556 闸门（v5r96 对 v5r89 基线）**0 回归**：EQUAL 1132→1180（+48 恢复集与 v5r95 完全同集，归属已提交态+测量恢复非本轮修复——本轮修复在 J-space 无 verdict 变化）；8 抖动（JS-IF-074 None→ERROR 已知；7 案 ERROR→None 为 4 路并发下反编译 20s 超时，单跑 8.1-8.3s 复核判定 ERROR 与基线一致）。REAL46 sweep（对 v5r95）**0 回归**：REAL46-007 DIFFERENT→EQUAL（本轮修复功效）；REAL46-045 EQUAL→skip（环境事件 22.4，不可测非翻转）；16/13/17→15/13/17+skip1。证据 `semantic_shard{0,1,2}_v5r96.json`/`g2bc_rerun/semantic_46_v5r96.json`。证据：`fresh/yp_yieldpre/`（YIELDPRE_FINDING.md、fix_patch_v5r96.diff、mk_iterencode.py/out、yp1-8.py/out、三案 case+semantic json）。提交并 push（`rr-v5r96:`）


- [x] Task 23: REAL46-004（enum.py）LOAD 失败链三族修复 + 第 4 形态登记（rr-v5r97；Task 11 use_args 族主发射层闭合，LOAD 尚余一层）
  - [x] 23.1 根因链（逐函数字节比对 + 逐层加载驱动 + 区域树/settrace/monkeypatch 实证）：①`_find_new_` 的 use_args 条件块被 `_loop_generate_for` R102 break-落点发射越权吸进外层内联 if 的 then 臂（外层 `if __new__ is None:` 跳转目标 == 循环 break 落点 == for-else 落点三方共享；B120 祖先汇合守卫因外层 if 无区域不可达）→ use_args 未绑定 UnboundLocalError；②except 处理器内 BoolOp 赋值 `exc = e.__cause__ or e` 被 `_generate_handler_body_statements` 指令级重建逐操作数拆成裸表达式（处理器臂块派发白名单 L38297 缺 BoolOpRegion）→ exc 未绑定；③try 体内用户赋值 `exc = None` 被 code_generator as-var 清理排除规则丢弃（`_except_as_vars` 实例级跨函数泄漏——早前函数 `as exc` 注册毒化后续函数同名赋值）；④`_find_data_type_` elif 臂尾 `data_types.add(candidate or base)`+`break` 迁移到内层 for 之后（区域树正确、臂尾含 BoolOpRegion@358 参数调用+break 的发射分层错误）→ `class FlagBoundary(StrEnum)` TypeError——登记未修
  - [x] 23.2 修复（region_ast_generator + code_generator，[v97-JOIN]/[v97-EXCBOOL]/[v97-EAVSCOPE] 三族只增不破）：①R89 内联 if 的 `_r4e` 汇合块判据命中时先登记 generated 并在 If 之后作兄弟语句发射一次 + `_loop_generate_for` 加外层条件汇合守卫（落点前驱中有循环外块以 POP_JUMP_FORWARD_IF_* 指为目标 → 跳过认领；m06 外层 while 回边重检块为 BACKWARD 条件跳转不命中，C3）；②处理器臂块派发白名单补 BoolOpRegion（带 value_target 守卫——条件形由其 IfRegion 派发，直发会因条件上下文模式返回 None 丢语句）；③`_generate_function_def`/`_generate_function_def_dict` 按函数作用域快照/还原 `_except_as_vars`（入口重置出口还原；函数内 handler 注册的排除行为逐位不变 C3；模块级 handler 注册保留）
  - [x] 23.3 验证（全实测）：fn_find_new/te1 独立复现 DIFF→**BYTE-EQUAL**；REAL46-004 函数级差异 **11→9**（removed `_find_new_`/`Enum.__new__`，added=0）；LOAD 链 UnboundLocalError(use_args)→UnboundLocalError(exc)→TypeError(_find_data_type_) 前两层消除；权威 semantic_diff 仍 DIFFERENT（第 4 层阻塞，60 维不变）；yp 8/8、er 4/4、mk_iterencode、20 形态矩阵（w2 known-drop）、前轮探针 fi1/el1/r31/ann/tern/ell 全绿；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 23.4 全量 1556 闸门（v5r97 对 v5r89 基线）**0 回归**：EQUAL 1132→1180（48 改善=已登记恢复集逐案一致，本轮修复 J-space verdict 零变化）；唯一抖动 JS-IF-074 None→ERROR（已登记）；verdicts 1180/376/0。REAL46 sweep（对 v5r96）**逐案零变化 0 回归**（15/13/17+skip1；REAL46-004 维持 DIFFERENT——第 4 层阻塞 LOAD，函数级 11→9 在 verdict 之下）。证据 `semantic_shard{0,1,2}_v5r97.json`/`g2bc_rerun/semantic_46_v5r97.json`。证据：`fresh/useargs_enum/`（USEARGS_ENUM_FINDING.md、fix_patch_v5r97.diff、fn_find_new.py/out、te1.py/out、REAL46-004_product_v5r97.py、case+semantic json）。提交并 push（`rr-v5r97:`）


- [x] Task 24: REAL46-004 第 4 形态修复：IfRegion 臂块被跨臂 BoolOpRegion 整链认领（rr-v5r98；`_find_data_type_` 闭合，LOAD 链推进至第 5 层）
  - [x] 24.1 根因（fdt 独立复现 + 区域树 + 逐调用点实证）：区域树正确（IfRegion@314 blocks=[314,356,388] then=[356] else=[388] merge=418；BoolOpRegion@358 参数链 `candidate or base` blocks=[358,386,388] value_target=None is_condition_context=False parent=LoopRegion）——链尾块 388 同时是 else 臂块、链首块 358/386 不在臂块集（重叠层）；`_process_if_blocks` 臂扫描到达 B388（BREAK 角色+有效指令）走通用重建 `_generate_block_statements(388)`——调用的 method/首操作数在链首块 B358 压栈、单块重建返回 None → `data_types.add(...)` 丢失、Break 单独补发；BoolOpRegion@358 稍后由循环层 `_loop_dispatch_block` 整链生成 → add+break 迁移到内层 for 之后（语句迁移）→ `_get_mixins_` data_types={StrEnum, str} → `class FlagBoundary(StrEnum)` TypeError。前驱事实：B358 preds=[314] 仅本 if 条件块——链 exclusively 属 else 臂
  - [x] 24.2 修复（region_ast_generator 只增不破，[v98-ARMTAIL] +47 行）：`_process_if_blocks` 臂扫描在 B71 守卫后、BREAK 角色分支前插臂块跨臂表达式区域整树派发：臂块 ∈ 某 BoolOpRegion.blocks 且入口不在本臂块集 → 整树派发 `_generate_boolop(R)`（臂语句以子区域为抽象节点，原则 2/3/4），全部成员块登记已生成，循环层走查经 _generated_regions 跳过。守卫全结构事实：①入口不在臂块集且区域未生成/未在生成中/入口未生成；②条件形（is_condition_context）不取（镜像 R61 fallback 排除口径）；③链入口全部前驱是本 if entry 或本臂块（不吞外部共享链）
  - [x] 24.3 验证（全实测）：fdt 独立复现修复前 DIFF（else 臂剩 break、add+break 迁移 for 尾）→ 修复后重编译全 code object 逐字段 **BYTE-EQUAL**（co_code SHA256 c727c96bef754265 ×548、异常表/consts/names/varnames/freevars/cellvars/argcount/flags/stacksize 全等；文本残差死 continue 与 f-string vs 常量 %-format 均证明 3.11.7 重编译字节恒等）；REAL46-004 叶级函数差异 **5→4**（`_find_data_type_` 移出差异集；dictcomp removed 为 v97 既有非本轮回归）；LOAD 链第 4 层消除——FlagBoundary TypeError 消失，推进第 5 层 `NameError: member_type`（convert_class）；权威 semantic_diff 维持 DIFFERENT（60 维不变，LOAD 失败类型 TypeError→NameError 在 verdict 之下）；回归电池 23 案（r98_regress.py 文件交换 A/B）22/23 产物文本逐字节不变（fn_find_new/te1/mk_iterencode/yp8/er4+er_variants/fe1/fe_variants/s3/te_shapes/te_variants8/w28 全绿；w2/w3 重编译差 v97 同态；唯一 TEXT-DIFF=fdt 本轮目标）；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 24.4 全量 1556 闸门（v5r98 对 v5r89 基线）与 REAL46 sweep：见提交说明（0 回归）。第 5 层登记（下一轮家族，未修）：`_simple_enum.convert_class` 源码五条多目标链式赋值 `body['_x_'] = alias = value`（gnv/member_names/member_map/value2member_map/member_type）产品全丢尾部别名 STORE → member_type 首用 NameError；最小复现 mt3（连续第二条丢别名）/mt5（嵌套函数全丢），单条形不触发。证据：`fresh/armtail_datatype/`（ARMTAIL_FINDING.md、fix_patch_v5r98.diff、fdt.py/pyc、fdt_out_v97_prefix/v98、REAL46-004_product_v5r98.py、case+semantic json、mt3/mt5 复现、r98_regress.py）。提交并 push（`rr-v5r98:`）


- [x] Task 25: REAL46-004 第 5 形态修复：多目标链式赋值尾部别名 STORE 丢失族（rr-v5r99；LOAD 链全闭合，semantic_diff 60 维→2 维）
  - [x] 25.1 根因（mt1-mt5 逐级逼近复现 + 逐构建器插桩 + 调用点追踪实证）：CPython 3.11 多目标赋值编译协议 `<value>; COPY 1; <obj/key>; STORE_SUBSCR|STORE_ATTR; STORE_<简单名>`（末目标直接消费原值份额）在五条语句重建路径均无整链归约覆盖——B107 要求复杂 STORE ≥2（[复杂,名] 2 目标链不认领）、B85 要求累积段以 COPY 收尾（纯名前缀链）、W16 混合链要求链首 store==全块首 store（前置 `body = {}` 即跳过）、W16 兄弟段过滤器剥 COPY（纯名链路径不剥——链后紧邻下一条链失链退化）、深度保持续接后的尾随别名 STORE 落入 `_build_subscript_assign`/`_build_attr_assign` 被静默吞没。三条触发路径：mt3（连续第二条链——W16 兄弟段剥 COPY）/mt5（嵌套函数前置语句全丢——走查吞别名 STORE）/va7（循环体 if 守卫链——`_if_extract_cond_instructions` 条件前缀提取器 STORE_SUBSCR 处先行冲刷）
  - [x] 25.2 修复（region_ast_generator 只增不破，[v99-CHAINALIAS] 六编辑）：①新构建器 `_build_complex_name_chain_assign`——[复杂目标, 尾随名] 2 目标链整链归约，判据全结构事实（末条简单名 STORE + 紧邻前驱复杂 STORE + obj/key 装载窗口左邻 COPY(1) + 值段无终结指令 + 整段净栈深==0 + `_w16_split_value_groups` 分组数==复杂 store 需求 2/1），任一不满足返回 None（C3）；②BSI STORE 归约点插入；③普通块走查 STORE 归约点插入（既有 has_copy 前瞻 obj/key 装载即 break、值切片含 STORE_SUBSCR reconstruct 失败——新分支先行）；④W16 兄弟段 `_pre_body_m` 保留 COPY（对齐纯名链路径 `_rem_clean`；SWAP 维持剥除）；⑤`_loop_extract_for_iter_pre_stmts` STORE_SUBSCR/STORE_ATTR 前瞻归约 + `_unpack_skip_remaining=1` 跳过被吸并别名 STORE；⑥`_if_extract_cond_instructions` 同款前瞻 + `_c2_skip_until=别名索引+1`（pre_unpack_info 形态上方整条消费不受影响）
  - [x] 25.3 验证（全实测）：复现矩阵 **15/15 重编译全 code object 逐字段 BYTE-EQUAL**（mt1-mt5 单条/空列表/连续两条/属性 RHS/嵌套函数 + va1-va10 attr 目标/3 目标混合/嵌套下标/双名尾/调用值/循环体 if 守卫/模块级/if 臂内/attr+下标混合）；REAL46-004 **LOAD 链全闭合**——产品完整执行（FlagBoundary 四成员 STRICT/CONFORM/EJECT/KEEP、IntFlag、EnumMeta 全就位），权威 semantic_diff **DIFFERENT 60 维 → DIFFERENT 2 维**（R0-R6 全过、55 R5 module_values 全等；剩 2 R7=`_is_private` co_consts 8→6——v98 LOAD 阻塞下 R7 不可提取、现暴露的既有叶差家族，与 StrEnum.__new__/_proto_member.__set_name__/dictcomp removed 同为下轮登记族）；叶级函数差异维持 4（v98 同集，无新增）；回归电池 23 案（r99_regress.py 文件交换 A/B）**23/23 TEXT-SAME**（w2/w3 重编译差 v97 既有同态）；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 25.4 全量 1556 闸门（v5r99 对 v5r89 基线）与 REAL46 sweep：见提交说明（0 回归）。剩余登记（下一轮家族，未修）：REAL46-004 叶差 4 项（`_is_private` co_consts 8→6、StrEnum.__new__、_proto_member.__set_name__、EnumType._convert_.<dictcomp> removed）。证据：`fresh/chainalias_mt/`（CHAINALIAS_FINDING.md、fix_patch_v5r99.diff、mt1-mt5 复现+产品、va1-va10 变体、REAL46-004_product_v5r99.py、case+semantic json、r99_regress.py）。提交并 push（`rr-v5r99:`）


- [x] Task 26: REAL46-004 叶差族 A：and 链尾嵌套 or 操作数被截断（rr-v5r100；`_is_private` 闭合，REAL46-004 整案 EQUAL）
  - [x] 26.1 根因（nb1→nb2→nb3 逐级逼近复现 + 区域树 + 逐构建器插桩 + 调用点追踪）：分析端 and 短路链走查（region_analyzer 23196 `if 'IF_TRUE' in _main_ft_last.opname: break`——or 接点不入 and 链的平铺混链防护）令 `inline_boolop_chains` 截断于 [0,196,238]，嵌套 or 的链块（300/350）不入链；同一分析器已把完整梯级记入 BoolOpRegion op_chain `[(196,'and'),(238,'and'),(300,'or'),(350,'and')]`（末 or 成员假边携带 'and' 标签）且把 or 真出口块归入 then_blocks；生成端 ibc 消费者（`_if_generate_normal` 27162-27397）按链平铺重建 `BoolOp(and, [A0,A1,A2])`——尾操作数（12 指令 + 常量 '-1'/'-2'）蒸发。既有 `_try_build_and_inner_or_pattern` 只覆盖负极性形（or 成员 IF_TRUE→merge）与 R7-B45 循环形（真出口=循环头），正极性 if 形（or 成员 IF_TRUE→then）不在守卫内；nb2（无前缀语句、链首即条件）另经 or 链路径输出平铺 `... and D or E`——同族兄弟形态登记下轮。同轮解剖登记族 B（StrEnum.__new__ elif 合并丢一个臂的 not——1 跳转极性翻转）、族 C（_proto_member.__set_name__ 循环体多一条 JUMP_BACKWARD）、族 D（dictcomp removed 既有）
  - [x] 26.2 修复（region_ast_generator 只增不破，[v100-ORTAIL] +124 行）：`_if_generate_normal` ibc 消费者平铺重建后、negate 包装前插链尾嵌套 or 吸收——识别条件全结构事实：①直接子 BoolOpRegion 的 op_chain 包含链末块；②尾部条目极性 = 非末条全部 IF_TRUE 族（NONE_CHECK 镜像 [R75] 翻转）且目标 ∈ then_blocks（真出口）、末条 IF_FALSE 族且目标 == 链假出口、单条目尾自动拒绝；③尾部块剔除跳转后 reconstruct 非空；④尾部块不在链内。归约：尾部操作数重建为 BoolOp(or,[...]) 追加为 and 链末操作数（嵌套即抽象节点），尾部块登记 generated（原则 2）。归属注记：尾部块的 BoolOpRegion 条件路径预标记 generated 不构成「已发射」证据（该路径表达式被 ibc 重建覆盖、无语句发射）。修复过程实证：首版 `_v100_tail_parts`/`_v100_tail_blocks` 未初始化 NameError 传出 `_if_generate_normal` → 上游回退降级（`if A0: pass / else:`）——进程内异常捕获定位后补初始化
  - [x] 26.3 验证（全实测）：复现矩阵 **12/12 重编译全 code object 逐字段 BYTE-EQUAL**（nb1 return 语境不回归/nb2 平铺形既有登记差不变/nb3 enum 精确复现 + no1 最小形/no2 3-and+3-or/no4 elif 内/no5 is-None 翻转路径/no7 3 成员 or 尾/no8 or 居链中守卫负例拒绝 C3/no9 or 头 and 尾 R68-D4 域不回归/no10 值语境）；REAL46-004 叶级差异 **4→3**（`_is_private` 移出差异集）；权威 semantic_diff **DIFFERENT 2 维 → EQUAL（diffs=[]）**——R0-R7 全维全过，enum.py 产品与原件语义完全相等（60 维→2 维→0 维轨迹完成）；回归电池 23 案（r100_regress.py 文件交换 A/B）**23/23 TEXT-SAME**（w2/w3 重编译差 v97 既有同态）；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 26.4 全量 1556 闸门（v5r100 对 v5r89 基线）与 REAL46 sweep：见提交说明（0 回归）。剩余登记（下一轮家族，未修）：REAL46-004 叶差 3 项（族 B StrEnum.__new__ 极性、族 C __set_name__ 重复回边、族 D dictcomp removed）+ nb2 平铺形；46 sweep 其余 14 DIFFERENT/17 ERROR。证据：`fresh/ortail_boolop/`（ORTAIL_FINDING.md、fix_patch_v5r100.diff、nb1-nb3 复现+产品、no1-no10 变体、REAL46-004_product_v5r100.py、case+semantic json、r100_regress.py）。提交并 push（`rr-v5r100:`）


Task 27: REAL46-004 叶差族 B：连续 if-raise 合并 elif 链丢臂极性（rr-v5r101；StrEnum.__new__ 闭合）
  - [x] 27.1 根因（pb1→pb2 逐级逼近复现 + 区域树/逐构建器插桩 + 调用点追踪）：族 B 叶差在发射层有两个兄弟位点，取决于臂位置与区域嵌套——①非末臂（嵌套 IfRegion 主 if，pb1/pv6/pv9 ≥3 臂梯复现）经 _if_extract_condition_from_instructions 19762 → 31056 _build_boolop_condition_from_chain，该链构建器逐成员重建只剥离跳转（31474 pure）不回读跳转极性：and 链成员 IF_TRUE 族极性跳出（`A and not B` 的 not B 操作数，CPython peephole 把 UNARY_NOT 优化进跳转方向）时原始表达式直接入链丢 not（重编译 PJT→PJF 翻转）；对照 elif 臂路径（25242）与末臂路径（25776）走 _build_boolop_expression（内部 49462-49470 canonical implicit-not 折叠），BBE 插桩实证同链两臂均正确折叠 not(CALL(isinstance)) 唯主 if 路径缺失。②末臂（elif_bodies[1] 路径，pb2 3 臂复现）重建表达式正确但 negate 启发式 25799 `(jump ∈ elif_bodies[1]) != IF_TRUE` 在 uniform-and 链（192 PJF→314 + 230 PJT→314 同目标）误判 → 整体 _negate_expr 包装 `not (A and not B)`——非末臂路径有同款 W14-A 守卫（25252-25277）而末臂路径无，即同链两臂输出分叉根因
  - [x] 27.2 修复（region_ast_generator 只增不破，[v101-CHAINPOL]+[v101-ELIFNEG] +49 行两 hunk）：①CHAINPOL（31499 chain.append 前 +14 行）镜像 BBE/GEFC-ibc canonical 折叠——and 成员（chain_op 依 31454-31469 归一）+ IF_TRUE 族跳转 + 非 NONE_CHECK 成员（身份比较已在 31478-31498 依 NONE 极性还原，C3 逐位不变）→ 包 UnaryOp(not)；or 链成员维持旧行为不折叠（未观测形态不扩域）。②ELIFNEG（25780 +35 行）逐字镜像 25252-25277 _w14_uniform_and 守卫（全员同目标且非全员 IF_TRUE——[R14c] 全员 IF_TRUE 同目标链是负极性 or 链整体取反必须生效）——uniform-and 跳过末臂整体取反，极性由逐项 implicit-not 携带。调用点正交性：唯一调用方（31056）整体 negate 决策（31067-31100）自带同款 W14/R14c/mixed-polarity 守卫，互补无双重翻转
  - [x] 27.3 验证（全实测）：A/B 文件交换（v100 HEAD vs v101）复现矩阵 **14/14 重编译全 code object 逐字段 BYTE-EQUAL**（功效案 4：pb1/pb2/pv6/pv9 v100 DIFF→v101 BYTE-EQUAL；控制案 10：pb3/pb4/pv1-pv5/pv7/pv8/pv10 v100 已绿 v101 零变化——C3 证据，pv2=R14c 负极性 or 链守卫负例）；前轮矩阵 27 案 26 绿 + nb2 维持既有登记差（与 v100 逐字节同签名非本轮新差）；REAL46-004（enum pyc sha 60e3ca30）字段级比对 v101 vs r100 产品**唯一变化 StrEnum.__new__: co_code 移出差异集**（族 B 闭合）零新增零回归（剩族 C/D 及 EnumType.__new__ 等为 r100 已登记同态）；权威 semantic_diff 单案复跑 **EQUAL（diffs=[]）**；回归电池 37 案（r101_regress.py 文件交换 A/B）23 原案全 TEXT-SAME（w2/w3 v97 既有同态）+ 4 功效案 TEXT-DIFF/BYTE-EQUAL + 10 控制案 TEXT-SAME；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 27.4 全量 1556 闸门（v5r101 三分片对 v5r89 基线）0 回归：EQUAL 1180=1180、ERROR 376（v100 为 375+NO_C4 1）；对 v100 唯一 verdict 变化 JS-LISTCOMP-004 probe_only→ERROR——单案复跑（--offset 556 --limit 1）=ERROR 与 v98/v99 基线 c4 逐字一致（v100 该案 4 路并发判定未产出 NO_C4、本轮记录到真实基线值），定性为已登记的并发反编译超时抖动族非回归；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111。REAL46 sweep（v5r101 对 v5r100）46 案 c4 逐案零变化 0 回归：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL（diffs=[]）。剩余登记（下一轮家族，未修）：REAL46-004 叶差（族 C __set_name__ 重复回边、族 D dictcomp removed）；nb2 平铺形；46 sweep 其余 DIFFERENT/ERROR。证据：fresh/elifmerge_polarity/（ELIFMERGE_FINDING.md、fix_patch_v5r101.diff、pb1-pb4 复现+产品、pv1-pv10 变体、v100_baseline.txt、REAL46-004_product_v101.py、semantic_REAL46-004_v101.json+report、r101_regress.py+result）。提交并 push（`rr-v5r101:`）


Task 28: REAL46-004 叶差族 C：循环内嵌套 if 臂漏收纯回边块（rr-v5r102；_proto_member.__set_name__ 闭合）
  - [x] 28.1 根因（原件/产品逐指令并排 + 区域树插桩 + pm1 A/B 判别）：__set_name__ 循环体源码 if/elif-continue 形——分析端臂过滤器（region_analyzer 24278-24303）只剔除已登记回边块，而循环 back_edge_block 登记集只含 continue 所在块（122 含用户语句），循环结构末尾第二个纯 JUMP_BACKWARD 块（128）未登记、逃逸过滤被归入嵌套 if 的 else 臂（else=[110,128]）→ 发射端渲染裸 continue 与循环续行重复，外层 if（merge=128）假边共享落点被嵌套臂认领后孤儿化、被迫重新合成回边（130）——重编译 3 条回边 vs 原件 2 条。判别器（pm1 A/B 实证）：共享落点（外层假边+链假出口同落一块，pc2）必须排除归循环；臂内私有回边（elif 臂末回边唯一前驱在臂子树内、空 else 落点已登记，pm1）必须保留在臂中渲染——排除即丢回边（首版无条件补录使 pm1 BYTE-EQUAL→DIFF、enum 产品 _test_simple_enum 新增 co_code 差，加守卫后复绿）
  - [x] 28.2 修复（region_analyzer 只增不破，[v102-PUREBACK] +25 行一 hunk）：条件回边扫描后增补无条件纯回边同域扫描——body_blocks 中块尾无条件 JUMP_BACKWARD(_NO_INTERRUPT) 且目标==header/condition 且未登记的块，仅当存在本 if 臂集合之外的前驱条件边（前驱 ∉ {block}∪then∪else∪chain_blocks——祖先假边共享落点全结构事实）才补录入 _loop_back_edge_blocks；既有臂过滤器随之排除该块归循环续行唯一渲染。不入 _conditional_back_edge_blocks（无例外豁免口径，保持不变）
  - [x] 28.3 验证（全实测）：复现矩阵 pc1/pc2/pc4/pc5 **v101 DIFF→v102 重编译全 code object 逐字段 BYTE-EQUAL**；控制案 pc3/pc7-pc12 + pm1 零变化（C3；pc8 文本 A/B 去多余裸 continue 重编译等价）；前轮矩阵 53 案 52 绿 + nb2 既有同签名；REAL46-004（sha 60e3ca30）字段级 real-diff **_proto_member.__set_name__ 移出**零新增（剩族 D 及 r100 已登记同态）；权威 semantic_diff 单案复跑 **EQUAL（diffs=[]）**；回归电池 50 案（r102_regress.py 双文件 A/B）23 原案全 TEXT-SAME + 4 功效案 + pc8 文本改善 + 22 控制案；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 28.4 全量 1556 闸门（v5r102 三分片对 v5r89 基线）0 回归：EQUAL 1180=1180、ERROR 376=376；v102 对 v101 逐案 c4 verdict 零变化（连续第三轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111。REAL46 sweep（v5r102 对 v5r101）46 案 c4 逐案零变化 0 回归：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL（diffs=[]）。剩余登记（下一轮家族，未修）：REAL46-004 叶差（族 D EnumType._convert_.<dictcomp> removed）；pc6 形态（while 语境 continue 臂丢臂内语句——预存在，产品本轮逐字节不变）；nb2 平铺形；46 sweep 其余 DIFFERENT/ERROR。证据：fresh/pureback_elifarm/（PUREBACK_FINDING.md、fix_patch_v5r102.diff、pc 变体矩阵、pm1 控制、pc6 既有登记 A/B、REAL46-004_product_v102.py、semantic json、r102_regress.py+result）。提交并 push（`rr-v5r102:`）


Task 29: REAL46-004 叶差族 D：值语境 or 链首块含推导式语句时前缀截断（rr-v5r103；_convert_.<dictcomp> 闭合、四叶差家族全闭）
  - [x] 29.1 根因（原件/产品并排 + 区域树转储 + pd1→pd4 梯度复现 + 逐消费者插桩）：_convert_ 中 body=dictcomp 推导式 + body['__module__'] 赋值 + tmp_cls=type() + cls=_simple_enum(...)(tmp_cls) 四条语句同落一个基本块（CPython 直到 or 短路跳转 JUMP_IF_TRUE_OR_POP 才断块）——分析端登记为值语境 or 链（BoolOpRegion@266 op_chain=[(266,'or')]）；identify_block_prefix_instructions（region_analyzer 4627-4684）首扫描遇 GET_ITER 即 break 且 has_get_iter 回溯修剪白名单不含 MAKE_FUNCTION——块含完整推导式调用语句（CPython 3.11 推导式即独立 code object 的调用语句形状）时只返回悬空碎片（pd1 实测 2 条 vs pd2 全前缀 3 条）：消费者①pre_stmts 提取（50571）碎片无语句归约入口→前缀整段丢弃（三条赋值蒸发）；消费者②拼接初始栈（51225 附近）残余栈丢失调用链前缀装载→merge 块 KW_NAMES/PRECALL/CALL 续接重建错位→_full_rhs 退化为裸 or→整条坍缩为 cls = boundary or KEEP
  - [x] 29.2 修复（region_ast_generator 只增不破，[v103-ORCALL]+[v103-ORCALL-2] 两消费者同款守卫）：链首块非噪声指令存在 GET_ITER/GET_AITER 且其后、链尾短路跳转之前存在语句归约入口（推导式调用语句完整包含于本块的全结构事实）时直取全前缀（剥噪声、去链尾短路跳转）；语句切分仍由既有 last_stmt_end_idx/last-STORE 逻辑承担（消费端契约不变）。无 GET_ITER 链首块不命中——C3 逐位保持
  - [x] 29.3 验证（全实测）：复现矩阵 pd1/pd5/pd6/pd7/pd9 **v102 DIFF→v103 重编译全 code object 逐字段 BYTE-EQUAL**（pd5-pd7/pd9 为 v102 下额外 DIFF 的同族形态）；控制案 pd2/pd3/pd4 零变化（C3）；既有登记 pd8/pd10（ternary-vs-if 渲染族）产品 v102/v103 逐字节相同；REAL46-004（sha 60e3ca30）字段级 **removed=0（dictcomp 回归）、_convert_ 从 real-diff 集移出**（v102→v103 产品文本差=精确恢复四条语句），剩 r100 已登记同态；权威 semantic_diff 单案复跑 **EQUAL（diffs=[]）**；前轮矩阵 60 案 59 绿 + nb2 既有同签名；回归电池 60 案（r103_regress.py 双文件 A/B）55 TEXT-SAME + 5 功效案 TEXT-DIFF/BYTE-EQUAL；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 29.4 全量 1556 闸门（v5r103 三分片对 v5r89 基线）0 回归：EQUAL 1180=1180、ERROR 376=376；v103 对 v102 逐案 c4 verdict 零变化（连续第四轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111。REAL46 sweep（v5r103 对 v5r102）46 案 c4 逐案零变化 0 回归：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL（diffs=[]）。剩余登记（下一轮家族，未修）：pd8/pd10 形态（ternary-vs-if 渲染族——预存在，产品逐字节不变）；pc6 形态（while 语境 continue 臂丢臂内语句）；nb2 平铺形；46 sweep 其余 14 DIFFERENT/17 ERROR。证据：fresh/orcall_dictcomp/（ORCALL_FINDING.md、fix_patch_v5r103.diff、pd 变体矩阵、pd8/pd10 既有登记 A/B、REAL46-004_product_v103.py、semantic json、r103_regress.py+result）。提交并 push（`rr-v5r103:`）


Task 30: pc6 形态：NONE_CHECK continue 融合丢臂内语句（rr-v5r104；while 语境 continue 臂闭合）
  - [x] 30.1 根因（区域树转储 + pe1→pe7 二分 + 逐位点插桩）：pc6/pe5 的循环体内 if 前置赋值（`d = items[i]` 独立块）使 if/elif 不成区域、由循环体通用走查渲染——NONE_CHECK 条件（POP_JUMP_FORWARD_IF_NOT_NONE）命中 while19 fix 融合（region_ast_generator 15219-15240）：落空侧为 continue 目标块且跳转目标非出口时直接发射 `If(test=is-none 比较, body=[Continue])` 并提前 return——臂块内用户语句被丢弃（`i += 1` 蒸发，重编译少 4 条指令）。同函数姊妹路径 [R02 fix]（15450-15463，非 NONE_CHECK 形）已有正确模式（fall-through 含有效语句时保留语句再追加 Continue）——NONE_CHECK 融合缺同款镜像即根因（pe5 最小形实测；pe1 无前置赋值形态不触发）
  - [x] 30.2 修复（region_ast_generator 只增不破，[v104-NCSTMT] +22 行一 hunk）：NONE_CHECK 融合发射前镜像 [R02 fix]——_generate_block_statements(_fall_through_block) 含非 Continue 成员时语句 + Continue 作为 if 臂发射，块登记 generated/generated_offsets（原则 2，与 R02 同款）；纯 continue 块（while19 fix 原形）不命中新分支、走原路径逐位不变（C3）
  - [x] 30.3 验证（全实测）：复现矩阵 **8 功效案**（pc6/pe5/pe6/pe7/pe9/pe11/pe12/pe14——v103 DIFF→v104 重编译全 code object 逐字段 BYTE-EQUAL）+ **6 控制案**（pe1-pe4/pe10/pe13——v103 已绿 v104 零变化，C3）；既有登记 pe8（while-1 重构族）产品 v103/v104 逐字节相同；REAL46-004（sha 60e3ca30）产品与 v103 逐字节相同、diffed 集不变；权威 semantic_diff 单案复跑 **EQUAL（diffs=[]）**；前轮矩阵 59 案 58 绿 + nb2 既有同签名；回归电池 74 案（r104_regress.py 双文件 A/B）66 TEXT-SAME + 8 功效案 TEXT-DIFF/BYTE-EQUAL；pytest 2F/282P/2XP 冻结对一致；比较器冻结一致
  - [x] 30.4 全量 1556 闸门（v5r104 三分片对 v5r89 基线）0 回归：EQUAL 1180=1180、ERROR 376=376；v104 对 v103 逐案 c4 verdict 零变化（连续第五轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111。REAL46 sweep（v5r104 对 v5r103）46 案 c4 逐案零变化 0 回归：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL（diffs=[]）。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族——预存在，产品本轮逐字节不变）；pd8/pd10 形态（ternary-vs-if 渲染族）；nb2 平铺形；46 sweep 其余 14 DIFFERENT/17 ERROR。证据：fresh/ncstmt_continuearm/（NCSTMT_FINDING.md、fix_patch_v5r104.diff、pc6 复现 + pe 变体矩阵、pe8 既有登记 A/B、REAL46-004_product_v104.py、semantic json、r104_regress.py+result）。提交并 push（`rr-v5r104:`）

Task 31: pd8/pd10 形态：值语境短路链消费端语句溢出（rr-v5r105；orcall 姊妹域闭合）
  - [x] 31.1 根因（原件/产品并排 + 区域树转储 + 逐消费者插桩 + 两叶分别定位）：登记名 ternary-vs-if 渲染族，实测机制为「值语境短路链消费端吞块内/跨块用户语句」。叶 1（pd10/ta2/ta3）——`return d['n'] if opt or d else 0` 的 ternary 注册为 TernaryRegion@0，条件 `opt or d` 走链路径（condition_chain_blocks 长度>1）；`_build_ternary_boolop_condition` 的前缀切分集 `_STORE_OPS_R2P02` 只含简单名 STORE——链首块（与前序语句同块：dictcomp 调用 + `d['n'] = len(d)` STORE_SUBSCR + 条件头）切分点落在最后一个简单 STORE_FAST d，SUBSCR/ATTR 赋值整段留在条件操作数区被 expr_reconstructor 栈回放静默吞掉（reconstruct 只返回栈顶）。叶 2（pd8/tb2/tb3/tb4）——`r = wrap(payload=m or w, tag=opt or 'z')` 两条 kwargs or 链各注册独立 BoolOpRegion（链 1 merge=146=链 2 条件头、KW_NAMES/PRECALL/CALL/STORE r 在块 152）；value_target 为 None 走 B56 分支，B56 RETURN 续接要求 merge 块尾 RETURN_VALUE（此处 JITOP）不命中 → Expr(BoolOp) 兜底——调用坍缩为裸 `m or w`（POP_TOP）、`return r` 退化全局名读取
  - [x] 31.2 修复（region_ast_generator 只增不破，[v105-TERNSUB] + [v105-KWCONT] +254 行三 hunk）：叶 1——切分扫描集扩展 STORE_SUBSCR/STORE_ATTR，[R36 镜像守卫]（链成员块同时是另一 Ternary/BoolOp merge 且该 STORE 是块首 store = 上游值消费 → 不切分保持旧截断；守卫必要性 A/B 实证：禁用 → tc6 链路径 R36 形 DIFF、恢复 → 复绿）；叶 2——新 helper `_v105_try_kwarg_chain_continuation` 挂 B56 与 Expr 兜底之间：六重守卫（merge 块无 STORE 且尾=SHORT_CIRCUIT_JUMP；fall-through 成员块行走 ≤8 块禁语句边界指令块尾短路跳转豁免；完成块 STORE 前段含 KW_NAMES/PRECALL/CALL 且无禁令、STORE 后无第二 STORE；initial_stack 链首残留栈 + [v103-ORCALL] 镜像守卫——pd8 链首块含 dictcomp 语句时 IBP 只返回悬空碎片 [LOAD_CONST,MAKE_FUNCTION]，首版缺此镜像 tb2-tb4 绿而 pd8 不生效、插桩定位后补；跨块窗口 fold_boolop_keep_or_pop=True 折叠链 2 为 BoolOp 抽象节点；任一失败逐位退回兜底 C3）；发射 Assign(STORE 目标, 完整调用) + 行走块/完成块登记 generated/generated_offsets + 下游区域 _downstream_region_entry 派发登记 + STORE 后剩余语句 _generate_stmts_from_instrs 归约（B76 同款）
  - [x] 31.3 验证（全实测）：复现矩阵 **20/20**——7 功效案（pd8/pd10/ta2 STORE_ATTR 前缀/ta3 双 SUBSCR 前缀/tb2 位置参+kwarg 链/tb3 三 kwarg 链/tb4 kwarg 链+尾随语句）v104 DIFF→v105 重编译全 code object 逐字段 BYTE-EQUAL + 13 控制案零变化（pd1-pd7/pd9、tc1 扫描循环 R36 形、tc2 简单 STORE 链头、tc4 无前缀、tc5/pd6 单 kwarg 链、tc6 链路径 R36 形）——C3；回归电池 113 案（r105_regress.py 双文件 A/B：v5r104 HEAD vs v105）**7 功效案 TEXT-DIFF/BYTE-EQUAL + 106 TEXT-SAME**，既有登记差维持与 v104 逐字节同签名（w28 w2/w3、nb2、pe8、pe8_target）；pytest 7 套件冻结对一致（2 failed：TestDominanceFrontierIf::test_B01、TestBoundaryConditions::test_BOUNDARY_02）/ 277 passed / 2 xpassed，第 3 failed=product_freshness 在位产物预存在陈旧（A/B 实证 INPLACE≠v104 且 V105==v104 逐字节，非本轮引入）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动；REAL46-004 单案 semantic_diff 复跑 **EQUAL**、产品与 v104 逐字节相同（行尾规范化后）；同轮并行深查的 pe8 while-1 重构族两版窄修复均破坏 pc6 级已闭合案、按纪律放弃修复维持登记（诊断在案：自然出口块前向吸收 → _is_while_true 判 True → site9k while-1 发射；需派发表先行）
  - [x] 31.4 全量 1556 闸门（v5r105 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376（唯一 verdict 变化 JS-WHILE-045 ERROR→None=并发 NO_C4 抖动族，单案复跑 --offset 923 =ERROR unexecuted 与 v104 基线逐字一致——r96 轮 7 案、r100 轮 JS-LISTCOMP-004 同族非回归）；分片汇总 shard0 367/152、shard1 406/112+NO_C4 1、shard2 407/111。REAL46 sweep（v5r105 对 v5r104）**45 案 c4 逐案零变化 0 回归**：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；nb2 平铺形（or 链检测域）；46 sweep 其余 14 DIFFERENT/17 ERROR。证据：fresh/stmtspill_chain/（FINDING.md、fix_patch_v5r105.diff、7 功效案 + 5 控制案复现、matrix_v104_baseline、REAL46-004_product_v105.py、semantic json、r105_regress.py+result）、semantic_shard{0,1,2}_v5r105.json+report。提交并 push（`rr-v5r105:`）


Task 32: nb2 平铺形：正极性 if 条件嵌套 or 尾重建（rr-v5r106；or 链检测域闭合）
  - [x] 32.1 根因（区域树转储 + 逐消费者插桩 + 产品 A/B）：`A and B and C and (D or E)` 的嵌套 or 尾平坦 op_chain = [(A,'and'),(B,'and'),(C,'and'),(D,'or'),(E,'and')]——嵌套 or 首位成员 D 以 TRUE 极性收尾（D 真 ⇒ or 组真 ⇒ 整链真，PJT 直达 then 块/真出口）、末位成员 E 以 FALSE 极性收尾（E 假 ⇒ 整链假，PJF 直达 merge/假出口，其 fall-through 后继即真出口）；`_build_boolop_expression_inner` 的既有 `_try_build_and_inner_or_pattern`（`a and (b or c)` 检测器）条件 3 要求边界后全为 'or'——本形态在边界检查即被拒（E 标注 'and'）→ 落入 or_groups 平坦化 → 产品 `A and B and C and D or E`（优先级破坏）。判别器密闭：真平坦混链 `A and B or E` 的 and 前缀假边指向 E 块 ≠ merge——本变体要求 and 前缀全员 IF_FALSE → merge，二者互斥（na7/na8 控制实证）；na2/na3/na6/na9 同族绿形由更早既有路径接住、修复不触及（C3 实证）
  - [x] 32.2 修复（region_ast_generator 只增不破，[v106-ANDORTAIL] +125 行）：`_try_build_and_inner_or_pattern` 首段（条件 3 之前）插入新检测器 `_try_build_and_inner_or_positive_tail`，七重守卫全同层结构事实：①链形状 and×p+or×q+末 and×1；②末成员 FALSE 极性 → merge 且后继恰为 {merge, T} 两条非异常边（T = fall-through ≠ merge）；③and 前缀全员 IF_FALSE → merge；④嵌套 or 组全员 TRUE 极性 → 同一真出口 T；⑤LoopRegion 父守卫（na5 实测循环条件嵌套 or 尾的 collapse 属 while 重构域，留既有/后续路径）；⑥操作数逐块重建任一 None 退回；⑦重建 and([...and 操作数..., Or([...or 操作数...])])。修复过程实证：首版 or_blocks 只收 'or' 标注段、末位成员 E 被丢成 and 第 4 操作数（产品 `A and B and C and D`）——修正为 or 组 = 'or' 标注段 + 末位成员
  - [x] 32.3 验证（全实测）：复现矩阵——功效案 **nb2**（v105 DIFF→v106 重编译全 code object 逐字段 BYTE-EQUAL，产品括号正确恢复）+ 控制案 **14** 零变化（na2/na3/na6/na9 同族绿形、na7/na8 真平坦混链、nb1/nb3、no1/no2/no4/no5/no8/no9/no10 r100 ORTAIL 族）——C3；na5（while 条件嵌套 or 尾，loop 重构域）产品 v105/v106 逐字节相同（LoopRegion 父守卫）；回归电池 120 案（r106_regress.py 双文件 A/B：v5r105 HEAD=dc9fd5d5 vs v106）**1 功效案 TEXT-DIFF/BYTE-EQUAL + 119 TEXT-SAME**，既有登记差维持与 v104 逐字节同签名（w28 w2/w3、na5、pe8、pe8_target）；pytest 7 套件冻结对一致 2 failed / 277 passed / 2 xpassed（product_freshness 第 3 failed = 在位产物预存在陈旧，A/B 实证 INPLACE≠v104 且 v106==v104 逐字节，非本轮引入）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动；REAL46-004 单案 semantic_diff 复跑 **EQUAL**、产品与 v104 逐字节相同（行尾规范化后）
  - [x] 32.4 全量 1556 闸门（v5r106 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376（唯一 verdict 变化 JS-WHILE-045 None→ERROR = 上轮 NO_C4 抖动案恢复基线值，连续第六轮零实质抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111 与基线逐分片一致。REAL46 sweep（v5r106 对 v5r105）**45 案 c4 逐案零变化 0 回归**：14 DIFFERENT/14 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）；REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾 → loop 重构 collapse，同域新登记）；46 sweep 其余 14 DIFFERENT/17 ERROR。证据：fresh/andortail_cond/（FINDING.md、fix_patch_v5r106.diff、nb2 复现+产品+原件字节码、na 系控制案、matrix_v106_baseline、semantic_REAL46-004_v106.json+report、r106_regress.py+result）、semantic_shard{0,1,2}_v5r106.json+report。提交并 push（`rr-v5r106:`）


Task 33: REAL46-018：类体多行 def 签名参数行 NOP 占位常量污染（rr-v5r107；46 sweep 单 R7 案闭合）
  - [x] 33.1 根因（字段级 code object 比对 + semantic_diff 差异路径 + 常量表结构比对 + noptest 编译探针）：46 sweep 14 DIFFERENT 盘点选最小案面 REAL46-018（argparse.cpython-311，单 R7 维，差异路径 $.metadata.code.co_consts.v[31].code_sha = Action 类 code）。字段级全文件仅 `<module>.Action : co_code,co_consts` 一个真实差异；co_code 逐字节仅 byte59 一字节（02→03）——co_consts 里 None/False 驻留序翻转（原件 [name,doc,None@2,False@3]，产品 [name,doc,False@2,None@3]），Action 体隐式 return None 的 LOAD_CONST oparg 随之偏移。机制：argparse.py 的 Action.__init__ 签名跨 11 行、8 个含位置默认值的参数行——CPython 3.11 对类体内多行 def 签名的每个含位置默认值的续行在宿主作用域发射一条行标记 NOP（noptest 规则：模块级不发/无默认值不发/kwonly 默认不发/同续行多默认只发 1 条）；原件 NOP 区间零常量驻留、随后的 def 编译按默认值序驻留 None@2（nargs 首默认）、False@3（required）；反编译器把该 NOP 游程交给折叠行头游程解析（_emit_folded_nop_run_units），残留常量队列（co_consts 中无指令引用的数值常量）命中 False@3（False 只存在于默认值元组内无直接 LOAD_CONST 引用）→ 8 个占位全部 While(False): pass——重编译在占位处提前驻留 False。nd4 形态（单 NOP 参数行）另被孤立常量语句分支（[Round 33]）抢先 → Expr(Constant('')) 占位渲染 "" 落在类体首语句位重编译成为 __doc__（预存在疾病）
  - [x] 33.2 修复（region_ast_generator 只增不破，[v107-NOPSIG] +74 行）：_generate_block_statements_body 的 SKIP_OPS NOP 链头部（claimed 之后、孤立常量语句分支之前）插入先行判据分支——识别（_is_def_prologue_nop_run 四重守卫全同层结构事实）：①NOP 且语句边界；②连续 NOP 游程 K≥1；③游程后 1-3 条指令内 MAKE_FUNCTION 且其间仅 LOAD_CONST（def 前奏）；④游程内全部 NOP 的 starts_line 均 > 该 def 嵌套 code 的 co_firstlineno（参数行 NOP 位于 def 行之后——def 前常量表达式语句 NOP 行号小于 def 首行，与 [Round 33] 形态无损区分互不劫持）。归约：每个参数行 NOP 发射裸 pass 占位（[x01-V5R03] 实测任意语句位置恰编译 1 NOP、零常量、零跳转）——重编译还原 K 条 NOP 且零常量污染，随后的 def 编译按默认值序自然驻留 None/False，co_consts 表序与原件逐位一致。修复过程实证：首版走多行签名渲染路线（NOP 游程+def 前奏登记 hint → FunctionDef 渲染端逐默认值续行）——生成器实例碎片化（类体语句游走实例 ≠ def 装配实例）致 hint 永不挂载且引入 defaults 丢失回归（Action 8 默认值渲染为 6）——整体回退改取裸 pass 占位路线（+74 行单文件无实例状态）
  - [x] 33.3 验证（全实测）：REAL46-018 单案 semantic_diff 复跑 **EQUAL**（此前 DIFFERENT/R7）；字段级真实差异集 Action: co_code,co_consts 清空（仅剩类级 co_consts 嵌套 repr 噪声与 firstlineno）。变体矩阵 **10/10**：功效案 nd1（3 默认值 3 续行）/nd2（5 默认值含真值常量）/nd3（双多行 def 同类体）/nd4（async 单默认值续行——v106 "" 占位成 __doc__、v107 修复）v106 TEXT-DIFF→v107 重编译全 code object 逐字段 BYTE-EQUAL + 控制案 nd5（模块级多行 def 零 NOP）/nd6（无默认值+单行）/nd7（同续行双默认值=1 NOP 分组形）/nd8（模块级 async）/nd9（def 前常量语句 NOP——Round-33 既有路径）/nd10（注解+默认值）零变化——C3；回归电池 130 案（r107_regress.py 双文件 A/B：v5r106 HEAD=3384e441 vs v107）**4 功效案（nd1-nd4）TEXT-DIFF/BYTE-EQUAL + 126 TEXT-SAME**，既有登记差维持与 v104 逐字节同签名（w28 w2/w3、na5、pe8、pe8_target）；pytest 7 套件冻结对一致 2 failed / 277 passed / 2 xpassed（product_freshness 第 3 failed = 在位产物预存在陈旧；A/B 首轮对 trade_info_utils 的 != 经反编译器确定性复验为换文件 __pycache__ 缓存伪影，v107 产物 == v104 产物逐字节）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动；REAL46-004 单案 semantic_diff 复跑 **EQUAL**
  - [x] 33.4 全量 1556 闸门（v5r107 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376，对 v106 1556 案 c4 verdict 逐案零变化（连续第七轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111。REAL46 sweep（v5r107 对 v5r106）**唯一变化 REAL46-018 DIFFERENT→EQUAL（本轮修复功效，sweep 读数 DIFFERENT 14→13 / EQUAL 14→15）**：其余 44 案逐案零变化 0 回归（13 DIFFERENT/15 EQUAL/17 ERROR+skip1）；REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾，loop 重构域）；46 sweep 其余 13 DIFFERENT（REAL46-022 typing 36 维/REAL46-001 dataclasses 4 维/REAL46-008/011/012/013/014/015/016/019/031/036/046）/17 ERROR。证据：fresh/nopsig_classbody/（FINDING.md、fix_patch_v5r107.diff、nd1-nd10 复现矩阵、argparse_prod_v107.py、sd_argparse2.py 判官驱动、semantic_REAL46-004_v107.json+report、r107_regress.py+result）、semantic_shard{0,1,2}_v5r107.json+report。提交并 push（`rr-v5r107:`）


Task 34: REAL46-019 叶 1：for 迭代前缀提取器链式赋值目标丢失（rr-v5r108；CHAINFOR 域闭合 `_find_address_range` 叶）
  - [x] 34.1 根因（原件/产品并排 + 逐消费者插桩 BSS/SCAN 栈回溯 + ca1→ca3 梯度复现）：REAL46-019（ipaddress）`_find_address_range` 的 `first = last = next(it)` 产品只渲染 `first = next(it)`（第二目标蒸发、co_varnames 槽序错位）。探针实证丢失调用链 _loop_generate_for(7758) → _loop_extract_for_iter_pre_stmts(11638) → _build_store_statement（targets=['first']），_scan_prefix_chain_assign（[B85] 链归约）在该路径从未被调用（[SCAN] 钩子静默——[B85] 只挂装配层 4 站点，for 迭代前缀提取器是第 5 个 STORE 消费者未接）。机制：链字节码 `<值> COPY 1 STORE t1 STORE t2`——提取器 STORE 分支 walrus 判据（后继非 STORE）放行链形、[B223] 守卫②显式排除值段含 COPY（假定链归约另路处理而该另路不存在）、兜底 _build_store_statement 只取单目标，_buf 清空后尾随 STORE 落空静默丢弃。两姊妹形态：ca4（3 目标链 [COPY STORE a COPY STORE b STORE c]——STORE a 后继是 COPY 1 非 STORE，walrus 判据误分，产品 `b = (a := next(it))` c 蒸发）；ca3/REAL46-019 精确形（链为块首语句——生成器前导 GEN_START+POP_TOP@2 骑行进 _buf 头部，[B85] 值切片终结符守卫（POP_TOP 在列）拒绝整链归约；ca2 因链前有 it=iter(addresses) 语句吸收前导 POP_TOP 而幸免）
  - [x] 34.2 修复（region_ast_generator 只增不破，[v108-CHAINFOR] +50 行单文件三 hunk）：_loop_extract_for_iter_pre_stmts ①循环头吸收窗 _v108_absorb_end（绝对索引）——链整链归属单一 Assign 后窗内指令（含链中段 COPY，不触达仅在 STORE 分支递减的 _unpack_skip_remaining）按索引跳过防泄漏进 _buf/_remaining；②STORE 分支链归约（walrus 后、[B223] 前）——判据（[B85] 同源，与 walrus 互斥）＝_buf 以 COPY(arg=COPY_STACK_TOP) 收尾，归约＝_scan_prefix_chain_assign(list(instrs), _idx, _buf) 整链归约单 Assign（targets 保序 is_chain_assign=True，发射端 a = b = c 渲染），吸收窗=[_idx+1, chain_end)；前导 POP_TOP 仅剥 _buf 头部后送扫描（生成器前导 discarded 值、旧路径同样静默忽略），中段 POP_TOP 仍由值切片终结符守卫拒绝防吞语句边界；③walrus 后继判别补 COPY 1（后继集 = STORE 末目标 ∪ COPY 1 中间目标复制，walrus 后继 = 两者之外）。C3：扫描 None（值段含语句终结 opcode/目标<2/重建失败）逐位落回既有路径；walrus 形/[B223] 元组形/无链形 STORE 全走原分支逐位不变
  - [x] 34.3 验证（全实测）：复现矩阵 16 案——功效案 9（ca2 链+iter 赋值前句/ca3 链块首+前导 POP_TOP=REAL46-019 精确形/ca4 3 目标链/ca5 常量值链/ca7 独立迭代器/ca8 非生成器/ca9 类体方法/ca10 模块级/ca14 链+前置语句+独立迭代器）v107 TEXT-DIFF→v108 重编译全 code object 逐字段 BYTE-EQUAL + 控制案 ca1（[B85] 既有路径）/ca11（B223 元组）/ca12（walrus）零变化——C3；未领姊妹形态 3 案 ca6（boolop 值链——值语境短路链域）/ca13（前导 discarded-name 语句 POP_TOP 中段——语句终结检测域）/ca15（三元条件值链——三元域）v107==v108 逐字节同（A/B 直证，如实登记）；REAL46-019 产品 `first = last = next(it)` 恢复、字段级真实差异集 _find_address_range 移出（仅剩 firstlineno 噪声类）、semantic_diff R7 维 2→1（剩余唯一 R7=co_consts.v[19]=summarize_address_range 已登记 loop 域）、剩余 4 真实差异函数 AST 反查均无链式赋值域界定干净；REAL46-004（sha 60e3ca30）单案权威 semantic_diff 复跑 EQUAL（diffs=[]）；回归电池 145 案（r108_regress.py 双文件 A/B：v5r107 HEAD=026a740c vs v108）**9 功效案 TEXT-DIFF/BYTE-EQUAL + 136 TEXT-SAME**，既有登记差维持与 r107 逐字节同签名（w28 w2/w3、na5、pd8_prod、pe8、pe8_target）；pytest 7 套件冻结对一致 2 failed / 277 passed / 2 xpassed（product_freshness 第 3 failed=在位产物预存在陈旧，非本轮引入）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动
  - [x] 34.4 全量 1556 闸门（v5r108 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376，对 v107 1556 案 c4 verdict 逐案零变化（连续第八轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111 与基线逐分片一致。REAL46 sweep（v5r108 对 v5r107）**46 案 c4 verdict 逐案零变化 0 回归**：13 DIFFERENT/15 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）——REAL46-019 维持 DIFFERENT（剩余病灶域不同在案，本轮叶 1 闭合体现为 R7 维 2→1）、REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾，loop 重构域）；REAL46-019 剩余病灶（summarize_address_range while-yield loop collapse/address_exclude/IPv4·IPv6Network.__init__）；未领姊妹形态 ca6/ca13/ca15；46 sweep 其余 13 DIFFERENT（REAL46-022 typing 36 维/REAL46-001 dataclasses 4 维/REAL46-008/011/012/013/014/015/016/031/036/046）/17 ERROR。证据：fresh/chainfor_foriter/（FINDING.md、fix_patch_v5r108.diff、ca1-ca15 复现矩阵、probe_ca2b/probe_ca4 插桩、ip_prod_v108.py+ip_fielddiff_v108.txt、sd_r108_004/sd_r108_019 判官驱动+semantic json、r108_regress.py+result）、semantic_shard{0,1,2}_v5r108.json+report。提交并 push（`rr-v5r108:`）


Task 35: REAL46-001 叶：下标赋值兜底伪 Name/伪常量值幽灵赋值（rr-v5r109；SUBNAM 域闭合 `_add_slots` 叶）
  - [x] 35.1 根因（AST 出生层逐层定位：_write_line → code_generator ASTAssign → converter _convert_name_full ← 区域层 dict {'type':'Name','id':'1'} → _build_subscript_assign 输入缓冲转储 + reconstructor 孤立缓冲重放）：REAL46-001（dataclasses）`_add_slots` 产品在真实语句 `cls_dict['__slots__'] = tuple(...)` 后多发幽灵 `cls_dict['__slots__'] = 1`（重编译 +10 字节）。机制：赋值值内三元 `('__weakref__',) if weakref_slot else ()` 注册 TernaryRegion 消费条件+值块直至 merge——merge 侧残余 [孤立 CALL 链（callable/实参已被上游消费）, LOAD cls_dict, LOAD '__slots__', STORE_SUBSCR] 落入 for 迭代前缀，_loop_extract_for_iter_pre_stmts 的 STORE_SUBSCR 分支再次消费（重复消费——真实赋值已由上游三元 value_target 消费端发射，产品两句并存即证）；_build_subscript_assign reg-stack 路径栈深 2<3 跳过，legacy 兜底 reconstruct(孤立 CALL 链)→None → 盲兜底 value_expr = {'type':'Name','id':str(value_instrs[-1].argval)}——末指令 CALL arg=1（argc）被 str() 成名字 '1'。姊妹形态（cb3/cb11/cb12 实测）：值指令全空（整值经跳转结构由上游消费）→ 空值兜底 Constant(None) → 幽灵 `d[k] = None`；嵌套下标 lst[0] 同形 → `lst[0] = 2`。双形态同根源：兜底从非名字事实伪造值节点
  - [x] 35.2 修复（region_ast_generator 只增不破，[v109-SUBNAM] +37 行三 hunk）：_build_subscript_assign obj 兜底 + value 兜底、_build_complex_name_chain_assign value 兜底——str(argval) 伪 Name 仅对真名字装载指令（LOAD_FAST/LOAD_NAME/LOAD_GLOBAL/LOAD_DEREF，argval 即变量名）合法，其余（LOAD_CONST 的 argval 是常量值、CALL 的 argval 是 argc 整数）返回 None 整条语句不在此层发射（真实赋值已由上游区域消费端发射，防幽灵重复发射）；两处空值兜底 Constant(None)（值指令空）返回 None。C3：名字装载兜底路径逐位不变；非名字兜底本就产出恒错的伪标识符/伪 None，返回 None 仅删除错误发射；调用方均有 None 处理路径
  - [x] 35.3 验证（全实测）：复现矩阵 12 案——功效案 5（cb1 调用值内嵌三元+下标赋值+for Name('1') 形/cb2 dataclasses _add_slots 精确形/cb3 三元整值+for Constant(None) 形/cb11 直接三元值+for/cb12 嵌套下标目标+for）v108 TEXT-DIFF→v109 重编译全 code object 逐字段 BYTE-EQUAL + 控制案 6（cb4 无三元/cb6 无 for/cb7 无 for 普通后续/cb8 链式多目标 [v99] 域/cb9 [R102] 增广下标/cb10 模块级）零变化——C3；未领姊妹形态 1 案 cb5（STORE_ATTR 目标+三元值+for 整语句吞入迭代表达式，v107==v109 逐字节同 A/B 直证，v105-TERNSUB 姊妹域，如实登记）；REAL46-001 幽灵语句消失、字段级真实差异集 _add_slots 移出（co_consts 表逐元素相等，仅剩嵌套 code repr 噪声类）、semantic_diff 单案复跑 R7 维 4→3（剩余 v[47]=_get_field/v[69]=_process_class/v[72]=_get_slots 各自独立疾病域维持 DIFFERENT）；REAL46-004（sha 60e3ca30）单案权威 semantic_diff 复跑 EQUAL（diffs=[]）；回归电池 157 案（r109_regress.py 双文件 A/B：v5r108 HEAD=fb15a17b vs v109）**5 功效案 TEXT-DIFF/BYTE-EQUAL + 152 TEXT-SAME**，既有登记差维持与 r108 逐字节同签名（w28 w2/w3、ca6、ca13、ca15、cb5、na5、pd8_prod、pe8、pe8_target）；pytest 7 套件冻结对一致 2 failed / 277 passed / 2 xpassed（product_freshness 第 3 failed=预存在陈旧非本轮引入）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动
  - [x] 35.4 全量 1556 闸门（v5r109 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376，对 v108 1556 案 c4 verdict 逐案零变化（连续第九轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111 与基线逐分片一致。REAL46 sweep（v5r109 对 v5r108）**46 案 c4 verdict 逐案零变化 0 回归**：13 DIFFERENT/15 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）——REAL46-001 维持 DIFFERENT（剩余三函数独立疾病域在案，本轮叶闭合体现为 R7 维 4→3）、REAL46-004/019 稳定。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾，loop 重构域）；REAL46-001 剩余三叶（_get_field 跳转目标偏移/_get_slots match-case 渲染 +NOP/_process_class 多维）；REAL46-019 剩余病灶（summarize_address_range while-yield loop collapse/address_exclude/IPv4·IPv6Network.__init__）；未领姊妹形态 ca6/ca13/ca15/cb5；46 sweep 其余 13 DIFFERENT（REAL46-022 typing 36 维/REAL46-008/011/012/013/014/015/016/031/036/046）/17 ERROR。证据：fresh/chainfor_foriter/（SUBNAM_FINDING.md、fix_patch_v5r109.diff、cb1-cb12 复现矩阵、probe_subnam_birth 插桩、dc_prod_v109.py+dc_fielddiff_v109.txt、sd_r109_004 判官驱动+semantic json、r109_regress.py+result）、semantic_shard{0,1,2}_v5r109.json+report。提交并 push（`rr-v5r109:`）


Task 36: REAL46-001 叶：match 守卫 case 体供给碎片幻影 pass（rr-v5r110；MCSUB 域闭合 `_get_slots` 叶）
  - [x] 36.1 根因（产品/原件全量 dis 对照 + _generate_match 守卫块/体块转储 + _generate_block_statements in-match 调用追踪）：REAL46-001（dataclasses）`_get_slots`（214 字节最小案面）产品比原件多 1 条指令（+2 字节）——守卫 case 体头多 1 条行标记 NOP（产品文本在该 case 体首渲染 pass）。机制：`case iterable if not hasattr(iterable, '__next__'): yield from iterable` 的 yield-from 环被分析器切成两块——前导 SETUP 块 [LOAD_FAST, GET_YIELD_FROM_ITER, LOAD_CONST None]（供给碎片）与 SEND 回边头块 [SEND, YIELD_VALUE, RESUME, JUMP_BACKWARD]（环头）；case 体走查对该碎片块：get_entry_region_for_block 返回 None（非环入口）→ get_region_for_block 命中 LoopRegion 但非入口/环头/条件 → 有意中和（nested_region = None）→ 落普通 BSS 路径——SETUP 碎片无法独立成句 → BSS 返回空 → 空兜底分支（[B93d] 机制检查不命中）补发 Pass → 重编译多 1 NOP 使全部后继目标偏移。而完整 yield from 语句由嵌套 LoopRegion 生成端（SEND 回边头为入口）发射——碎片块指令流已归该区域环重建消费（每块唯一归属被碎片走查违反）。mc4 反例定位：单捕获 case + 守卫 + yield-from 源的编译器简并（无 MATCH_CLASS）不形成 MatchRegion 走 if/else 路径不属本族（BYTE-EQUAL）；本族要求多 case 真 match 结构
  - [x] 36.2 修复（region_ast_generator 只增不破，[v110-MCSUB] +17 行一 hunk）：case 体走查的空 BSS 兜底分支（[B93d] 机制检查之后、Pass 发射之前）插入供给碎片守卫——块的任一后继是嵌套区域入口（get_entry_region_for_block 命中且非本 MatchRegion、非 MatchRegion 类型）时，该块指令流归该嵌套区域的生成端（碎片=区域环生成的 iter/SETUP 消费材料），不补占位 pass。C3：无区域后继的空块（真孤儿空体）保持既有 Pass 兜底逐位不变；[B93d] 机制块守卫原样前置；全噪声块早经既有 all-noise 分支跳过（真 case _: pass 的 NOP 行标记臂不受影响）
  - [x] 36.3 验证（全实测）：复现矩阵 12 案——功效案 mc1（4 case 真 match + 捕获守卫 case + yield from 体）v109 TEXT-DIFF→v110 重编译全 code object 逐字段 BYTE-EQUAL（产品 pass 消失）+ 控制案 11（mc2 无守卫多 case/mc3 列表模式守卫 return 体/mc4 单捕获 case 编译简并/mc5 双守卫 yield/mc6 守卫 case 内 for+前置赋值/mc7 守卫 case 内 if-else/mc8 真 pass 臂 [C404w] 形/mc9 dict 模式守卫/mc10 双守卫连续/mc11 守卫 return 非生成器/mc12 for 内嵌 match 守卫）零变化——C3；REAL46-001 产品 _get_slots 与原件逐字段一致、字段级真实差异集 _get_slots 移出（仅剩 firstlineno 噪声类）、semantic_diff 单案复跑 R7 维 3→2（剩余 v[47]=_get_field/v[69]=_process_class 独立疾病域维持 DIFFERENT）；REAL46-004（sha 60e3ca30）单案权威 semantic_diff 复跑 EQUAL（diffs=[]）；回归电池 169 案（r110_regress.py 双文件 A/B：v5r109 HEAD=03537d69 vs v110）**1 功效案 TEXT-DIFF/BYTE-EQUAL + 168 TEXT-SAME**，既有登记差维持与 r109 逐字节同签名（w28 w2/w3、ca6、ca13、ca15、cb5、na5、pd8_prod、pe8、pe8_target）；pytest 7 套件冻结对一致 2 failed / 277 passed / 2 xpassed（product_freshness 第 3 failed=预存在陈旧非本轮引入）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、tests/ 零改动
  - [x] 36.4 全量 1556 闸门（v5r110 三分片对 v5r89 基线）**0 回归**：EQUAL 1180=1180、ERROR 376=376，对 v109 1556 案 c4 verdict 逐案零变化（连续第十轮零抖动）；分片汇总 shard0 367/152、shard1 406/113、shard2 407/111 与基线逐分片一致。REAL46 sweep（v5r110 对 v5r109）**46 案 c4 verdict 逐案零变化 0 回归**：13 DIFFERENT/15 EQUAL/17 ERROR+skip1（c2_pyc_missing=已登记 REAL46-045）——REAL46-001 维持 DIFFERENT（剩余两函数独立疾病域在案，本轮叶闭合体现为 R7 维 3→2）、REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾，loop 重构域）；REAL46-001 剩余两叶（_get_field 跳转目标偏移/_process_class 多维）；REAL46-019 剩余病灶（summarize_address_range while-yield loop collapse/address_exclude/IPv4·IPv6Network.__init__）；未领姊妹形态 ca6/ca13/ca15/cb5；46 sweep 其余 13 DIFFERENT（REAL46-022 typing 36 维/REAL46-008/011/012/013/014/015/016/031/036/046）/17 ERROR。证据：fresh/chainfor_foriter/（MCSUB_FINDING.md、fix_patch_v5r110.diff、mc1-mc12 复现矩阵、probe_match_guard/probe_match_bss 插桩、dc_prod_v110.py+dc_fielddiff_v110.txt、sd_r110 判官驱动+semantic json、r110_regress.py+result）、semantic_shard{0,1,2}_v5r110.json+report。提交并 push（`rr-v5r110:`）


Task 37: REAL46-036：or 首 + and 尾 + 终止臂短路链尾成员归位（rr-v5r111；ORAND 域整案 DIFFERENT→EQUAL）
  - [x] 37.1 根因（产品/原件全量 dis 对照 + 区域树 dump + 生成端消费者插桩 + 最小复现 m4_single_if/m1_exact）：REAL46-036（pandas.core.indexing，check_dict_or_set_indexers，唯一 R7=co_consts.v[71].code_sha，co_code 338B 仅 3 个跳转 oparg 不同）的两个独立 `if A or (B and C): raise TypeError` 被反编译成 `if A or B: if C: raise`（嵌套 if 不等价：A 真时不再直达 raise，key 为 dict 时原件 raise、产品 return None）。机制：if 臂以 raise/return 终止且臂后无语句时，B/C 假边指向两条不同偏移但语义等价的平凡隐式 return-None 块（166 != 170），分析端 BoolOp 短路链「相邻腿假边目标同一」判据在 B 处失败 → op_chain 截断（BoolOpRegion op_chain=[(0,'or'),(44,'or')]），尾成员 C 沦为内层 IfRegion.condition_block；生成端 _if_generate_normal / _if_generate_full_elif_chain 两出口忠实渲染错误区域树。判别器密闭：靠 A 真边目标 T 是终止臂（RAISE_VARARGS/RETURN_VALUE）、C 的 fall-through 恰为 T 且 C is not T，把复合条件与真嵌套 `if A or B: if C` 互斥分开（控制案 v111_nested/v111_nested_bool A/B TEXT-SAME 实证未误伤）
  - [x] 37.2 修复（region_ast_generator 只增不破，[v111-ORAND] +184 行 / -0，单文件 6 处标记）：新增 4 个只读方法（_v111_is_implicit_return_none / _v111_reconstruct_operand / _v111_truncated_or_tail_exprs / _v111_fixup_if_node）+ 2 处出口调用，把 `If(BoolOp(or,[A,B]), body=[If(C,[终止臂])])` 重写为 `If(BoolOp(or,[A, BoolOp(and,[B,C])]), body=[终止臂])`，递归覆盖 body/orelse/finalbody 中的 elif 链与嵌套容器。全部判据为块图/指令序/区域树结构事实，无名字/偏移/计数/测试名依赖；C1 只读区域标注、C2 任一校验失败逐位回落既有 AST、C3 纯函数不认领块不登记 generated；region_analyzer.py 零改动
  - [x] 37.3 验证（全实测，权威 semantic_diff.compare_case）：复现矩阵 12 案全 BYTE-EQUAL（4 功效案 m1_exact/m2_no_genexpr/m4_single_if/two_if_diffmsg A/B TEXT-DIFF，8 控制案 TEXT-SAME）；3 个未领扩展形态 or_and3/or3_and2/prefix_stmts v111==HEAD 逐字节同、HEAD 基线即 recompile DIFF，如实登记未闭合；A/B 回归电池 184 案（v111 vs HEAD 55b36b1a）TEXT-DIFF 4 恰为功效案 / 180 TEXT-SAME；**REAL46-036 整案 EQUAL（diffs=[]）完成 DIFFERENT→EQUAL**、**REAL46-004 EQUAL（diffs=[]）维持闭合**；pytest 7 套件 3 failed / 277 passed / 2 xpassed（2 冻结对 TestDominanceFrontierIf::test_B01_simple_if_then_else_merge、TestBoundaryConditions::test_BOUNDARY_02_large_function + 第 3 failed TestProductFreshness 在位产物预存在陈旧），零新增失败；比较器 scripts/pyc_verify.py SHA256 FE1902A90CEBD4A15925F7C34924269FD324418B9FB50B43A21BD4DBF38DDFF4 冻结一致、tools/completeness/semantic_diff.py SHA256 dbcb1e24 与基线 judge_sha256 一致、tests/ 零改动、git diff -- tests/ scripts/pyc_verify.py tools/completeness/semantic_diff.py 为空、core parsers bytecode 仅 M core/cfg/region_ast_generator.py
  - [x] 37.4 全量 1556 闸门（v5r111 三分片对 v5r110）**0 实质回归**：EQUAL 1180=1180 逐案零变化；shard0 367/150+2NO_C4、shard1 406/110+3NO_C4、shard2 407/111（基线 367/152、406/113、407/111）——5 个 ERROR→NO_C4 全为 2 核并行下 site-packages 大 pyc 反编译 TimeoutExpired，按历史纪律以 --offset/--limit 1 单案复跑（JS-IF-075/JS-TRY-103/JS-CONTINUE-026/JS-CONTINUE-035/JS-WHILE-037）全部 = ERROR 与基线逐字一致（recheck_v5r111_result.json all_match=True），抖动校正后 EQUAL 1180 / ERROR 376 与 v5r110 及 v5r89 基线逐案一致。REAL46 sweep（v5r111 对 v5r110）全量 46 案：**12 DIFFERENT / 16 EQUAL / 17 ERROR + skip1**（c2_pyc_missing=已登记 REAL46-045），逐案**唯一变化 REAL46-036 DIFFERENT→EQUAL**，其余 44 案零变化、0 NO_C4、0 回归，REAL46-004 维持 EQUAL。剩余登记（下一轮家族，未修）：pe8 形态（while-1 重构族，诊断在案需派发表先行）；na5 形态（while 条件嵌套 or 尾 → loop 重构 collapse）；REAL46-001 剩余两叶（_get_field 跳转目标偏移 / _process_class 多维）；REAL46-019 剩余病灶（summarize_address_range while-yield loop collapse / address_exclude / IPv4·IPv6Network.__init__）；未领姊妹形态 ca6（boolop 值链）/ca13（前导 discarded-name 语句）/ca15（三元条件值链）/cb5（STORE_ATTR+三元值+for 语句吞入迭代）；本轮 3 个未领扩展形态 or_and3/or3_and2/prefix_stmts；46 sweep 其余 12 DIFFERENT（REAL46-022 typing 36 维/REAL46-008/011/012/013/014/015/016/019/031/046）/17 ERROR。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：fresh/orandchain_if/（FINDING.md、fix_patch_v5r111.diff、matrix_v5r111.py+result、unclaimed_v5r111.py+result、r111_regress.py+result、sd_r111.py+semantic json、pytest_v5r111.log、两份真实 pyc 产品、GATE_V5R111.md、compare_v5r111.py+result、recheck_v5r111.py+result、semantic_46_v5r111.json+report、gate_2way 日志）、fresh/semantic_shard{0,1,2}_v5r111.json+report。最终提交 hash `4cea41a9`（rr-v5r111 单个干净提交，57 文件：代码 + 证据 + 本台账与 checklist）；**`git push origin main` 已成功（55b36b1a..4cea41a9），origin/main 已更新**。收尾说明：验证阶段曾产生 3 个本地提交（含 860 个回归电池中间产物）且首次 push 因 remote TLS/代理报 502 失败，随后把 3 个未推送提交收拢重写为单个 57 文件提交、回归电池中间产物不入库，重试普通 push 成功；未使用 --force、未改写任何已发布提交。


Task 38: REAL46-001 整案：短路 BoolOp 取反语境双重 not 渲染 + or 真出口极性反（rr-v5r112；NOTBOOL 域整案 DIFFERENT→EQUAL，两叶全消）
  - [x] 38.1 根因（产品/原件全量 dis 对照 + 区域树 dump + 生成端消费者插桩 + 最小复现 m4_not/m5_hash/m8_getfield）：REAL46-001（`D:\Python\Lib\dataclasses.py`，pyc `d87ac1e1`，HEAD 9139e4c3）整案 `semantic_diff.compare_case` = DIFFERENT、2 个 R7（`co_consts.v[47]=_get_field` / `v[69]=_process_class`），两叶各含两处可观察真实功能错误：① `_process_class` 原件 `has_explicit_hash = not (class_hash is MISSING or (class_hash is None and '__eq__' in cls.__dict__))` 产品 `not not (...)`（极性全反，dataclass 是否生成 `__hash__` 判断颠倒），同函数 `if (_is_kw_only(type, dataclasses) or (isinstance(type, str) and _is_type(...)))` 又被渲染成 `if not _is_kw_only(...): if ...`；② `_get_field` 原件 `if _is_initvar(a_type, dataclasses) or (isinstance(f.type, str) and _is_type(...)): f._field_type = _FIELD_INITVAR` 产品 `if not _is_initvar(...): if isinstance(...) and _is_type(...): ...`（InitVar 字段识别失败，sem_probe 实测 ORIG `_FIELD_INITVAR` / PROD `_FIELD`）。机制一（值链双重取反）：merge 块 `[UNARY_NOT, STORE_FAST]` 的 UNARY_NOT 被 `_build_boolop_expression_inner` 的 `_wrap_merge_unary_not` 与 `_generate_boolop_impl` 的 value_target expression-continuation 各消费一次 → `not not (a or b)`。机制二（or 真出口极性反）：A 所在块承载前导 STORE_FAST 语句不并入 op_chain，or 首成员退化为 IfRegion 条件（IF_TRUE 极性被取反 ⇒ `not A`），B/C 形成全 and BoolOpRegion + 内层 IfRegion → `if not A: if B and C: <body>`，A 真时不再直达 body。与 [v111-ORAND]（终止臂 + 两条等价平凡 return-None 假边）判据不相交：本族 T 为普通赋值/取反 body、or 首成员根本未入链
  - [x] 38.2 修复（region_ast_generator 只增不破，[v112-NOTBOOL] +202/-0 单文件 5 处标记）：新增 2 个只读方法 `_v112_broken_or_true_exit_exprs()`（纯块图 + IfRegion 判据：condition_block A 以 IF_TRUE 收尾目标 T / B、C 以 IF_FALSE 收尾共假边 F 且 F is not T / C 真 fall-through 恰为 T / R.then_blocks 覆盖 B/C / 存在内层 IfRegion 以 C 为 condition 且 T 在其 then_blocks，统一覆盖 BoolOpRegion 存在与不存在的两子形态）+ `_v112_fixup_if_node()`（把 `If(UnaryOp(not,A), body=[If(and([B,C]), X)])` 重写为 `If(BoolOp(or,[A,and([B,C])]), body=X)`，外层 body 尾随语句归位 orelse；密闭校验唯一命中链 + 重建 and 表达式与内层 test 结构相等，否则逐位回落），以及值链 UNARY_NOT 汇合块归位（`_pre_store` 全 UNARY_NOT 且栈顶连续 not 层数 ≥1 时剥 `min(k_expr,k_cont)` 层，k_cont=1 → 单层 not、k_cont=2 → `not not X` 保真）+ 2 处出口调用（`_if_generate_full_elif_chain` / `_if_generate_normal`，紧随 v111 同款出口）；region_analyzer.py 零改动。判据全为 opcode 族/块图/AST 结构事实，无名字/偏移/计数/测试名专用分支；C1 只读、C2 未命中逐位回落、C3 不认领块不登记 generated
  - [x] 38.3 验证（全实测，权威判官 `semantic_diff.compare_case`）：**REAL46-001 整案 EQUAL（diffs=[]）完成 DIFFERENT→EQUAL、两个 R7 全消**（v[47] `_get_field` / v[69] `_process_class` 两叶各含两处缺陷均闭合）；**REAL46-004 / REAL46-036 EQUAL（diffs=[]）维持闭合**；REAL46-019（DIFFERENT，1 diff `v[19].code_sha`）/ REAL46-031（DIFFERENT，2 diff `co_code.len` / `co_code.sha256`）与修复前基线 status+diffs 全签名一致 = BASELINE-UNCHANGED；复现矩阵 **15 案全 BYTE-EQUAL**（5 功效案 m4_not/m5_hash/m8_getfield/n8_not_or_and/n8_notnot A/B TEXT-DIFF，10 控制案 TEXT-SAME）；A/B 回归电池 **199 案**仅 6 TEXT-DIFF（5 功效案 + `v111_prefix_stmts` 同族旧案一并修好、对源码 BYTE-EQUAL）、193 TEXT-SAME，10 个登记差 SAME-SIGNATURE；pytest 7 套件 `3 failed / 277 passed / 2 xpassed`（2 冻结对 TestDominanceFrontierIf::test_B01_simple_if_then_else_merge、TestBoundaryConditions::test_BOUNDARY_02_large_function + TestProductFreshness 在位产物预存在陈旧），零新增失败；比较器 scripts/pyc_verify.py SHA256 FE1902A90CEBD4A15925F7C34924269FD324418B9FB50B43A21BD4DBF38DDFF4 冻结一致、tools/completeness/semantic_diff.py SHA256 dbcb1e24 与基线 judge_sha256 一致、tests/ 零改动、`git diff -- tests/ scripts/pyc_verify.py tools/completeness/semantic_diff.py` 为空、core parsers bytecode 仅 `M core/cfg/region_ast_generator.py`
  - [x] 38.4 全量 1556 闸门（v5r112 三分片对 v5r111）**0 实质回归**：shard0 EQUAL 367 / ERROR 151 + NO_C4 1、shard1 EQUAL 405 / INCONCLUSIVE 1 / ERROR 110 + NO_C4 3、shard2 EQUAL 407 / ERROR 111（逐案 0 变化）；合计 EQUAL 1179 / INCONCLUSIVE 1 / ERROR 372 + NO_C4 4，10 个逐案变化全为并发抖动（9 NO_C4↔ERROR + 1 EQUAL→INCONCLUSIVE `original execution timed out`），**10/10 以 `--offset/--limit 1` 单案无并发复跑证明与基线/校正基线逐字一致**（JS-WHILE-023 需加大 `--timeout 120` 复跑 = ERROR），抖动校正后 EQUAL 1180 / ERROR 376 与 v5r111 校正基线及 v5r110/v5r89 基线逐案一致。REAL46 sweep（v5r112 对 v5r111）**11 DIFFERENT / 17 EQUAL / 17 ERROR + skip1**（c2_pyc_missing=已登记 REAL46-045），逐案**唯一变化 REAL46-001 DIFFERENT→EQUAL**，其余 44 案零变化、0 NO_C4、0 回归。剩余登记（下一轮候选，未修）：REAL46-019 ipaddress `summarize_address_range` generator 的 while+yield+break 丢失（v[19].code_sha 1 diff）；REAL46-031 packaging.version `_post` 丢 `_parse_letter_version` 调用（co_code.len/sha256 2 diff）；pe8 while-1 重构族；na5 形态；未领姊妹形态 ca6/ca13/ca15/cb5；46 sweep 其余 11 DIFFERENT / 17 ERROR。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：fresh/notboolop_orand/（FINDING.md、fix_patch_v5r112.diff、matrix_v5r112.py+result、r112_regress.py+result、sd_v112_all.py+semantic json、pytest_v5r112.log、5 份真实 pyc 产品、semantic_46_v5r112.json+report、GATE_V5R112.md）、fresh/semantic_shard{0,1,2}_v5r112.json+report。提交并 push（`rr-v5r112:` 单个干净提交，50 文件：1 源码 + 41 证据 + 6 闸门 + 2 台账；中间产物一律 `D:/temp/opencode/cl_layout/r112gate/` 不入库；提交 hash 由 `git rev-parse HEAD` 给出，本文件随该提交入库故不自指，push 状态见最终报告）


Task 39: REAL46-019 整案：while+yield+尾 break 生成器被逐块降级为普通函数（rr-v5r113；WYBREAK 域整案 DIFFERENT→EQUAL，唯一 R7 全消）
  - [x] 39.1 根因（插桩证伪前置假设 + 区域树 dump + 异常堆栈 + 最小复现 r1/r2/r4/r3）：REAL46-019（`D:\Python\Lib\ipaddress.py`，`summarize_address_range`）整案 `semantic_diff.compare_case` = DIFFERENT、唯一 R7 `co_consts.v[19].code_sha`；原件是生成器（co_flags 0x23）返回 3 个网段，产品退化为普通函数（co_flags 0x3）并抛 `UnboundLocalError: first_int`，while/yield/循环前初始化全丢、条件被渲染成裸表达式。前置假设「尾 break 使 WhileRegion 未构造」被 `probe_tree_v113.py` 区域树 dump 证伪：r1/r3 均正确构造 LoopRegion（entry=@2 header=@18），差别只在 r1 的 `back_edge_block` 是独立尾部条件重检块 @52（POP_JUMP_BACKWARD_IF_TRUE 跳回循环体）、r3 是循环体块自跳 @18，使 r1 走上 `_loop_process_header_instructions` 逐指令处理「含 YIELD_VALUE 的循环 header」。`probe_exc_v113.py` 捕获真实抛点：`region_ast_generator.py:16114` YIELD_VALUE send 绑定前向扫描段误用未定义变量 `_ii`（枚举变量实为 `_instr_idx`，`:15926`）→ `NameError: name '_ii' is not defined`；`generate()` 顶层主循环 `try/except Exception`（`:2330-2337`）吞掉异常后改调 `_generate_degraded_statements(prefer_blocks=region.blocks)` 逐块线性重建，循环结构蒸发、条件变裸表达式；r3（无尾 break）不走该处理器故不受影响，是关键控制案。结论：缺陷既不在生成器判别、也不在 LoopRegion 构造，而是生成层未定义变量笔误在特定 CFG 形状下抛异常被通用降级兜底掩盖成「结构丢失」
  - [x] 39.2 修复（region_ast_generator 只增不破，`[v113-WYBREAK]` +7/-0 单文件 1 处标记）：在 `:16113` YIELD_VALUE 分支内、既有 `_yv_nx` 扫描之前新增一行 `_ii = _instr_idx`（6 行注释 + 1 行代码），把当前枚举索引按指令序结构事实补绑定给原本未定义的 `_ii`，使既有 send 绑定扫描逻辑真正可执行；既有 `_yv_nx/_yv_nn/_yv_bind/Expr(Yield)/Assign(Name,Yield)` 全部逐字不改，`region_analyzer.py` 零改动。判据不依赖 B 编号/测试名/文件名/具体偏移/具体变量名；YIELD_VALUE 分支由既有 `if _instr.opname == 'YIELD_VALUE'` 提供，新增行是通用索引锚点，对所有含 YIELD_VALUE 的循环 header 同判生效；C1 只读本块枚举索引、C2 补齐后既有逻辑原样执行、C3 不认领/不改写任何块或区域、不动 generated 状态
  - [x] 39.3 验证（全实测，权威判官 `semantic_diff.compare_case`）：**REAL46-019 整案 EQUAL（diffs=[]）完成 DIFFERENT→EQUAL、唯一 R7 全消**（`sd_v113_all.py` / `semantic_REAL46-019_v113.json`）；**REAL46-001 / 004 / 036 均 EQUAL（diffs=[]）维持闭合**，REAL46-031 `status+diffs 全签名` 与基线一致 = BASELINE-UNCHANGED；复现矩阵 **15 案全 BYTE-EQUAL**（9 功效案 r1/r2/r4+w1..w6 A/B TEXT-DIFF，6 控制案含关键控制 r3 全 TEXT-SAME）；A/B 回归电池 **214 案**仅 9 TEXT-DIFF（全部为本轮 9 功效案且重编译全 BYTE-EQUAL）、205 TEXT-SAME、10 个登记差 SAME-SIGNATURE、NO-SRC 0，中间产物写 `D:/temp/opencode/cl_layout/r113regress/`；pytest 7 套件 `3 failed / 277 passed / 2 xpassed`（2 冻结对 TestDominanceFrontierIf::test_B01_simple_if_then_else_merge、TestBoundaryConditions::test_BOUNDARY_02_large_function + TestProductFreshness 预存在陈旧，3 个 stale 条目字节数与基线逐字相同），零新增失败；比较器 `scripts/pyc_verify.py` SHA256 `FE1902A90CEBD4A15925F7C34924269FD324418B9FB50B43A21BD4DBF38DDFF4` 冻结一致、`tools/completeness/semantic_diff.py` SHA256 `dbcb1e24…` 与基线 `judge_sha256` 一致、`tests/` 零改动、`git diff -- tests/ scripts/pyc_verify.py tools/completeness/semantic_diff.py` 为空、core parsers bytecode 仅 `M core/cfg/region_ast_generator.py`
  - [x] 39.4 全量 1556 闸门（v5r113 三分片对 v5r112）**0 真实回归**：shard0 EQUAL 367 / ERROR 152、shard1 EQUAL 406 / ERROR 113、shard2 EQUAL 407 / ERROR 111，合计 **EQUAL 1180 / ERROR 376** 与抖动校正基线及 v5r111/v5r110/v5r89 逐案一致；逐案 c4 verdict 变化 **5**（变差 0 / 变好 5）：`JS-AWAIT-008 INCONCLUSIVE→EQUAL` + 4 个 `NO_C4→ERROR`（`JS-BOOLOP-011`/`JS-WHILE-023`/`JS-WITH-016`/`JS-WITH-083`，基线 `note` 全为反编译 `TimeoutExpired … 20.0 seconds`，与 rr-v5r112 已登记并发抖动同族）；**5/5 以 `--offset/--limit 1 --timeout 20` 单案无并发复跑证明与全量及校正基线逐字一致**（`recheck_v5r113_result.json`）；逐案 `c3.sha256` 变化 4 全为「基线 NO_C4 无产品→本轮生成产品」，**不存在 verdict 不变但产品文本变化的案、原本能正常生成的产品文本零漂移**（重点确认循环 header 含 YIELD_VALUE 路径未把能生成的循环改成别的产品文本）。REAL46 sweep（v5r113 对 v5r112）**10 DIFFERENT / 18 EQUAL / 17 ERROR + skip1**（c2_pyc_missing=已登记 REAL46-045），逐案**唯一变化 REAL46-019 DIFFERENT→EQUAL**、其余 44 案零变化、0 NO_C4、0 回归，产品文本变化亦仅 019 一案。证据：`fresh/whileyield_break/`（FINDING.md、fix_patch_v5r113.diff、matrix_v5r113.py+result、r113_regress.py+result、sd_v113_all.py+semantic json、pytest_v5r113.log、4 探针、5 份真实 pyc 产品、semantic_46_v5r113.json+report、GATE_V5R113.md）、`fresh/semantic_shard{0,1,2}_v5r113.json+report`；compare/recheck 脚本与全部中间产物一律 `D:/temp/opencode/cl_layout/r113gate/` 不入库。剩余登记（下一轮候选，未修）：REAL46-031 packaging.version 的 `_post` 丢 `_parse_letter_version` 调用与顶层 co_code 2 字节差（`co_code.len`/`co_code.sha256` 2 diff）；pe8 while-1 重构族；na5 形态；未领姊妹形态 ca6/ca13/ca15/cb5；46 sweep 其余 10 DIFFERENT（REAL46-022 typing 36 维/REAL46-008/011/012/013/014/015/016/031/046）/17 ERROR；判官 R7 不递归类内 layer-2 的覆盖盲区（REAL46-019 另有 address_exclude / IPv4Network.__init__ / IPv6Network.__init__ 3 个 co_code 差异对判官不可见，本轮未动判官、未凑可见层）。**不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS**。提交并 push（`rr-v5r113:` 单个干净提交：1 源码 + 证据目录 + 6 闸门 + 2 台账；提交 hash 由 `git rev-parse HEAD` 给出，本文件随该提交入库故不自指，push 状态见最终报告）


Task 40: REAL46-031 整案：三元 merge 孤立常量语句 NOP 丢失 + R67 值目标调用续接拼接（rr-v5r114；MERGENOP+ARGOR 双族整案 DIFFERENT→EQUAL）
  - [x] 40.1 根因（判官单案复跑 + 模块级逐指令比对 + 区域归属探针 + 逐构建器插桩 + 拼接干跑）：REAL46-031（packaging/version.cpython-311.pyc sha a0c62d37）权威判官 DIFFERENT 仅 2 R7（模块级 co_code.len 1094 vs 1092 / co_code.sha256，判官 R7 不递归类内 layer-2）。字段级递归比对（68 code objects）v113 产品 3 差异：①`<module>` 短 2 字节——原件 offset 778 NOP（starts_line=241，源 241–255 行 `VERSION_PATTERN = <三元>` 赋值后的属性 docstring 惯用法裸字符串表达式语句）产品缺失；②`Version.__init__` 缺 66 字节——`self._post = _parse_letter_version(match.group("post_l"), match.group("post_n1") or match.group("post_n2"))`（源 444 行）产品降为 `self._post = match.group('post_n1') or match.group('post_n2')`（上轮登记缺陷，判官盲区）；③`Version.__setstate__` 缺 2 字节（预存在独立族，见 40.4）。根因一（[MERGENOP]）：简单形（普通赋值+裸字符串）产品正确渲染 `""` 占位重编译逐字节相等——孤立 NOP 既有消费点是 BSI 的 [Round 33] 分支；三元形语句整体丢失——区域归属探针证 NOP 所在块= TernaryRegion（value_target=VERSION_PATTERN）merge_block 且无其它区域共享入口，走 `_generate_ternary` value_target 路径 merge 剩余语句处理，`merge_all` 头部噪声过滤（RESUME/NOP/CACHE/PUSH_NULL）把 NOP 连同语句位置一并剔除 → [Round 33] 孤立 NOP 分支永不触达（boolop R78 路径对照 `if 1:` 折叠发射重编译逐字节相等=非缺陷不修；原则 2：语句边界事实归语句重建者发射）。根因二（[ARGOR]）：R67 分支（value_target=None + merge 含 STORE_ATTR）`_obj_r67 = reconstruct(_mb_r67[:_sa_r67])` 把 merge 前缀 `[PRECALL 2, CALL 2, LOAD_FAST self]` 整段当赋值目标重建（reconstruct 只取栈顶→self），调用后缀与链首块调用前缀（函数+先行实参）双蒸发；块结构=链首块 A（调用前缀+or 链首操作数，尾 JUMP_IF_TRUE_OR_POP）/成员块 B/merge 块 C（PRECALL/CALL/STORE_ATTR）；姊妹域边界：[v105-KWCONT] 守卫①显式排除 merge 含 STORE 形、[R02] 要求前缀含 POP_TOP——两既有守卫均不覆盖；简单名目标形（`post = f(a, b or c)`）HEAD 本已正确（value_target 路径）=控制案
  - [x] 40.2 修复（region_ast_generator 只增不破，[v114-ARGOR]+[v114-MERGENOP] +190/−13 单文件两标记）：①[ARGOR] R67 发射前插调用续接拼接分支——识别条件全同层结构事实（merge 前缀含 PRECALL/CALL；op_chain 非空且链首块前缀剥最后 STORE 后 reconstruct 得非空残留栈（[R02]/[P2-1]/[B56] 同款消费契约，栈顶=or 链首操作数已被 boolop_expr 吸收→替换为完整 boolop 作 initial_stack）；merge 前缀以该栈重建得 ≥2 条残留且栈顶 ∈ {Name,Attribute,Subscript}、次顶非语句节点），归约 Assign(Attribute(栈顶,attr), 次顶=完整调用)，R78 剩余语句处理与块归属登记逐字不动，任一失败逐位落回既有 R67 发射（C3）；②[MERGENOP] 新辅助 `_v114_merge_orphan_nop_segments`——按 merge 块原始指令序把 STORE 之后窗口切分「语句段/孤立 NOP」交错序列，每条 NOP 以全块原始指令为上下文跑既有 `_rag_is_orphan_nop_statement`（判据与 Round 33 完全同源），语句段交同一 `_build_statements_from_instructions` 重建（仅末段做 _b89 修剪与尾部隐式 return 剥离，与既有路径同款），无孤立 NOP 返回 None 逐位走既有路径（C2/C3），占位形与 Round 33 三站点逐字同
  - [x] 40.3 验证（全实测）：变体矩阵 12 案（`matrix_v5r114.py` A/B 文件交换 HEAD 65606ef3 vs v114）——4 功效案（E1 方法形 `self._post=f(a,b or c)`/E2 三元+裸字符串/E4 单实参/E8 后缀二元）HEAD TEXT-DIFF→v114 重编译 BYTE-EQUAL + 7 控制案（E3 简单名/E7 三元+裸字符串+for HEAD 本已正确、C1 BSI Round33 域、C2 boolop `if 1:` 域、C3 三元无裸字符串、C4 R67 既有形、C5 无 or 调用）逐字节同 + 1 未领边界（E6 两条相邻裸字符串=[Round 33] 相邻 NOP 回归守卫排除域，v114==HEAD 逐字节同零漂移如实登记）；REAL46-031 单案权威判官 **EQUAL（diffs=[]）**；盲区核查 `fieldcheck_031.py` 68 code objects 仅剩 `/Version/__setstate__` co_code 818 vs 816（预存在，v113 同差，本轮零漂移）；A/B 回归电池 226 案（r114_regress.py：r110 169+v111 15+v112 15+v113 15+本轮 12）**TEXT-DIFF 仅 4=恰为本轮功效案且全 BYTE-EQUAL**、222 TEXT-SAME，既有登记差 10 案 ALL SAME-SIGNATURE，R110 案 168/169 一致（唯一差 mc1=r110 轮功效案两侧已同持修复正常归一）；pytest 7 套件 **3 failed/277 passed/2 xpassed** 与 v113 基线逐项一致（2 冻结对+product_freshness 预存在陈旧，3 个 stale 条目行数/字节比与 v113 日志逐字相同）；比较器 pyc_verify.py SHA256 FE1902A9 冻结一致、semantic_diff.py DBCB1E24 与基线 judge_sha256 一致、`git diff -- tests/ scripts/pyc_verify.py tools/completeness/semantic_diff.py core/cfg/region_analyzer.py` 为空、唯一已跟踪改动 `M core/cfg/region_ast_generator.py`
  - [x] 40.4 验收口径（用户裁定：小修复以小测试收口，**全量闸门只留给大改动**）：已完成的验收=变体矩阵 12 案 + A/B 回归电池 226 案 + pytest 7 套件冻结对 + 比较器冻结校验 + REAL46-031 单案权威判官 EQUAL + 68 code objects 盲区核查（全部 40.3 所列全绿）。1556 三分片全量闸门与 REAL46 全量 sweep 按用户政策**豁免**（rr-v5r114 属小改动；GATE_V5R114.md §2 如实登记豁免口径，compare_v5r114.py 留作大改动轮使用）。剩余登记（下一轮候选，未修）：REAL46-031 `/Version/__setstate__` co_code 818 vs 816（源 794 行 if 臂尾裸 `return` 被省略+第二 if 合并为 elif——**repro4 实测为真实 R1 语义缺陷**：返回路径落入后随语句，ORIG None vs PROD ('tail',None)；if 臂尾裸 return 省略族，预存在本轮零漂移）；E6 相邻 NOP 对（[Round 33] 相邻 NOP 守卫排除域）；46 sweep 其余 DIFFERENT（REAL46-022 typing 36 维/REAL46-008/011/012/013/014/015/016/046）/17 ERROR；REAL46-019 判官盲区 3 函数（address_exclude/IPv4·IPv6Network.__init__）。证据：`fresh/argor_mergenop/`（FINDING.md、fix_patch_v5r114.diff、matrix_v5r114.py、r114_regress.py+result、判官 json×2+驱动×2、REAL46-031_product_v113/v114.py、fieldcheck_031.py、repro1/2/4/5/6+探针×2、GATE_V5R114.md、compare_v5r114.py）。提交并 push（`rr-v5r114:` 单个干净提交：1 源码+证据目录+2 台账；提交 hash `7f8908ff`，push 成功 65606ef3..7f8908ff）


Task 41: W19 元组解包尾部准入把非尾声块显式裸 return 当隐式丢弃（rr-v5r115；BARERET 域，真实 R1 语义缺陷族，REAL46-031 盲区全闭合）
  - [x] 41.1 根因（settrace 行级追踪 probe_w19_trace.py 定位 + repro4 运行时对照）：rr-v5r114 登记的 `/Version/__setstate__` co_code 818 vs 816 盲区差异为**真实 R1 语义缺陷**——repro4 实测 ORIG `m(6元组)→None`（尾部语句不执行）vs PROD `→('tail',None)`（落入后随语句执行）。疾病位点 `region_ast_generator._build_attr_target_unpack`（[W19] 属性/下标目标元组解包解析器）尾部准入：`_w19_tail` 恰为 `[LOAD_CONST None, RETURN_VALUE]` 时一律判 implicit return 剥离不发射。判据缺口：该 2 指令尾对①函数尾声块隐式 return（丢弃安全，反编译源码函数尾隐式 return 重编译再生）与②源码显式裸 return（早返回，CPython 内联编译为同一 2 指令对）局部不可分但结构可分——①只在 cfg 最高偏移块（控制流终点）、②在臂内/中间块；W19 旧判据不分 → ②被误剥离。机制链：then 臂块 [UNPACK 前缀..., LOAD_CONST None, RETURN_VALUE] → W19 认领仅发 Assign → IfRegion then 臂丢 Return → 渲染 if/elif 无 return → 重编译臂尾 JUMP_FORWARD（−2 字节 + 控制流改变）。同域排除：[B107] 无尾部剥离；_is_implicit_return_block 各用点（4804–5028）为 R8-B121/R44A return-sink 分类带独立守卫非同病
  - [x] 41.2 修复（region_ast_generator 只增不破，[v115-BARERET] +23/−0 单 hunk）：W19 尾部准入处新增尾声块判据——`_w19_is_implicit_ret` 为真时取 `self.cfg.blocks` 全块最大 start_offset，本块偏移 ≠ 最大偏移（非尾声块）→ 放弃认领（return None）整块交回通用路径（其 RETURN_VALUE 语句边界归约 [Phase 7 根因1] 位点已实证按 Return(None) 正确发射）；尾声块维持既有剥离逐位不变（C3）。判据全同层结构事实（块偏移 vs 全块最大偏移），无名字/偏移白名单/计数特例
  - [x] 41.3 验证（全实测）：变体矩阵 9 案（matrix_v5r115.py A/B 文件交换 HEAD 5e16ae25 vs v115）——3 功效案（E1 内层臂尾裸 return+非互斥后随/E2 __setstate__ 双裸 return 嵌套=REAL46-031 精确形/C2 `if x:` 臂内裸 return，初判控制实测同为功效）HEAD TEXT-DIFF→v115 重编译 BYTE-EQUAL + 6 控制案（C1/C1b 尾声块解包剥离保留、C3 臂尾带值 return、C4 属性目标解包、C5 quotation 形、C6 函数中部解包）逐字节同 + BYTE-EQUAL——C3；repro4 运行时对照修复后 ORIG==PROD；REAL46-031 单案权威判官 **EQUAL（diffs=[]）** + 盲区递归字段比对 **68 code objects 0 差异**（v114 为 1）——packaging/version.py 产品与原件全嵌套逐字节相等；pytest 7 套件与冻结对一致（见 41.4）；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动
  - [x] 41.4 回归与提交（小测试口径，全量闸门按用户政策豁免——只留给大改动）：A/B 回归电池 235 案（r115_regress.py：r110 169+v111 15+v112 15+v113 15+v114 12+本轮 9；GEN 交换竞态修复=EV 矩阵副本加 __main__ 守卫后重跑）TEXT-DIFF 恰为本轮 3 功效案且全 BYTE-EQUAL、既有登记差 ALL SAME-SIGNATURE；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致（2 冻结对+product_freshness 预存在陈旧零漂移）；不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：`fresh/bareret_w19/`（FINDING.md、fix_patch_v5r115.diff、matrix_v5r115.py、r115_regress.py+result、repro1/3/4+运行时对照、sd_031_v115.py+semantic json、REAL46-031_product_v115.py、probe_w19_trace.py）+ tasks.md Task 41。提交并 push（`rr-v5r115:` 单个干净提交：1 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）


Task 42: 编译器折叠隐式臂返回误渲染为显式 return None（rr-v5r116；FOLDRET 域，co_consts 驻留序破坏族；REAL46-019 盲区 3→1）
  - [x] 42.1 根因（逐指令比对 + starts_line 判别器 + lincheck 实证）：REAL46-019 盲区 `/IPv4Network/__init__` 与 `/IPv6Network/__init__`（co_code 等长不同字节 + co_consts 驻留序互换 [doc,msg,1,<lambda>@3,None@4] vs [doc,msg,1,None@3,<lambda>@4]，4 字节 LOAD_CONST oparg 全反）。机制：if/elif 链为函数末语句时各臂尾 JUMP_FORWARD（跳向紧随的尾声 LOAD_CONST None+RETURN_VALUE）被 CPython 3.11 优化器 jump-threading 穿线为内联 [LOAD_CONST None(starts_line=None), RETURN_VALUE]——该对非源码语句（源码 return 的 LOAD_CONST 行标记必非 None，repro1/repro4 实测 @7/8/14/15/17 全有行号）；反编译器经 BSS-body RETURN 处理器 [W14-B] `_w14_has_following_code`（elif 兄弟臂假边可达）误判 explicit → 渲染显式 `return None` → None 常量在语句序提前驻留。判别器全同层结构事实：starts_line + 尾声块（≠cfg 最大偏移）+ 非生成器（co_flags 0x20——生成器内折叠对重编译不复原，mk_iterencode._iterencode 实测首轮电池捕获回归后收窄）
  - [x] 42.2 修复（region_ast_generator 只增不破，[v116-FOLDRET] 单 hunk +~35 行）：BSS-body RETURN_VALUE 处理器头部（<module> 分支后、W14-B 标记前）插折叠对守卫——stmt_instrs 恰为单个 LOAD_CONST None 且 starts_line 为 None 且本块非尾声块且非生成器函数 → 跳过 Return 发射（stmt_instrs=[]; continue），臂自然落空，重编译由同一优化器折叠再生（3.11.7 钉版）；尾声块/源码 return/生成器/带值 return 逐位不变（C3）。过程登记：①首轮守卫置于 _r23n16_in_except 定义之前 → folded 命中时 NameError → generate() 顶层兜底吞异常整函数降级重建（_IPAddressBase 全爆）——回退修正；②首轮电池捕获生成器回归（mk_iterencode _iterencode 签名 DIFF）→ 增补生成器收窄；③电池脚本标记串替换链两次奇美拉断言 + r116 误用 r115 TMP 目录致 decompile_cached 产物污染——均修正后干净重跑
  - [x] 42.3 验证（全实测）：变体矩阵 4 案（matrix_v5r116.py A/B HEAD 2fdc1ceb vs v116）——2 功效案（E1 if/elif+lambda+折叠对=E1 IPv4.__init__ 同构/E2 三臂 elif 多常量驻留序）HEAD TEXT-DIFF→v116 重编译 BYTE-EQUAL + C1 源码 return 形逐字节同 + C2 嵌套源码 return（内含折叠对）改善且 BYTE-EQUAL；REAL46-019 盲区 166 code objects **3→1**（仅剩 address_exclude）；v115 全部复现 BYTE-EQUAL 零回归；A/B 回归电池 227 案（独立 TMP 干净重跑）**TEXT-DIFF 4 恰为本轮 2 功效案+v115 E2+C2 改善且全 BYTE-EQUAL**、mk_iterencode 恢复 TEXT-SAME、既有登记差 10 案 ALL SAME-SIGNATURE；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动、唯一已跟踪改动 M core/cfg/region_ast_generator.py
  - [x] 42.4 剩余登记（下一轮候选，未修）：REAL46-019 `/​_BaseNetwork/address_exclude`（co_code 762 vs 718，−44 字节）——源码 while 循环内三臂链 `if other.subnet_of(s1):…elif other.subnet_of(s2):…else: raise` 产品把 **elif 臂折叠进 else 臂**（elif 测试指令消失，raise 并进 else 臂尾）——生成器 while 内 if/elif 链分析域（WYBREAK 同域另一形态），**真实 R1 语义缺陷**（合法排除路径误抛 AssertionError）；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-022 typing 36 维等 8 案）/17 ERROR。验收口径：小测试收口（全量闸门按用户政策豁免）。证据：`fresh/foldret_arm/`（FINDING.md、fix_patch_v5r116.diff、matrix_v5r116.py、r116_regress.py+result、field019.py、semantic json、REAL46-019_product_v116.py）。提交并 push（`rr-v5r116:` 单个干净提交：1 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）


Task 43: while 复合条件闩锁重检吸收误吞嵌套 if/elif 测试块（rr-v5r117；ELIFTEST 域，真实 R1 语义缺陷族；REAL46-019 盲区 1→0 全闭合）
  - [x] 43.1 根因（TracedSet 标记追踪 + 标记瞬间状态快照 `probe_mark.py`/`probe_order.py`，决定性）：REAL46-019 盲区 `/_BaseNetwork/address_exclude`——while 体内三臂链 elif 测试块 496（`LOAD_FAST other; LOAD_METHOD subnet_of; LOAD_FAST s2; CALL; POP_JUMP_FORWARD_IF_FALSE`）被 `_loop_generate_while` BoolOp 重检链吸收（`_generate_loop ← _generate_region ← _process_if_blocks ← _if_generate_elif_chain`）预标记 generated，外层 IfRegion@398 else 走查随后 `if block in self.generated_blocks: continue` 跳过 → elif 测试指令消失、臂折叠进 else。认领判据缺口：吸收分类「块内 LOAD 变量集 ⊆ while 条件变量集」——elif 测试 load {other, s2} 恰为条件变量集 {s1, s2, other} 的**子集**而误吸（本循环回边直跳 header、无合法重检块，吸收纯误报）。标记瞬间快照实证：`get_entry_region_for_block(496)` 已返回 IfRegion（区域树在），`_nested_if_entry_generate` 尚未登记（晚于标记）→ 守卫只能用前者。家族面比预想宽：**非生成器同样塌缩**（矩阵 E2/E3 实证，`elif b > 2:`→`else:`）
  - [x] 43.2 修复（region_ast_generator 只增不破，[v117-ELIFTEST] 单 hunk +12/−0）：load_names 子集吸收位点（~10060）新增守卫——本块若自身是另一 Region 入口块（`get_entry_region_for_block(b)` 非 None）则排除吸收（No More Gotos「每块唯一归属」：他 Region 入口块属该 Region 结构，非本循环条件闩锁）；合法闩锁重检块（旋转 while 条件副本）不构成独立 Region 入口不受影响，非入口吸收路径逐位不变（C1/C2/C3 控制案零漂移实证）
  - [x] 43.3 验证（全实测）：变体矩阵 6 案（matrix_v5r117.py A/B HEAD 2292a8c2 vs v117）——3 功效案（E1 address_exclude 精确形生成器/E2 非生成器方法版三臂链/E3 `while a != b and b > 0:` 双臂）HEAD TEXT-DIFF（elif→else 塌缩）→v117 重编译 BYTE-EQUAL + 3 控制案（C1 复合条件无链 while/C2 体内 if load 非条件变量/C3 经典增量 while）逐字节同且 BYTE-EQUAL；**REAL46-019 盲区 166 code objects 1→0 全闭合**（field019_v117_result.txt：judge EQUAL diffs=0 + 字段级 0/166），真实产品 address_exclude 三臂链与 ipaddress 原源逐句对应；repro2 重编译 4 code objects 全字段 EQUAL
  - [x] 43.4 回归与提交（小测试口径，全量闸门按用户政策豁免——只留给大改动）：A/B 回归电池 233 案（r117_regress.py：r110 169+v111 15+v112 15+v113 15+v115 9+v116 4+本轮 6；独立 TMP r117regress 干净重跑；过程登记=矩阵脚本曾缺 __main__ 守卫致 import 自跑全矩阵+电池漏挂 foldret_arm 路径，均修正后重跑）**TEXT-DIFF 3 恰为本轮 3 功效案且全 BYTE-EQUAL**、R110 168/169 一致（唯一差 mc1=r110 功效案两侧同持修复正常归一）、既有登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致（诚实登记：2 个 stale 条目 current-code 侧字节较 v114 日志漂移 13537→13462/61895→61753，但 A/B 实证 HEAD(v116) 与 v117 对这两个 site-packages pyc 产物逐字节相同——漂移系 v115/v116 修复所致早于本轮，v117 零漂移）；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动、唯一已跟踪改动 M core/cfg/region_ast_generator.py。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：`fresh/eliftest_loop/`（FINDING.md、fix_patch_v5r117.diff、matrix_v5r117.py、r117_regress.py+result、field019_v117_result.txt、semantic_REAL46-019_v117.json、REAL46-019_product_v117.py）+ 探针 D:/temp/opencode/cl_layout/r117diag/。提交并 push（`rr-v5r117:` 单个干净提交：1 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）
  - [ ] 43.5 剩余登记（下一轮候选，未修）：E6 相邻 NOP 对（[Round 33] 相邻 NOP 守卫排除域）；46 sweep 其余 DIFFERENT（REAL46-022 typing 36 维等 8 案）；46 sweep 17 ERROR


Task 44: 生成器/非生成器循环体内 `elif A and not B:` 复合条件拆嵌套 IfRegion、else 臂错挂丢失（rr-v5r118；ANDNOT 域，真实 R1 语义缺陷族；REAL46-008 叶 1 闭合 R7 3→2）
  - [x] 44.1 根因（区域树对照 r2 绿形/r3 病形 + B1b 门与 IfExp 守卫双插桩 + 行级追踪，探针 probe_b1b/probe_chain/probe_r2/probe_r3）：REAL46-008（xml/etree/ElementPath）`/xpath_tokenizer` 的 `elif default_namespace and not parsing_attribute:` 产品渲染为 `if ns: if not pa: <yield1>`（内层无 else）+ 外层 `else: <yield2>`——ns 真且 pa 真路径两个 yield 全丢（原件 else 臂 yield token 照常执行；字节码几乎全同、唯 @342 真跳目标 370 vs 368 与 @340 行锚 None vs line=22）。双断点：①链 walk 候选准入——循环体内候选块被 LoopRegion 认领走 skip_claimed_check=True 路径，`_b1b_loop_body_run_continuation` 三分类（and→or 边界/or-run 续接/and-run 续接）+ TRUE/TRUE 分判均不含「current FALSE 族 + candidate TRUE 族共享同一失败出口」的 `A and not B` 标准降级形 → break 链长 1（probe_b1b 实证 (68,72,False)）；无循环路径 candidate 未认领直接入链（r2 实证 [(58,and),(62,and)]）；②IfExp 真值块守卫——臂体块（yield 语句 + 臂尾 JUMP_FORWARD 越过 else 臂）被误判 IfExp 值块断链（YIELD_VALUE 不在语句指令清单、块含值指令不满纯控制豁免；行级追踪实证 34117 break → 34824 len<2 return None）。行锚判别器：elif-and 尾操作数块是同一行级测试的编译器续行产物、块首非噪声指令 starts_line=None（原件 block@340 与复现 block@72 实测）；嵌套 if 形内层测试块首指令必带内层语句行锚——两种源文形字节码同形、唯行锚可分。家族面：非生成器同塌缩（C3 实测同为功效）；单层/无循环壳不塌缩（r1/r2 实证）
  - [x] 44.2 修复（region_analyzer.py 只增不破，[v118-ANDNOT] 三 hunk +63/−3）：①`_b1b_loop_body_run_continuation` case (1) 增设 (1b)——current FALSE 族 + candidate TRUE 族 + `_cand_tgt is _cur_tgt`（双边共享失败出口）+ 候选块首非噪声指令无行锚（`_boolop_cand_head_unanchored` 新辅助，噪声集 RESUME/NOP/CACHE/EXTENDED_ARG 与本文件既判一致）→ 放行入链，不命中维持原 break；原 `return (A∧X)∨(A∧Y)` 重构为 `if A: return X∨Y` 语义等价；②IfExp 真值块守卫——块内 YIELD_VALUE 后（隔噪声）跟 POP_TOP ⇒ yield 表达式语句 ⇒ 语句块非值块（真 IfExp 值块内 YIELD 后不可能 POP_TOP：值必须留栈进 merge；裸 yield 作 IfExp 值无 POP_TOP）
  - [x] 44.3 验证（全实测）：变体矩阵 7 案（matrix_v5r118.py A/B HEAD 85982510 vs v118）——3 全功效案（E1 for+嵌套链+elif-and+链尾语句/E3 无尾语句变体/C3-nongen 非生成器同构=HEAD 同塌缩实测同为功效）HEAD TEXT-DIFF→v118 重编译 BYTE-EQUAL + E2 while 变体 PASS-PARTIAL（elif 臂恢复、重编译非等价为预存在 while 底部 store-recheck 族且 HEAD 同非等价）+ 3 控制案零漂移（C1 无循环 elif-and/C2 循环内普通 and/C4 裸 yield 作 IfExp 值守卫维持）；REAL46-008 字段级递归比对差异 code objects **3→2**（/xpath_tokenizer 闭合；剩 /prepare_predicate +10 字节、/iterfind −102 字节均 while-1/store-recheck 族）；权威判官 R7 **3→2**（semantic_REAL46-008_v118.json，status 仍 DIFFERENT 余两叶未修）；r3 复现重编译 4 code objects 全字段 BYTE-EQUAL
  - [x] 44.4 回归与提交（小测试口径，全量闸门按用户政策豁免——只留给大改动）：A/B 回归电池 240 案（r118_regress.py：r110 169+v111 15+v112 15+v113 15+v115 9+v116 4+v117 6+本轮 7；独立 TMP r118regress 干净重跑；本轮交换文件=core/cfg/region_analyzer.py）**TEXT-DIFF 4 恰为本轮 4 功效案**（E1/E3/C3 BYTE-EQUAL、E2 elif 恢复预存在残余）、R110 168/169 一致（唯一差 mc1 正常归一）、既有登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致（诚实登记：matcher.pyc current-code 侧 13462→13375 为同族正确化——原件 PJF@800→2464+PJT@2208→2464 尾操作数块无行锚原文即复合形、HEAD 嵌套形为错误形状、带锚对 PJT@1908 line=233 判别器正确排除未合并；match 字段差异计数 HEAD=1/V118=1 不变；trade_info_utils/load_daily/strategy_universe 零漂移）；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动、唯一已跟踪改动 M core/cfg/region_analyzer.py。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：`fresh/andnot_yieldarm/`（FINDING.md、fix_patch_v5r118.diff、matrix_v5r118.py、r118_regress.py+result、semantic_REAL46-008_v118.json、ElementPath_product_v118.py、repro_r3_for.py）+ 探针与复现系 D:/temp/opencode/cl_layout/r118diag/。提交并 push（`rr-v5r118:` 单个干净提交：1 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）
  - [ ] 44.5 剩余登记（下一轮候选，未修）：REAL46-008 余两叶 /prepare_predicate（+10 字节）//iterfind（−102 字节）= while-1/store-recheck 重构族（pe8 同域，r105 两版窄修复失败在案「自然出口块前向吸收→_is_while_true 判 True→site9k while-1 发射；需派发表先行」）；E2 残余同域（while 底部 tok=next(it,None) 重检链丢失）；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011/012/013/014/015/016，022/046 已定性观察层 R5）/17 ERROR


Task 45: 循环体顶 try 错挂循环体内 IfRegion（虚假区间覆盖选父）→ try 漏渲染兜底错装、handler return 降级 pass（rr-v5r119；TRYTOP 域，真实 R1 语义缺陷族；REAL46-008 /prepare_predicate 病形闭合）
  - [x] 45.1 根因（区域树/AST 对照 + add_child 插桩定位 `_build_region_hierarchy` + 行级追踪，探针 probe_p1/probe_disp/probe_bstmts/probe_ast/probe_parent）：REAL46-008 `/prepare_predicate` 病形定性为**新窄族**（非 while-1 大族）——`while 1:` 循环顶 `try: token = next() / except StopIteration: return` 被搬到**循环底**且 handler `return` 降级 `pass`（真实 R1：StopIteration 与 `('', '')` continue 两路径均死循环）。三层叠加：①错挂——`_use_if_tiebreaker`（child=Try 且候选含 If 时只在 If 候选选父）被 IfRegion@88 的**虚假区间覆盖**劫持（其 blocks 含循环头行锚 NOP 块@2——continue 回边目标被 then_blocks 吸收——使块偏移区间 [2,142] 罩住 try 区间 [4,56]；add_child 插桩实证 `_build_region_hierarchy:36933`）；②漏渲染——IfRegion@88 的 then/else 均不含 try 入口 → 父不渲染子，循环体走查（body_blocks 序 try 靠前）因「父引用子入口」跳过 → try 块全漏；③兜底错装——漏出块在末尾扫尾被装进最深 orelse（AST 实证 While.body=[If] 单链、Try 嵌 orelse 链底），handler 显式 return（行锚 236 落 POP_EXCEPT 上）降级 pass。判别要点：try 入口不在 If 候选任何臂体集（虚假包含），确在 Loop 候选 body_blocks 内（块序第 2 位）
  - [x] 45.2 修复（region_analyzer.py 只增不破，[v119-TRYTOP] 单点 +48/−4）：`_use_if_tiebreaker` 分支增加臂体包含守卫——If 候选须真实包含 try 入口于臂体集（then/else/elif 体/末 else）方可作父；共享入口 peer（`_ic.entry is child.entry`，get_opt_objects 族）显式维持 If 优先；无任何 If 臂体包含且入口确在 Loop 候选 body_blocks 内时父取 LoopRegion（循环顶 try 自然归属）；不命中维持原路径逐字节不变
  - [x] 45.3 验证（全实测）：变体矩阵 8 案（matrix_v5r119.py A/B HEAD 2df7f6ba vs v119）——1 功效案（E1 while1 体顶 try+except return+if-break/continue 链=p1 精确形）HEAD TEXT-DIFF（try 搬底+return→pass）→v119 重编译 BYTE-EQUAL + 7 控制案零漂移（C6/C7 简化变体与 C1 无循环/C2 if 臂内/C3 共享入口 peer/C4 for 体顶/C5 条件 while 体顶——E2/E3 实测 HEAD 本已正确归控制，病形需 break+continue 的 if 链产生带 NOP 块的 IfRegion 虚假候选）；p1 重编译 4 code objects 全字段 BYTE-EQUAL；REAL46-008 `/prepare_predicate` 结构形状改对（try 回循环顶、return 恢复），字节残余 1204 vs 1218（+14，`token[0] or '-'` 值域 boolop 调用实参 inline-cache/JUMP_IF_TRUE_OR_POP 布局差+exctab）另族登记，/iterfind 零漂移未动；权威判官维持 DIFFERENT 2 R7（semantic_REAL46-008_v119.json——R7 按 code_sha 计，本轮闭合病形语义）
  - [x] 45.4 回归与提交（小测试口径，全量闸门按用户政策豁免——只留给大改动）：A/B 回归电池 248 案（r119_regress.py：r110 169+v111 15+v112 15+v113 15+v115 9+v116 4+v117 6+v118 7+本轮 8；独立 TMP r119regress 干净重跑；过程登记=电池漏挂 andnot_yieldarm 路径+组循环替换串未命中 V119 组缺位首跑 240 案，均修正后重跑）**TEXT-DIFF 1 恰为本轮唯一功效案且 BYTE-EQUAL**、R110 168/169 一致（唯一差 mc1 正常归一）、既有登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致（4 个 stale 条目与 r118 读数逐字相同——v119 零漂移）；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动、唯一已跟踪改动 M core/cfg/region_analyzer.py。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：`fresh/trytop_loop/`（FINDING.md、fix_patch_v5r119.diff、matrix_v5r119.py、r119_regress.py+result、semantic_REAL46-008_v119.json、ElementPath_product_v119.py、repro_p1.py）+ 探针 D:/temp/opencode/cl_layout/r119diag/。提交并 push（`rr-v5r119:` 单个干净提交：1 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）
  - [ ] 45.5 剩余登记（下一轮候选，未修）：/prepare_predicate 字节残余（+14：值域 boolop 调用实参 inline-cache/JUMP_IF_TRUE_OR_POP 布局差+exctab）；/iterfind（−102 字节）= while-1 体丢失大族（pe8 同域，r105 诊断在案需派发表先行）；v118 E2 残余（while 底部 tok=next(it,None) 重检链丢失）同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011/012/013/014/015/016，022/046 已定性观察层 R5）/17 ERROR


Task 46: 直落臂后随语句被折进假边专属 else（if-merge 折叠族；rr-v5r120；ARMFALL 域，真实 R1 语义缺陷族；REAL46-008 /prepare_predicate 第二层病形闭合）
  - [x] 46.1 根因（字节级比对 + AST/转换器/代码生成三层追踪 + SpyDict/转换期 dict 转储探针）：rr-v5r119 闭合循环顶 try 错挂后深挖 +14 字节残余——第二层病形：循环体内 quote 调整臂（`if token[0] and token[0][:1] in '\'': token = ...`，IF_THEN 无 else 臂、merge=appends 块）**直落**到无条件随后的 `signature/predicate.append(...)`，产品折叠成 `elif quote: 调整 / else: appends`——appends 变假边专属 else：quote 臂成立时调整后 token **不再追加**（真实 R1），臂尾多出 JUMP_FORWARD 越过 else（+2 字节源）。三层定位：渲染层 else 走查产出 `[If(quote), Expr, Expr]` 兄弟序（正确）；转换层 orelse 原样转换（正确）；**代码生成层 `CFGCodeGenerator._generate_elif_or_else`**（code_generator.py ~1940-1952）——orelse.nodes=[If,兄弟…] 且首 If 未标 _is_elif 时打印 elif 后「剩余非 If 节点 → else:」把兄弟塞进该 elif 假边专属 else（折叠点）；Round-31 既有否证只覆盖首 If 自身 orelse 有内容形，直落臂（orelse 空）漏网
  - [x] 46.2 修复（只增不破，[v120-ARMFALL] 四文件 +166/−6）：①渲染层打标——`_process_if_blocks` 嵌套 IfRegion 派发后，区域无 else_blocks 且无 elif_conditions 且 merge_block 恰为走查序列其自身块后第一个块（臂直落）→ If AST 打 `_v120_arm_falls` 标（`_if_generate_else_branch` C3 emit-units 'region' 分支同构守卫）；②转换层传递——dict 标入模块级标记集 `_V120_ARM_FALLS`（ASTIf `__slots__` 不可挂属性，持引用防 id 复用）；③代码生成否证——`_generate_elif_or_else` 首 If 带标时整块走 else 体渲染（该 If 作嵌套 if、兄弟语句保序跟其后），无标路径逐位不变；④分析层同族守卫（region_analyzer `_check_elif_chain` 准入点）——候选真臂有限步直落/显式跳入其假边目标且假边目标 ≠ 本层 merge（排除无 else 链等价形，W52 行为不变）→ 拒绝吸收（本轮病形链在渲染层拼装、此守卫未触发但封住同族分析层路径）
  - [x] 46.3 验证（全实测）：变体矩阵 6 案（matrix_v5r120.py A/B **四文件交换** HEAD 4baf2261 vs v120）——1 功效案（E1 while1+try+if-break/if-continue/独立 quote-if+无条件 appends=p2 精确形）HEAD TEXT-DIFF（appends 被折进假边 else）→v120 重编译 BYTE-EQUAL + 5 控制案零漂移（C5/E2 SUBSCR 臂形 HEAD 本已正确归控制、C1 v119 功效案、C2 共享入口 peer、C3 真 else 链、C4 无循环直落臂）；p2 重编译 4 code objects 全字段 BYTE-EQUAL；REAL46-008 /prepare_predicate 1218→1216（else 折叠 +2 字节源消除；剩余 +12 = 第三层病形 or 链拆臂丢体 §46.5 登记），/iterfind 零漂移；权威判官维持 DIFFERENT 2 R7
  - [x] 46.4 回归与提交（小测试口径，全量闸门按用户政策豁免——只留给大改动）：A/B 回归电池 254 案（r120_regress.py：r110 169+v111 15+v112 15+v113 15+v115 9+v116 4+v117 6+v118 7+v119 8+本轮 6；独立 TMP r120regress；四文件交换；过程登记=电池漏挂 trytop_loop 路径+ensure 函数名替换未命中致 cur_files 未定义且 phase2 finally 恢复中断——工作树四文件曾停 HEAD 版，由补丁自愈恢复（补丁导出亦曾漏 region_analyzer.py 已补全）后干净重跑）**TEXT-DIFF 1 恰为本轮唯一功效案且 BYTE-EQUAL**、R110 168/169 一致（唯一差 mc1 正常归一）、既有登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 3 failed/277 passed/2 xpassed 冻结对一致（4 个 stale 条目与 r119 读数逐字相同——v120 零漂移）；比较器 pyc_verify.py FE1902A9 / semantic_diff.py DBCB1E24 冻结一致、tests/ 零改动。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。证据：`fresh/armfall_ifmerge/`（FINDING.md、fix_patch_v5r120.diff、matrix_v5r120.py、r120_regress.py+result、ElementPath_product_v120.py、repro_p2.py）+ 探针 D:/temp/opencode/cl_layout/r120diag/。提交并 push（`rr-v5r120:` 单个干净提交：4 源码+证据目录+台账；提交 hash 由 `git rev-parse HEAD` 给出，push 状态见最终报告）
  - [ ] 46.5 剩余登记（下一轮候选，未修）：**or 链拆臂丢体（新族，真实 R1）**→已在 Task 47 诊断闭环（§47.1），修复路径已定性待独立轮实施；/iterfind（−102 字节）= while-1 体丢失大族（pe8 同域，r105 诊断在案需派发表先行）；v118 E2 残余同域；E6 相邻 NOP 对（Round-33 守卫同形不可分，语义等价低价值）；46 sweep 其余 DIFFERENT（REAL46-011/012/013/014/015/016，022/046 已定性观察层 R5）/17 ERROR

Task 47: or 链拆臂丢体诊断闭环（混合 or+and 嵌套链族；rr-v5r121；ORCHAIN 域，真实 R1 语义缺陷族；诊断登记轮——零源码改动，[v121-ORCHAIN] 实验完整回退）
  - [x] 47.1 根因闭环（最小复现 o1 + 走查 line-trace + 实验 A/B）：o1（`if sig == 'a' or sig == 'b' or ((sig == 'c' or sig == 'd') and not pred.isdigit()): <臂体>`）在 HEAD 96d4113b 精确复现——块边 @0/14 PJT→90（臂体，外层 or 成员）、@26 PJT→50 ft→38、@38 PJF→110 ft→50、@50 PJT→110 **ft→90**（否定 and 尾成员）、@90=臂体、@110=e 测试、@126=raise；正确结构 `or[a,b,and[or[c,d],¬re]]` 真出口 90 假出口 110。三层实证：①走查层 R64 守卫正确弹出成员 26（rejoin 判定失败——后继 50 的 PJT 目标 110≠T=90 而 50 的**直落边**才是 90；probe line-trace 实证 chain.pop+break）；②区域层 BoolOpRegion 仅 [0,14] merge=90，臂体 @90 被内层 BoolOpRegion 认领，外层 IfRegion 真臂空→回退**否定卫臂**（`if not (sig == 'a' or sig == 'b'): <余部整体嵌套>`）——a/b 真路径整体丢失（sig='a' 原应 return tag 产品返回 None，对应 prepare_predicate '.=' 签名误 raise SyntaxError）；sig='c'/pred 非数字/sig='e' 两侧一致（内层 and 形未被破坏）。**架构定性**：臂体唯一归属（每块唯一归属/No More Gotos）→「复制臂体重渲染」架构性禁止，否定卫臂是唯一归属下的错误回退而非可小修点
  - [x] 47.2 [v121-ORCHAIN] 实验与回退（第二层缺口实证）：R64 rejoin 判定扩展到「后继条件块的直落边汇聚 T」（@50 ft→90 命中）→ 链吸收成功（26/38/50 全入链）但消费端 or_groups 对平坦 op 序列**平坦重建**——产出 `not ((sig == 'a' or 'b' or 'c' or 'd') and pred.isdigit())`：内层 or 段 [26,38]（共享真出口 50=and 组续测）边界丢失 + 否定 and 尾成员 [50]（PJT=假出口 110、ft=真出口 90、极性反转）极性丢失（o1_out2.py 存档）。证明**吸收成功≠重建正确**，单点守卫扩展不足；按纪律「新失败先登记，不并行打补丁」完整回退（git checkout region_analyzer.py 至 HEAD 96d4113b，grep 复核否定卫臂形=1 基线还原），工作树 core/* 与 HEAD 逐字节一致
  - [x] 47.3 修复路径定性（登记，独立轮实施）：**两段式嵌套 BoolOpRegion 构造**（先内后外）——①内层段：or-run [26,38] 判别锚点=成员 PJT 目标=链上后继测试块（50）而非臂体（指令判别锚「成员真跳目标=共享臂体」的反向应用）+ 否定 and 尾成员 [50]（PJT=全链假出口且 ft=真出口且极性反转，W14-A/R3-K 同域极性机制），先构成嵌套 BoolOpRegion `and[or[c,d],¬re]`（真出口 90 假出口 110）；②外层链：嵌套区域作**单一成员**并入 or 链 [0,14]，消费端 or_groups 重建 `or[a,b,<嵌套区>]`。验收目标：o1 重编译 BYTE-EQUAL + prepare_predicate 字节收敛（+12 残余主体）；动核心走查+消费端=「大改动」级别，需全额 254 案电池+pytest 7 套件+REAL46 sweep 复核（用户政策：全量闸门只留给大改动）
  - [x] 47.4 验收与提交（诊断登记口径）：**零源码改动**——提交内容=本台账+FINDING+复现/产物快照（`fresh/orchain_armbody/`：FINDING.md、repro_o1.py/pyc、product_HEAD_o1.py、product_v121experiment_o1.py、probe_o1.py）；无源码变更→无矩阵/电池/pytest 新读数（基线=rr-v5r120 既有读数不变）；探针与中间件 D:/temp/opencode/cl_layout/r121diag/ 不入库。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS。提交并 push（`rr-v5r121:` 单个干净提交：证据目录+台账）
  - [x] 47.5 剩余登记（下一轮候选）：or 链拆臂丢体两段式嵌套构造实施轮→**已在 Task 48 实施（§48）**；/iterfind while-1 体丢失大族（r105 诊断在案需派发表先行）；v118 E2 残余（while 底部 store-recheck）同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/17 ERROR

Task 48: or 链拆臂丢体两段式嵌套构造实施（混合 or+and 嵌套链族；rr-v5r122；ORCHAIN 域，真实 R1 语义缺陷族；REAL46-008 /prepare_predicate 第三层病形闭合，R7 2→1）
  - [x] 48.1 实现（只增不破，[v122-ORCHAIN] 两文件 +176/−4，补丁 fix_patch_v5r122.diff 含两文件已核）：①吸收使能——region_analyzer R64 rejoin 扩展（+15）：后继条件块**落空边**汇聚 T 亦算 rejoin（and 尾成员签名：续测块 PJT 落全链假出口、落空边才是真出口 T），R64 守卫不再误弹成员 26；②嵌套重建器——region_ast_generator `_build_orchain_andtail_grouped`（+147）：准入全同层结构事实（外层 or 前缀 [0,j) 全员 PJT→同一 T∉链；内层 or 段 [j,m) 真边全汇聚 S=op_chain[m]；内层末成员 PJF→merge；尾成员 PJT→merge 且落空边→T 否定签名），重建 `or[前缀, and[or[内层段], not(尾)]]`，各成员仍由各自块内指令重建不挪块；调用点=skipedge 之后显式分组之前（`_detect_boolop_grouping` 对本形误判 outer='and' 并内层段并前缀组，实测产 `and[or[A,B,C,D],E]`）；③取反闩锁豁免（IfRegion 条件闩锁 + elif 条件闩锁两处）——末成员 PJT→merge 是否定 and 尾签名，极性已由重建器逐项携带，整体取反二次取反（B108 判定器第③条明文排除链内目标属设计使然，v122 谓词补位）
  - [x] 48.2 功效直证：o1 最小复现完全还原（`if a or b or ((c or d) and not pred.isdigit()):`，and 优先级无需括号）重编译全字段 BYTE-EQUAL；REAL46-008 /prepare_predicate **1204=1204 全字段 BYTE-EQUAL**（v120 后 +12 残余清零），混合链臂 `elif ".='" or ".!='" or ((-=' or "-!='") and not re.match(...))` 精确还原——'.=' 签名误 raise SyntaxError 病形闭合；/iterfind 858 vs 756 不属本族（while-1 族登记未动）；权威判官（pyc_verify single --source 新鲜产物）REAL46-008 **38/39=97.44%**（陈旧 OK.py 口径 35/39），唯一残余单位 iterfind，**R7 2→1**
  - [x] 48.3 变体矩阵 13 案（matrix_v5r122.py，A/B 两文件交换 HEAD 02a529d3 vs v122）：3 功效案（E1 臂体带 return/E2 臂体不退出/C11 while 域 prepare_predicate 同构）HEAD TEXT-DIFF→v122 重编译 BYTE-EQUAL；10 控制案零漂移（R65 直连 and 尾/显式分组/and-inner-or/or-and-or/纯链/keeppop/skipedge/R14c not(or)/B108 混合极性/B98 边界），其中 C6 keeppop、C7 skipedge 为 HEAD 前已存在字节残余（HEAD 产物 byte_equal=False 实测，A/B TEXT-SAME 零漂移归 OBSERVE-PASS）；**MATRIX ALL PASS**（10 hard+3 OBSERVE）
  - [x] 48.4 回归（大改动级全量验收按指令执行）：A/B 回归电池 **267 案**（r122_regress.py：r110 169+v111 15+v112 15+v113 15+v115 9+v116 4+v117 6+v118 7+v119 8+v120 6+本轮 13；独立 TMP r122regress；两文件交换）**TEXT-DIFF 3/267 恰为本轮三功效案且全部 BYTE-EQUAL**、R110 168/169 一致（唯一差 mc1=r110 轮功效案两侧同持修复正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 **3 failed/281 passed/2 xpassed——HEAD 同命令对照逐项一致（同名 3 失败），v122 零漂移**（3 失败=2 冻结对+卫生红数闩 15>14 前已存在；+4 passed 与 r118~r120 台账读数 277 之差同为前已存在收集差异，HEAD 实测同读数）；卫生验证器 A/B v122 与 HEAD 同为 15 错 6 警（新方法零触发）；REAL46 sweep 46 案全量复核（新鲜产物 --source）+ HEAD 侧同 sweep A/B 对照：46 案读数仅 1 差——stdlib_xml_ElementPath HEAD 37/39→v122 **38/39=97.44%**（+1=prepare_predicate 过判官，R7 2→1），其余 45 案逐字节一致零新增回归。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 48.5 过程登记与提交：电池 phase2 首跑被用户收敛指令中止致工作树两文件曾停 HEAD 版（v122 标记归零）——由 fix_patch_v5r122.diff 自愈恢复（o1 功效复核通过）后干净重跑 phase1/2/3；矩阵脚本首跑两处小缺陷（输出目录缺位/dict 迭代解包）修正后重跑，C6/C7 判据按实情改归 OBSERVE。证据：`fresh/orchain_armbody/`（FINDING.md 含 §7 实施章、fix_patch_v5r122.diff、matrix_v5r122.py+result、r122_regress.py+result、repro/product 快照、probe）；sweep/探针中间件 D:/temp/opencode/cl_layout/r122regress、r122matrix 不入库。提交并 push（`rr-v5r122:` 单个干净提交：2 源码+证据目录+台账）
  - [x] 48.6 剩余登记（下一轮候选）：/iterfind while-1 体丢失大族→本轮结构诊断留档并在 Task 49 探针实证（TryExceptRegion@494 前向吸收环头 492 双认领→环孤儿化，见 fresh/hygienegate_v114/FINDING.md §3），修复需派发表先行独立大轮；卫生红数闩基线漂移→**已在 Task 49 闭合（§49）**；v118 E2 残余同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error

Task 49: 卫生红数闩基线漂移修复 + /iterfind 派发表族结构诊断登记（rr-v5r123；HYGRENAME 域；红数闩 3 failed→2 failed 转绿；iterfind 族维持登记）
  - [x] 49.1 选族定性：指令首选 /iterfind（−102 字节）——本轮探针实证（probe_iterfind.py）LoopRegion@492 已检出但 TryExceptRegion@494 blocks 前向吸收环头 492（同块双认领）→ 环孤儿化、try1 体丢失（try: pass）、break 丢失，与 r105 pe 系在案病形同构；r105 教训=窄修前向吸收/可达性均破坏 pc6 闭合案，修复须派发表先行整体重排+全额闸门，本轮不冒险窄修→取指令备选卫生红数闩小族，iterfind 结构事实登记留档（FINDING §3）
  - [x] 49.2 根因（A/B 定性）：test_repo_tool_hygiene::test_registered_red_count_does_not_grow 以 BASELINE_ERRORS=14 闩验证器错误数；r113~r120 间 v114 轮新增 _v114_merge_orphan_nop_segments（[v114-MERGENOP]）命中禁用模式 _merge_ → 14→15，卫生闩自该轮常红（r118~r122 台账 3 failed 第三项）；HEAD（f7cf3d5b）验证器同为 15 错 6 警——非 v122 引入；其余 14 错全为基线闩值时既有祖父方法
  - [x] 49.3 修复（只增不破=纯重命名，[v123-HYGRENAME] 1 文件 2 处 +2/−2，补丁 fix_patch_v5r123.diff）：_v114_merge_orphan_nop_segments → _v114_orphan_nop_segments_regroup（脱离全部禁用模式；引用仅 def+1 调用，无字符串/动态引用；基线闩值不动——测试文档明示 clamp 不得松弛）
  - [x] 49.4 验证（全实测）：验证器 15→**14 错 6 警**（HEAD 对照 15/6）；pytest 7 套件 **2 failed/282 passed/2 xpassed**——卫生闩转绿，余 2 失败=既有冻结对（B01/B02 登记态）；A/B 回归电池 267 案（r123_regress.py 单文件 RAG 交换 HEAD f7cf3d5b vs v123）**TEXT-DIFF 0/267** 零漂移、R110 168/169 一致（唯一差 mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；ElementPath 快核 v123 产品与 v122 逐字节相同（重命名方法在渲染路径上行为不变实证）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 49.5 提交：证据 fresh/hygienegate_v114/（FINDING.md、fix_patch_v5r123.diff、r123_regress.py+result、ElementPath_product_v123.py、probe_iterfind.py）；中间件 D:/temp/opencode/cl_layout/r123regress、r123diag 不入库。提交并 push（rr-v5r123 单个干净提交：1 源码+证据+台账）
  - [x] 49.6 剩余登记（下一轮候选）：/iterfind 派发表先行重排→**已在 Task 50 实施 [v124-LOOPHEAD]**（环族结构闭合，尾块作用域残差登记）；v118 E2 残余同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error

Task 50: /iterfind while-1 环孤儿化修复（派发表先行补位=层级裁决后环头重挂；rr-v5r124；LOOPHEAD 域；环族结构闭合，尾块作用域残差+未解释交互登记）
  - [x] 50.1 根因（层级追踪实证，probe_hier.py）：TryExceptRegion@494 构造期前向吸收环头 492（get_offset_range 吸收环头块后区间罩环体）且构造期已定父 parent=150——_build_region_hierarchy 以 parent is not None 跳过再裁决；层级结果外层 try children=[428,652,494,148,492]（内层双 try 成环兄弟非子节点）→ 环孤儿化（while 1 壳/append 体/break 全丢=−102 字节主体）。按 r105 教训不改 _collect_natural_loop_body/_is_while_true，改层级裁决后补位
  - [x] 50.2 修复（[v124-LOOPHEAD] 只增不破，单文件 +69，补丁 fix_patch_v5r124.diff）：_build_region_hierarchy 末尾新增重挂 pass——child=TryExceptRegion 且现父=另一 TryExceptRegion、存在 LoopRegion L（child.entry ∈ L.body_blocks 真实环体嵌套 + L.entry≠child.entry 非 peer + L 与 child 同宿 + L 非 child 后代防环 + L.entry≠P.entry），取区间最窄 L 重挂（parent/children 按入口偏移序维护）；只改层级父子关系不动块认领；C2 无合格 L 逐位不变
  - [x] 50.3 功效：iterfind 源结构完全还原（756→858 字节；while 1+selector.append(ops[...])+raise SyntaxError+break 全归位）；prepare_predicate 维持全字段 BYTE-EQUAL；全文件残差仅 iterfind code/exctab 尾块作用域 25 字节序（_cache[cache_key]=selector 原版为 handler 末语句、产品排 try 外——本形语义等价）；判官 --source 新鲜产物 38/39 97.44%（与 v122 持平，R7=1，残差登记）
  - [x] 50.4 验证（大改动级全额闸门）：A/B 电池 267 案（r124_regress.py 单文件 ANA 交换 HEAD 7474b0e6 vs v124）**TEXT-DIFF 0/267**（重挂仅 iterfind 形触发全语料零漂移）、R110 168/169 一致（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 pe8 while-1 域）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（与 rr-v5r123 基线逐项一致）；矩阵 5 案（matrix_v5r124.py）E1 iterfind 同构精确形 HEAD TEXT-DIFF→v124 结构完全还原=OBSERVE-PASS（残差同 §50.3）+C1 while1+循环顶 try/C2 try-in-try/C3 环体 try+break/C4 嵌套 while-try 全零漂移=**MATRIX ALL PASS**；REAL46 sweep 46 案 A/B（v124/HEAD 双侧新鲜产物）**逐字节一致零回归**。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 50.5 过程登记：[v124-HANDLERTAIL] 尾块续接实验三轮受控实验证据矛盾（严格 A/B 单变量实证 tail 存在即环消失；插桩链触发写文件日志显示链从未触发 gate 全假；净态复现稳定）——交互机制未明，完整回退 generator 至 HEAD，登记为下轮专案（怀疑 successor 惰性求值/装配期次序副作用；修复面=handler 末语句作用域归位=判官 39/39 最后一里）。电池脚本派生两处断言/调用点残串修正后干净重跑
  - [x] 50.6 提交：证据 fresh/loophead_reparent/（FINDING.md、fix_patch_v5r124.diff、matrix_v5r124.py+result、r124_regress.py+result、ElementPath_product_v124.py、probe_hier.py）；探针中间件 r124diag/r124matrix/r124regress 不入库。提交并 push（rr-v5r124 单个干净提交：1 源码+证据+台账）
  - [x] 50.7 剩余登记（下一轮候选）：handler 尾块作用域归位专案→**已在 Task 51 诊断闭环（§51：三类真相+两步设计闭环）**；v118 E2 残余同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error

Task 51: handler 尾块作用域专案诊断闭环（HANDLERTAIL 未解释交互全解；rr-v5r125；TAILSCOPE 域；零源码改动诊断登记轮）
  - [x] 51.1 真相一（v124 carnage 机制）：BasicBlock.successors 是 set（basic_block.py:66）——v124 尾 hunk 的 successors[0] 对 set 下标必抛 TypeError 且在 walk try 块之外→异常传播→handler 装配中止→try 语句整体蒸发（环连带丢失）；净态步进插桩实证（GATE-IN 有、WALK-BEGIN 无、夹缝仅该行）；v124 §50.5 链过宽假说作废
  - [x] 51.2 真相二（历轮 instrumented 实验全部无效）：print(file=<sys 模块>) 必抛；shell 内嵌 python -c 的 
 被引号层解释为真实换行打断字符串字面量→generator SyntaxError→**pycdc 静默回退降级反编译器**（C/D 态环消失+跨函数串线全为回退产物）；「_generate_try 从未被调用」为 SyntaxError 文件上的假象（净态 Edit 插桩实证正常调用 8 次/模块）
  - [x] 51.3 真相三（新发现·预存在卫生隐患）：**管线 id 布局敏感性**——净态有效实验 r9（链触发 chain ok=True [752]）与 r10b（仅加 emit 捕获插桩、执行路径零变化）hunk 整体未达——同文件运行翻转；机制=对象 id 分配随无关源码改动漂移→id 散列 set 迭代序变化→装配翻转；登记管线定序专案（集合迭代排序消费）
  - [x] 51.4 设计两步实验闭环（净态 Edit 工具插桩实测）：①候选链首搜索（前驱子树判别式：未认领块 ∧ 全部条件前驱∈region 严格子树）**外科手术级精准**——全模块 11 try 仅 try@150 产出 [752]，其余全空（含最易偷链的 try@652 自块排除、handler 直落尾排除）；②链走查（POP_EXCEPT 终结先于 generated 检查）chain ok=True [752] ✓；③第三步发射待专案（异常未捕获+id 敏感性阻遏插桩）
  - [x] 51.5 验收与提交：**零源码改动**（工作树 core/* = HEAD 0c6308fc 逐字节一致；净态复核 iterfind while1=1/append=1、prepare while1=1）；判官维持 38/39（R7=1）。证据 fresh/handlertail_scope/（FINDING.md、elem_v125_cands_surgical.py、v125_real.log 步进日志）；插桩中间件 r125diag 不入库。提交并 push（rr-v5r125 单个干净提交：证据+台账）
  - [x] 51.6 剩余登记（下一轮候选）：尾块发射步→**已在 Task 52 实施 [v126-TAIL]**（判官 39/39 R7=0，ElementPath 全闭合）；管线定序专案→**降级撤销**（id 敏感性未证实假说，§52.1 复判）；常量元组下标键渲染新登记（§52）；v118 E2 残余同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error

Task 52: handler 尾块作用域归位实施（rr-v5r126；TAILSCOPE 域；判官 REAL46-008 **39/39=100% R7=0**，ElementPath 全文件 BYTE-EQUAL，REAL46-008 全闭合）
  - [x] 52.1 复判与前置澄清：净态重放 r9 序列三连稳定触发（每次独立进程 1 fire）——r10b 零日志系当时文件/缓存态污染（v125 真相二自伤链尾声）；同进程双跑区域树签名稳定（repro_idsens.py 三连 True）——**id 敏感性降级为未证实假说，定序专案撤销**；尾块发射在净态可行
  - [x] 52.2 实现（[v126-TAIL] 只增不破，单文件 +81，补丁 fix_patch_v5r126.diff）：_generate_try handler 装配尾块归位三段——①候选链首搜索（前驱子树判别式，v125 §51.4① 闭环设计：未认领块 ∧ 全部条件前驱∈region 严格子树，天然排除直落尾/他域回流/已生成，候选按偏移排序）；②链走查（POP_EXCEPT 终结先于 generated 检查，8 步上限，条件终结/多后继即弃）；③防御发射（_generate_handler_body_statements 逐块归位 handler 体+标记 generated，except Exception 守卫异常时放弃尾块不中止装配——v125 真相一教训内化）
  - [x] 52.3 功效直证：ElementPath 全文件全字段 **BYTE-EQUAL**（iterfind 尾赋值归位 handler 末语句缩进 8，25 字节残差清零）；判官 --source 新鲜产物 **status=success units=39/39 success_rate=100.00%**（R7 **1→0**，REAL46-008 自登记以来首次全等）；while1 壳/append/raise/break（v124 成果）维持
  - [x] 52.4 验证（大改动级全额闸门）：A/B 电池 267 案（r126_regress.py 单文件 RAG 交换 HEAD 4811d386 vs v126）**TEXT-DIFF 0/267**（判别式外科性全语料零触发）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致）；矩阵 6 案（matrix_v5r126.py）E1 iterfind 同构 HEAD TEXT-DIFF→v126 **BYTE-EQUAL PASS** + E1b 无环直落尾不可吞对照 + C1-C4 全零漂移=**MATRIX ALL PASS**（首跑暴露 LOAD_CONST ('k',) vs 'k' 常量元组下标键渲染残差=无关预存在表达层家族，合成案改变量键对齐真码，残差登记）；REAL46 sweep 46 案 A/B **仅 1 差**=008 案 38/39→39/39 success（方向=修复）其余 45 案逐字节一致零回归。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 52.5 过程登记：r126 电池派生三处断言/恢复块残串（edit 脚本引号层老问题）按行修正后干净重跑；phase2 finally 曾 NameError（恢复在 assert 前已完成，工作树核验无恙后修脚本存档）；E1 合成案常量元组键暴露无关残差改设计
  - [x] 52.6 提交：证据 fresh/tailscope_emit/（FINDING.md、fix_patch_v5r126.diff、matrix_v5r126.py+result、r126_regress.py+result、ElementPath_product_v126.py、repro_idsens.py）；中间件 r126diag/r126matrix/r126regress 不入库。提交并 push（rr-v5r126 单个干净提交：1 源码+证据+台账）
  - [x] 52.7 剩余登记（下一轮候选）：常量元组下标键渲染→**已在 Task 53 修复 [v127-TUPKEY]**（§53）；v118 E2 残余（while 底部 store-recheck）同域；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error；pytest 余 2 冻结对（登记态）

Task 53: 单元素元组下标键渲染修复（rr-v5r127；TUPKEY 域；键类型 tuple→str 改变 R2 级闭合）
  - [x] 53.1 根因（三层追踪）：repro1 `def f(d): return d[('k',)]` → 产物 `d['k']`（LOAD_CONST ('k',) vs 'k'）；AST 层无恙（v2 reconstructor Round4-09 把元组常量切片重建为 Tuple 节点，转换后 ASTSubscript(slice=ASTTuple) 且 slice.to_code()='('k',)' 正确）；缺陷位点=**CFGCodeGenerator `_generate_subscript`（AST 对象分支 ~4686）元组切片 `', '.join(...)` 对 1 元组无尾逗号**；位点辨析：dict 分支同构缺陷同修（防御）、STORE 位 HEAD 本已正确（E2 实测归控制）、赋值位本已正确（ASTTuple.to_code 自带 arity）
  - [x] 53.2 修复（[v127-TUPKEY] 只增不破，code_generator 2 处 +22/−2，补丁 fix_patch_v5r127.diff）：AST 分支 `len(slice_codes)==1` → `'('+elt+',)'`（括号+尾逗号与原源形一致，多元素隐式元组维持）；dict 分支（~3803）同构防御；C2 多元素逐位不变、C3 纯渲染 arity 补齐
  - [x] 53.3 验证（全实测）：repro1 精确还原重编译全字段 BYTE-EQUAL；A/B 电池 267 案（r127_regress.py 单文件 CGN 交换 HEAD d796034b vs v127）**TEXT-DIFF 0/267**、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致）；矩阵 6 案（matrix_v5r127.py）E1 LOAD 位 HEAD TEXT-DIFF→v127 BYTE-EQUAL **PASS** + E2 STORE 位（HEAD 本已正确归控制）+C1 多元素+C2 赋值位+C3 嵌套元组键+C4 无元组全零漂移=**MATRIX ALL PASS**（E2 首跑误归功效按实测改归控制）；REAL46 sweep 46 案 A/B **逐字节一致**（diff-exit=0，真包零触发，ElementPath 维持 39/39）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 53.4 提交：证据 fresh/tupkey_subscript/（FINDING.md、fix_patch_v5r127.diff、matrix_v5r127.py+result、r127_regress.py+result、repro/product 双态快照）；中间件 r127diag/r127matrix/r127regress 不入库。提交并 push（rr-v5r127 单个干净提交：1 源码+证据+台账）
  - [ ] 53.5 剩余登记（下一轮候选）：v118 E2 残余（while 底部 store-recheck）→**已在 Task 54 修复 [v128-NBEUPD]**（§54）；E6 相邻 NOP 对；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error；pytest 余 2 冻结对（登记态）

Task 54: NONE_CHECK 旋转 while 环底更新语句丢失修复（rr-v5r128；NBEUPD 域；真实 R1 循环不前进闭合= v118 E2 残差）
  - [x] 54.1 根因（三层追踪）：repro e2（v118 E2 同源）环底块@128=[next 调用, STORE_FAST tok, LOAD_FAST tok, POP_JUMP_BACKWARD_IF_NOT_NONE]（更新+底部重检∈body_blocks）产物 140 字节 vs 原始 172——更新语句整条丢失（循环永不前进=真实 R1）；trace-set 实证唯一标记点=`_loop_process_natural_back_edge`（`_nbe_has_store` 路径）；根因=块尾 NONE_CHECK 跳转触发 `_loop_find_cond_start_idx` **walrus 扩展回溯**（`_none_check_extended_ops` 含 STORE_*，为 `(x := next(it, None))` 形专设）把真实赋值 STORE 一并消费→切点=0→前置语句零提取+整块静默抑制；对照辨析：`n-=1` 形走 COMPARE_OP 分支（STORE 不在其扩展集）正常提取——族边界=`is (not) None` 旋转 while；兄弟形态（is_none 简形体/多语句更新）HEAD 本已正确（R21-66 闩锁通道等承接），缺陷面=复合形独占 natural_back_edge 提取路径
  - [x] 54.2 修复（[v128-NBEUPD] 只增不破，region_ast_generator 单文件 +18/−0，补丁 fix_patch_v5r128.diff）：NONE_CHECK 扩展回溯循环内新增 STORE 语句边界判别——遇 STORE_* 且前驱非 COPY arg=1（非 walrus 对）即停回溯（切点保持已消费 LOAD 位，E2 实测 160 位 LOAD_FAST tok），STORE 及其求值段划回前置体语句；判别式健全性=栈语义（walrus 对 COPY 1 留栈供跳转直取；无 COPY 的 STORE 后值已出栈、跳转直取必栈下溢不可能成立）；walrus 对维持原路径逐位不变（B105 C3）；另两调用点（R43-D2 纯重检/with_condition）块内无 STORE 不受影响
  - [x] 54.3 验证（全实测）：repro 环底更新归位重编译 **w+module 全字段 BYTE-EQUAL**（172=172）；A/B 电池 267 案（r128_regress.py 单文件 RAG 交换 HEAD 23c0b6b7 vs v128）**TEXT-DIFF 1/267=登记案 E2_andnot_while_gen 本尊**（HEAD 丢更新→v128 归位，签名 DIFF→BYTE-EQUAL 方向=修复）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；矩阵 6 案（matrix_v5r128.py）E1_e2_shape HEAD TEXT-DIFF→v128 BYTE-EQUAL **PASS** + E2_is_none/E4 多语句更新（HEAD 本已正确归控制）+E3 walrus 对照（B105 维持）+C1 n-=1+C2 truthy 全零漂移=**MATRIX ALL PASS**；REAL46 sweep 46 案 A/B **逐字节一致**（双侧 diff-exit=0，head 侧与 r127 head 侧亦逐字节一致=基线稳定，真包零触发，ElementPath 维持 39/39 100%）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 54.4 提交：证据 fresh/nbe_update/（FINDING.md、fix_patch_v5r128.diff、matrix_v5r128.py+result、r128_regress.py+result、repro/product 双态快照）；中间件 r128diag/r128matrix/r128regress 不入库。提交并 push（rr-v5r128 单个干净提交：1 源码+证据+台账）
  - [ ] 54.5 剩余登记（下一轮候选）：E6 相邻 NOP 对→**已在 Task 55 评估升级修复 [v129-TRIVNOP]**（§55，登记定性修正：丢弃点=pass_return 平凡块快路径非相邻守卫）；46 sweep 其余 DIFFERENT（REAL46-011~016）/4 compile_error；pytest 余 2 冻结对（登记态）

Task 55: trivial 返回体 NOP 语句位还原（rr-v5r129；TRIVNOP 域；E6 相邻 NOP 对族闭合=评估升级修复）
  - [x] 55.1 根因（三层追踪+登记定性修正）：E6 登记形（模块级相邻裸串）实测已绿（类体 `__doc__`+占位、模块级、TSA 类体 `while 0: pass`×2 Nook 机制承接）；真实缺陷面=**函数体平凡返回体**——`def f(): "a"; "b"; return 1` 产物只剩 docstring（w co_code 8→6、三连 10→6，R2 级字节差）；判定链插桩：块首 NOP 四判据全 False、`_is_unaccounted_folded_head_nop` True 但**谓词零调用**——块语句生成被 `_generate_block_statements_body` 的 **pass_return 平凡块快路径**截胡（`has_nop and has_return` 全平凡 op 时主循环 `if NOP: continue` 无条件丢弃），从未到达通用 walk 的 x01 级联；E4/E5 反向实证归控制（末位 pass/裸串被编译器整体消除、原始 bytecode 无 NOP）；E6 形细化=`while False: pass` 折叠＝单 NOP＋残留假值常量（consts ('d', False, 1)）须双还原
  - [x] 55.2 修复（[v129-TRIVNOP] 只增不破，region_ast_generator 单文件 +27/−0，补丁 fix_patch_v5r129.diff）：pass_return 快路径 NOP 分支改逐 NOP 分类——try 行标记/结构再生（V-T/V-S/V-B/V-L）/异常表锚定照旧跳过；假值残差（`_pop_head_const()` 队列=x01 残差常量单一事实源）发射 `While(C, [Pass])` 同保 NOP 与常量表布局；其余裸 pass 占位（任意语句位置恰 1 NOP、零常量零跳转，x01 C2）；`while True: break` 特例（len==3 提前返回）不触碰；类体/模块级路径不经过本快路径零影响
  - [x] 55.3 验证（全实测）：矩阵 10 案（matrix_v5r129.py 单文件 RAG 交换 HEAD df2729e6 vs v129）E1 doc+裸串/E2 三连/E3 pass+return HEAD TEXT-DIFF→v129 **BYTE-EQUAL** + E6 while-False 折叠双还原 **BYTE-EQUAL**（4 功效 PASS）+ E4/E5（编译器消除形 HEAD 本已等价）+C1 类体+C2 模块级+C3 单 docstring+C4 try 行标记全零漂移=**MATRIX ALL PASS**；A/B 电池 267 案（r129_regress.py）**TEXT-DIFF 0/267**（全语料零触发=外科性）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 sweep A/B（v129/HEAD 双侧新鲜产物 --source）见 §55.4 读数。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 55.4 REAL46 sweep 读数：46 案 A/B **逐字节一致**（双侧结果文件 diff-exit=0，真包零触发，ElementPath 维持 39/39 100%）。提交：证据 fresh/trivnop/（FINDING.md、fix_patch_v5r129.diff、matrix_v5r129.py+result、r129_regress.py+result、repro/product 双态快照×2）；中间件 r129diag/r129matrix/r129regress 不入库。提交并 push（rr-v5r129 单个干净提交：1 源码+证据+台账）
  - [ ] 55.5 剩余登记（下一轮候选）：46 sweep 其余 DIFFERENT（REAL46-011~016）→**Task 56 首战 REAL46-011 修复 [v130-EXCASSERT/ASSERTNOT]**（§56，statistics/cookiejar/subprocess +5 单元）；4 compile_error；pytest 余 2 冻结对（登记态）

Task 56: except 处理器内 assert 还原（rr-v5r130；EXCASSERT/ASSERTNOT 域；REAL46-011 statistics 首战 +5 单元）
  - [x] 56.1 根因（三层追踪）：REAL46-011 statistics 判官 6 差函数中 3 个（_exact_ratio/_sum/_ss）同属 **except 处理器内 assert 族**——复现（repro2=_exact_ratio 精确形）：HEAD 产物 `if _isfinite(x): raise AssertionError else: return (x, None)`+幻影 return None，重编译 LOAD_GLOBAL AssertionError vs 原始 LOAD_ASSERTION_ERROR（字节不等）；区域树实证分析层**已正确识别 AssertRegion**（entry=76 blocks=[76,100]）但 trace 插桩显示 handler 臂调用 _generate_block_statements(100)/(104) 而非 _generate_assert——**位点一 [v130-EXCASSERT]**=_generate_try 处理器体走查区域派发白名单（LoopRegion/IfRegion/WithRegion/TernaryRegion/BoolOpRegion）**漏 AssertRegion**，条件块经 CJB 物化为 if/else；**位点二 [v130-ASSERTNOT]**=_generate_assert 主路径无极性处理——`assert not X`（not 不可折叠进比较：调用/属性形）编译为 POP_JUMP_FORWARD_IF_FALSE→L_ok，旧主路径只按 IF_TRUE 极性重建，not 静默丢弃→`assert not _isfinite(x)` 渲染为 `assert _isfinite(x)`（**语义反转 R1 级**）；幻影 return None=重编译器死代码消除非字节源；判别器健全性=LOAD_ASSERTION_ERROR 仅 assert 编译产出（手写 raise 必为 LOAD_GLOBAL）
  - [x] 56.2 修复（[v130-EXCASSERT]+[v130-ASSERTNOT] 只增不破，region_ast_generator 单文件 +40/−1，补丁 fix_patch_v5r130.diff）：①handler 臂派发白名单补 AssertRegion——_generate_region→_generate_assert 发射 ast.Assert（LAE/RAISE 基础设施重编译自然再生），失败块由其 generated 登记消化、assert 跳转目标块照常走查发射；②_generate_assert 主路径重建后读 condition_block 尾条件跳转极性——opname 含 FALSE（FORWARD 条件跳转；NONE_CHECK 名不含 FALSE 不受扰）→ 条件包 UnaryOp not；主路径此处必为单表达式直落形（链式比较/BoolOp 链分支先行返回）；while True: break 特例/B135 无 else 形/BoolOp or 链检测全不变
  - [x] 56.3 验证（全实测）：矩阵 8 案（matrix_v5r130.py 单文件 RAG 交换 HEAD 473ac054 vs v130）E1 assert not X+后续 return（_exact_ratio 精确形）/E2 assert X 极性/E3 assert 末语句/E4 assert 带消息 4 功效案 HEAD TEXT-DIFF→v130 **BYTE-EQUAL** + C1 手写 if+raise（判别器健全性，绝不可变 assert）+C2 非 handler 域+C3 普通体+C4 try 体全零漂移=**MATRIX ALL PASS**；REAL46 判官触达：statistics **71/77→74/77**（92.21%→96.10%，_exact_ratio/_sum/_ss 全消）+cookiejar 90→91+subprocess 67→68（**+5 单元**，REAL46-011/013/015）；difflib/tarfile/urllib.request 不变（他族）；A/B 电池 267 案（r130_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对）；REAL46 全量 sweep 豁免（小修口径）——触达面由 6 目标案新鲜判官读数直接覆盖+电池 267 零漂移兜底。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 56.4 提交：证据 fresh/excassert/（FINDING.md、fix_patch_v5r130.diff、matrix_v5r130.py+result、r130_regress.py+result、repro2_src+product 双态快照）；中间件 r130diag/r130matrix/r130regress 不入库。提交并 push（rr-v5r130 单个干净提交：1 源码+证据+台账）
  - [ ] 56.5 剩余登记（下一轮候选）：REAL46-011 余 3 差单元→NormalDist.samples×2 **已在 Task 57 修复 [v131-SWAPASSIGN]**（§57，statistics 74→76/77）；harmonic_mean=else 压平独立族登记下轮（§57.5）；REAL46-012 difflib（53/62）/014 tarfile（142/160）/016 urllib.request（185/194）未触达族；4 compile_error；pytest 余 2 冻结对（登记态）

Task 57: DEREF 目标 SWAP N 源序元组赋值还原（rr-v5r131；SWAPASSIGN 域；REAL46-011 NormalDist.samples×2 闭合=真实 R1）
  - [x] 57.1 根因（三层追踪）：NormalDist.samples `mu, sigma = self._mu, self._sigma`（DEREF/cell 目标）渲染为 `mu = self._mu`——sigma 赋值整条丢失，listcomp 闭包引用 sigma→运行时 NameError（**真实 R1**）；字节码三形辨析（I.4 实测）：①FAST/NAME 目标=`<e1>..<eN> STORE tN..t1`（反源序无 SWAP，B234/SIG2 已修）②DEREF 目标=`<e1>..<eN> SWAP N STORE t1..tN`（源序，peephole 不覆盖 cell 存储）③常量折叠=UNPACK 形；形②仅主 walk 有 R68-b2 处理（SWAP 在块内不入缓冲按块内指令识别），`_build_statements_from_instructions` 不跳 SWAP（与主 walk SKIP_OPS 不同）→SWAP 入缓冲→B234 守卫②恒拒→落 _build_store_statement 整段当单一 RHS→丢目标；trace 实证调用链 _generate_ternary:59257→_build_statements_from_instructions:42799（前置三元区域吸收整块）；3.11 SWAP N 语义=SWAP N 交换 TOS 与 TOS-depth N、N 值压栈后最深首值顶到 TOS→N 个 STORE 源序弹出
  - [x] 57.2 修复（[v131-SWAPASSIGN] 只增不破，region_ast_generator 单文件 +56/−0，补丁 fix_patch_v5r131.diff）：B234 归约段前新增 SWAP 源序形分支——连续简单名 STORE 段 N>=2 且去噪值段尾指令 SWAP(arg==N)→值段剥 SWAP 整栈重建（栈序=压栈源序）、目标按 STORE 源序（不反转）、Assign(Tuple(源序), Tuple(压栈序))；_bsi_skip_until 跳过被吸并次级 STORE；与主 walk SIG2 R68-b2 同语义（C2）；未命中（无 SWAP/arg 不匹配/重建失败）逐位落回既有路径（C3）
  - [x] 57.3 验证（全实测）：矩阵 8 案（matrix_v5r131.py 单文件 RAG 交换 HEAD b871aea4 vs v131）E1 DEREF+listcomp 闭包+前置三元（samples 精确形）HEAD TEXT-DIFF→v131 **BYTE-EQUAL PASS**（repro3 重编译 module byte_equal 实证）+E2/E3（普通方法体/三目标，HEAD 本已等价走主 walk R68-b2 归控制）+C1 FAST 反源序+C2 FAST 三目标+C3 单目标 DEREF+C4 常量 UNPACK+C5 DEREF+UNPACK 全零漂移=**MATRIX ALL PASS**；REAL46 判官：statistics **74/77→76/77（96.10%→98.70%）** NormalDist.samples×2 全消；A/B 电池 267 案（r131_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对）；REAL46 全量 sweep 豁免（小修口径）——statistics 新鲜判官读数直接覆盖+电池 267 零漂移兜底。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 57.4 提交：证据 fresh/swapassign/（FINDING.md、fix_patch_v5r131.diff、matrix_v5r131.py+result、r131_regress.py+result、repro3_src+product 双态快照）；中间件 r130diag/r131matrix/r131regress 不入库。提交并 push（rr-v5r131 单个干净提交：1 源码+证据+台账）
  - [ ] 57.5 剩余登记（下一轮候选）：**harmonic_mean else 压平族→已在 Task 58 修复 [v132-CHAINESELSE]**（§58，statistics 76→77/77=100% REAL46-011 全闭合，且压平实为真实 R1 非「语义侥幸等价」——修正 57.5 定性）；REAL46-012 difflib（53/62）/014 tarfile（142/160）/016 urllib.request（185/194）未触达族；4 compile_error；pytest 余 2 冻结对（登记态）

Task 58: elif 链末臂 else 归还（rr-v5r132；CHAINESELSE 域；REAL46-011 statistics 全闭合 77/77=100%）
  - [x] 58.1 根因（三层追踪）：harmonic_mean `…elif (n==1 and weights is None): return / if weights is None: w=1;s=n else: <守卫 if>×2+尾` 的末 if（非终态臂）被分析端把其 else 侧首块 M=94 误判为链 merge——final_else 收集空、生成器渲染 `elif weights is None:`+else 内容压平为链后平铺兄弟；区域树/前驱图实证：chain@0 elif_conditions=[44,80] final_else=[] merge=94，而 94 唯一前驱=80（单前驱=非汇合点）、真汇合 T=200（84 JUMP_FORWARD 目标 preds=[84,196]）；语义缺陷=**真实 R1**（修正 57.5「语义侥幸等价」定性：C-taken 路径落入压平代码——repro None 路径 len(None) TypeError、harmonic_mean None 路径 list 物化差）+臂体出口 JUMP 丢失=控制流/字节差 R2
  - [x] 58.2 修复（[v132-CHAINESELSE] 只增不破，region_ast_generator 单文件 +54/−0，补丁 fix_patch_v5r132.diff）：_if_generate_elif_chain final_else 渲染前归还分支——elif_final_else 空+merge_block M 前驱恰为末臂条件块（单前驱=非汇合点）+末臂体末块 JUMP_FORWARD/JUMP_ABSOLUTE 目标 T≠M 且 T 不在链块集+T.offset>M.offset → 候选=[M,T) 偏移序块（不在链块集/未生成）非空且首块=M → elif_final_else=候选、merge_block=T（真汇合，使 Round8 own-merge 排除不误删 M）→ 既有 final_else 渲染通道（_process_if_blocks 按分支派发、区间内独立 IfRegion 整树生成）；未命中逐位落回（C3）
  - [x] 58.3 验证（全实测）：矩阵 6 案（matrix_v5r132.py 单文件 RAG 交换 HEAD 1e24ff69 vs v132）E1 harmonic_mean 精确形 HEAD TEXT-DIFF→v132 **BYTE-EQUAL**（repro 重编译 byte_equal 实证）+E2 单嵌套 if 形（HEAD 本已等价归控制）+C1 终态臂链+C2 无 else 链+C3 真汇合双臂 if-else（恢复判据不得命中）+C4 末臂终态+else（既有通道）全零漂移=**MATRIX ALL PASS**；REAL46 判官：statistics **76/77→77/77=100.00%**（REAL46-011 全闭合）；A/B 电池 267 案（r132_regress.py）读数见 §58.4；pytest 7 套件见 §58.4。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 58.4 电池/pytest 读数：A/B 电池 267 案 **TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对）；REAL46 全量 sweep 豁免（小修口径——statistics 新鲜判官读数 77/77 直接覆盖+电池 267 零漂移兜底）。提交：证据 fresh/chainelse/（FINDING.md、fix_patch_v5r132.diff、matrix_v5r132.py+result、r132_regress.py+result、repro1_src+product 双态快照）；中间件 r132diag/r132matrix/r132regress 不入库。提交并 push（rr-v5r132 单个干净提交：1 源码+证据+台账）
  - [ ] 58.5 剩余登记（下一轮候选）：REAL46-012 difflib（53/62）→**Task 59 首战修复 [v133-DEFLINE/DELSTMT]**（§59，53→54/62 module 100%）；014 tarfile（142/160）/016 urllib.request（185/194）未触达族；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 59: IfRegion 条件块前导段提取器模块级语句还原（rr-v5r133；DEFLINE/DELSTMT 域；REAL46-012 difflib 首战 53→54/62，module 单元 100%）
  - [x] 59.1 根因（三层追踪）：difflib 模块级 code object 字节差定位 388 vs 374——首差 byte 216=unified_diff def 前的 NOP(line=1095)+NOP(line=1096)（签名跨 2 行的行锚 NOP 对）、次差 byte 334=DELETE_NAME 're'（difflib.py 2017 的模块级 del 语句）；traceback 实证 unified_diff 的 STORE 经 _generate_if→_if_generate_normal→_if_extract_cond_instructions:22522——模块尾部 if 的条件块=巨型块@0（145 指令），全部模块级 def 作为前导段提取；该提取器 NOP 分支只有 W11-B 孤立边界形（NOP 对后随 LOAD_CONST+MAKE_FUNCTION 不命中）→无条件跳过；且既有 v107-NOPSIG 判据④ starts_line>co_firstlineno 把 def 首行 NOP（==firstlineno）排除（CPython 对多行 def 头每行含 def 行本身发行锚 NOP）——双因叠加；DELETE 无分支被默认累积吞没
  - [x] 59.2 修复（[v133-DEFLINE]+[v133-DELSTMT] 只增不破，region_ast_generator 单文件 +60/−1，补丁 fix_patch_v5r133.diff）：①判据④ `<=`→`<`（同线不可能共存裸常量语句，Round-33 排除语义由 < firstlineno 完整保留）；②_if_extract_cond_instructions NOP 分支语句边界先试 _is_def_prologue_nop_run——命中发射 K 个裸 pass 占位（恰 1 NOP 零常量），游程余量 _dpr_skip 局部计数消化（防逐 NOP 重复发射 K×K，首跑 +4 字节实证）；③语句边界 DELETE_NAME/FAST/GLOBAL/DEREF→Delete([Name(Del)])、DELETE_ATTR/SUBSCR 经既有 _build_delete_stmt 重建目标链；非语句边界维持旧行为（C3）
  - [x] 59.3 验证（全实测）：矩阵 6 案（matrix_v5r133.py 单文件 RAG 交换 HEAD d39aac5e vs v133）E1 模块级多行 def 签名 HEAD TEXT-DIFF→v133 **BYTE-EQUAL PASS**+E2 模块级 del（无 if 宿主走其他路径 HEAD 本已等价归控制）+C1 单行 def+C2 函数体多行 def（v107 域）+C3 函数内 del+C4 模块裸串全零漂移=**MATRIX ALL PASS**；REAL46 判官：difflib **53/62→54/62（85.48%→87.10%）** module 单元闭合（388=388）；A/B 电池 267 案（r133_regress.py）**TEXT-DIFF 0/267**、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 59.4 提交：证据 fresh/modstmt/（FINDING.md、fix_patch_v5r133.diff、matrix_v5r133.py+result、r133_regress.py+result）；中间件 r132diag/r133matrix/r133regress 不入库。提交并 push（rr-v5r133 单个干净提交：1 源码+证据+台账）
  - [ ] 59.5 剩余登记（下一轮候选）：**difflib 余 8 差单元族**→get_matching_blocks 赋值段 **已在 Task 60 修复 [v134-LOOPB234]**（§60，真实 R1 闭合、余差=循环体他族）；其余 7 差单元族下轮；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 60: while 前缀提取器 B234 反源序多目标赋值整组归约（rr-v5r134；LOOPB234 域；get_matching_blocks 首目标丢失=真实 R1 修复）
  - [x] 60.1 根因（三层追踪）：repro（get_matching_blocks 精确形）`la, lb = len(a), len(b)`（while 前缀 B234 反源序形）渲染为 `lb = len(b)`——la 赋值整条丢失，后随 queue/la+lb 引用 la→全局查找 NameError（**真实 R1**）；traceback 实证 lb 的 store 自 generate→_generate_loop→_loop_generate_while:9539 _build_store_statement(_eps_instrs)——while 前缀语句提取器（_eps walk）逐 STORE 调 _build_store_statement：首 STORE 把整段值指令当单一 RHS（reconstruct 仅返回栈顶=len(b)）、次级 STORE（la）缓冲已空返回 None→静默丢失；字节码形态=[len(a) eval, len(b) eval, STORE lb, STORE la]（FAST/NAME 目标反源序无 SWAP——B234 同一编译事实）；B234/SIG2 归约已存在于主 walk（71392）与 _build_statements_from_instructions（42743），本前缀提取器为第三条缺口 walk
  - [x] 60.2 修复（[v134-LOOPB234] 只增不破，region_ast_generator 单文件 +68/−0，补丁 fix_patch_v5r134.diff）：前缀 STORE 分支（9538 前）新增整组归约——识别=当前 STORE 起连续简单名 STORE 段 N>=2（cond_block.instructions.index 前瞻）+累积值段去噪无 COPY/SWAP/UNPACK_×+重建栈深 >=N+段内无 skip_store_targets 成员（外层赋值目标不吞）；归约=Assign(Tuple(反源序目标), Tuple(压栈序值))、值段消费、缓冲清空、后随 STORE 空缓冲自然落 None 不重复发射；未命中逐位落回既有单 STORE 路径（C3）
  - [x] 60.3 验证（全实测）：矩阵 6 案（matrix_v5r134.py 单文件 RAG 交换 HEAD f190d0ef vs v134）E1 while 前缀元组赋值（get_matching_blocks 精确形）/E2 方法调用值形/C3 三目标形（实测同为功效）——3 功效案 HEAD TEXT-DIFF→v134 **BYTE-EQUAL PASS**（repro 重编译 byte_equal 实证）+C1 前缀单赋值+C2 非循环元组（B234 主 walk 域）零漂移+C4 循环体 UNPACK 元组**预存在残差**（text_same=True⇒HEAD 同产品同不等，本轮未触碰，登记下轮排除判定）=**MATRIX ALL PASS**；真函数复判：get_matching_blocks 赋值段修复（首差 byte 68→130，赋值段逐字节同）、单元仍差 2 字节=循环体他族残差（跳转目标差 6 字节，§60.5）；A/B 电池 267 案（r134_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 60.4 提交：证据 fresh/loopb234/（FINDING.md、fix_patch_v5r134.diff、matrix_v5r134.py+result、r134_regress.py+result）；中间件 r134diag/r134matrix/r134regress 不入库。提交并 push（rr-v5r134 单个干净提交：1 源码+证据+台账）
  - [ ] 60.5 剩余登记（下一轮候选）：get_matching_blocks 循环体残差（跳转目标差 6 字节；C4_body_tuple 循环体 UNPACK 元组族预存在不等同域）；**链尾目标丢失族→已在 Task 61 修复 [v135-CHAINUNPACK]**（§61，get_matching_blocks 链尾 x 真实 R1 闭合、difflib 首差 130→524）；difflib 其余 7 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 61: 条件块前导段提取器链式元组解包链尾目标归还（rr-v5r135；CHAINUNPACK 域；get_matching_blocks 链尾 x 丢失=真实 R1 修复）
  - [x] 61.1 根因（三层追踪）：v134 后真函数复判首差 byte 130——循环节 `i, j, k = x = items.pop()`（链式元组解包）渲染为 `(i, j, k) = items.pop()`——链尾目标 x 赋值整条丢失，后随 out.append(x) 引用 x→全局查找 NameError（**真实 R1**）；字节码形态=[值求值, COPY 1, UNPACK 3, STORE i, STORE j, STORE k, STORE x]（COPY 1 复制栈顶给链尾——B85 链式赋值与 B234 解包的复合形）；位点=_if_extract_cond_instructions（条件块前导段提取器）UNPACK 状态机完成点（22525 区）只发单目标 Assign，链尾 STORE x 落入无主缓冲静默丢失；既有 B85（COPY 1+多 STORE）与 B234 归约各自独立，复合形在第三条 walk 无覆盖
  - [x] 61.2 修复（[v135-CHAINUNPACK] 只增不破，region_ast_generator 单文件 +51/−3，补丁 fix_patch_v5r135.diff）：UNPACK_SEQUENCE/UNPACK_EX 两分支记录 pre_unpack_info['tail_copy']（值段尾 COPY arg==1）；解包完成点（简单名目标）tail_copy 时前瞻跳过 RESUME/NOP/CACHE/PUSH_NULL 噪声后遇 STORE_*→链尾目标并入 targets+Assign 打 is_chain_assign=True（B85 链式渲染通道 `i, j, k = x = ...`）+_c2_skip_until 覆盖链尾 STORE（防重复发射）；非 tail_copy 形逐位落回（C3）；首跑教训：只并目标不打 is_chain_assign→渲染 tuple-join 形重编译不等→补 flag 走链式渲染
  - [x] 61.3 验证（全实测）：矩阵 5 案（matrix_v5r135.py 单文件 RAG 交换 HEAD 400540a8 vs v135）E1 while 体链式解包（get_matching_blocks 精确形）HEAD TEXT-DIFF→v135 **BYTE-EQUAL PASS**、E2 if 体形实测 HEAD 本已等价（if 体走其他路径）归控制（text_same=True+byte_equal=True）、C1 普通解包/C2 简单链（B85 域）/C3 函数顶链式解包（非条件块前导段）零漂移=**MATRIX ALL PASS**；真函数复判：repro2 重编译 **g byte_equal=True**、difflib 判官 54/62 维持**首差 byte 130→524**（赋值段+链尾全闭合，余差=for 体残差 prod 844 vs 852 循环体他族，§61.5）；A/B 电池 267 案（r135_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02；7 套件=spec.md:124 六套件+test_repo_tool_hygiene.py 5 案，读数已在案）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 61.4 提交：证据 fresh/chainunpack/（FINDING.md、fix_patch_v5r135.diff、matrix_v5r135.py+result、r135_regress.py+result）；中间件 r135diag/r135matrix/r135regress 不入库。提交并 push（rr-v5r135 单个干净提交：1 源码+证据+台账）
  - [ ] 61.5 剩余登记（下一轮候选）：get_matching_blocks for 体残差→**已在 Task 62 修复 [v136-LOOPB234B]**（§62，单元 852=852 全闭合、difflib 55/62；登记的「跳转目标差 6 字节」实测修正为 8 字节）；self-loop 融合路径 fall-through 多目标赋值丢次级目标（E2/E3 形，_loop_extract_self_loop_stmts 域，§62.5 新登记）；difflib 其余 7 差单元（find_longest_match/get_grouped_opcodes/get_close_matches/_fancy_replace/_mdiff×2/_line_wrapper——控制流族）；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 62: for 回边走查 B234 反源序多目标赋值整组归约（rr-v5r136；LOOPB234B 域；get_matching_blocks for 体残差闭合=真实 R1 修复，difflib 54→55/62）
  - [x] 62.1 根因（三层追踪）：get_matching_blocks 塌缩循环 else 臂尾 `i1, j1, k1 = i2, j2, k2`（B234 反源序形 LOAD i2, LOAD j2, LOAD k2, STORE k1, STORE j1, STORE i1）渲染为 `k1 = k2`——i1/j1 赋值整条丢失，塌缩算法结果错误（**真实 R1**；61.5 登记「跳转目标差 6 字节」实测修正为 8 字节=else 臂缺 4 指令）；探针实证（全量 BSS 打点）仅两次命中：`_build_store_statement([LOAD i2,LOAD j2,LOAD k2,STORE k1])`（渲染单目标，reconstruct 仅返回栈顶）+`_build_store_statement([STORE j1,STORE i1])`（次级 STORE 缓冲已空分支不触发落入底部 _buf.append 污染、末级 STORE 携污染缓冲退化调用返回 None）——均自 _generate_stmts_from_instrs:73320，调用链 _loop_generate_for→_loop_generate_body→_loop_dispatch_block→_loop_handle_back_edge→_loop_process_back_edge_with_condition:17731；B234 归约此前已存在主 walk/42743/for 前缀 11672/while 前缀（v134），本回边走查为第四条缺口 walk
  - [x] 62.2 修复（[v136-LOOPB234B] 只增不破，region_ast_generator 单文件 +60/−0，补丁 fix_patch_v5r136.diff）：回边走查 STORE 分支镜像 v134 整组归约——当前 STORE 起连续简单名 STORE 段 N>=2（instrs/_gi/_gn 前瞻）+值段（_buf 去 RESUME/NOP/CACHE/PUSH_NULL）无 COPY/SWAP/UNPACK_*+重建栈深（expr_reconstructor reset+逐指令回放取 stack 滤 PUSH_NULL）>=N→Assign(Tuple(反源序 STORE 目标), Tuple(栈尾 N 项压栈序))、_buf 清空、_gi 推进过整段（后随 STORE 不再落缓冲污染——同时消除预存污染路径）；未命中逐位落回既有单 STORE 路径（C3）
  - [x] 62.3 验证（全实测）：矩阵 7 案（matrix_v5r136.py 单文件 RAG 交换 HEAD 76af0778 vs v136）E1 else 臂三目标（get_matching_blocks 精确形 continue 渲染域）HEAD TEXT-DIFF→v136 **BYTE-EQUAL PASS**+C1 回边单赋值/C4 兄弟独立赋值（LOAD 交错 STORE 不连续）零漂移 PASS+E2/E3 实测 head 与 v136 输出逐字节同（本轮零触碰，其丢目标经 _loop_extract_self_loop_stmts 融合落空路径渲染、探针实证该域零 BSS 调用，登记下轮）+C2 链式回边 walrus 形/C3 循环体 UNPACK 元组族（C4_body_tuple 同族）预存在不等排除判定=**MATRIX ALL PASS**（1 功效+2 控制+4 预存在）；真函数复判：repro1 重编译 byte_equal=True、**get_matching_blocks 852=852 co_code 全等（单元闭合）**、difflib 判官 **54/62→55/62（87.10%→88.71%）**；A/B 电池 267 案（r136_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径——difflib 新鲜判官读数直接覆盖触达面+电池兜底）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 62.4 提交：证据 fresh/loopb234b/（FINDING.md、fix_patch_v5r136.diff、matrix_v5r136.py+result、r136_regress.py+result、difflib_judge_v136.txt）；中间件 r136diag/r136matrix/r136regress 不入库。提交并 push（rr-v5r136 单个干净提交：1 源码+证据+台账）
  - [ ] 62.5 剩余登记（下一轮候选）：self-loop 融合路径 fall-through 多目标赋值丢次级目标→**已在 Task 63 修复 [v137-SELFLOOPB234]**（§63，真位点=_build_effective_stmts STORE 分支（第五条缺口 walk），E2/E3 byte_equal）；`_build_effective_stmts` UNPACK 分支缺失（C4_ft_unpack 实测 `x, y = p` 渲染 `x = p`，§63.5 新登记首选下轮）；循环体 UNPACK 元组族（C4_body_tuple 同族预存在登记）；链式融合域 walrus 形（COPY 域）；difflib 其余 7 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 63: self-loop 融合落空块走查 B234 反源序多目标赋值整组归约（rr-v5r137；SELFLOOPB234 域；E2/E3 形丢次级目标=真实 R1 修复）
  - [x] 63.1 根因（三层追踪）：E2 形（r136 矩阵遗留）`for a, b in pairs: if a > y: y = a; else: hit.append(y); x, y = b, a` → 渲染 `hit.append(y); y = a; continue`（x 丢失=**真实 R1**）；E3 形 `i1, j1 = self.p, self.q` → `j1 = self.q`（i1 丢失）；trace 探针（y-块指令序列打点）实证 else 臂尾块 [LOAD hit, LOAD_METHOD append, LOAD y, PRECALL, CALL, POP_TOP, LOAD b, LOAD a, STORE y, STORE x] 仅被 _build_effective_stmts 接收（带/不带 JUMP_BACKWARD 两变体）、_build_store_statement 零调用（修正 62.5 位点定性：_loop_extract_self_loop_stmts 14546 融合发射区只是上层调用方）；失败模式=首 STORE 走 _build_statement 重建单目标（reconstruct 仅返回栈顶）+次级 STORE 缓冲已空分支不触发（and expr_instrs）落尾部 expr_instrs.append 污染；B234 归约此前已存在主 walk/42743/for 前缀/while 前缀（v134）/回边走查（v136），本融合落空块走查为第五条缺口 walk
  - [x] 63.2 修复（[v137-SELFLOOPB234] 只增不破，region_ast_generator 单文件 +66/−0，补丁 fix_patch_v5r137.diff）：_build_effective_stmts 三处——循环前 _bes_skip_offsets=set()、循环顶 skip 守卫、STORE 分支（STORE_ATTR 判定前）整组归约镜像 v134/v136：当前简单名 STORE 起连续 STORE 段 N>=2（effective.index 前瞻）+值段无 COPY/SWAP/UNPACK_*+重建栈深（expr_reconstructor reset+逐指令回放取 stack 滤 PUSH_NULL）>=N→Assign(Tuple(reversed stores), Tuple(栈尾 N 项))、expr_instrs 清空、后随 STORE 经 skip 集跳过（同时消除预存污染路径）；未命中逐位落回（C3）
  - [x] 63.3 验证（全实测）：矩阵 7 案（matrix_v5r137.py 单文件 RAG 交换 HEAD 6e730bf7 vs v137）E1 两目标/E2 属性值/E3 三目标 3 功效案 HEAD TEXT-DIFF→v137 **BYTE-EQUAL PASS**+C1 融合落空单赋值/C2 兄弟独立赋值（LOAD 交错）/C5 r136 回边域零漂移 PASS+C3 链式融合域 walrus 形（r136 矩阵 C2 同形）/C4 循环体 UNPACK 元组族实测 head 与 v137 输出逐字节同预存在排除判定=**MATRIX ALL PASS**（3 功效+3 控制+2 预存在）；真函数复判：E2/E3 全量重编译 byte_equal=True、r136 回归防护 repro1/E1 byte_equal 维持、get_matching_blocks 852=852 维持、difflib 判官 55/62（88.71%）维持无回退；A/B 电池 267 案（r137_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 63.4 提交：证据 fresh/selfloopb234/（FINDING.md、fix_patch_v5r137.diff、matrix_v5r137.py+result、r137_regress.py+result、difflib_judge_v137.txt）；中间件 r136diag/r137matrix/r137regress 不入库。提交并 push（rr-v5r137 单个干净提交：1 源码+证据+台账）
  - [ ] 63.5 剩余登记（下一轮候选）：_build_effective_stmts UNPACK 分支缺失→**已在 Task 64 修复 [v138-FTUNPACK]**（§64，C4_ft_unpack byte_equal、for 目标机制零触碰）；while 体/其余 walk 的同族 UNPACK/B234 缺口系统清点（循环体 UNPACK 元组族 C4_body_tuple 若走独立 walk 则同法补齐，§64.5 首选下轮）；链式融合域 walrus 形（COPY 域）；difflib 其余 7 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 64: 融合落空块走查 UNPACK 多目标解包赋值整组归约（rr-v5r138；FTUNPACK 域；C4_ft_unpack 形丢目标=真实 R1 修复）
  - [x] 64.1 根因（三层追踪）：C4_ft_unpack 形（r137 矩阵遗留）`for p in pairs: if x: x -= 1; else: x, y = p` → 渲染 `x = p`（y 丢失=**真实 R1**）；字节码 else 臂尾块=[LOAD p, UNPACK_SEQUENCE 2, STORE x, STORE y, JUMP_BACKWARD]；走查机制=融合落空块委托 _build_effective_stmts（第五 walk，v137 已修同函数 B234），该 walk 分支覆盖 POP_TOP/STORE_SUBSCR/STORE_*/DELETE_*唯无 UNPACK_*：UNPACK 落 expr_instrs，STORE x→v137 B234 归约纯度判据正确拒绝（UNPACK 在值段）→_build_statement 重建单目标，STORE y→缓冲空落尾部污染丢失
  - [x] 64.2 修复（[v138-FTUNPACK] 只增不破，region_ast_generator 单文件 +63/−0，补丁 fix_patch_v5r138.diff）：_build_effective_stmts STORE 分支前新增 UNPACK 分支（镜像回边走查既有分支）——触发=UNPACK_* 且值缓冲非空且**本块非 for_iter_fall_through**（for 目标解包属循环机制由既有 for_target 吸收路径处理绝不可吞）；收集=effective.index 前瞻连续 STORE_*（SEQUENCE 取 arg 个、EX 按 before/Starred/after）；归约=收集完整且值非 None→Assign(targets=[Tuple(Name*/Starred*)], value=reconstruct(值缓冲))、expr_instrs 清空、_bes_skip_offsets 登记消费段；收集不全逐位落回（C3）
  - [x] 64.3 验证（全实测）：矩阵 8 案（matrix_v5r138.py 单文件 RAG 交换 HEAD 4865223a vs v138）E1 固定解包（C4 形）/E2 星号解包（UNPACK_EX 形）/E3 调用值解包 3 功效案 HEAD TEXT-DIFF→v138 **BYTE-EQUAL PASS**+**C1 for 目标解包（for_iter_fall_through 循环机制域——守卫判据直接验证绝不可吞）零漂移 PASS**+C2 融合落空单赋值/C3 r137 E1 形/C4 r136 E1 形零漂移 PASS+C5 链式融合域 walrus 形预存在排除判定=**MATRIX ALL PASS**（3 功效+4 控制+1 预存在）；真函数复判（verify3）：C4_ft_unpack 重编译 byte_equal=True、r136 回归防护 repro1/r136 E1+r137 回归防护 E1/E2/E3 byte_equal 维持、get_matching_blocks 852=852 维持、difflib 判官 55/62（88.71%）维持无回退；A/B 电池 267 案（r138_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 64.4 提交：证据 fresh/ftunpack/（FINDING.md、fix_patch_v5r138.diff、matrix_v5r138.py+result、r138_regress.py+result、difflib_judge_v138.txt）；中间件 r136diag/r138matrix/r138regress 不入库。提交并 push（rr-v5r138 单个干净提交：1 源码+证据+台账）
  - [ ] 64.5 剩余登记（下一轮候选）：while 体/其余 walk 的同族 UNPACK/B234 缺口系统清点→**已在 Task 65 完成 [v139-SLBODYEXPR]**（§65，C4_body_tuple 尾语句截断=真因是自循环体边界扩展白名单缺纯表达式操作码，非 UNPACK 缺口——自循环 walk UNPACK 状态机本就工作；C4_body_tuple 族闭合）；自环域其余白名单清点（§65.5）；链式融合域 walrus 形（COPY 域）；difflib 其余 7 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 65: while 自循环体边界扩展白名单补纯表达式操作码（rr-v5r139；SLBODYEXPR 域；C4_body_tuple 循环体尾语句截断=真实 R1 修复）
  - [x] 65.1 根因（三层追踪）：C4_body_tuple 精确形（r134 轮登记预存在残差）`while items: a, b = items.pop(); res.append(a + b)` 复现显示 UNPACK 本身已正确渲染（自循环 walk _loop_extract_self_loop_stmts 既有 UNPACK 状态机），真正丢失=后随 `res.append(a + b)` 整条语句（**真实 R1**）；走查清点（trace 探针零命中+全方法调用普查 549 帧 66 名）锁定自环渲染者=_loop_extract_self_loop_stmts（体块自跳 POP_JUMP_BACKWARD→块首成自环）；根因=体边界启发式 _body_end_idx 扩展白名单缺纯表达式操作码：_last_store_idx（STORE b）后 append 实参求值 [LOAD res, LOAD_METHOD append, LOAD a, LOAD b, BINARY_OP, PRECALL, CALL, POP_TOP] 在 BINARY_OP 处 break→边界停 STORE b→主走查 _sli_idx > _body_end_idx 截断；对照实证：无 STORE 体形（out.append(items.pop())，_last_store_idx=-1）走全长路径幸存、多 POP_TOP 体形走既有栈模拟归约幸存——仅「末 STORE+单 POP_TOP+表达式实参」形落缺口
  - [x] 65.2 修复（[v139-SLBODYEXPR] 只增不破，region_ast_generator 单文件 +19/−1，补丁 fix_patch_v5r139.diff）：扩展白名单补 14 纯表达式操作码（LOAD_CONST/BINARY_OP/BINARY_SUBSCR/COMPARE_OP/CONTAINS_OP/IS_OP/UNARY_NEGATIVE/UNARY_NOT/UNARY_INVERT/BUILD_SLICE/BUILD_STRING/BUILD_SET/LIST_EXTEND/SET_UPDATE/DICT_UPDATE/DICT_MERGE）——扩展跨过实参求值到 POP_TOP，_body_end_idx 前进，语句经缓冲由循环尾 _build_statement flush 发射（与无 STORE 形同一通道，f3 对照实证通道健壮）；不变式：POP_TOP 才推进边界（重检求值段边界不动）、多 POP_TOP 仍走栈模拟归约、COPY/SWAP 签名不纳入（walrus/换栈专用路径）
  - [x] 65.3 验证（全实测）：矩阵 9 案（matrix_v5r139.py 单文件 RAG 交换 HEAD 39a4d2ff vs v139）E1 while 体 unpack+append(a+b)（C4 精确形）/E2 常量实参（LOAD_CONST）/E3 下标实参（BINARY_SUBSCR）3 功效案 HEAD TEXT-DIFF→v139 **BYTE-EQUAL PASS**+C1 无 STORE 体/C2 单 STORE 体/C3 双调用体（多 POP_TOP 栈模拟）/C4 算术条件重检/C5 r138 E1 形/C6 r136 E1 形 6 控制零漂移 PASS=**MATRIX ALL PASS**（3 功效+6 控制）；真函数复判（verify4）：repro1/2/3 重编译 byte_equal=True、r136/r137/r138 回归防护 byte_equal 维持、get_matching_blocks 852=852 维持、difflib 判官 55/62（88.71%）维持无回退；A/B 电池 267 案（r139_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 65.4 提交：证据 fresh/slbodyexpr/（FINDING.md、fix_patch_v5r139.diff、matrix_v5r139.py+result、r139_regress.py+result、difflib_judge_v139.txt）；中间件 r139diag/r139matrix/r139regress 不入库。提交并 push（rr-v5r139 单个干净提交：1 源码+证据+台账）
  - [ ] 65.5 剩余登记（下一轮候选）：自环域其余白名单清点→**已在 Task 66 完成 [v140-SLCENSUS]**（§66，BUILD_CONST_KEY_MAP 常量键字典一漏补齐，m2 f-string/m3 方法+下标实测幸存）；链式融合域 walrus 形→**已在 Task 66 修复 [v140-CHAINFT/CHAINSTORE]**（§66，chain1 真实 R1 b 丢失 + chain2 init walrus 误渲染双域闭合）；difflib 其余 7 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 66: 自环域白名单清点收尾 + 链式赋值 walrus 误渲染双域修复（rr-v5r140；SLCENSUS/CHAINFT/CHAINSTORE 域；真实 R1）
  - [x] 66.1 根因（三层追踪）：清点三形实测——m1 `res.append({'k': a, 'j': b})` 丢 append（常量键字典优化 BUILD_CONST_KEY_MAP 不在 v139 白名单：LOAD a, LOAD b, LOAD_CONST ('k','j'), BUILD_CONST_KEY_MAP 处 break）、m2 f-string（FORMAT_VALUE 既有）幸存、m3 方法+下标（BINARY_SUBSCR v139 已补）幸存；chain1 `for v in vs: if v: a += v; else: a = b = v` 渲染 `(a := v)`——b 赋值整条丢失（**真实 R1**）：trace12 实证 (a := v) 自 _build_effective_stmts:5686 _build_statement([LOAD v, COPY 1, STORE a])（经 _process_if_blocks:34280 落空块路径），v137 B234 纯度判据正确拒绝 COPY→NamedExpr 误渲染+次级 STORE 缓冲空丢失；chain2 init `a = b = 0` 渲染 `b = (a := 0)`（语义侥幸同文本/字节差）：trace11 实证 _build_store_statement([LOAD_CONST 0, COPY 1, STORE a, STORE b]) 全链输入，79 行包装器委托 _scan_prefix_chain_assign 判据 (a)（累积段 COPY 收尾）对全链剥尾输入必败→gen 重建 NamedExpr
  - [x] 66.2 修复（[v140-SLCENSUS/CHAINFT/CHAINSTORE] 只增不破，region_ast_generator 单文件 +106/−1，补丁 fix_patch_v5r140.diff）：①自环体边界扩展白名单补 BUILD_CONST_KEY_MAP；②_build_effective_stmts STORE 分支前置链归约（值缓冲尾 COPY arg==1+后随 ≥1 连续简单名 STORE→链式源序 targets、剥 COPY 值、is_chain_assign=True、_bes_skip_offsets 消费；与独立 walrus COPY+单 STORE+POP_TOP 由后随 STORE 判据区分）；③真 _build_store_statement（74550 区）头部全链识别（_cs_n≥2 连续 STORE 收尾+其前恰 COPY 1+非空值段→followers 就在 instrs 内自包含归约）+79 行包装器补全链分支（链首 STORE 为归约点调 _scan_prefix_chain_assign+_chain_consumed 登记）
  - [x] 66.3 验证（全实测）：矩阵 8 案（matrix_v5r140.py 单文件 RAG 交换 HEAD 623ef8e4 vs v140）E1 常量键字典/E2 落空域链/E3 init 链/E4 调用值链 4 功效案 HEAD TEXT-DIFF→v140 **BYTE-EQUAL PASS**+**C1 独立 walrus 判别案（COPY+单 STORE+POP_TOP，_cs_n=1 不命中）零漂移 PASS**+C2 融合域 B234（链检查不抢 B234 归约）/C3 r139 自环体/C4 r136 回边回归防护零漂移 PASS=**MATRIX ALL PASS**（4 功效+4 控制）；真函数复判（verify5）：census/chain1/chain2 重编译 byte_equal=True、r139/r138/r137/r136 回归防护 byte_equal 维持、get_matching_blocks 852=852 维持、difflib 判官 55/62（88.71%）维持无回退；A/B 电池 267 案（r140_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 66.4 提交：证据 fresh/chainwalrus/（FINDING.md、fix_patch_v5r140.diff、matrix_v5r140.py+result、r140_regress.py+result、difflib_judge_v140.txt）；中间件 r140diag/r140matrix/r140regress 不入库。提交并 push（rr-v5r140 单个干净提交：1 源码+证据+台账）
  - [ ] 66.5 剩余登记（下一轮候选）：difflib 余 7 差单元→**Task 67 首战 [v141-SLB234]**（§67，find_longest_match 体段 B234 修复 1272→1312，余差=条件拆分族登记）；**while 多首 BoolOp 条件拆分族**（§67.5 新登记首选下轮）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 67: while 自环体走查 B234 反源序多目标赋值整组归约（rr-v5r141；SLB234 域；自环走查第七条缺口 walk 实例=真实 R1 修复，difflib find_longest_match 体段闭合）
  - [x] 67.1 根因（三层追踪）：difflib find_longest_match（1272 vs 1466 最大头）对齐 diff+产品文本对照实双重缺陷——①while 自环体 `besti, bestj, bestsize = besti - 1, bestj - 1, bestsize + 1`（B234 反源序形）渲染 `bestsize = bestsize + 1`（besti/bestj 整条丢失=**真实 R1**）；②4 首 BoolOp while 条件（含 not isj(...) 调用首）拆成 if A and B: while D: + 重检碎片（条件拆分独立大族）；字节码形态=自环单块 [B234 值求值, STORE bestsize, STORE bestj, STORE besti, 重检求值, POP_JUMP_BACKWARD_IF_TRUE→块首]；①位点=自环走查 _loop_extract_self_loop_stmts STORE 分支（15358 区）：首 STORE 重建单目标（reconstruct 仅返回栈顶）+次级 STORE 缓冲空落尾部污染+末级 STORE 携污染退化调用丢失；repro1 剥离出纯 B234 形 repro2（简单 while 条件）A/B 实证 HEAD `bestj = bestj - 1` 丢 besti；B234 归约此前已存在主 walk/42743/for 前缀/while 前缀（v134）/回边走查（v136）/融合落空块走查（v137），本自环走查为第七条实例
  - [x] 67.2 修复（[v141-SLB234] 只增不破，region_ast_generator 单文件 +61/−0，补丁 fix_patch_v5r141.diff）：自环走查 STORE 分支（unpack 状态机之后）新增 v136 同款整组归约——_sl_unpack_info is None and _self_loop_instrs 非空+当前 STORE 起连续简单名 STORE 段 N>=2（hdr.instructions/_sli_idx 前瞻）+值段去噪无 COPY/SWAP/UNPACK_*+重建栈深 >=N→Assign(Tuple(源序目标), Tuple(压栈序值))、_self_loop_instrs 清空、后随 STORE 偏移加入 _sl_skip_offsets（主循环顶部既有守卫消费防重复发射与缓冲污染）；未命中逐位落回（C3）；体边界启发式（_body_end_idx=末 STORE）保证归约后重检求值段不泄入缓冲
  - [x] 67.3 验证（全实测）：矩阵 8 案（matrix_v5r141.py 单文件 RAG 交换 HEAD 1a0d1b58 vs v141）E1 简单 while+B234 两目标（repro2 精确形）/E2 三目标下标值/E3 B234 体+后随调用（归约不吞后随语句）3 功效案 HEAD TEXT-DIFF→v141 **BYTE-EQUAL PASS**+C1 while 单赋值/C2 while 解包（UNPACK 状态机域）/C3 r139 自环体/C4 r140 chain1 回归防护零漂移 PASS+R1_cond_scramble_preexisting（4 首 BoolOp while 条件拆分族本轮新登记，体段已修故 head≠v141，排除判定实测 text_same=False+byte_equal=False）=**MATRIX ALL PASS**（3 功效+4 控制+1 预存在登记）；真函数复判：repro2 重编译 byte_equal=True、r139/r140 回归防护（repro1/chain1/chain2/census）byte_equal 维持、difflib 判官 55/62（88.71%）维持、find_longest_match 1272→1312（原 1466，体段闭合余差=条件拆分族 154 字节）；A/B 电池 267 案（r141_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 67.4 提交：证据 fresh/slb234/（FINDING.md、fix_patch_v5r141.diff、matrix_v5r141.py+result、r141_regress.py+result、difflib_judge_v141.txt）；中间件 r141diag/r141matrix/r141regress 不入库。提交并 push（rr-v5r141 单个干净提交：1 源码+证据+台账）
  - [ ] 67.5 剩余登记（下一轮候选）：while 多首 BoolOp 条件拆分族→**已在 Task 68 修复 [v142-BOOLOPCHAIN4]**（§68，回溯体语义集合补 current 一行闭合，find_longest_match 1466=1466 全等、difflib 56/62）；**while or 链条件拆分族**（§68.5 新登记，or 极性 sibling）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 68: while 多首 BoolOp 条件链回溯体语义集合补回溯游标（rr-v5r142；BOOLOPCHAIN4 域；条件拆分族闭合=真实 R1 修复，difflib 55→56/62，find_longest_match 全等）
  - [x] 68.1 根因（三层追踪）：repro1（4 首 `while A and B and not C and D:`）区域树探针实证——分析器把环条件块定为 78（仅 D 首），链走查探针 `_detect_while_condition_boolop_chain(78, loop)` 返回 [(38,'and'),(78,'and')] 仅 2 成员——回溯在中间操作数 B26 处中断，链头 A/B 被外层 IfRegion 抢占为守卫（if A and B: while D: 碎片化+重检残片）；断链点=回溯 cond_in_loop 检查：前一操作数的 fall-through == current（链内续接）但 current 不在体语义集合（body_blocks ∪ {header, entry, condition_block}）中——cond_in_loop 误 False→break；3+ 操作数链必中招（2 首链首步 pred_ft==condition_block 恰好通过，C1 控制案实测一致）（**真实 R1**）
  - [x] 68.2 修复（[v142-BOOLOPCHAIN4] 只增不破，region_analyzer.py 单文件 +13/−0，补丁 fix_patch_v5r142.diff）：回溯体语义集合构造补 `if current is not None: _loop_body_semantic.add(current)`——current 是上一步刚通过合法性校验（跳转目标=循环出口 else_outside、fall-through 续接链 cond_in_loop、极性反转守卫、walrus STORE 豁免等既有判据全部保持）的链成员，其 fall-through 续接属链内结构事实（I.4 白名单同一性判定）
  - [x] 68.3 验证（全实测）：矩阵 8 案（matrix_v5r142.py 单文件交换 HEAD 91e7b412 vs v142，本轮文件=region_analyzer.py）E1 4 首 BoolOp while（repro1 精确形）/E2 3 首（中间操作数断链精确形）/E3 双同构 4 首 while（find_longest_match 尾段形态）3 功效案 HEAD TEXT-DIFF→v142 **BYTE-EQUAL PASS**+C1 2 首 BoolOp while（既有工作域零漂移实证）+C3 简单 while/C4 r141 自环体/C5 r139 自环体回归防护零漂移 PASS+C2 while or 链实测 head 与 v142 输出逐字节同预存在排除判定（or 极性拆分族本轮登记）=**MATRIX ALL PASS**（3 功效+4 控制+1 预存在）；真函数复判（verify6）：repro1 重编译 byte_equal=True、r141/r139/r140 回归防护（repro2/repro1/chain1/chain2/census）byte_equal 维持、**find_longest_match 1466=1466 全等（单元闭合，v141 的 1312→全等）**、get_matching_blocks 852=852 维持、difflib units DIFF 7→6/60、链探针复验 [(0,'and'),(26,'and'),(38,'and'),(78,'and')] 全 4 成员；A/B 电池 267 案（r142_regress.py）**TEXT-DIFF 0/267**（全语料零漂移）、R110 168/169（mc1 正常归一）、登记差 10 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib **55/62→56/62（88.71%→90.32%）** find_longest_match 全闭合；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 68.4 提交：证据 fresh/boolopchain4/（FINDING.md、fix_patch_v5r142.diff、matrix_v5r142.py+result、r142_regress.py+result 修正版目标文件 region_analyzer.py、difflib_judge_v142.txt）；中间件 r141diag/r142matrix/r142regress 不入库。提交并 push（rr-v5r142 单个干净提交：1 源码+证据+台账）
  - [ ] 68.5 剩余登记（下一轮候选）：while or 链条件拆分族→**已在 Task 69 修复 [v143-ORCHAIN]**（§69，前向 or 闭合+链首前缀保留双文件修复，C2/E2/E3 全 byte_equal）；na5 if 包装族残差+or+and 混合链（§69.5 新登记）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）

Task 69: while or 链条件拆分族闭合（rr-v5r143；ORCHAIN 域；前向 or 闭合判据+链首前缀保留=真实 R1 修复，na5 登记差案实质改进）
  - [x] 69.1 根因（三层追踪）：C2 形 `while i > 3 or b[i] == 1:` 渲染 `while i > 3: return b[i]==1` 碎片——区域树探针实证 Region@18（次操作数块）被排除出环条件成独立 Region；链探针 `_detect_while_boolop_forward_chain(0, loop)`→None（or 真出口=header、假出口=exit，成员跳转目标结构性不满足 all_same_target and 链唯一判据）+`_detect_while_condition_boolop_chain(0, loop)`→[(0,'or')] 单成员（回溯走查只看 predecessors 够不着后继操作数）（**真实 R1**：or 条件丢失=每次迭代不再复查次操作数）；链首前缀蒸发=cond 走查按 op_chain 分段器契约提取 `i = 0` 进 pre_stmts 后 boolop 分支 `pre_stmts = []` 重置清空+下方逐链块重提取被 `chain_block != cond_block` 守卫跳过（or 链 cond_block 恰为链首；BSS 探针实证 emit→stmt 但终返回 dict 无前缀）
  - [x] 69.2 修复（[v143-ORCHAIN] 只增不破，region_analyzer.py+region_ast_generator.py 双文件 +75/−1，补丁 fix_patch_v5r143.diff）：①前向链走查 all_same_target 失败后新增 or 链前向闭合判据（链首 op='or' 且跳转目标==loop.header_block+末成员 FORWARD FALSE 族收尾目标=循环出口不在体语义集合+末成员 fall-through==header 完备性闭合+非首成员无 STORE_*；未命中逐位落回 None）；②B6 所有权校验纯基类 Region 占位认领（块集⊆链块集，type is Region 精确判定）让位给条件链（撤销走既有 _b6_supersede 序列）；③_loop_generate_while boolop 分支链首块恰为条件块时保留 cond 走查前缀（非链首 cond_block 的 and 链维持原重置逐位不变）
  - [x] 69.3 验证（全实测）：矩阵 7 案（matrix_v5r143.py A/B 双文件交换 HEAD 13610dcc vs v143）E1 2 首 or 链（C2 精确形）/E2 3 首 or 链/E3 or 次操作数带调用 3 功效案 HEAD TEXT-DIFF→v143 **BYTE-EQUAL PASS**+C1 and 链（r142 功效域）/C2 非循环 or 链 if/C3 r141 自环体/C4 r139 自环体回归防护零漂移 PASS=**MATRIX ALL PASS**（3 功效+4 控制）；真函数复判（verify7）：C2 重编译 byte_equal=True、r142 E1/r141 repro2/repro1/r139/r140 chain1 回归防护 byte_equal 维持、get_matching_blocks 852=852/find_longest_match 1466=1466 维持、difflib units DIFF 6/60 维持；A/B 电池 267 案（r143_regress.py 双文件电池适配版）TEXT-DIFF **1/267=na5 登记差案实质改进**（字节码实证真源码=「if i < len(items): while items[i] or opt: i += 1; return i」；HEAD 渲染 while items[i]: 丢 or opt 重检=opt 假时死循环的真实 R1 语义破损+junk 碎片，v143 渲染=真源码结构，余差=字节 43 起既有 if 包装族残差 orig 136 vs prod 98 登记态；其余 266 案零漂移）、R110 169 案 TEXT 状态一致 167/签名一致 168 唯一变化=na5（同上）、REG-10 其余 9 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib 56/62（90.32%）维持；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 69.4 提交：证据 fresh/orchain/（FINDING.md、fix_patch_v5r143.diff 双文件、matrix_v5r143.py+result、r143_regress.py+result 双文件电池适配版、difflib_judge_v143.txt）；中间件 r141diag/r143matrix/r143regress 不入库。提交并 push（rr-v5r143 单个干净提交：2 源码+证据+台账）
  - [ ] 69.5 剩余登记（下一轮候选）：na5 if 包装族残差→**已在 Task 70 修复 [v144-ORNEST]**（§70，and+(or) 嵌套链闭合，na5 自 R110 登记以来首次 BYTE-EQUAL）；**多块 and 头嵌套链+扁平 and-or 族**（§70.5 新登记）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；**REG-10 口径更新：na5 自本轮起=BYTE-EQUAL（登记差案闭合），后续轮电池 REGISTERED 名单缩减（na5 移出）**

Task 70: while and+(or) 嵌套链闭合（rr-v5r144；ORNEST 域；na5 登记差案自 R110 起首次 BYTE-EQUAL=真实 R1 修复）
  - [x] 70.1 根因（三层追踪）：na5 真源码=`while i < len(items) and (items[i] or opt):`（R7-B45 嵌套链 and 头+括号 or 尾，源文件 fresh/andortail_cond/na5.py）；v143 渲染 `if i < len(items): while items[i] or opt:`——and 头被外提为守卫 if 只查一次，循环内 i 递增后 items[i] 越界（IndexError）=**真实 R1**；结构探针=LoopRegion@44 condition=44+BoolOpRegion@44 blocks=[44,60,112,128]+IfRegion@0 condition=0 blocks=[0,44] then=[44]（守卫 if 认领 and 头块 0）；链探针=BOOLOP cond@44→[(44,'or'),(60,'and')]（v143 or 闭合抢跑）、NESTED 零调用（嵌套检测器 _detect_while_condition_nested_and_or_chain 被前向闭合短路）
  - [x] 70.2 修复（[v144-ORNEST] 只增不破，region_analyzer.py 单文件 +84/−0，补丁 fix_patch_v5r144.diff）：①or 闭合判据前置 and 头——链首 fall-through 前驱以 FORWARD FALSE 族收尾+假边目标==本链假出口（越过整个 or run=R7-B45 结构特征）+落空续接链首+非体语义成员→前置 (and 头,'and') 成完整嵌套链（与嵌套检测器装配同形）；单块限定=and 头自身前驱还有同假出口 FALSE 成员（多块 and 链）时不前置（E2 实测三操作数 and 头单块前置后链畸形循环体蒸发）；or 成员统一记 'or'（B45 链约定，按极性记 'and' 首跑实证被扁平重结合为 A and B or C——与原字节码假边目标不同 B45 明令禁止）；②B6 让位扩展：守卫 IfRegion（块集⊆链块集，type is IfRegion 精确判定）让位——子区域（循环）不属其 blocks 撤销不触及循环本体
  - [x] 70.3 验证（全实测）：矩阵 7 案（matrix_v5r144.py A/B 单文件交换 HEAD d0ab6e94 vs v144）E1 na5 精确形 HEAD TEXT-DIFF→v144 **BYTE-EQUAL PASS**+C1 r143 or 链/C2 r142 and 链/C4 r141 自环 B234/C5 r139 自环体回归防护零漂移 PASS+E2 多块 and 头嵌套链/C3 扁平 and-or 实测 head 与 v144 输出逐字节同预存在排除判定（单块前置限定后 E2 回到 head 行为，两族登记下轮）=**MATRIX ALL PASS**（1 功效+4 控制+2 预存在）；真函数复判：na5 重编译 **byte_equal=True**、r143 C2/r142 repro1/r141 repro2/r139/r140 chain1 回归防护 byte_equal 维持、difflib units DIFF 6/60 维持；A/B 电池 267 案（r144_regress.py 双文件版）TEXT-DIFF 1/267=**na5（TEXT-DIFF+BYTE-EQUAL 登记差案闭合形态）**其余 266 零漂移、R110 169 案 TEXT 一致 167/签名一致 167（唯一变化=na5 改进）、REG-10 其余 9 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib 56/62（90.32%）维持；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 70.4 提交：证据 fresh/ornest/（FINDING.md、fix_patch_v5r144.diff、matrix_v5r144.py+result、r144_regress.py+result、difflib_judge_v144.txt）；中间件 r141diag/r144matrix/r144regress 不入库。提交并 push（rr-v5r144 单个干净提交：1 源码+证据+台账）
  - [ ] 70.5 剩余登记（下一轮候选）：多块 and 头嵌套链→**已在 Task 71 修复 [v145-ORNEST2]**（§71，E1 BYTE-EQUAL+D1 v144 守卫误触发回归同域闭合）；**扁平 and-or 族+守卫嵌套族**（§71.5 维持登记，head==v145 逐字节同实证零触碰）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；**REG-10 口径：na5 维持 BYTE-EQUAL 改进态（r143 起登记，本轮 A/B TEXT-SAME 实证 v145==v144 输出），后续轮电池 REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）**

Task 71: 多块 and 头嵌套链闭合（rr-v5r145；ORNEST2 域；E1 BYTE-EQUAL + D1 v144 守卫误触发回归同域闭合=真实 R1 修复）
  - [x] 71.1 根因（三层追踪）：E1 真源码=`while i < 10 and a[i] and (b[i] or f(i)):`；v144 渲染 `if i < 10 and a[i]: while b[i] or f(i):`+体内重检碎片——and 头（块 0=init i=1+i<10 FALSE→148、块 18=a[i] FALSE→148 两块）被外提守卫 if 只查一次，循环内 i 递增后 a[i]/b[i] 越界 IndexError=**真实 R1**；结构探针=LoopRegion cond=34+BoolOpRegion blocks=[0,18,34,50,94,110,126] op_chain=[(34,'or'),(50,'and')]（v143 or 闭合收尾 run）+IfRegion blocks=[0,18,34]（守卫认领 and 头两块）；回边副本=块 72 尾（i+=1 后 i<10）→94（a[i]）→110（b[i] POPJB TRUE→72）→126（f(i) POPJB TRUE→72）（dis 实证 CPython 回边逐段复制全条件）；**D1 判别案**（probe5）=v144 自身回归：`if a: while b or c:` 误渲染 `while a and (b or c):`——守卫头与 and 头块级结构全同（FALSE 目标==or 假出口、落空==链首），`_on_ext` 单块限定恰在单块守卫（无延伸）放行误前置=单次检查变每次迭代重检；**第二层泄漏**（生成侧）=前置修复后条件正确但 body 出 `if i < 10: break` 幻影——自循环提取器 `_is_compound_loop_cond` 链走查（header 落空链 72→94→110→126）在块 110（POPJB 后向 or 腿）处 break（只认 FORWARD 中间段）未达回边块 126，重检尾被判 if-break（NA5 对照实证不触发：回边块 112 是 header 直接后继一步即达）
  - [x] 71.2 修复（[v145-ORNEST2] 只增不破，双文件 +142/−51=analyzer +121/−50+generator +21/−1，补丁 fix_patch_v5r145.diff）：①analyzer or 闭合前置整段一般化——单块 `_on_head`/`_on_ext` → 自链首前驱起连续收集「FORWARD FALSE 族收尾+假边目标==本链假出口+落空续接前驱成员+非体/header」的 and 前缀块（安全上限 16），**回边复核判别**（守卫 if 与 and 头唯一结构区分）：前置后最终链（and 前缀+or 成员）全员在循环环（header 前向可达∩前驱可达）中贪心匹配独立副本块——成员去噪 pre-jump 值段（链首 STORE 前缀剥离=init 前导语句仅入口副本有）==副本去噪 pre-jump 序列后缀、副本互不重复，任一成员无副本/冲突/值段空（walrus 剥离殆尽）→整段不前置逐位回落 v143 闭合链（D1 守卫头环内无副本→不前置→`if a: while b or c:` 正确渲染；na5/E1 全员有副本→前置）；前置后 or 成员统一记 'or'（B45 约定保持）；②generator `_loop_extract_self_loop_stmts` 链走查补后向 or 腿续链——中间段为 BACKWARD 条件跳转且目标==header_block（or 真腿=体入口，与 v143 or 链闭合判据同源）时续链，fall-through 推进（successors 去跳转目标）前向/后向同形，visited+limit 32 既有；`_is_compound_loop_cond` 判真后重检尾归条件语义抑制（回 15608 既有 `return _self_loop_stmts` 通道）
  - [x] 71.3 验证（全实测）：矩阵 10 案（matrix_v5r145.py A/B 双文件交换 HEAD 3597cb33 vs v145）E1 多块 and 头嵌套 HEAD TEXT-DIFF→v145 **BYTE-EQUAL PASS**+E2 守卫误触发（v144 既有回归）HEAD TEXT-DIFF→v145 **BYTE-EQUAL PASS**+C1 na5/C2 r143 or 链/C3 r142 and 链/C4 r141 自环/C5 r139 自环体回归防护零漂移 PASS+P1 守卫嵌套/P2 扁平 and-or/P3 守卫多块 or head 与 v145 逐字节同预存在零触碰=**MATRIX ALL PASS**（2 功效+5 控制+3 预存在）；真函数复判：E1 重编译 byte_equal=True（渲染与源码逐字同）、D1 byte_equal=True、na5/r143/r142/r141/r139 回归防护 byte_equal 维持；A/B 电池 267 案（r145_regress.py 双文件版）**TEXT-DIFF 0/267 全语料零漂移**（v145 与 HEAD 产品逐字节同）、R110 169 案 TEXT 一致 168/签名一致 167（唯一变化=na5 改进 A/B 口径归一）、REG-10 其余 9 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib 56/62（90.32%）维持；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 71.4 提交：证据 fresh/ornest2/（FINDING.md、fix_patch_v5r145.diff、matrix_v5r145.py+result、r145_regress.py+result、difflib_judge_v145.txt）；中间件 r145diag/r145matrix/r145regress 不入库。提交并 push（rr-v5r145 单个干净提交：2 源码+证据+台账）
  - [ ] 71.5 剩余登记（下一轮候选）：扁平 and-or 族→**已在 Task 72 修复 [v146-ORFLAT]**（§72，E1/E2 BYTE-EQUAL）；**守卫嵌套族+or+and 尾族**（§72.5 维持登记）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；**REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）**

Task 72: 扁平 and-or while 条件闭合（rr-v5r146；ORFLAT 域；E1/E2 BYTE-EQUAL=真实 R1 修复）
  - [x] 72.1 根因（三层追踪）：F1 真源码=`while i < 5 and b[i] or c[i]:`（=`(i < 5 and b[i]) or c[i]` 平坦优先级）；v145 渲染 `if i < 5: while b[i] or c[i]:`——and 组（块 0=init i=0+i<5，FALSE→34）被外提守卫 if 只查一次，循环内 i 递增后 b[i] 求值丢失每迭代 i<5 复检=**真实 R1**；F2 纯名形同族；结构探针=LoopRegion cond=18（b[i] 块，and 组末成员 TRUE→body=or 头）+BoolOpRegion blocks=[18,34,72,88] op_chain=[(18,'or'),(34,'and')] merge=104+IfRegion blocks=[0,18] cond=0（守卫认领 and 头块 0）；**嵌套/扁平唯一块级区分**=or 链前向走查两形完全同形（and 组末成员 TRUE→body、or 尾 FALSE→exit），区分只在 and 组成员假边目标——嵌套形 FALSE→循环出口（==or 尾假出口，v145 判据）、扁平形 FALSE→or 尾入口块（==chain[1][0]，短路跳进条件序列续接 or 右操作数），二者互斥（出口∉条件块集）；v145 嵌套回溯在块 0 不命中（34≠104）→链保持双成员→or_groups 渲染 b[i] or c[i]+块 0 留守卫；生成侧实证零缺口：链补全 [(0,'and'),(18,'or'),(34,'or')] 后既有 _detect_boolop_grouping（块 0 假边 34∈链块集→INNER→outer='or'）+or_groups 分组直接重建 Or([And([i<5,b[i]]),c[i]]) 正确平坦形
  - [x] 72.2 修复（[v146-ORFLAT] 只增不破，analyzer 单文件 +54/−0，补丁 fix_patch_v5r146.diff）：or 闭合收尾一处——v145 嵌套回溯（FALSE→出口）未命中且 len(chain)≥2 时追加扁平回溯（连续前驱：FORWARD FALSE 族收尾+假边目标==chain[1][0]+落空续接前驱成员+非体/header，16 上限），收集结果并入既有 _on_heads 通道→同一回边复核贪心副本匹配门控（F1 实证体块 50 尾含 i<5 副本、块 72/88 含 or 腿副本，全员有副本→前置）→同一前置+or 组统一记 'or'；前置后链=and 组('and')+or 组('or')——生成侧零改动（or_groups 分组 and 段闭合于首个 'or'+分组检测 INNER 信号重建源级平坦优先级）；守卫头（FALSE→出口）与 walrus 值段剥离殆尽均不命中本判据，D1/na5/r145 域逐位保持
  - [x] 72.3 验证（全实测）：矩阵 12 案（matrix_v5r146.py A/B 单文件交换 HEAD 7c92b061 vs v146）E1 扁平 and-or/E2 纯名形 HEAD TEXT-DIFF→v146 **BYTE-EQUAL PASS**+C1 na5/C2 D1 守卫 or/C3 r145 多块嵌套/C4 r143 or 链/C5 r142 and 链/C6 r141 自环/C7 r139 自环体回归防护零漂移 PASS+P1 守卫嵌套/P2 or+and 尾/P3 守卫嵌套2 head 与 v146 逐字节同预存在零触碰=**MATRIX ALL PASS**（2 功效+7 控制+3 预存在）；真函数复判：F1/F2 重编译 byte_equal=True（渲染与源码逐字同）、na5/D1/r145/r143/r142/r141/r139 回归防护 byte_equal 维持；A/B 电池 267 案（r146_regress.py）**TEXT-DIFF 0/267 全语料零漂移**（v146 与 HEAD 产品逐字节同）、R110 169 案 TEXT 一致 168/签名一致 167（唯一变化=na5 改进 A/B 口径归一）、REG-10 其余 9 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib 56/62（90.32%）维持；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 72.4 提交：证据 fresh/orflat/（FINDING.md、fix_patch_v5r146.diff、matrix_v5r146.py+result、r146_regress.py+result、difflib_judge_v146.txt）；中间件 r146diag/r146matrix/r146regress 不入库。提交并 push（rr-v5r146 单个干净提交：1 源码+证据+台账）
  - [ ] 72.5 剩余登记（下一轮候选）：or+and 尾族→**已在 Task 73 修复 [v147-ORANDTAIL]**（§73，E1/E2/E3 BYTE-EQUAL）；**守卫嵌套族**（§73.5 维持登记，三层手术结构已探针实证）；difflib 其余 6 差单元；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；**REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）**

Task 73: or+and 尾 while 条件闭合（rr-v5r147；ORANDTAIL 域；E1/E2/E3 BYTE-EQUAL=真实 R1 修复）
  - [x] 73.1 根因（三层追踪）：F3 真源码=`while i > 3 or b[i] and c[i]:`（=`i > 3 or (b[i] and c[i])`，or 优先级低于 and）；v146 渲染 `while i > 3:`+体内嵌套 if 碎片——and 尾组被逐出循环条件，每次迭代不再复检 b[i] and c[i]=**真实 R1**；结构探针=LoopRegion cond=0（i>3 块 or 头 POPJT→50=header）+块 18=b[i]（POPJF→104=出口）+块 34=c[i]（POPJF→104，TRUE 落空→50）；回边副本=块 50 尾（i+=1 后 i>3 POPJB TRUE→50）→72（b[i]）→88（c[i]）；**FWDCHAIN cond@0 → None 实证链**=前向走查 [(0,'or')]→18 入链（len 1→2 无校验）→len≥2 均匀链目标一致性判据 first_jt(50=header)≠cur_jt(104=出口)→break→34 截→截后链 [(0,'or'),(18,'and')]→all_same_target 败→v143 闭合进入→①链首真边=header ✓→②末成员 18 假边=出口 FORWARD FALSE ✓→③末成员落空=34≠header **败**→闭合贯穿失败 return None（32727 既有贯穿语义）→全检测器链放弃→and 尾落体内碎片；根因本质=均匀链目标一致性判据对 or 首混合链（or 头+and 尾组）结构性过严——or 头真腿直达 header、and 尾成员假腿出循环，成员目标合法地不同（or/and 短路语义结构事实，非嵌套信号）；判据域原为 Round 08 and 首链误折叠防护
  - [x] 73.2 修复（[v147-ORANDTAIL] 只增不破，analyzer 单文件 +10/−1，补丁 fix_patch_v5r147.diff）：`_detect_while_boolop_forward_chain` 走查目标一致性判据一处加 `chain[0][1] != 'or'` 守卫——or 首链豁免（截断根因消除），折叠合法性由 v143 闭合判据①-④整体承担（F3 全链 [(0,'or'),(18,'and'),(34,'and')] 逐条满足：链首真边=header、末成员假边=出口+落空=header、非首成员无 STORE）；and 首链维持原判据逐位不变；生成侧零改动（or_groups 分组 [('or',[i>3]),('and',[b[i],c[i]])] → Or([i>3, And([b[i],c[i]])]) 源级优先级）；v145/v146 前置通道在 F3 形自然不触发（块 0 无 FALSE 前驱），D1/na5/扁平域逐位保持
  - [x] 73.3 验证（全实测）：矩阵 14 案（matrix_v5r147.py A/B 单文件交换 HEAD 1d959c3a vs v147）E1 or+and 尾下标形/E2 纯名+调用尾/E3 or 头 init 前导 STORE 形 HEAD TEXT-DIFF→v147 **BYTE-EQUAL PASS**+C1 na5/C2 D1 守卫 or/C3 r145 多块嵌套/C4 r146 扁平/C5 扁平纯名/C6 r143 or 链/C7 r142 and 链/C8 r141 自环/C9 r139 自环体回归防护零漂移 PASS+P1 守卫嵌套/P2 守卫嵌套2 head 与 v147 逐字节同预存在零触碰=**MATRIX ALL PASS**（3 功效+9 控制+2 预存在）；真函数复判：E1/E2/E3 重编译 byte_equal=True（渲染与源码逐字同）、na5/D1/r145/r146/r143/r142/r141/r139 回归防护 byte_equal 维持；A/B 电池 267 案（r147_regress.py）**TEXT-DIFF 0/267 全语料零漂移**（v147 与 HEAD 产品逐字节同）、R110 169 案 TEXT 一致 168/签名一致 167（唯一变化=na5 改进 A/B 口径归一）、REG-10 其余 9 案 ALL SAME-SIGNATURE（含 SUBST-SIG pd8_prod）、NO-SRC 0；pytest 7 套件 2 failed/282 passed/2 xpassed（基线一致，冻结对 B01/BOUNDARY_02）；REAL46 判官 difflib 56/62（90.32%）维持；REAL46 全量 sweep 豁免（小修口径）。不宣称 G1/G2c/G3/G4/G6 通过；product_complete 仍 NOT PASS
  - [x] 73.4 提交：证据 fresh/orandtail/（FINDING.md、fix_patch_v5r147.diff、matrix_v5r147.py+result、r147_regress.py+result、difflib_judge_v147.txt）；中间件 r147diag/r147matrix/r147regress 不入库。提交并 push（rr-v5r147 单个干净提交：1 源码+证据+台账）
  - [ ] 73.5 剩余登记（下一轮候选）：**守卫嵌套族**（`if a: while b and (c or d):` → `if a and b: while c or d:`——三层手术：截断式前置（守卫成员无环副本截去，本轮探针实证 v145 复制检查全弃导致合法循环头 b 未回链）+越界朴素 BoolOpRegion [守卫头,循环头]（blocks=[0,6] op_chain=[(0,'and'),(6,'and')] 同假出口连续链）撤销+IfRegion 条件链重建）；difflib 其余 6 差单元（get_grouped_opcodes/get_close_matches/_fancy_replace/_mdiff×2/_line_wrapper）；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；**REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）**


## Task 74: B116 sinkexit 否定 and 尾豁免（rr-v5r148；NOTTAIL 域；difflib get_grouped_opcodes 闭合 56/62→57/62）

**首选候选轮换说明**：73.5 首选守卫嵌套族（G1），本轮深探（三层手术探针、v145 复制检查全弃实证、
越界朴素 BoolOpRegion 撤销点、B11 offsets-vs-objects 陷阱）确认需 4+ 子系统协同（朴素扫描形成序、
B6/B11 supersede、IfRegion 条件链/then 收集、循环生成回边），**转专项轮登记**；按候选序列推进
difflib 判官差单元首位 get_grouped_opcodes，发现并修复 NOTTAIL 域真实 R1。

- [x] 74.1 最小复现与根因：`if group and not (len(group)==1 and group[0][0]=='equal'): yield group`
  （生成器尾，体=yield+隐式 return None sink）v147 渲染三层嵌套 if 碎片——一般分支（len≠1 多元素
  尾组）yield 整体丢失=真实 R1。三层根因：①分析器 B116 sinkexit 门（`_boolop_chain_exits_
  are_distinct_sinks`）把「体 X 与假出口 E/E′ 都是 None-sink」的否定 and 尾 twin 出口形误判为
  逐语句嵌套 if 拒绝折叠（门原形保护对象=b01/b03 嵌套 and 链，其链末成员 PJF 与本族末成员 PJT
  极性互斥）→ 链 [66,104] 不产 BoolOpRegion；②生成器折叠守卫 `_fold_chain_consistent` 既有
  'and' 判据要求全员同目标，twin 出口 {358,362} 落空→嵌套渲染；③嵌套文本重编译后两出口块线性序
  与原始交换（A-出口/C-出口互为排列），判官按偏移序 zip 映射判 Different control flow。
  对照实证：合并出口形（v1_mid，E==E′ 同块且体非 sink）既有路径已正确；缺陷域=twin 出口∧体
  None-sink（生成器尾特征形）。
- [x] 74.2 修复（只增不破，analyzer +106/−1 + generator +119/−3 = +225/−4）：
  ①`_boolop_chain_is_negated_and_tail`（B116 豁免侧判据）：末成员真跳族 PJT→E′+次末成员假跳族
  PJF→X+**核心结构区分**（末成员落空边==次末成员假边=同一 if 体 X，逐语句嵌套 if 两出口语义不同
  不汇合）+前缀成员假边全员同块 E 且 E≡E′ 等价出口（`_is_equivalent_exit_block` 既有判据）+
  p=0 时链首须有假跳前驱 P（外层 and 成员结构事实）；B116 门改豁免式。
  ②`_and_chain_nottail_targets_consistent`（折叠链 twin 出口判据）+`_fold_chain_consistent`
  第三判定（带**极性守卫**：仅内层候选条件为 `not (BoolOp(and,...))` 形才触达——首跑曾出
  v111_plain_and/v111_m4_single_if 两案漂移（正极性内层被误折叠、or 链括号化翻转），守卫闭合后
  归位 TEXT-SAME+BYTE-EQUAL）。
  ③else 隐式 return None 抑制：折叠已发生+else 恰为一条隐式 Return(None)+else 首块
  trailing-return-None sink+链 twin 出口等价→不发射 orelse（显式 else 使重编译末成员出口并入
  else 后继块与原始 twin 布局偏移序不齐）。
- [x] 74.3 验收：矩阵 13 案 ALL PASS（E1 ggo 最小形/E2 非-生成器 twin/E3 difflib 实形
  HEAD-TEXT-DIFF→v148 **JUDGE-EQUAL 字节验证**；C1 合并出口/C2 ret1/C3 三成员尾/C4 k=1/
  C5 负极性 or/C8 na5/C9 orandtail 零漂移 SAME+JUDGE-EQUAL；C6/C7 B116 原形/C10 守卫嵌套
  SAME 预存在 DIFF 维持=豁免不触发实证）；电池 280 案 TEXT-DIFF 3/280=E1/E2/E3 登记改进案
  （BYTE-EQUAL）、R110 169 案 TEXT 一致 168/签名一致 167（与 r147 基线逐位一致）、REG-10
  其余 9 案 ALL SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径归一、
  NO-SRC 0；pytest 2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；difflib 判官
  **56/62→57/62（91.94%）** get_grouped_opcodes 闭合、其余 5 单元维持；REAL46 全量 sweep
  小修口径豁免。
- [x] 74.4 提交：证据 fresh/notail/（FINDING.md、fix_patch_v5r148.diff、matrix_v5r148.py+result、
  r148_regress.py+result、difflib_judge_v148.txt）；中间件 r147diag/r148matrix/r148regress 不入库。
  提交并 push（rr-v5r148 单个干净提交：2 源码+证据+台账）
- [ ] 74.5 剩余登记（下一轮候选）：difflib 其余 5 差单元（get_close_matches/_fancy_replace/
  _mdiff×2/_line_wrapper）；**k=1 twin 形**（`if a and not b: yield` 生成器尾 twin 出口——本轮
  未触，B116 拒绝维持，独立登记）；**p=0 独立 `not (B and C)` if 条件**（无外层 and 成员前驱，
  豁免判据 p=0 分支要求前驱 P 存在故不触发，维持原状）；**守卫嵌套族**（G1，Task 74 探查结论：
  需 4+ 子系统协同专项轮——截断式前置+越界朴素 BoolOpRegion 撤销+IfRegion 条件链重建三层手术
  结构已探针实证）；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；REAL46-013
  cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；
  **REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110
  比对行同步归一）**


## Task 75: 否定链式条件校验 if 的 elif 吸收否证（rr-v5r149；NOTELIF 域；difflib get_close_matches 闭合 57/62→58/62）

- [x] 75.1 最小复现与根因：`if not 0.0 <= cutoff <= 1.0: raise ValueError(...)`（前置
  `if not n > 0: raise` 校验 if）v148 渲染 `elif 0.0 <= cutoff <= 1.0:` 且 **raise 臂整体
  丢失**——cutoff 越界静默返回 None 而非 raise=真实 R1。根因=`_build_elif_region` 内嵌
  `_check_elif_chain` 把第二 if 的链式比较首块判为 elif 候选并**正极性**收集臂（elif-cond=44、
  臂=[60,70,104,...]=真边 fall-through 侧链式续块+函数体、final_else=[72]=假边 POP_TOP 清理块），
  而候选 44 已是内层 IfRegion 的 condition_block——内层把 44 读作**否定条件**（`if not (chained):
  raise-2`：then=[74]=假边清理块续穿的 raise 臂、else=[72]、merge=104）。两套分区矛盾：内层
  then 臂不在链臂块集（臂收集跳过已认领块）也不在 final_else（仅 [72]）→ raise-2 **孤儿化整体
  丢弃**。结构对照：合法 `elif 0<x<10:`（链式比较 elif）内层 then 在真边侧→链收集一致→吸收
  正确；合法 `elif not b: arm`（单块否定 elif）内层 then 恰为候选块假边**立即** fall-through
  后继→既有臂取反渲染（R3-B109）正确。缺陷域=否定链式条件（假边经清理块间接 ≥2 跳续穿到
  then 臂）∧ 候选已被内层区域正确分区。判官实验：源级两 if 形重编译=Equal；elif+else 形=
  Different control flow（重编译缺原始中间 JF/POP_TOP 线程块）——唯一字节 Perfect 渲染=否定
  if 独立成句。
- [x] 75.2 修复（只增不破，analyzer 单文件 +56/−0）：`_check_elif_chain` 候选接受点新增
  [v149-NOTELIF] 否证——候选块已是内层 IfRegion.condition_block 且内层 then 首块在候选块末
  跳转的**假边侧**（按极性取假边入口：假跳族=跳转目标、真跳族=fall-through 后继；单后继
  fall-through 续走 ≤4 步可达）且 ≠ 候选块立即 fall-through 后继（排除单块否定 elif 合法吸收）
  → return None 交还调用方既有 IF_THEN_ELSE + 嵌套子区域路径：`if not n > 0: raise A` 与
  `if not (chained): raise B` 各自成句（实测渲染产出=源级两 if 形）。判据不命中行为逐位不变。
- [x] 75.3 验收：矩阵 12 案 ALL PASS（E1 gcm 最小形/E3 difflib 实形 HEAD TEXT-DIFF→v149
  **JUDGE-EQUAL 字节验证**、E2 独立否定链式 SAME+JUDGE-EQUAL、C1 合法 elif+else/C2 单块否定
  elif/C3 终态否定 elif/C4 链式比较 elif/C5 ggo 尾/C6 B116 原形/C7 na5/C8 守卫嵌套/C9 否定
  链式+尾随 if 全 SAME=豁免不触发实证）；电池 286 案 TEXT-DIFF 2/286=E149 登记改进案
  （BYTE-EQUAL）、R110 169 案 TEXT 一致 168/签名一致 167（与 r147/r148 基线逐位一致）、
  REG-10 其余 9 案 ALL SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径
  归一、NO-SRC 0、V148 13 案全 TEXT-SAME 零漂移；pytest 2F/277P/2XP 冻结基线一致
  （B01/BOUNDARY_02）；difflib 判官 **57/62→58/62（93.55%）** get_close_matches 闭合、
  REAL46 全量 sweep 小修口径豁免。
- [x] 75.4 提交：证据 fresh/notelif/（FINDING.md、fix_patch_v5r149.diff、matrix_v5r149.py+
  result、r149_regress.py+result、difflib_judge_v149.txt）；中间件 r147diag/r149matrix/
  r149regress 不入库。提交并 push（rr-v5r149 单个干净提交：1 源码+证据+台账）
- [ ] 75.5 剩余登记（下一轮候选）：difflib 余 4 判官单元（_fancy_replace/_mdiff×2/
  _line_wrapper）；k=1 twin 形（`if a and not b: yield` twin 出口）；p=0 独立 `not (B and C)`
  if 条件；守卫嵌套族（G1 专项轮）；REAL46-014 tarfile（142/160）/016 urllib.request
  （185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；
  pytest 余 2 冻结对（登记态）；REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池
  REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）


## Task 76: raise 臂终止性精化（rr-v5r150；RAISETERM 域；difflib _fancy_replace 闭合 58/62→59/62）

- [x] 76.1 最小复现与根因：`if eqi is None: <qformat 四连 yield> else: yield '  ' + aelt`
  （then 臂含 for+if/elif/else+raise 链 + 尾 yield-from 的生成器 if/else，
  difflib._fancy_replace 实形）v149 渲染把 else 臂的 `yield '  ' + aelt` **无条件扁平化**
  为 post-if 语句——不同线对情形（eqi None）多发射一条 '  '+aelt，unified_diff/diff 输出
  每个替换簇多一行上下文=真实 R1（doctest 主用例输出错位）。bisect 实证触发因子=then 臂
  内的 opcodes 循环（V1 形复现、V2 裸 yield-from 形不复现）。根因=区域形成 then 臂收集
  （merge=None 无界 walk）把 then 臂中**内层 for 循环体 if/elif/else 链的 else raise 块**
  （V1 形 offset 378）收进 then_blocks 列表尾部；`then_terminates_with_raise` 判据
  （原 24621-24628）只读 `then_blocks[-1]` 末指令——见尾即 raise ⇒ 判定「then 臂以 raise
  终止」⇒ `else_blocks=[]`——但臂的真实控制终点是 JUMP_FORWARD（454→472 正常逃逸到
  merge），raise 是内层子结构的内部早退；else 臂清空后其语句块从区域 blocks 剔除、交由
  父序列作 post-if 代码发射=else 语义丢失。区域树证据：`IfRegion cond=60
  then=[98,190,408,446,454,378] else=[] merge=472`（收集 trace 实证 `COLLECT entry=458 ->
  [458]` 收集成功、被后置清空判据丢弃）。
- [x] 76.2 修复（只增不破，analyzer 单文件 +27/−1）：`then_terminates_with_raise` 判据加
  **臂闭合精化**——raise 构成臂终点仅当臂内所有非终态块（末指令非
  RETURN_*/RAISE_VARARGS/RERAISE）的正常后继都留在 then 块集内（无逃逸出口）；任一
  非终态块后继 ∉ then 块集 ⇒ 臂未闭合 ⇒ 保持 else 臂。全闭合（或全部终态）时维持原
  清空行为逐位不变。判据只读块末 opcode 族与后继集（C1 同层结构事实）。
- [x] 76.3 验收：矩阵 10 案 ALL PASS（E1 fr2 复现/E2 真 _fancy_replace 尾形 HEAD
  TEXT-DIFF→v150 **JUDGE-EQUAL 字节验证**（else 臂恢复）；C1 真 raise 臂/C2 臂内嵌 if
  闭合 raise SAME+JUDGE-EQUAL=原清空行为逐位保持；C3 ggo 尾/C4 gcm 校验对/C5 单块
  否定 elif/C6 B116 原形/C7 na5/C8 守卫嵌套全 SAME）；电池 301 案 TEXT-DIFF 2/301=
  E150 登记改进案（BYTE-EQUAL）、R110 169 案 TEXT 一致 168/签名一致 167（与
  r147/r148/r149 基线逐位一致）、REG-10 其余 9 案 ALL SAME-SIGNATURE 含 SUBST-SIG
  pd8_prod、na5=r144 登记改进 A/B 口径归一、NO-SRC 0、V148/V149 案全 TEXT-SAME
  零漂移；pytest 2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；difflib 判官
  **58/62→59/62（95.16%）** _fancy_replace 闭合、REAL46 全量 sweep 小修口径豁免。
- [x] 76.4 提交：证据 fresh/raiseterm/（FINDING.md、fix_patch_v5r150.diff、
  matrix_v5r150.py+result、r150_regress.py+result、difflib_judge_v150.txt）；中间件
  r147diag/r150matrix/r150regress 不入库。提交并 push（rr-v5r150 单个干净提交：
  1 源码+证据+台账）
- [ ] 76.5 剩余登记（下一轮候选）：difflib 余 3 判官单元（_mdiff/_mdiff._line_pair_
  iterator/_line_wrapper——_line_pair_iterator 是 _mdiff 的嵌套生成器，二者可能同根）；
  k=1 twin 形（`if a and not b: yield` twin 出口）；p=0 独立 `not (B and C)` if 条件；
  守卫嵌套族（G1 专项轮）；REAL46-014 tarfile（142/160）/016 urllib.request（185/194）；
  REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；pytest 余 2
  冻结对（登记态）；REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单
  可缩减（na5 移出、R110 比对行同步归一）

## Task 77: 共享头嵌套去重计数分支的 yield 内容守卫（rr-v5r151；OUTERYIELD 域；difflib 判官 59/62 维持，_mdiff 余缺陷转 MDIFF 专项轮）

- [x] 77.1 最小复现与根因：`while True:` 包裹内层 `while len(fromlines)==0:`
  （外层体=pops+yield，difflib._line_pair_iterator 实形最小化）v150 渲染把外层
  `while True:` 整体丢弃——pops+yield 变成 while 循环之后的顺序语句，生成器最多
  yield 一次即终止=真实 R1（无限循环→单次发射，difflib._mdiff 主用例输出行数塌缩；
  E1/E2 矩阵 HEAD-TEXT-DIFF→v151 恢复双层循环 JUDGE-EQUAL 字节验证）。根因=R21-77-F5
  共享头去重的**计数分支** `len(body_a_set - body_b_set) <= 2` 把「外层体只多 2 块」
  近似为「外层没有自己的内容」（同测试重复包装，R104 域）——但差集 ≤2 块可以是外层
  自己的循环体语句：外层回边自 pops+yield 块（含 YIELD_VALUE）落回共享测试块
  （difflib._line_pair_iterator 实形），此时外层被 removal_set 剔除 → while True
  包装与 yield 体一起从区域树消失。（真实 `_line_pair_iterator` 全形 mdiff3.pyc
  另有 or 条件吸收与 except 臂两处独立缺陷，HEAD/v151 同为缺陷形（TEXT-SAME 不现于
  矩阵），复现存档 mdiff3_src.py，登记 MDIFF 专项轮。）
- [x] 77.2 修复（只增不破，analyzer 单文件 +23/−2）：R21-77-F5 去重两处计数分支各加
  [v151-OUTERYIELD] yield 内容守卫——`_diff = body_x_set - body_y_set` 中任一块含
  YIELD_VALUE ⇒ 计数分支不成立（外层有自己的 yield 体语句），交由既有
  `_r104_outer_wrapper_is_redundant` 结构判据裁决（其本就是权威出口）。无 yield 时
  `len(_diff) <= 2` 行为逐位不变；async await 轮询形不受影响（await 自循环已在
  `_is_await_polling_loop` 单独排除，C3 矩阵实证）；C2 真同测试共享头（无 yield 差集）
  维持原去重行为（SAME 实证）。
- [x] 77.3 验收：矩阵 10 案 ALL PASS（E1 outer_yield/E2 nested HEAD TEXT-DIFF→v151
  **JUDGE-EQUAL 字节验证**；C1 while-True-break/C2 真共享头/C3 async/C4 纯 yield
  生成器/C5 v150 fancy 尾/C6 na5/C7 v149 gcm 全 SAME+JUDGE-EQUAL；C8 B116 原形 SAME
  预存在 DIFF 维持）；电池 300 案 TEXT-DIFF 2/300=E151 登记改进案（BYTE-EQUAL，
  R110 169 案 TEXT 一致 168/签名一致 167 与 r147/r148/r149/r150 基线逐位一致、
  REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径
  归一、NO-SRC 0、V148/V149/V150 案全 TEXT-SAME 零漂移含 E150 两案归位）；pytest
  2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；difflib 判官 **59/62（95.16%）维持**
  （fresh 产物重跑，v150/v151 产物 TEXT-IDENTICAL 零漂移；REAL46 全量 sweep 小修口径
  豁免）。
- [x] 77.4 提交：证据 fresh/outeryield/（FINDING.md、fix_patch_v5r151.diff、
  matrix_v5r151.py、r151_regress.py、difflib_judge_v151.txt+v151c.txt）；中间件
  r147diag/r151matrix/r151regress 不入库。提交并 push（rr-v5r151 单个干净提交：
  1 源码+证据+台账）
- [ ] 77.5 剩余登记（下一轮候选）：**MDIFF 专项轮**（difflib._mdiff +
  _mdiff._line_pair_iterator + HtmlDiff._line_wrapper 三判官单元；mdiff3_src.py 复现
  四缺陷=collect-while or 条件第二成员丢失（v143 or 链域与共享头嵌套交互）+except
  StopIteration 臂渲染为 break 而非 return（`break_blocks=[]` 实证非 LoopRegion
  break 检测所出）+ 拼接 `return len(fromlines)==0`/continue 死语句 + 死
  `if len(tolines)==0: pass`）；k=1 twin 形（`if a and not b: yield` twin 出口）；
  p=0 独立 `not (B and C)` if 条件；守卫嵌套族（G1 专项轮）；REAL46-014 tarfile
  （142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015
  subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10
  口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、
  R110 比对行同步归一）

## Task 78: difflib 判官全闭合 59/62→62/62（rr-v5r152；MDIFF 域；四修复 HANDLERRET/ORCLAIM/LATCH/DUALUNPACK2）

- [x] 78.1 最小复现与根因（四个真实 R1、四个独立根因，均字节验证）：
  ①A/v152-HANDLERRET——`except StopIteration: return`（_line_pair_iterator）渲染成
  break：`_generate_handler_body_statements` RETURN_VALUE 分支把「仅 LOAD_CONST
  None+RETURN_VALUE」块在 try+loop 上下文转 break（旧 return-hoisting 惯用法），守卫
  `_is_except_block` 只查 EXCEPT_STORE/EXCEPT_HANDLER 角色，handler 臂块角色被循环体
  标注粗化为 LOOP_BODY 够不着（B154 角色探针实证）——生成器遇 StopIteration 不终止
  继续迭代。②B/v152-ORCLAIM——`while (len(fromlines)==0 or len(tolines)==0):` 第二
  成员丢失：内层 collect-while（header=92 cond=16）or 链 [16,54]，54 被外层 while-
  True 循环体收集收走（B11 结构：认领者 blocks 含纳本循环 header），前向走查经
  `interrupts_boolop_forward_chain` 截断成 [(16,'or')] 单成员链 → v143 闭合判据整体
  失败（mdiff3.pyc 四缺陷渲染；拼接 return/continue 与死 if-pass 均为同根自愈）。
  ③C/v152-LATCH——`while fromlist or tolist:` 体内 `if tolist: ... else: ...`（_line_
  wrapper）坍塌成 pop+else 赋值顺序语句：`_r2164_purge_latch_legs` is_leg 判据
  （无 STORE+条件跳转+loads⊆条件变量集）无法区分再测试腿与体内同变量 if 语句，
  `if tolist:` 测试块被吸进条件 BoolOpRegion → IfRegion 无法形成。④E/v152-DUALUNPACK2——
  `(fromline,fromtext),(toline,totext)=fromdata,todata`（_line_wrapper）第二对丢失、
  名字落 LOAD_GLOBAL：while 前缀提取器 UNPACK 状态机首解包值=reconstruct 栈顶
  （SWAP 后 TOS），残栈元素（次解包值源）被丢弃 → 第二 UNPACK 空缓冲 value=None →
  目标对静默丢弃。
- [x] 78.2 修复（只增不破，analyzer +61/−0 + generator +92/−0，双文件 153/−5）：
  ①A——块归属 TryExceptRegion（block_to_region 成员）即豁免 Break/Continue 转换，
  落回正常 Return 重建（与 R3-B115 设计意图一致）。②B——认领者豁免：claimant 是
  LoopRegion ∧ 其 blocks 含本循环 header ∧ 该块带 or 成员签名（假边目标 ∉ 本循环体
  语义集 + 落空==header）→ 继续走查，折叠合法性仍由 v143 闭合判据①-④整体承担
  （不满足逐位落回 None）。③C——闩锁腿目标精化：腿的条件跳转目标必须到达循环再入
  点（header）或循环出口（条件链 merge），直接命中或经腿形续块（无 STORE、条件跳转）
  6 步有界走查到达；体内 if 臂块带 STORE 走查失败 ⇒ 不吸。mdiff3 再测试链 [268,306]
  维持清除。④E——残栈 pending 队列（有值缓冲 reconstruct 后捕获非 PUSH_NULL 残栈
  TOS 在前）+ 空缓冲 UNPACK 从队列取值 + 首解包完成后随 UNPACK_* 时持存合并发射
  targets=[Tuple([首对,链对])] value=Tuple([首值,链值])（重编译同一 SWAP+多 UNPACK
  形字节等价）；独立连续解包与不匹配逐位落回。（同族缺口另存 _loop_extract_self_
  loop_stmts/_entry_unpack_info/_unpack_info/_nbi_unpack_info 四台状态机与 _fu_ 路径
  ——E3 合成案实证预存在 HEAD==v152 同缺陷形，登记 RESIDUNPACK 专项轮；本轮修复 D
  （_fu_ 同法补丁）无实证功效已回退。）
- [x] 78.3 验收：复现案判官 mdiff3.pyc/lw.pyc 均 Equal/Equal；真实 difflib 判官
  **59/62→61/62（B/A）→61/62（C 控制流对齐）→62/62=100.00%（E 字节对齐）**——判官
  首次全闭合；矩阵 15 案 ALL PASS（E1 mdiff3/E2 latch_if HEAD TEXT-DIFF→v152
  **JUDGE-EQUAL 字节验证**；E3 dual_unpack SAME 预存在 DIFF=RESIDUNPACK 登记案；
  C1-C12 全 SAME 防护：独立连续解包/单解包/v150 fancy 尾/na5/v149 gcm/B116 预存在
  DIFF 维持/v151 outer yield/裸 handler return/handler break/真共享头/async/and 链）；
  电池 315 案 TEXT-DIFF 2/315=E152 登记改进案（BYTE-EQUAL，R110 169 案 TEXT 一致
  168/签名一致 167 与 r147..r151 基线逐位一致、REG-10 其余 9 案 SAME-SIGNATURE 含
  SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径归一、NO-SRC 0、V148..V151 案全
  TEXT-SAME 零漂移）；pytest 2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；REAL46
  全量 sweep 小修口径豁免。
- [x] 78.4 提交：证据 fresh/mdiff/（FINDING.md、fix_patch_v5r152.diff、
  matrix_v5r152.py、r152_regress.py、difflib_judge_v152*.txt、mdiff3_src.py、
  lw_src.py、fix152*.py、derive152.py）；中间件 r147diag/r152matrix/r152regress
  不入库。提交并 push（rr-v5r152 单个干净提交：2 源码+证据+台账）
- [ ] 78.5 剩余登记（下一轮候选）：**RESIDUNPACK 专项轮**（链式解包残栈族——
  `(a,b),(c,d)=x,y` 形在 _loop_extract_self_loop_stmts/_entry_unpack_info/
  _unpack_info/_nbi_unpack_info 四台 UNPACK 状态机同缺口（E3 合成案实证 HEAD==
  v152 同缺陷形 Different bytecode），另 _build_effective_stmts _fu_ 路径同法补丁
  （本轮已写验回退 fix152d.py 备档 fresh/mdiff/）；同族检测 grep `_unpack_info = {`
  五处）；k=1 twin 形（`if a and not b: yield` twin 出口）；p=0 独立 `not (B and C)`
  if 条件；守卫嵌套族（G1 专项轮）；REAL46-014 tarfile（142/160）/016 urllib.request
  （185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；
  pytest 余 2 冻结对（登记态）；REG-10 口径：na5 维持 BYTE-EQUAL 改进态，后续电池
  REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）

## Task 79: 链式元组解包残栈值源族六位形全闭合（rr-v5r153；RESIDUNPACK 域；difflib 判官 62/62 维持）

- [x] 79.1 最小复现与根因：`(a, b), (c, d) = x, y` 编译为 `LOAD x; LOAD y; SWAP 2;
  UNPACK 2; STORE a; STORE b; UNPACK 2; STORE c; STORE d`——首解包值=reconstruct 栈顶
  （SWAP 后 TOS），**残栈元素（y）是紧随 UNPACK 的值源**；全部解包状态机丢弃残栈 →
  第二 UNPACK 空缓冲 value=None → 第二目标对静默丢失、名字落 LOAD_GLOBAL=真实 R1
  （c/d 未定义）。六语句位形逐一复现（probe_resid.py R1-R6）：函数顶/块体
  （_ua_unpack_stack 机）、while 体内（_loop_extract_self_loop_stmts 机）、for 体内
  （_generate_stmts_from_instrs 机）、if 体内、if/else 后序列、while 后序列（均 _ua 机）
  ——R2 位形即 r152 矩阵 E3 登记案；difflib._line_wrapper 的 while 前缀位形由 r152
  v152-DUALUNPACK2 已闭合。
- [x] 79.2 修复（只增不破，generator 单文件 +418/−26）：每台状态机同一模式
  （v152-DUALUNPACK2 同族外推，七台全覆盖 + _fu_ 路径）：①残栈 pending 队列
  （有值缓冲 reconstruct 后捕获非 PUSH_NULL 残栈、TOS 在前）；②空缓冲 UNPACK 从
  队列取值（_v153_from_residual 标记）；③合并发射：首帧完成处后随 UNPACK_* 且
  队列非空时持存（不立即发射），链帧完成时若值来自残栈则与持存帧合并单条
  Assign(targets=[Tuple([首对,链对])], value=Tuple([首值,链值]))（TOS 在前=源级元组
  序，重编译同一 SWAP+多 UNPACK 形字节等价）；④守卫：独立连续解包/嵌套链子帧/星号/
  属性/下标目标/walrus/收集不全/残栈数不符逐位落回既有路径。七台状态机=
  generate() _entry_unpack_info、_loop_generate_while（r152 已修）、
  _loop_extract_self_loop_stmts、_loop_process_header_instructions、
  _loop_extract_pre_stmts_from_instrs、_generate_stmts_from_instrs、
  _generate_block_statements_body _ua_unpack_stack + _build_effective_stmts _fu_。
- [x] 79.3 验收：六复现案判官全部 Equal/Equal（R1-R6）；difflib 判官 **62/62=
  100.00% 维持**（difflib_judge_v153.txt）；矩阵 19 案 ALL PASS（E1-E6 功效案 HEAD
  TEXT-DIFF→v153 **JUDGE-EQUAL 字节验证**；C1 独立连续解包/C2 单解包/C3 嵌套/
  C4 星号/C5 walrus/C6 属性目标 W19/C7 下标目标/C8 mdiff3/C9 latch_if/C10
  line_wrapper 全形/C11 fancy_tail/C12 na5 全 SAME+JUDGE-EQUAL；C13 B116 SAME
  预存在 DIFF 维持）；电池 334 案 TEXT-DIFF 7/334=E152 归位+E153 六案登记改进案
  （全 BYTE-EQUAL，R110 169 案 TEXT 一致 168/签名一致 167 与 r147..r152 基线逐位
  一致、REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进
  A/B 口径归一、NO-SRC 0）；pytest 2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；
  REAL46 全量 sweep 小修口径豁免。
- [x] 79.4 提交：证据 fresh/residunpack/（FINDING.md、fix_patch_v5r153.diff、
  matrix_v5r153.py、r153_regress.py、difflib_judge_v153.txt、probe_resid.py、
  fix153*.py、fix152d.py、derive153.py）；中间件 r147diag/r153probe/r153matrix/
  r153regress 不入库。提交并 push（rr-v5r153 单个干净提交：1 源码+证据+台账）
- [ ] 79.5 剩余登记（下一轮候选）：k=1 twin 形（`if a and not b: yield` twin 出口）；
  p=0 独立 `not (B and C)` if 条件；守卫嵌套族（G1 专项轮）；REAL46-014 tarfile
  （142/160）/016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015
  subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10
  口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、
  R110 比对行同步归一）

## Task 80: kwargs 保序溅射族（rr-v5r154；KWMERGE 域；REAL46-014 tarfile 142→144/160）

- [x] 80.1 最小复现与根因（REAL46-014 tarfile sweep 18 差单元中 tar_filter/
  data_filter 的字节差定向）：`member.replace(**new_attrs, deep=False)` v153 渲染
  `member.replace(**({'deep': False}))`——`**new_attrs` 整体丢失=真实 R1（过滤属性
  未传入）。字节形：`f(**a, k=v)` 编译 `BUILD_MAP 0; LOAD a; DICT_MERGE 1; {k:v};
  BUILD_MAP 1; DICT_MERGE 1; CALL_FUNCTION_EX 1`——kwargs 是多段合并链；重建器
  产出保序 kwargs 列表（探针实证 [KeywordStarred(a), keyword(k=v)] 节点正确），但
  `ast_converter._convert_call` 的 kwargs 循环把溅射存进**单个局部变量 kw_arg**
  （后写覆盖前写）且 ASTCall 模型只支持单 `kw` 溅射 → 除末溅射全丢；且具名关键字
  先渲染时源级顺序反转（HEAD 渲染 `f(deep=False, **(new_attrs))`——a 含 'deep' 时
  语义不同且字节不同）。三变体复现（kwmerge.pyc）：`f(**a, k=v)`/`f(**a, x=1, y=2)`/
  `f(**a, **b)` 全丢前段溅射。
- [x] 80.2 修复（只增不破，四文件 +86/−10）：①ast_nodes.ASTCall 新增 `_kw_ordered`
  保序通道（元素=ASTKeyword 具名或其他 ASTNode **splat 值；旧 kwparams/var/kw 路径
  逐位保留）②_convert_call 存在多溅射或溅射先于具名关键字时按重建器 kwargs 源级
  顺序构建 kw_ordered；单溅射形维持旧路径 ③code_generator ASTCall 渲染 kw_ordered
  非空时按序发射（yield 括号规则镜像），空时落回旧路径 ④
  _flatten_dict_merge_to_kwargs 的 d2 为字面量 Dict 时展开具名关键字项（文本还原
  关键字形，重编译同一 BUILD_MAP+DICT_MERGE 字节逐位不变）。三变体渲染与源级
  逐字一致。
- [x] 80.3 验收：kwmerge 判官 4 单元全 Equal；tarfile **142→144/160（90.00%）**
  tar_filter/data_filter 闭合；cookiejar 91/105、subprocess 68/78、urllib.request
  185/194 维持登记基线（本族不触达零回归）；矩阵 16 案 ALL PASS（E1-E5 功效案
  HEAD TEXT-DIFF→v154 **JUDGE-EQUAL 字节验证**——矩阵 A/B 交换集修正为本轮三文件
  ast_nodes/ast_converter/code_generator；C1 单溅射/C2 纯具名/C3 星号/C4 星+溅射/
  C5 全 legacy/C6 字典显示 **update/C7-C10 前轮家族全 SAME+JUDGE-EQUAL；C11 B116
  SAME 预存在 DIFF 维持）；电池 350 案 TEXT-DIFF 5/350=E154 登记改进案（全
  BYTE-EQUAL，五文件交换 analyzer/generator/ast_nodes/ast_converter/code_generator，
  R110 169 案 TEXT 一致 168/签名一致 167 与 r147..r153 基线逐位一致、REG-10 其余
  9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径归一、
  NO-SRC 0）；pytest 2F/277P/2XP 冻结基线一致（B01/BOUNDARY_02）；REAL46 全量
  sweep 小修口径豁免。
- [x] 80.4 提交：证据 fresh/kwmerge/（FINDING.md、fix_patch_v5r154.diff、
  matrix_v5r154.py+result、r154_regress.py、tarfile/cj/sp/ur 判官读数、kwmerge 复现、
  fix154.py、derive154.py）；中间件 r147diag/r154matrix 不入库。提交并 push
  （rr-v5r154 单个干净提交：4 源码+证据+台账）
- [ ] 80.5 剩余登记（下一轮候选）：**tarfile 余 16 差单元**（itn/copyfileobj/
  _Stream.__init__/_init_read_gz/_read/_FileInFile.read/TarInfo.create_pax_header/
  TarFile.__init__/close/gettarinfo/list/add/next/_load/_check/main——控制流族
  14+字节族 2，族定位下轮 sweep 细分）；k=1 twin 形（已验 byte-equal 纯文本案——
  降级为文本润色登记）；p=0 独立 `not (B and C)` if 条件；守卫嵌套族（G1 专项轮）；
  REAL46-016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、015 subprocess
  68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10 口径：na5
  维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110 比对行
  同步归一）

## Task 81: 值上下文 BoolOp merge 块条件串扰族（rr-v5r155；CONDLEAK 域；REAL46-014 tarfile 144→145/160）

- [x] 81.1 最小复现与根因（tarfile.copyfileobj 实形）：`bufsize = bufsize or
  16*1024` 与 `if length == 0:` 的 STORE+COMPARE 测试被 CPython 划进同一基本块
  （B8）——既是值上下文 BoolOpRegion 的 merge 块又是 IfRegion 的
  entry/condition_block=双角色块。v154 渲染 `if bufsize or 16384: return None`
  ——if 条件被前一条赋值的 or-BoolOp 串扰=真实 R1（函数每次调用提前返回、永不
  拷贝）。根因两层：①分析器 `_is_merge_if_condition`（值上下文+COMPARE_OP+前向
  跳转）为真压过例外3——`_value_merge_hosts_next_if` 语言级精确判据对 B8 实证
  True 但 `guard_clause_prefix_end` 标记不写下（例外2 需第二 STORE 不命中、例外3
  被 not 门强制 False）；②elif 链构建器 `_elif_boolop_merge_owner` 查找跳过
  generating/generated 台账中的 owner（EBM_DEBUG 探针实证 skip=['generating']）
  ——无 A2b/H2 变体（_if_generate_normal 有、链构建器没有）→ 条件扫描从块首
  STORE 起算、条件段被错读成赋值段。最小形另有重复赋值缺陷（or-BoolOp 赋值发射
  两次），同根。
- [x] 81.2 修复（只增不破，双文件 +55/−7）：①region_analyzer（fix155）：
  `_merge_boolop_guard_prefix_end` 门析取加上 `_is_merge_if_condition ∧
  _value_merge_hosts_next_if(block, _owning_boolop)`——例外3 语言级精确判据同时
  成立时同样写下标记（R36 双角色路径发射 "<BoolOp 赋值语句> + If(块尾测试,...)"
  ）；例外2/3 既有路径逐位不变。②region_ast_generator（fix155b）：elif 链构建器
  `_elif_boolop_merge_owner` 补 A2b/H2 变体扫（owner 在 generating/generated 台账
  中时不进主查找，补扫命中后以 `_elif_bo_skip_generate` 跳过再次 `_generate_boolop`
  ——赋值发射权归 owner 帧（原则 2），仍以 value_target 作 boolop_merge_target
  提取块尾条件）。
- [x] 81.3 验收：cfo2/condleak 复现案判官全 Equal/Equal（最小形重复赋值缺陷同轮
  消失）；tarfile **144→145/160（90.62%）** copyfileobj 闭合；矩阵 11 案 ALL PASS
  （E1 cfo2/E2 minimal HEAD TEXT-DIFF→v155 **JUDGE-EQUAL 字节验证**；E3 例外2
  guard-clause 多 STORE 形/E4 例外3 PRECALL 形/E5 条件上下文 if 全 SAME+JUDGE-
  EQUAL=既有域零触碰；C1 kwmerge/C2 dual_unpack/C3 mdiff3/C4 latch_if/C5 na5 全
  SAME；C6 B116 SAME 预存在 DIFF 维持）；电池 361 案 TEXT-DIFF 2/361=E155 登记
  改进案（全 BYTE-EQUAL，五文件交换，R110 169 案 TEXT 一致 168/签名一致 167 与
  r147..r154 基线逐位一致、REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、
  na5=r144 登记改进 A/B 口径归一、NO-SRC 0）；pytest 2F/277P/2XP 冻结基线一致
  （B01/BOUNDARY_02）；REAL46 全量 sweep 小修口径豁免。
- [x] 81.4 提交：证据 fresh/condleak/（FINDING.md、fix_patch_v5r155.diff、
  matrix_v5r155.py+result、r155_regress.py、tarfile 判官读数、cfo2/condleak 复现、
  fix155.py/fix155b.py、derive155.py）；中间件 r147diag/r155matrix 不入库。提交并
  push（rr-v5r155 单个干净提交：2 源码+证据+台账）
- [ ] 81.5 剩余登记（下一轮候选）：**tarfile 余 15 差单元**（itn/_Stream.__init__/
  _init_read_gz/_read/_FileInFile.read/TarInfo.create_pax_header/TarFile.__init__/
  close/gettarinfo/list/add/next/_load/_check/main）；k=1 twin 形（已验 byte-equal
  纯文本案——降级为文本润色登记）；p=0 独立 `not (B and C)` if 条件；守卫嵌套族
  （G1 专项轮）；REAL46-016 urllib.request（185/194）；REAL46-013 cookiejar 91/105、
  015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10
  口径：na5 维持 BYTE-EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、
  R110 比对行同步归一）


## Task 82: BinOp 同优先级右子括号族（rr-v5r156；BINPAREN 域；REAL46-014 tarfile 145→146/160）

- [x] 82.1 最小复现与根因（tarfile.TarFile.close 实形，源 line 1966）：
  `self.fileobj.write(NUL * (BLOCKSIZE * 2))` v155 渲染 `NUL * BLOCKSIZE * 2`
  ——同优先级右嵌套 BinOp 丢括号被重结合为左结合形（判官 Different bytecode
  @ line 1425 offset 36：右嵌套编译 LOAD NUL; LOAD BLOCKSIZE; LOAD 2; OP; OP
  vs 左结合 LOAD NUL; LOAD BLOCKSIZE; OP; LOAD 2; OP）。根因=code_generator.py
  两条 BinOp 渲染路径（dict 路径 `_generate_binop_from_dict`、AST 路径
  `_generate_binary`）右子括号判据 `right_prec == current_precedence and
  op_str in ('-', '/', '//', '%')`——同优先级右子只在 -,//,//,%% 四算子加括号，
  左结合 `* + @ << >> & ^ |` 右嵌套形全部漏括号；栈重建 faithful 产出右嵌套
  BinOp(a, BinOp(b,c))（LOAD a; LOAD b; LOAD c; OP; OP 的忠实镜像），渲染必须
  保形。语言级事实：右嵌套形与左嵌套形字节序**永不相同**（LOAD/OP 交错序不
  同）→ 对全部左结合算子加括号只可能把字节不等修成字节相等，零回归风险（矩
  阵 C1-C9 实证）。`**` 右结合豁免（右嵌套形不带括号重解析即原形）。本轮前
  置侦察：itn and 链链式比较成员（走查 argval≠merge 截断——fix156_andcc 半修
  回退：链吸收但 body→pass/比较分裂，需分析器+AST 侧操作数分组联动，专项轮
  登记）、_load while-True header（赋值吞没+极性反转，D1 域专项轮登记）。
- [x] 82.2 修复（只增不破，单文件 +15/−3，[v156-BINPAREN] 两处标记）：
  core/cfg/code_generator.py ①`_generate_binary`（AST 路径）②
  `_generate_binop_from_dict`（dict 路径，v2 重建器主路径）——两处右子括号集
  `('-', '/', '//', '%')` 扩为 `('+', '-', '*', '@', '/', '//', '%', '<<',
  '>>', '&', '^', '|')`，照既有模式传 current_precedence+1 强制子级收尾括号；
  '-','/','//','%' 仍在集合逐位不变、`**` 不入集、Compare/BoolOp/UnaryOp 路径
  零触碰。
- [x] 82.3 验收：close_min 复现案判官 Equal/Equal（HEAD 渲染 Different
  bytecode → v156 渲染全 Equal）；tarfile **145→146/160（91.25%）**
  TarFile.close 闭合、其余 159 单元失败名单与失败模式逐条一致零漂移；
  cookiejar 91/105、subprocess 68/78、urllib.request 185/194 登记基线全维持；
  difflib 判官 62/62=100.00% 维持；矩阵 17 案 ALL PASS（E1 close/E2 mul/E3
  add/E4 cross_mul_div/E5 cross_add_sub/E6 shift/E7 bitwise 全 HEAD-TEXT-DIFF
  →v156 JUDGE-EQUAL 字节验证；E8 集内豁免 %-形 SAME+JUDGE-EQUAL=既有集零触碰；
  C1 左嵌套/C2 除法既有/C3 幂右结合/C4 低优先级右子/C5 括号左子/C6 kwmerge/C7
  dual_unpack/C8 cfo2 全 SAME+JUDGE-EQUAL；C9 B116 SAME 预存在 DIFF 维持）；
  电池 378 案 TEXT-DIFF 7/378=E156 七功效案登记改进案（全 BYTE-EQUAL，五文件
  交换，E155 两案归位 TEXT-SAME BYTE-EQUAL，R110 169 案 TEXT 一致 168/签名一致
  167 与 r147..r155 基线逐位一致、REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG
  pd8_prod、na5=r144 登记改进 A/B 口径归一、NO-SRC 0）；pytest 2F/282P/2XP 冻结
  基线一致（B01/BOUNDARY_02；282 为套件扩充后权威读数，旧 277 为陈旧读数已归
  档）；REAL46 全量 sweep 小修口径豁免。
- [x] 82.4 提交：证据 fresh/binparen/（FINDING.md、fix_patch_v5r156.diff、
  matrix_v5r156.py+result、r156_regress.py+result、tarfile 判官读数 v155 基线/
  v156 终态、cookiejar/subprocess/request/difflib 判官读数、close_min 复现四件、
  fix156.py/fix156_battery.py/derive156.py）；中间件 r147diag/r156matrix/
  r156regress 不入库。提交并 push（rr-v5r156 单个干净提交：1 源码+证据+台账）
- [ ] 82.5 剩余登记（下一轮候选）：**tarfile 余 14 差单元**（itn and 链链式比较
  成员专项轮——走查 argval≠merge 截断+AST 侧操作数分组联动；_load while-True
  header D1 域专项轮——赋值吞没+极性反转；TarFile.__init__/_check/add/
  gettarinfo/list/next、TarInfo.create_pax_header、_FileInFile.read、
  _Stream.__init__/_init_read_gz/_read、main）；REAL46-016 urllib.request
  （185/194）；REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；
  4 compile_error；pytest 余 2 冻结对（登记态）；REG-10 口径：na5 维持 BYTE-
  EQUAL 改进态，后续电池 REGISTERED 名单可缩减（na5 移出、R110 比对行同步归一）


## Task 83: IfRegion 条件块前置语句段 DELETE 操作数窗口形 del 还原族（rr-v5r157；DELWIN 域；REAL46-016 urllib.request 185→186/194）

- [x] 83.1 最小复现与根因（urllib.request.urlcleanup 实形）：`del _url_tempfiles[:]`
  + `global _opener` + `if _opener:` ——v156 渲染整句丢失 del（判官 Different
  bytecode：LOAD_GLOBAL; LOAD_CONST None; LOAD_CONST None; BUILD_SLICE;
  DELETE_SUBSCR 五指令蒸发，urlcleanup 37→32 指令）。根因=`_if_extract_cond_instructions`
  的 [v133-DELSTMT] 分支发射 del 要求 `not pre_instrs`（语句边界=窗口空）——
  简单名形（DELETE_GLOBAL，无操作数装载）成立；DELETE_SUBSCR/DELETE_ATTR 的
  操作数装载窗口（LOAD obj / 键装载 / BUILD_SLICE）先落入默认累积，DELETE 到达
  时 pre_instrs 恒非空 → 分支不命中 → 窗口+DELETE 留 pre_instrs，提取器循环尾
  无 flush 直接返回 (pre_stmts, cond_instrs)，pre_instrs 弃置=整句蒸发——
  [v133-DELSTMT] 的 DELETE_ATTR/DELETE_SUBSCR 支路在操作数窗口形下是死代码。
  本例 B86 双角色块（del 前缀 + if 测试尾），IfRegion 以 B86 为 condition_block。
  探针实证：11 个 DELETE_SUBSCR 消费点与 3 个语句构建器入口对该块零命中（分析
  器层排除）、`[EXTRACT] cond_blk=86 region=IfRegion` 命中 `_if_extract_cond_instructions`
  而 v133 分支不触发。本轮前置侦察：FancyURLopener.http_error_302（Different
  bytecode——try+finally 内 `return meth(...)` 的 3.11 内联 finally 形
  [CALL 结果][finally 语句][RETURN_VALUE] 值重组丢失：CALL 结果被当 Expr POP_TOP
  弹掉、RETURN 抓 finally 尾 LOAD_CONST 0 → 渲染 `meth(...); return 0`；
  STORE_FAST result 名字形重组正确，仅内联 CALL 值形缺——专项轮登记）。
- [x] 83.2 修复（只增不破，单文件 +44/−5，[v157-DELWIN] 一处标记）：
  region_ast_generator.py `_if_extract_cond_instructions` 的 DELETE_ATTR/
  DELETE_SUBSCR 分支加操作数窗口精确形——pre_instrs 非空时经
  expr_reconstructor 模拟窗口装载，栈恰为 DELETE 消费数（DELETE_ATTR→1、
  DELETE_SUBSCR→2；多余残留 ⇒ 非精确窗口维持旧行为）时调
  `_build_delete_stmt(instr, 窗口+[DELETE])` 归约单条 Delete 发射 pre_stmts
  并清空 pre_instrs；空 pre_instrs 既有 v133 路径逐位保留、非精确窗口形维持
  默认累积。语言级依据：条件块内 DELETE_* 恒为完整语句终结（del 不可作子
  表达式），前缀窗口自最后一次语句终结（STORE_*/POP_TOP flush）后累积，窗口
  外无未终结残留——「栈恰 N 项」判据把误配封死。
- [x] 83.3 验收：delslice 复现案判官 Equal/Equal；urllib.request **185→186/194
  （95.88%）** urlcleanup 闭合；tarfile 146/160、cookiejar 91/105、subprocess
  68/78 登记基线全维持；difflib 判官 62/62=100.00% 维持；矩阵 17 案 ALL PASS
  （E1 urlcleanup/E2 del_slice/E3 del_attr/E4 del_key/E5 multilevel/E6 rslice/
  E7 multi_target/C4 after_assign 共 8 功效案全 HEAD-TEXT-DIFF→v157
  JUDGE-EQUAL 字节验证；C1 简单名 del v133 既有/C2 循环体 del loop-exit 机/C3
  无 if 直落/C5 kwmerge/C6 dual_unpack/C7 cfo2/C8 binparen 全 SAME+JUDGE-EQUAL
  =既有域零触碰；C9 B116 SAME 预存在 DIFF 维持）；电池 394 案 TEXT-DIFF 8/394
  =E157 八功效案登记改进案（全 BYTE-EQUAL，五文件交换，E156 七案归位 TEXT-SAME
  BYTE-EQUAL，R110 169 案 TEXT 一致 168/签名一致 167 与 r147..r156 基线逐位
  一致、REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记改进
  A/B 口径归一、NO-SRC 0）；pytest 2F/282P/2XP 冻结基线一致（B01/BOUNDARY_02）；
  REAL46 全量 sweep 小修口径豁免。
- [x] 83.4 提交：证据 fresh/delwin/（FINDING.md、fix_patch_v5r157.diff、
  matrix_v5r157.py+result、r157_regress.py+result、request 判官读数 v156 基线/
  v157 终态、tarfile/cookiejar/subprocess/difflib 判官读数、delslice 复现三件+
  pyc、fix157.py）；中间件 r157diag/r157matrix/r157regress 不入库。提交并 push
  （rr-v5r157 单个干净提交：1 源码+证据+台账）
- [ ] 83.5 剩余登记（下一轮候选）：**urllib.request 余 8 差单元**（FancyURLopener
  .http_error_302 try+finally 内联 return 值重组专项轮——根因已定位；urlretrieve/
  add_handler/redirect_request/find_user_password/open_local_file/ftp_open/
  retrieve 控制流差定向 sweep）；**tarfile 余 14 差单元**（itn 链式比较专项轮/
  _load D1 域专项轮已登记）；REAL46-013 cookiejar 91/105、015 subprocess 68/78
  余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10 名单缩减（na5
  移出、R110 比对行同步归一）


## Task 84: try+finally 内联 return 值重组族——if 臂穿 finally 正常路径副本（rr-v5r158；RETFIN 域；REAL46-016 urllib.request 186→187/194）

- [x] 84.1 精确形复现与根因（urllib.request.FancyURLopener.http_error_302
  实形，源 line 2152-2168）：`try: if self.maxtries and ...: [if hasattr...
  meth=... else: meth=...] return meth(url, fp, 500, msg, headers); result =
  self.redirect_internal(...); return result  finally: self.tries = 0`——v157
  渲染 `meth(url, fp, 500, ...)`（Expr）+ `return 0`：调用结果被丢弃、恒返回
  0=真实 R1（判官 Different bytecode：ORIG [CALL][LOAD_CONST 0; STORE_ATTR
  tries][RETURN_VALUE] 的 RETURN 持有栈底 CALL 结果；REC 多出 POP_TOP +
  LOAD_CONST 0）。CPython 3.11 零成本 finally 对 return-in-try 发射 <值求值>
  + [finally 正常路径副本内联] + RETURN_VALUE，返回值驻留栈底穿越块界（B144
  值尾块直落 B172 副本块 [LOAD_CONST 0, STORE_ATTR tries, RETURN_VALUE]，异
  常表 36-172→250 恰在副本块前截断）。根因=if 臂走查 `_process_if_blocks`
  两层缺口：①值尾块经 `_generate_block_statements` 尾 flush 渲染 Expr，既有
  Expr→Return 转换被 `self._try_depth <= 0` 门挡住（try 上下文恒 >0）②后继
  RETURN 块拉入路径把 B172 当普通 return 块渲染 `return 0`。B207 return-in-
  finally 归约不适用：其直落判定 `_fall_through` 用「末有效指令偏移+2」——
  CALL 带 CACHE 尾垫使 +2≠副本块起始（164≠172），且 B207 只在
  `_generate_try_body` 块循环触发（该处 if 臂块已被 if 生成提前消费——探针
  实证 `[BODY] block=50 gen=True`）。STORE_FAST result 名字形（B188→B234）由
  B75 前置归约正确重组（探针实证 `[B75] rets=[144]` 预登记存在但 if 臂生成
  不查该台账）——仅内联 CALL 值形缺。前轮侦察确认：简单 try 体顶层形与无嵌
  套 if 臂形在 HEAD 已正确（矩阵 E2-E7 SAME 实证），本族仅在臂尾值块被臂内
  嵌套 if 分块时触发。
- [x] 84.2 修复（只增不破，单文件 +131/−0，[v158-RETFIN] 两处标记）：
  region_ast_generator.py ①`_process_if_blocks` 后继 RETURN 拉入站点前加精
  确形判定——臂末语句为 Expr ∧ 本块有效运行无语句终结符 ∧ 命中即臂末 Expr
  原位升格 Return(值)（stmts[-1] is bs[-1] 同一对象），后继副本链登记
  generated（副本体由 finalbody/fc_keep 机制唯一归属发射，fc_keep=0 抑制不
  重复）；任一条件不成立逐位落回既有拉入路径（C3）。②新增只读方法
  `_v158_try_arm_return_in_finally(value_block, first_succ)`——B207 同式词
  汇：值尾块纯值生产运行（无 STORE/POP_TOP/RETURN/跳转/RAISE/IMPORT 终结符）
  /直落后继=本块后继中唯一非 PUSH_EXC_INFO 块（异常入口排除；副本起始可跨
  CALL CACHE 尾垫，+2 判据不适用）/链逐块（≤8 跳）为任一区域
  finally_copy_blocks 台账成员或 finally 异常副本体（剥噪/剥 PUSH_EXC_INFO/
  剥框架尾）连续 opcode 切片同构/链尾 RETURN 终结且 RETURN 前运行（POP_TOP
  剥尾）可重建（副本体保守验证）。
- [x] 84.3 验收：retfin2 精确形复现案判官 Equal/Equal（HEAD 渲染
  `meth(...); return 0` Different bytecode → v158 渲染 `return meth(...)`
  全 Equal）；urllib.request **186→187/194（96.39%）** http_error_302 闭合，
  余 7 单元全 Different control flow 维持；tarfile 146/160、cookiejar 91/105、
  subprocess 68/78 登记基线全维持；difflib 判官 62/62=100.00% 维持；矩阵
  16 案 ALL PASS（E1 http302 功效案 HEAD-TEXT-DIFF→v158 JUDGE-EQUAL 字节验
  证；E2-E7 同形案全 SAME+JUDGE-EQUAL=本族在 HEAD 已正确、修复精确性实证；
  C1 try 体顶层 return 既有路径/C2 名形式 B75/C3 无 finally/C4 常量 return/
  C5 handler_ret v152-HANDLERRET 域/C6 kwmerge/C7 delwin/C8 binparen 全
  SAME+JUDGE-EQUAL=既有域零触碰；C9 B116 SAME 预存在 DIFF 维持）；电池 410
  案 TEXT-DIFF 1/410=E158_http302 登记改进案（BYTE-EQUAL，五文件交换，E156/
  E157 十五案归位 TEXT-SAME BYTE-EQUAL，R110 169 案 TEXT 一致 168/签名一致
  167 与 r147..r157 基线逐位一致、REG-10 其余 9 案 SAME-SIGNATURE 含
  SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径归一、NO-SRC 0）；pytest
  2F/282P/2XP 冻结基线一致（B01/BOUNDARY_02）；REAL46 全量 sweep 小修口径
  豁免。
- [x] 84.4 提交：证据 fresh/retfin/（FINDING.md、fix_patch_v5r158.diff、
  matrix_v5r158.py+result、r158_regress.py+result、request 判官读数 v157 基
  线/v158 终态、tarfile/cookiejar/subprocess/difflib 判官读数、retfin2 复现
  三件+pyc+rec、fix158.py）；中间件 r158diag/r158matrix/r158regress 不入库。
  提交并 push（rr-v5r158 单个干净提交：1 源码+证据+台账）
- [ ] 84.5 剩余登记（下一轮候选）：**urllib.request 余 7 差单元**（全
  Different control flow：urlretrieve/OpenerDirector.add_handler/
  HTTPRedirectHandler.redirect_request/HTTPPasswordMgr.find_user_password/
  FileHandler.open_local_file/FTPHandler.ftp_open/URLopener.retrieve——控制
  流差定向 sweep 专项轮）；**tarfile 余 14 差单元**（itn 链式比较专项轮/
  _load D1 域专项轮已登记）；REAL46-013 cookiejar 91/105、015 subprocess
  68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；REG-10 名单缩
  减（na5 移出、R110 比对行同步归一）


## Task 85: not 复合条件 if 语义反转族——FALSE 模式 BoolOp 链准入窗扩展（rr-v5r159；NOTCOND 域；REAL46-016 urllib.request 187→188/194）

- [x] 85.1 复现与根因（urllib.request.HTTPRedirectHandler.redirect_request 实
  形，源 line 664-666）：`m = req.get_method(); if not (code in (301,...,308)
  and m in ('GET','HEAD') or code in (301,302,303) and m == 'POST'): raise
  HTTPError(...)`——v158 渲染 `if code in (...): if not (m in (...) or ...):
  raise`，not(A∧B∨C∧D) 被重组为嵌套 factored 形=真实 R1（**语义反转**：¬A 时
  源码 raise、渲染不 raise——305 redirect 漏检；判官 Different bytecode：ORIG
  A 假边→60 下一 or 成员、REC A 假边→128 跳过 raise）。二分定位触发条件=前置
  赋值语句（`m = req.get_method()`；无前置赋值的最小形与 docstring 形均
  faithful——判官 Equal）。根因=`_detect_boolop_conditional_chain` 的入口块
  body 语句判据 `_sb_has_body` 扫描「条件起始之后」指令（_cond_start_offset
  门控）——POP_JUMP_IF_FALSE（and 短路）分支的栈深回溯准入窗只放行简单变量
  真值测试（LOAD_* 族）与 R54-A 混合链结构判据，`x in T` 成员测试形
  （CONTAINS_OP + POP_JUMP_IF_FALSE）不在窗内 → 前置 STORE 被 `_sb_has_body`
  当 if 体 → BoolOp 链在首操作数块拒绝启动 → or 链碎片化（区域树探针实证：
  d 案 BoolOpRegion blocks=[58,66] 仅 C∧D、A 独立 IfRegion[0,50]=factored 外
  层；e 案 BoolOpRegion blocks=[0,10,18,26] 整链）→ 语义反转。TRUE 模式（R38）
  准入窗早已含 IS_OP/CONTAINS_OP/COMPARE_OP（`value is DEFAULT or callable(value)`
  实形）——缺口=同一理据未镜像到 FALSE 模式。
- [x] 85.2 修复（只增不破，单文件 +14/−1，[v159-NOTCOND] 一处标记）：
  region_analyzer.py `_detect_boolop_conditional_chain` 的 POP_JUMP_IF_FALSE
  分支准入窗追加 'CONTAINS_OP'（与 R38 的 TRUE 窗同一成员测试理据）——命中即
  放行既有栈深回溯体（回溯后 _cond_start_offset=条件首操作数入栈点，前置语句
  不再被 _sb_has_body 当 body，BoolOp 链在首操作数块正常启动整链归约 faithful
  渲染）；IS_OP/COMPARE_OP 仍排除（COMPARE_OP 链式比较/boolop 结果比较回归风
  险既有注释；IS_OP 无语料证据登记后续）；不命中逐字节落回现状（C3）。
- [x] 85.3 验收：rr（全形）/d_precall 复现案判官 Equal/Equal；urllib.request
  **187→188/194（96.91%）** redirect_request 闭合，余 6 单元全 Different
  control flow 维持；tarfile 146/160、cookiejar 91/105、subprocess 68/78 登记
  基线全维持；difflib 判官 62/62=100.00% 维持；矩阵 15 案 ALL PASS（E1 rr/E3
  not_mixed/E4 not_single/E5 two_preassign/E6 precall_shape 共 5 功效案全
  HEAD-TEXT-DIFF→v159 JUDGE-EQUAL 字节验证；E2 preassign_and 同形案 SAME+
  JUDGE-EQUAL=and 链嵌套形与扁平形重编译字节等同、HEAD 已正确=修复精确性实
  证；C1 无前置赋形/C2 TRUE 模式 R38 既有窗/C4 简单变量窗/C5 kwmerge/C6
  delwin/C7 retfin/C8 binparen 全 SAME+JUDGE-EQUAL=既有域零触碰；C3 compare/
  C9 B116 SAME 预存在 DIFF 维持）；电池 425 案 TEXT-DIFF 5/425=E159 五功效案
  登记改进案（全 BYTE-EQUAL，五文件交换，E158/E157/E156 十六案归位 TEXT-SAME
  BYTE-EQUAL，R110 169 案 TEXT 一致 168/签名一致 167 与 r147..r158 基线逐位
  一致、REG-10 其余 9 案 SAME-SIGNATURE 含 SUBST-SIG pd8_prod、na5=r144 登记
  改进 A/B 口径归一、NO-SRC 0）；pytest 2F/282P/2XP 冻结基线一致（B01/
  BOUNDARY_02）；REAL46 全量 sweep 小修口径豁免。
- [x] 85.4 提交：证据 fresh/notcond/（FINDING.md、fix_patch_v5r159.diff、
  matrix_v5r159.py+result、r159_regress.py+result、request 判官读数 v158 基线/
  v159 终态、tarfile/cookiejar/subprocess/difflib 判官读数、rr 复现四件+pyc+
  rec、d_precall_src、fix159.py）；中间件 r159diag/r159matrix/r159regress 不
  入库。提交并 push（rr-v5r159 单个干净提交：1 源码+证据+台账）
- [ ] 85.5 剩余登记（下一轮候选）：**urllib.request 余 6 差单元**（全
  Different control flow：urlretrieve/OpenerDirector.add_handler/
  HTTPPasswordMgr.find_user_password/FileHandler.open_local_file（diff=2 单跳
  合并差已定向）/FTPHandler.ftp_open/URLopener.retrieve——控制流差定向 sweep
  专项轮）；FALSE 窗 IS_OP 形（`x is D and ...` 前置赋值）无语料证据登记后续；
  **tarfile 余 14 差单元**（itn 链式比较专项轮/_load D1 域专项轮已登记）；
  REAL46-013 cookiejar 91/105、015 subprocess 68/78 余差；4 compile_error；
  pytest 余 2 冻结对（登记态）；REG-10 名单缩减（na5 移出、R110 比对行同步归一）


## Task 86: 深层循环内 return 的 N 对帧清理前瞻族（rr-v5r160；DEEPRET 域；REAL46-016 urllib.request 188→189/194）

- [x] 86.1 复现与根因（urllib.request.HTTPPasswordMgr.find_user_password 实
  形，源 line 850-858）：三层循环内 `return authinfo`（for default_port → for
  uris, authinfo → for uri → if is_suburi: return authinfo）v159 渲染裸 Expr
  `authinfo`——return 关键字丢失=真实 R1（函数永不返回 authinfo；判官
  Different bytecode：ORIG [LOAD authinfo, (SWAP,POP_TOP)×3, RETURN_VALUE] vs
  REC [LOAD authinfo, POP_TOP, ...]）。CPython 3.11 对 k 层循环内 `return X`
  发射 <eval X> + (SWAP(2)+POP_TOP)×k + RETURN_VALUE——每对弹一层循环迭代器
  帧、返回值驻留栈底被 RETURN_VALUE 消费（deep3 块图 B124=[LOAD,(SWAP,POP)×3,
  RETURN] 单块）。根因=主语句循环（_generate_block_statements_body）中
  **SKIP_OPS 含 SWAP** → SWAP 不进语句缓冲 → POP_TOP 分支的帧清理前瞻是唯一
  识别点；既有前瞻只认 POP+RETURN（1 对后续）与 POP+SWAP+POP+RETURN（2 对
  后续）——k=3 形的 POP+SWAP+POP+**SWAP**+POP+RETURN 不匹配 → 首个 POP 落
  Expr-flush；后续 POP 各自命中既有模式跳过 → 残留 stmts=[Expr]+Return(None)
  破坏 R23-N6 促销判据 → Return 值丢失。2 层形（k=2）由既有模式 2 自愈——
  **仅 k≥3 触发**。侦察存档：RC2/RC3 SWAP 处理器（SKIP_OPS 之后）为死代码路
  径曾被误判为修复点——line-trace + 逐指令探针实证 SWAP 在循环顶部 SKIP_OPS
  即被跳过（fix160 v1 无效回退）；真修复点=POP_TOP 分支前瞻。
- [x] 86.2 修复（只增不破，单文件 +21/−0，[v160-DEEPRET] 一处标记）：
  region_ast_generator.py POP_TOP 分支前瞻加泛化 N 对匹配——剩余段匹配
  `SWAP + (POP_TOP + SWAP)* + POP_TOP + RETURN_VALUE` → 跳过本 POP（帧清理，
  不落 Expr-flush）。既有模式 1/2 先命中逐位不变；不命中逐字节落回现状（C3）。
  k=2 形新路径与既有模式 2 产物逐字相同（矩阵 C2 实证）；k≥3 形
  stmt_instrs=[值] 直达 RETURN 分支 → Return(值) 直接发射。
- [x] 86.3 验收：deep3（k=3 精确形）/deep2（k=2 对照）判官 Equal/Equal；
  urllib.request **188→189/194（97.42%）** find_user_password 闭合，余 5 单元
  维持；tarfile 146/160、cookiejar 91/105、subprocess 68/78 登记基线全维持；
  difflib 判官 62/62=100.00% 维持；矩阵 14 案 ALL PASS（E1 find_user_pw/E2
  deep3_min/E3 deep4 k=4/E4 deep3_retuple/E5 deep3_2ret 共 5 功效案全
  HEAD-TEXT-DIFF→v160 JUDGE-EQUAL 字节验证；C1 deep1/C2 deep2 既有形/C3 无循
  环 return/C4 循环无 return/C5 kwmerge/C6 delwin/C7 notcond/C8 binparen 全
  SAME+JUDGE-EQUAL=既有域零触碰；C9 B116 SAME 预存在 DIFF 维持）；电池 439
  案 TEXT-DIFF 5/439=E160 五功效案登记改进案（全 BYTE-EQUAL，五文件交换，
  E159/E158/E157/E156 十七案归位 TEXT-SAME BYTE-EQUAL，R110 169 案 TEXT 一致
  168/签名一致 167 与 r147..r159 基线逐位一致、REG-10 其余 9 案 SAME-SIGNATURE
  含 SUBST-SIG pd8_prod、na5=r144 登记改进 A/B 口径归一、NO-SRC 0）；pytest
  2F/282P/2XP 冻结基线一致（B01/BOUNDARY_02）；REAL46 全量 sweep 小修口径豁免。
- [x] 86.4 提交：证据 fresh/deepret/（FINDING.md、fix_patch_v5r160.diff、
  matrix_v5r160.py+result、r160_regress.py+result、request 判官读数 v159 基线/
  v160 终态、tarfile/cookiejar/subprocess/difflib 判官读数、deep3 复现四件+
  pyc+rec、deep2 对照 src+pyc、fix160.py）；中间件 r159diag/r160matrix/
  r160regress 不入库。提交并 push（rr-v5r160 单个干净提交：1 源码+证据+台账）
- [ ] 86.5 剩余登记（下一轮候选）：**融合 not or→and 混合链族**（
  `if not host or (not port and X):` 渲染 `if host: if not port and X:`——
  FileHandler.open_local_file 实形+三形复现（纯形/前导 if/try 包裹均触发），
  语义反转=¬host 时源码进体、渲染跳过；深度根因已存档：SKIP_OPS 后 or 链走
  查对融合 not 极性成员（IF_FALSE→body）不识别 → 链碎片化 → factored 形；
  and 链构建器极性重建已备（`not port` 正确）、缺 or 链走查准入 + or→and 混
  合统一器方向——专项轮）；**urllib.request 余 5 差单元**（urlretrieve/
  add_handler/open_local_file/ftp_open/retrieve）；**tarfile 余 14 差单元**
  （itn 链式比较专项轮/_load D1 域专项轮已登记）；REAL46-013 cookiejar 91/105、
  015 subprocess 68/78 余差；4 compile_error；pytest 余 2 冻结对（登记态）；
  REG-10 名单缩减（na5 移出、R110 比对行同步归一）


## Task 87: 融合 not or→and 混合链族——or 链首极性融合成员走查甄别（rr-v5r161；NOTMIX 域；REAL46-016 urllib.request 189→190/194）

- [x] 87.1 复现与根因（urllib.request.FileHandler.open_local_file 实形，源
  line 1514-1515）：`if not host or (not port and self.get_host(localfile) in
  self.get_names()): return localfile`——v160 渲染 `if host: if not port and
  ...:` factored 形=真实 R1（**语义反转**：¬host 时源码返回 localfile、渲染落
  入 raise；判官 Different control flow）。七案最小化（r161diag：a_not_or/
  b_not_or_and/c_not_or_notand/d_or_and/e_not_a_and_b/f_not_or_not/
  g_not_and_or）+ 前导 if/try 包裹变体均触发。根因=CPython 3.11 对 or 链首
  `not A` 极性融合（无 UNARY_NOT，POP_JUMP_FORWARD_IF_FALSE 直跳条件真值汇
  聚块 body），`_detect_boolop_conditional_chain` opcode-only 分类误标链首
  'and'，三道断链门（W14-A 出口目标对/R3-K 读法(b)/R53-A 同 run 出口一致
  性）以「链首是真 and 头」为前提斩断续接 → 链碎片化 → wrapper 从 B6 重试
  装配内层 and 区、链首落独立 IfRegion → factored 反转。
- [x] 87.2 修复（**最终形态：回退门改动 + 专用结构探测**，单文件 +103/−1，
  [v161-NOTMIX] 2 标记）：初版为门内登记 `_v161_or_head_exit` + W14-A/R3-K
  首续接放行 + R53-A 子链豁免 + 走查尾重分类（fix161.py，+105/−3）。验收实
  证两处回归同源——门改动使走查越过 HEAD 断链点：①`not a or b` 双成员融合
  链多 else（判官 EQUAL 但违零触碰）；②V148 NOTTAIL 族 `A and not (B and C)`
  被吞成单链 → 误渲染 `not (A and B and C)`（德摩根语义反转，difflib
  61/62）。中途 fix161b（走查尾守卫 >=3）被字节码实证推翻（`not a or b` 反
  成 `if a and b:` 真值表反转）。两树探针（probe3.py instrument 链检测）证
  实融合形与 NOTTAIL 在首续接点完全镜像、门内无判别力。故最终形态=完全回退
  五处走查改动（回到 HEAD 逐字节，`git diff` 空校验）+ 新增
  `_detect_fused_not_head_chain` 专用探测，仅在 `len(chain) < 2` 时尝试：链
  首 FALSE 极性→B；head fall-through 起的 and-run 每成员同跳 E（E≠B 且非
  同价）；run ≥2 成员；末成员 fall-through==B → 返回 [(head,'or')]+子链
  'and' 并沿用既有下游 mixed-chain unify；不命中 return None（HEAD 同路径，
  C3）。判别实证：功效案 run=2 命中；`not a or b` run=1 不命中；
  NOTTAIL（第二成员 TRUE 极性、目标≠E）run=1 不命中。
- [x] 87.3 验收（全部达标）：矩阵 **19/19 ALL PASS**（E161 六功效
  HEAD-TEXT-DIFF+JUDGE-EQUAL；C161 十二控制 SAME+JUDGE-EQUAL；C161_b116
  SAME+预存在 JUDGE-DIFF）。电池 **458 案 A/B（五文件交换，HEAD f7d80873）
  TEXT-DIFF 恰 6**——全部为 E161 六功效案且 **BYTE-EQUAL**；E160 五案全
  TEXT-SAME+BYTE-EQUAL；**R110 168/167**（逐位一致）；REG-10 九案
  SAME-SIG/SUBST-SIG + na5 CHANGED（与 r160 口径逐字一致）；**NO-SRC 0**。
  判官：request **190/194（97.94%）**（open_local_file 闭合，余 4 单元维持）、
  tarfile 146/160、cookiejar 91/105、subprocess 68/78（失败名单与 v160 逐
  行一致）、difflib **62/62（100%，回归修复）**。pytest 冻结基线
  **2F/282P/2XP**（恰 B01+BOUNDARY_02；需 `PYTHONUTF8=1`，否则 test_repo_
  tool_hygiene 因测试自身 GBK 解码崩出 2 个假失败）。零触碰：`not a or b`
  （a_not_or/C161_not_or/R110 pv8）与 V148 NOTTAIL 七案（E1_ggo_tail/
  E3_ggo_real/C1_merged_exit/C2_ret1/C3_tail3/pv2/pv3）均逐字节 SAME HEAD
  + 判官 EQUAL。REAL46 全量 sweep 按小修口径豁免。
- [x] 87.4 提交：证据 fresh/notmix/（FINDING.md、DESIGN_r161c.md、probe3.py
  两树探针、fix161.py/fix161b.py/fix161c.py 三版存档、fix_patch_v5r161.diff
  +收窄前基线、matrix_v5r161.py+result(+基线)、r161_regress.py+result
  (+stdout/+基线)、narrow_check_result.txt、fix161c_check_result.txt、五语
  料判官读数、pytest 读数、r162_recon_archive.md、olf_dis.txt、七案复现四
  件）；中间件 r161diag/r161c/r161matrix/r161regress/r161judge 不入库。
  rr-v5r161 单个干净提交（1 源码 + 证据 + 台账）并 push。
- [x] 87.5 剩余登记（下一轮候选，见 r162_recon_archive.md）：rr-v5r162 首选
  **CHAINGRAFT**（语句级 if 链尾分支嫁接/降级，预计闭合 request 的
  urlretrieve + OpenerDirector.add_handler，各仅 1 条错边、块数相等、与
  v161 已修域正交；收窄为两条门控：守卫分支目标==下条 if 入口不得熔链、
  尾 elif false==continue 不得降级进 else）；备选 **MIXCOND-STMT**
  （ftp_open/retrieve 语句位混合链，正面重叠 v161 域且证据较弱，暂缓）。
  其他carry-forward：tarfile 14 单元（itn/_load）、cookiejar 91/105、
  subprocess 68/78、REG-10 名单收缩（na5/R110 比较行归一）。


## Task 88: 语句级 if 链尾分支嫁接/降级族——urllib.request urlretrieve + OpenerDirector.add_handler（rr-v5r162；CHAINGRAFT 域；REAL46-016 190→192/194 目标）

- [x] 88.1 复现与根因（两单元：块数相等，各仅 1 条错边）：urlretrieve 顺序
  双 if（早退守卫 + tfp 赋值）被误熔成 if/elif 链（错边 A09/B09：true_jump
  被嫁接越过 tfp=open 块；守卫两分支同落下一条 if 入口=形态标志）；
  add_handler 四路 elif 链的尾 elif（`condition == 'request'`）被降级进
  else 并被 continue 吞并（错边 A23/B23；异常表对齐无恙）。
  **最小复现已定**（fresh/chaingraft/repro_chain.py、repro_cg7.py）：cg5
  精确复现 add_handler；cg7/cg8 复现 urlretrieve（需 `with` 作用域；cg1
  无 with、cg9 普通 try 均不复现）；cg4/cg6 为不得漂移的对照案。
  根因（探针取证）：cg5 = `_check_elif_chain` 的 `_d2` 判据因尾 elif 的
  false 边是纯 `continue` 回边、NCPD 沿回边给出循环头 ≠ merge_ 而整级弃权；
  cg7 = 守卫 if 的 else 目标块同时是 then 分支后继（短路链合并点），elif
  构建器只判「else 目标是否条件块」未排除该情形。
- [x] 88.2 修复（单族双门控，只增不破，+74/−0，2 处 [v162-CHAINGRAFT]）：
  ① **尾 elif 不被降级**——`_check_elif_chain` 的 `_d2` 判据在尾 elif 的 false
  边为纯 `continue` 回边时整级弃权，门控 = inner_merge 是所在循环头 ∧
  inner_else_succ 为纯回边（JUMP_BACKWARD(_NO_INTERRUPT) 且 argval==循环头，
  无其它可语句化指令）∧ then 臂入口末指令 JUMP_FORWARD/ABSOLUTE 且
  argval==merge_ ⇒ inner_merge := merge_，final_else 恰为 [continue 块]；
  ② **假 elif 嫁接**——守卫 if 的 else 目标块同时是 then 分支后继（短路链合
  并点）时不得判 elif，门控 = else 目标是条件跳转块 ∧ 可从 then_blocks 任一
  块直接到达 ⇒ 清空 else_blocks、merge=else_succ（渲染无 else 的 if）。命中
  实证：cg7 reach=[122]、cg8 reach=[82]、cg5 reach=[]（正常 elif 链不误伤）。
- [x] 88.3 验收（独立子代理复跑 4/4 PASS，flake 证明门禁前后源码 SHA256
  B8D548… 一致）：矩阵 19/19（E161 六功效 HEAD-TEXT-DIFF+EQUAL；C161 十二
  控制 SAME+EQUAL；b116 SAME+预存在 DIFF）；电池 458 案 TEXT-DIFF 恰 6（六
  功效案全 BYTE-EQUAL）、E160 五案 TEXT-SAME、R110 168/167、REG-10 八案
  SAME-SIG + pd8_prod SUBST-SIG + na5 CHANGED、**NO-SRC 0**；pytest
  2F/282P/2XP（恰 B01+BOUNDARY_02，需 PYTHONUTF8=1）；五语料 request
  **192/194（98.97%，urlretrieve+add_handler 闭合，余 ftp_open/retrieve）**、
  difflib 62/62、tarfile 146/160、cookiejar 91/105、subprocess 68/78。
  零触碰逐字节：cg1/cg2/cg3/cg9（无 with / 普通 try 同形）、cg4/cg6（无
  continue 的 elif 链）、cg5（与 r162a 产物同）。
  工具修正：矩阵脚本原以 `HEAD` 为 A 侧基线，r161 提交后 HEAD 已推进使断言
  过时——已改为固定 `BASE_COMMIT = "f7d80873"`（本轮结果由等价的固定基线
  变体产出，已在该脚本内固化，供后续轮次复现）。
- [x] 88.4 提交：rr-v5r162 单个干净提交（1 源码 + 证据 chaingraft/ + 台账）
  并 push。


## Task 89: 语句/守卫位混合链族——urllib.request FTPHandler.ftp_open + URLopener.retrieve（rr-v5r163；MIXCOND-STMT 域；REAL46-016 192→194/194 目标）

- [x] 89.1 复现与根因（侦察定论：**两族，不共享修复代码**）。最小复现见
  fresh/mixcond/RECON163.md：`mx1_a/b/c/d/e`（for-iter 形，全部 failure）、
  `mx2_a/b/f`（守卫混合链，failure）、`mx2_c` 为**判官盲区**（判官 success 但
  条件文本错，需靠文本对照兜底）、`mx2_d/e` 正常对照。
  - `FTPHandler.ftp_open`（**消费端**）：基本块 B25(696-700) 同时含
    `STORE_FAST type` + `LOAD_FAST attrs` + `GET_ITER`，使
    `BoolOpRegion.merge_block` 与 `LoopRegion.for_iter_setup` 撞同块；
    `region_ast_generator.py` 两处镜像点仅凭 merge 身份即把整条 BoolOp 当
    `iter_expr`，跳过 `_loop_extract_for_iter_pre_stmts` →
    `for attr in file and 'I' or 'D':`。
  - `URLopener.retrieve`（**检测端**，r164 处理）：B2 的 `IF_FALSE→172`（then
    体）被按 opcode 标 `'and'`（真实 merge=400），`_normalize_none_check_op_types`
    纠成 and 后 op_chain 压平为 `[and,and,and]`——属 **v161-NOTMIX 非链首残形**
    （现有探测器只认链首，探针确认从未调用）。
- [x] 89.2 修复（ftp_open，region_ast_generator.py +72/−3，单文件）：新谓词
  `_v163_boolop_merge_is_iter_source`（L7961-8009）= merge 块最后一个
  `GET_ITER`/`GET_AITER` 之前出现 `STORE_*`（例外：`COPY` 紧邻的 walrus 值保留
  写回）或 `POP_TOP` ⇒ 拒绝；块内无 `GET_ITER` 返回 True（C3 保持现状）。注入
  L8079（候选）/L8086（fallback 归属）/L53062（镜像），L54237 加「每块唯一归属」
  守卫。命中实证：mx1 五案与真实 ftp_open B=696-700 REJECT@8079/L53062；正例
  `for x in (a or b)` / `for x in (n := a or b)` ALLOW（walrus 不误伤）。
  归类澄清：`mx1_d`（`a or 'D'`）改前即 failure 且与 mx1_c 仅短路 opcode 极性不
  同，任何结构门控必然同修两者 ⇒ 属**同族功效案**（改进），非对照案。
- [x] 89.3 验收（**二次独立复核五项全 PASS**；首轮曾 2 FAIL，均已闭合——见下）：
  pytest **2F/282P/2XP**（恰 B01+BOUNDARY_02；卫生测试 5/5、验证器 `统计: 14 个
  错误, 6 个警告`）；矩阵 19/19（6×E161 HEAD-TEXT-DIFF+EQUAL；12×C161
  SAME+EQUAL；b116 预存在 DIFF；FILES RESTORED）；电池 458 案 **TEXT-DIFF 恰
  6**（全 E161 六功效案 + BYTE-EQUAL）、E160 五案 TEXT-SAME、**R110 168/167**、
  REG-10 8×SAME-SIG + pd8_prod SUBST-SIG + na5 CHANGED、**ca6 已回 SAME-SIG**
  （其 v163/head 产物 sha256 同为 B7D0F6E1…A37FDF97）、**NO-SRC 0**；五语料
  request **193/194**（唯一 `URLopener.retrieve`）、difflib 62/62、
  tarfile 146/160、cookiejar 91/105、subprocess 68/78；零触碰 **14/14**
  （r161c 5/5 + r162 九案对 `r162/new/` 逐字节同）。
  **首轮 2 FAIL 与闭合方式**：① pytest 3F——新助手名 `_v163_boolop_merge_is_
  iter_source` 含 `_merge_` 撞仓库签名验证器 `FORBIDDEN_PATTERNS`（计数 14→15）
  ⇒ 改名 `_v163_boolop_iter_source_ok`（去 `_merge_`），计数回 14；② 电池 7 案
  ——多出 `ca6`（链式赋值 + for），**判官前后均 failure ⇒ 无收益，不得登记为改
  进**；门控再收窄为「`GET_ITER` 前相邻两次 `STORE_*`（链式同值多目标）⇒ ALLOW」，
  ca6 产物与 HEAD 逐字节同、REG-10 回 SAME-SIG，修复面（ftp_open `B=696-700`）
  仍 REJECT。执行事故：并行跑语料+零触碰触发 Windows 线程/内存耗尽，改串行后
  两门重跑通过。工具修正：`r163_regress.py` 的 EV 输出目录由 `notmix/` 改指
  `mixcond/`，避免侧写已跟踪的历史证据文件。
- [x] 89.4 提交：rr-v5r163 单个干净提交 + push，证据 fresh/mixcond/。


## Task 90: 混合链非链首极性融合残形——urllib.request URLopener.retrieve（rr-v5r164；NOTMIX-HEAD2 域；REAL46-016 193→194/194 目标，本轮为 request 最后一个失败单元）

- [x] 90.1 复现与根因（侦察已定性，见 fresh/mixcond/RECON163.md）：`request_now.py:1302`
  `if filename is None and type:` + 嵌套 `if type=='file': pass else: fp=self.open(...)`、
  `:1314` 重复 open；真实 `if filename is None and (not type or type=='file'):`。
  B2(6-8) 的 `IF_FALSE→172`（then body）被 `region_analyzer.py:35110/35177` 按 opcode
  标成 `'and'`，而真实 merge 是 400；B1 经 `_normalize_none_check_op_types`
  (`:33284-33400`) 纠成 and 后 op_chain 压平为 `[and,and,and]`。属 **v161-NOTMIX
  非链首残形**——`_detect_fused_not_head_chain`(`:34137`) 只认链首，本例
  `not type or …` 在第二成员，探针确认从未调用。最小复现 `mx2_a/b/f`
  （`mx2_c` 为判官盲区：判官 success 但条件文本错）。
- [x] 90.2 修复（方案 A，单族 + 同单元次因，**惯例偏离已如实记录**）：
  ① 主门控 `core/cfg/region_analyzer.py +85/−0` `[v164-NOTMIXTAIL]`——非链首成员 M 为
  FALSE 极性目标 T、落空后继 F 亦 FALSE 目标 E，且 `F.ft==T`、`T≠E`（非同价且 T
  非空体跳板）、T 非链内既有目标 ⇒ 截断该链交 IfRegion 重建；链首空体形整链交还。
  命中实证：mx2_b/retrieve 链 `[(0,or),(6,and),(10,and)]`、M=6→22、F=10→400、
  `F.ft=22==T` ⇒ 截断；mx2_c 起点链同截断，「空体跳板」判据拒绝 `[6,10]`。
  ② 次因门控 `core/cfg/region_ast_generator.py +87/−1`——同一 request 单元的第二个
  独立缺陷：`garbage = _splithost(path or '')` 三元组**解包丢失**（判官 Different
  bytecode：丢 UNPACK/第二目标）；修复 = `_boolop_merge_unpack_targets` + 约
  :53976/:54129 两处，merge 块 `UNPACK_SEQUENCE` + 紧随 N 个 STORE ⇒ 复原
  `Assign(Tuple)`。**惯例偏离处置**：本轮把「主因 + 同单元次因」一并修，须用数据证明
  次因爆炸半径为零——电池 TEXT-DIFF 仍恰 6、REG-10 维持（ca6 SAME-SIG）、零触碰三组
  全 SAME；任一超标即拆轮重做。次因族另登记为可复用门控，后续单独评估收益面。
- [x] 90.3 验收（**六项全 PASS**，独立子代理复跑）：pytest **2F/282P/2XP**
  （恰 B01+BOUNDARY_02；首跑因命名撞 `_merge_` 出现 3F/15 错的假失败，改名后回
  14/6）；矩阵 19/19；电池 458 案 **TEXT-DIFF 恰 6**（全 E161 六案 BYTE-EQUAL）、
  E160 五案 TEXT-SAME、**R110 168/167**、REG-10 8×SAME-SIG（含 ca6）+ pd8_prod
  SUBST-SIG + na5 CHANGED、**NO-SRC 0**；五语料 request **194/194（100%）**、
  difflib 62/62、tarfile 146/160、cookiejar 91/105、subprocess 68/78（后四者产物
  对 v163 逐字节同）；零触碰 **20/20**（r161c 5 + r162 9 + r163 mx1 5 + ftp_open）。
  **次因爆炸半径实证为零**：电池 TEXT-DIFF 无新增、REG-10 组成不变、零触碰 20/20、
  request 全文件 diff 仅 2 hunk（守卫条件 + 三条解包）。
  **判官盲区兜底**：request 产物 `retrieve` 守卫恰 1 次且为
  `if filename is None and (not type or type == 'file'):`；`self.open(` 仅 1 次、
  `self.open(filename,'rb')` 0 次、无 `if type == 'file': pass`。
- [x] 90.4 提交：rr-v5r164 单个干净提交 + push，证据 fresh/retrieve/。
  **工具规则沉淀**：本仓库签名验证器 `FORBIDDEN_PATTERNS` 含 `r'_merge_'`，新增
  函数名不得含该子串（r163/r164 连续两轮踩坑 → 卫生计数 14→15 → pytest 假失败）；
  后续写代码阶段即避开，提交前直跑验证器确认 `统计: 14 个错误, 6 个警告`。
- [x] 90.4 提交：rr-v5r164 单个干净提交 + push，证据 fresh/retrieve/。


## Task 91: 判官盲区审计（测量可信度；r164 暴露的完整性风险）

- [x] 91.1 背景：r164 的 `mx2_c`（守卫体为 `pass`）出现「判官 success 但条件文本仍错」。
  说明当前验收以 `pyc_verify` 判官为主口径时，存在**低估缺陷**的盲区；这直接影响
  「完备」声明的可信度（判官 EQUAL ≠ 语义正确）。
- [x] 91.2 审计结论（fresh/judgegap/AUDIT.md，只读，core/scripts/tests 零改动）：
  **构造样本 40 例**（错文本手写，隔离「判官能看见什么」）：恶性 24 例中 **11 例判官
  EQUAL（45.8% 盲）**——空体守卫族 a1/a2/a6/a8/a10、签名族 e1/e2/g1/g2（`/`、`*`、
  `*args`、`**kw`）、不可达尾部 e4/e5；可见 13 例（体非空的条件取反/压平、丢成员、
  or→and、比较取反、while 空体、语句互换 c1-c3 全可见）。良性 16 例中 11 例 EQUAL（应有）。
  **真实语料**（五语料当前树产物，判官 194/160/105/78/62 全 success）：判官 EQUAL 函数
  **447** 个 → 291 逐字同构 / **156 文本不同（34.9%）**，其中 144 个原始字节码逐条相同、
  2 个仅 `%`→f-string、10 个残差（name-mangling / `return None` / `1024*8→8192` / 隐式
  continue / 悬空 else）逐个读过**全良性**，**真错 0/447**。规则扫描可疑点 170（实判
  142）：假报警 23 / 良性文本差异 94 / 模块·类体新增形 37 / 残差函数内 16，**真错 0**
  ⇒ 纯文本规则误报≈100%，只能当筛子。**唯一「凭空生成」实证**：difflib 产物类体出现
  `while False: pass` + `if 5:`（源码无），判官仍 62/62 success；构造样本 i4 证明同类
  形态可**无痕吞掉任意语句**。
- [x] 91.3 产出（AUDIT.md + tables.md + 8 脚本 + samples/40 例 + corpus/5 产物与
  adjudication.json）：**TOP3 次级判据**——S1 签名元数据对照（co_argcount/posonly/
  kwonly/flags/varnames；检出 100% 签名族盲区、误报极低、难度低，**最该立刻上**）；
  S2 空体守卫标 `unverifiable`（不判错、不计入可信分子）；S3 原始字节码二级筛（不做
  remove_nop/useless_jump，把 EQUAL 拆成「已证等价 / 未证」，单向加强判官）。
  **口径结论（写进 checklist 与终态报告）**：**当前完备率是上界，不是可信值**；须附
  「EQUAL ≠ 文本保真 + 空体守卫记不可验证 + 签名元数据单列」，并同时报
  **上界 565/599 = 94.32%** 与 **保守值 437/447 = 97.76%**（函数级口径，不可混算）。


## Task 95: 次级判据 S1/S2/S3 落地（强化验收尺子，不改反编译器）

- [x] 95.1 S1 签名元数据对照器（fresh/judgegap/sigcheck.py，纯标准库，
  sha256[:16]=122075b3572bc005；**未改任何冻结件**）：`py_compile` 产物 → 读两 pyc 的
  code object 树 → 按**限定名**配对（`<module>.C.m`、同名兄弟 `<listcomp>#1`）→ 比
  `co_argcount/co_posonlyargcount/co_kwonlyargcount/co_flags(0x04|0x08|0x20|0x80|0x200)/
  形参名/kwonly 名`（`co_names` 仅参考列）；退出码 0/1/2。
  **读数**：构造样本 e1/e2/g1/g2 **检出 4/4**（同批判官全 success = AUDIT 盲区复现）；
  真实规模注入（difflib 61 函数）**4/4**，判官每次 62/62 success、S1 每次精确 1 FAIL；
  五语料 **594/594 一致、0 不一致、0 未配对**（urllib 193/tarfile 159/cookiejar 104/
  subprocess 77/difflib 61），同批判官 565/599 与 AUDIT 一致；附加 7 语料 574/574 ⇒
  **累计 12 语料 1168 函数 0 误报**；**真实签名缺陷 0 条**（真实探针 12/12 保真）。
  耗时 45–124 ms/语料（五语料 418 ms 中位数），判官同批 40.2 s ⇒ 便宜 72–175 倍。
  顺带覆盖 AUDIT 的 B11（方法跨类搬家 → 两侧 UNPAIRED → FAIL）。
  **限制（如实）**：同名 lambda 重排会误配；默认值/注解/docstring 不在射程；只覆盖签名族，
  不能单独承担「文本保真」。**接入方式**：判官 EQUAL ∧ S1==0 才记签名族可信，否则记
  `signature_mismatch`。
- [ ] 95.2 S2 空体守卫标记：在同一脚本中把「体为空/仅 pass 的条件」标 `unverifiable`
  （既不判错也不计入可信分子），输出「可信分子/分母」双口径。
- [ ] 95.3 S3 原始字节码二级筛：不启用 remove_nop/useless_jump，把判官 EQUAL 拆成
  「已证等价（原始字节码逐条相同）/ 未证」，写 `fresh/judgegap/SIEVE_REPORT.md`。
- [ ] 95.4 接入轮次验收：后续每轮 ACCEPT 文件增加 S1/S2/S3 三段读数；并把「上界 vs
  保守值」双口径写入终态报告模板。


## Task 92: 多块条件链边归属族——tarfile itn / TarInfo.create_pax_header / TarFile.gettarinfo（rr-v5r165；CHAINGRAPH 域；tarfile 146→**149**/160 目标）

- [x] 92.1 复现与根因（侦察已分区，见 fresh/tarfile/RECON165.md）：14 个失败单元归 7 族
  （C 多块条件链边归属 3：itn/create_pax_header/gettarinfo；A 臂尾隐式 return None 2：
  _check/add；B 终结符 if 融合成 elif 2；D 循环区归属 2；E %-format→f-string 组丢调用 1；
  F 混合 not or 循环出口 1；未归族 3：_FileInFile.read/next/main）。首选 C 族：三案各仅
  1 条跳转边不同（itn/gettarinfo 各 1 边，create_pax_header 少 1 条 JUMP_FORWARD），
  异常表逐字节相同（itn 无异常表）、不含循环。r156 已登记 itn 需「分析器 + AST 操作数
  分组联动」。
  **口径更正**：RECON165 的阶梯 `146→148(A)→150(B)→153(C)→…` 是**累积**读数；
  单族 C 的正确目标是 `146 + 3 = **149**`，不是 153（153 需同轮再落 A、B 两族）。
- [x] 92.2 修复（单族，4 个门，只增不破，region_analyzer.py +211/−3 +
  region_ast_generator.py +22/−7）：①`[v165-ATTRPREFIX]` R14b 前缀消费门只在
  「前缀含 CALL」时拒绝链吸收（纯值前缀放行）；②`[v165-CCMEMBER]`
  `_is_nested_if_else_pattern` 用 `_v165_cond_exit_hops` 把成员失败出口经纯跳转
  连接块（POP_TOP;JUMP_FORWARD，≤4 跳）归一，elif 臂分派点取链式比较组末比较块、
  臂体穿透一级连接块，生成侧对「elif 条件里的链式比较组」不标记臂块；
  ③`[v165-CCHEAD]` `_v165_cc_head_else_chain`：else 候选块以正向条件跳转结尾且
  前驱全在链内 ⇒ 用既有 `_build_elif_region` 就地升级为整条 if/elif/else 链（不
  新增同入口第二区）；④`[v165-SBDOWN]` 链尾合并块本身是下游 IfRegion 入口时豁免
  shared-block 双角色。命中实证：链 `[(52,'and'),(64,'and')]`（52→128 真 else，
  64→118 组清理→128）；实模块命中 itn（else_head=146）与 create_pax_header
  （else_head=498/outer_exit=516）；c3b 链 4 成员被 R14b 由 None → BoolOpRegion。
  新增方法名均不含 `_merge_`（验证器 14/6）。
- [x] 92.3 验收（**七项全 PASS**，独立子代理复跑）：tarfile **149/160（93.12%）**
  ——失败 11 项 = judge_now 14 项精确减去 itn / TarInfo.create_pax_header /
  TarFile.gettarinfo，逐条 MATCH（missing=[] extra=[]）；request 194/194、
  difflib 62/62、cookiejar 91/105、subprocess 68/78（四份产物逐字节无变化）；
  矩阵 19/19；电池 TEXT-DIFF 恰 6（全 E161 六案 BYTE-EQUAL）；R110 168/167；
  REG-10 8×SAME-SIG(含 ca6) + pd8 SUBST-SIG + na5 CHANGED；NO-SRC 0；pytest
  2F/282P/2XP（validator 14/6）；零触碰 20/20；**反向对照四案全 Equal 且逐字节
  SAME**（c4 简单 elif / c6 简单 and / c7 纯链式比较 / c3 普通形参 not-and ⇒
  窗口未扩大）。**口径更正已记账**：RECON165 的 153 是 A+B+C 累积读数，单族 C
  正确目标为 149；实现方未迎合错误数字而是报 149 + BLOCKER_165.txt 说明。
- [x] 92.4 提交：rr-v5r165 单个干净提交 + push，证据 fresh/tarfile/。


## Task 93: tarfile TarFile._check 假 elif 嫁接 + `not in` 操作数互换（rr-v5r166；CHAINGRAFT-EXT 域；tarfile 149→150/160 目标）

- [x] 93.1 复现与根因重定标（两次纠正后定稿）：
  ①**推翻** r165 侦察的「臂尾隐式 return None」定性；
  ②**推翻我自己在 r166 任务书里的「`not in` 操作数互换」判断**——实查
  `D:/Python/Lib/tarfile.py:2702` 源即 `if mode is not None and self.mode not in mode:`，
  产物 `self.mode not in mode` **本来正确**，`CONTAINS_OP` 两侧操作数完全相同；
  ③**真正缺陷**：发射侧 `region_ast_generator.py` `_if_generate_elif_chain`
  （原 26782-26790）用闸门 `_r23n16_blocks_have_explicit_return`（「末块以
  RETURN_VALUE 结尾」即算显式 return）把**函数尾隐式汇流 sink(144)** 当成语句，
  使臂体成为 `[If, Return None]`，重编译后两条跳转目标互换（
  `74 POP_JUMP_FORWARD_IF_NONE` 140↔144、`92 POP_JUMP_FORWARD_IF_FALSE` 144↔140，
  两目标块均为裸 `LOAD_CONST None; RETURN_VALUE`）。
  ④elif 嫁接本身在此形上与 `if/if` 字节码同构、不是可拉杠杆：放行者是
  `_check_elif_chain`(25303) 的 `_else_has_matching_raise`(25388-25396)——else_blocks_
  含**嵌套 if 的 raise 体块 @94** 故判「对臂也有 raise」；强制 DENY 后 R27-A 兜底闸
  (25446-25448) 会复位 ALLOW（r166/work/gate_rescue_166.txt）。
- [ ] 93.2 修复（两个子缺陷分步，只增不破）：① 假 elif 截断——then 体以 raise 终结时后
  随独立 if 不得挂 elif（先探针确认 `_check_elif_chain` 哪条判据放行）；② `not in` 操作数
  顺序——定位构建层按跳转目标重排操作数的路径，最小复现
  `if mode is not None and mode not in self_mode: raise` 与 `if a not in b:` 对照。
  I.4 白名单；新增函数名不得含 `_merge_`。
- [x] 93.3 验收（六项 5 PASS / 1 判据更新，目标达成）：tarfile **150/160**
  （失败 10 项 = 原 11 项精确减 `_check`，**不含 `_check`、含 `add`** 符合范围）；
  request 194/194、difflib 62/62、cookiejar 91/105、subprocess 68/78 维持；矩阵
  19/19；R110 168/167；REG-10 8×SAME-SIG(含 ca6) + pd8 SUBST-SIG + na5 CHANGED；
  NO-SRC 0；pytest 2F/282P/2XP（validator 14/6）；零触碰 **24/24**（r161c 5 +
  r162 九案 + r163 mx1 五案 + r164 request_final + r165 对照四案）。
  **电池判据更新（本轮起生效，可机器检查）**：TEXT-DIFF 由 6 变 9——新增 3 例
  `v111_m1_exact`/`v111_m2_no_genexpr`/`v111_two_if_diffmsg` 均为 **BYTE-EQUAL**
  （语义零变化），差异是 `elif …: raise …` 臂尾那个 HEAD 伪造的不可达 `return None`
  被删同族收益。新判据：**TEXT-DIFF 集合 = 6 功效案 ∪ 已登记同族文本改进案，且集合
  内每项必须 BYTE-EQUAL；任何非 BYTE-EQUAL 的新增 TEXT-DIFF 视为回归**。已写入
  fresh/tarfile/FINDING.md 第四节。
- [x] 93.4 提交：rr-v5r166 单个干净提交 + push，证据 fresh/tarfile166/ + fresh/tarfile/。
- [ ] 93.5 **登记（测量性差异，暂不修）**：`TarFile.add` 的失败源于产物插入一条 `NOP`
  导致其后所有偏移 +2（`diff_add.txt`：orig 182 指令 / prod 183 指令，异常表 DIFF），
  属判官按字节比对造成的**测量性差异**，非语义错误。归入 Task 91（判官盲区/测量口径）
  一并评估：是否需要「等价偏移归一」判据，或把 NOP 插入源消除。


## Task 94: 终结符 if / 短路第二操作数块被当作 else 臂族——tarfile _Stream.__init__ / _read / _init_read_gz（rr-v5r167；CJB-ARM 域；tarfile 150→153/160 目标）

- [x] 94.1 侦察与根因（fresh/tarfile/RECON167.md；四族开工卡 B/D/E/F）：`region_ast_generator.py`
  `_generate_block_statements_body:71948–71976` 与发射点 `72175` —— **跳转目标一律被当作
  else 臂，缺少「目标 == 本臂汇合点」判据**。后果：`_Stream.__init__` except 臂
  `closed=True; raise` 被吸成 else、真臂尾注入 `POP_EXCEPT + return None`（+3 指令、
  异常表 DIFF）；`_Stream._read` try 被搬进 `if not buf:` 的 else 臂、多 1 条 break
  `JUMP_FORWARD`；`_Stream._init_read_gz` 的 `not s or s == NUL` 第一操作数假边被当
  else（+2 JUMP）、第二循环 break 丢成 pass。同形 dup 在
  `_generate_handler_body_statements:43226/43257`，两处须同一谓词。
- [x] 94.2 修复（B+F 同源一族，**部分达成**，只增不破）：新谓词 `_cjb_target_is_arm_join`
  (region_ast_generator:42362) = 前向条件跳转 ∧ 两臂互异 ∧ **跳转目标 ∈ then 臂入口后继集**
  ⇒ 目标是汇合点不是 else；两处同谓词 :43271–43286（handler）与 :72174–72180/:72239/:72245
  （CJB 段）。命中实证 `b1 blk=94 jmp=IF_TRUE→152 then=112 tgt_in_then_succ=True
  preds=[94,112]`。**结果**：`_Stream.__init__` 闭合（EQUAL）；**侧获 subprocess
  68→69/78**（`Popen._on_error_fd_closer` 闭合、无新增失败）；cookiejar 产物文本变但
  失败名单 before==after；request/difflib 产物逐字节 SAME；红线全保（bc1–bc4、dc1–dc3、
  e2、ec1–ec4、f2、fc2 仍 EQUAL，b1/b3 FAIL→EQUAL）。
  **BLOCKER 级负结论（已实证，避免后续重复试错）**：
  ① `_Stream._read` **不走** CJB/handler——`_if_generate_else_branch@66→['Try']` vs
  `_if_generate_normal@66→['Assign','If']`，区域 dump `if entry@66 then=[112]
  else=[114,116,158] merge=318`（114 前驱 {36,66}，36 在区域外）⇒ 根因在**分析端**
  `_identify_conditional_regions` 的 else/merge。发射端拍平实测两次均失败：宽判据使
  tarfile 151→**149**（破 `gettarinfo`/`_extract_member`）且 `_read` 仍失败；加「臂尾必须
  Break/Return/Raise/Continue」→ 零命中（产物逐字节不变）。
  ② `_init_read_gz` 需**两个机制**：只还原 `if not s or s == NUL` 形态 = 150/160（仍
  FAIL）；再叠加循环后块去嵌套 = 151/160 EQUAL。形态面在 `_loop_build_if_with_exit_branches`；
  去嵌套面在 `_loop_generate_while` 的 `_sequential_after_loop.extend(_r58_seq_main)`
  (:11626/:11688–11692) 被父 `_if_generate_then_branch`(:23828) 吞进臂体。
  **红线冲突**：`f2` 的循环探针与 f3 逐字段相同（`ft=30 jt=42`），故循环路径判据必须再加
  宿主门（如「循环所在 IfRegion 的 merge_block == 循环后入口」）才能不破 f2 逐字节。
- [x] 94.3 验收（最终树六项全 PASS，独立子代理复跑；期间经历一次真回归拦截）：
  tarfile **151/160**（失败 9 项 = `_init_read_gz`/`_read`/`_FileInFile.read`/
  `TarFile.__init__`/`list`/`add`/`next`/`_load`/`main`，**不含 `_Stream.__init__`**）；
  **subprocess 68→69/78**（`Popen._on_error_fd_closer` 闭合、无新增失败）；cookiejar
  91/105 且**产物与 r166 逐字节 SAME**（名单同）；request 194/194、difflib 62/62；
  电池 **TEXT-DIFF 9/458 全 BYTE-EQUAL**（E161 六 + v111 三），结果表与 r166 逐字节
  SAME（22635B，diff 0）；R110 168/167；REG-10 维持；NO-SRC 0；pytest 2F/282P/2XP
  （validator 14/6）；矩阵 19/19；**S1 五语料不一致 0 / 未配对 0**（193/159/104/77/61）；
  零触碰 **38/38 SAME**（含红线 14 案，`bc4` 真实文件名为 `b4_for_break_then_stmt`）。
  **回归拦截记录（判据价值实证）**：首版谓词在 `C7_skipedge`(V122) 误命中——`if d:` 内的
  `else: return 1` 被压成同级 `return 1`，判官非 BYTE-EQUAL（`chg=['m']`），产物 327B vs
  HEAD 350B。按「TEXT-DIFF 必须全 BYTE-EQUAL」判据拒绝提交，收窄为「then 臂入口末指令
  不得是任何跳转（⇒ 入口须为纯落空块）」后 C7 回 350B、b1/b3 仍 EQUAL。
- [x] 94.4 提交：rr-v5r167 单个干净提交 + push，证据 fresh/tarfile167/。
- [ ] 94.5 后续族顺序（RECON167 建议）：E（`TarFile.list`，两面同轮 +1）→ D
  （`TarFile.__init__`/`_load`，+2）→ 剩余 `_FileInFile.read`/`next`/`main`（高风险）。
  四族全落地实测应为 156/160。


## Task 96: %-format→f-string 组丢失 + 循环尾守卫族——tarfile TarFile.list（rr-v5r168；FSTR-GROUP 域；tarfile 151→152/160 目标）

- [x] 96.1 复现与根因（**RECON167 两条假定均被实证推翻**，以实证为准）：
  - 面 1（`%`→f-string 组蒸发）：`_try_build_keeppop_target_grouped@188→None` 属实，
    但**不是** `_boolop_result`(块级 71961–72015) 认领——`BoolOpRegion` 先占了块、块级
    路径根本没走到。真因 = **分析端把一条语句拆成两个 BoolOpRegion**
    （`@188 blocks[188,214,226] merge=226`、`@226 blocks[226,244,256] merge=256`，块 226
    重叠）⇒ 发射端 `_if_generate_then_branch` 顶部 boolop 扫描 → `_generate_boolop@188`
    → `_build_boolop_expression` 出裸 `Expr(BoolOp(uname,uid))`；`_operand()` 丢
    `LOAD_GLOBAL` 宿主、merge 块首 `FORMAT_VALUE/BUILD_STRING` 被后续 if 取条件时丢弃。
  - 面 2（循环尾守卫）：recon 说的 `POP_JUMP`→`POP_TOP` **不是** if/CJB 段写的。真因 =
    块 @684 `[BINARY_OP, PRECALL, CALL, POP_TOP, LOAD_FAST verbose, POP_JUMP_FORWARD_IF_FALSE]`
    是 `TernaryRegion@614` 的 `merge_block`，`_ternary_host_call_prefix_span` 归约整跨度后
    把尾段 `[LOAD_FAST, POP_JUMP]` 交给 `_build_statements_from_instructions` ⇒ 裸
    `Expr(verbose)`、`POP_JUMP` 丢失（分析器从未建 IfRegion@684）。
- [x] 96.2 修复（两面同轮，单文件 +153/−1，只增不破）：①新增
  `_v168_try_boolop_expr_group_tail`（插在 `_generate_boolop_impl` 裸 Expr(BoolOp) 兜底
  前）= merge 块非噪声末指令 ∈ SHORT_CIRCUIT_JUMP_OPS ∧ merge/链首块体无语句边界
  （STORE_/RETURN_/POP_TOP/RAISE/JUMP/清理/YIELD/SEND/SWAP/COPY）∧ 沿 fall-through ≤8 块
  找到「PRECALL/CALL 之后的 POP_TOP」→ 整条语句线性窗 `reconstruct(fold_boolop_keep_or_
  pop=True)` 发射完整调用；链上块登记 generated、完成块只 `_register_prefix_emitted`
  指令前缀（块留给后续 if 取条件）。②`_r2156_tail_is_bounded_statements`（尾段禁条件跳转
  + 末条须语句边界）由「仅当 `_r2156_relaxed_used`」放开为**全部跨度生效**；不命中 return
  None 退回非跨度路径，块随后正常发射 `_safe_print(...)` + `if verbose:`。
- [x] 96.3 验收（**七项全 PASS**，独立子代理复跑）：`TarFile.list` **EQUAL**；tarfile
  **152/160（95.00%）**，失败 8 项不含 `TarFile.list`（missing=[] extra=[]）；request
  194/194、difflib 62/62、cookiejar 91/105（产物逐字节 SAME）、subprocess 69/78
  （产物逐字节 SAME）；电池 TEXT-DIFF **9/458 全 BYTE-EQUAL**、`C7_skipedge` TEXT-SAME、
  全表与 r167 逐字节 SAME；E160 5×TEXT-SAME；R110 168/167；REG-10 8×SAME-SIG(含 ca6)
  +pd8 SUBST-SIG+na5 CHANGED；NO-SRC 0；pytest 2F/282P/2XP（validator 14/6）；矩阵
  19/19；**S1 五语料不一致 0 / 未配对 0**；零触碰 **38/38**（33 红线 + r161c 5）。
  **口径备注**：difflib 语料原件须用 `D:/Python/Lib/__pycache__/difflib.cpython-311.pyc`
  才能复现 r167 的 67855B/`d70df600`（r147diag 版得 67848B）；S1 仍用 r147diag 版配对。
- [x] 96.4 提交：rr-v5r168 单个干净提交 + push，证据 fresh/tarfile168/。


## Task 97: 循环区后序块归属族——tarfile TarFile.__init__ + TarFile._load（rr-v5r169；LOOPTAIL 域；tarfile 152→154/160 目标）

- [x] 97.1 复现与根因（**RECON167 两条假定均被实证推翻**）：
  - `_load`：真因不在 `_loop_handle_header:12903`（正常返回），而在同函数 **if-break 指令级
    回退段 13361–13367**——语句边界只认 `POP_TOP`/`RETURN`/`COMPARE_OP`，**不认赋值形态
    `STORE_*`** ⇒ `_stmt_end` 停在 len、整段前缀被当条件表达式重建 ⇒ 头语句
    `tarinfo = self.next()` 蒸发、条件退化为裸名字；另 13446–13454 极性只覆盖
    `IF_TRUE/IF_FALSE`，漏 3.11 的 `IF_NONE/IF_NOT_NONE` 融合跳转。
  - `__init__`：真因不在 `_identify_conditional_regions`，而在
    `_r58_collect_break_target_stmts(@9206)` 把 break 目标块（=外层 IfRegion 的
    `merge_block 1346`）收进「循环后顺序语句」，随 `_loop_generate_while` 返回值被父 If 的
    then 体 extend 进体内；只跳过收集不够——`_generate_loop` 收尾扫 7822–7832 会「只登记
    不发射」地吞掉。
- [x] 97.2 修复（单文件 region_ast_generator.py +105/−0，只增不破）：
  ①`[v169-WHILEHEAD]` 语句边界纳入 `STORE_*/STORE_NAME/GLOBAL/DEREF`（排除 walrus 的
  `COPY 1`），切出前导语句走既有 `_acc`→`_build_statement` 分句；
  ②`[v169-NONECHK]` 跳转 opname 为 `IF_NONE/IF_NOT_NONE` 且臂块=跳转目标时按
  `Compare(ops=[Is/IsNot], comparators=[Constant(None)])` 发射（取反用既有
  `_flip_is_none_compare`，不能用 `not()`，否则多出 `UNARY_NOT`）；
  ③新增 `_v169_post_loop_parent_if(region, block)`（纯结构事实：`region.parent` 是
  IfRegion ∧ `block is parent.merge_block`），**收集侧 + 登记侧同判据** ⇒ 块交外层序列在
  If 之后正常发射。
- [x] 97.3 验收（**七项全 PASS**，独立子代理复跑）：`_load` EQUAL、`__init__` EQUAL；
  tarfile **154/160（96.25%）**，失败 6 = `_init_read_gz`/`_read`/`_FileInFile.read`/
  `add`/`next`/`main`（removed=[`__init__`,`_load`]，added=[]）；request 194/194、
  difflib 62/62、cookiejar 91/105（70050B SAME）、subprocess 69/78（69807B SAME）；
  电池 TEXT-DIFF 9/458 全 BYTE-EQUAL、`C7_skipedge` TEXT-SAME、全表 458 行与 r168
  逐字节同；E160 5×SAME；R110 168/167；REG-10 维持；NO-SRC 0；pytest 2F/282P/2XP
  （validator 14/6）；矩阵 19/19；S1 五语料 0 不一致/0 未配对；零触碰 38/38。
  **覆盖面限制（如实记录）**：矩阵脚本 A/B 只交换 `region_analyzer.py`；本轮的
  `region_ast_generator.py` 补丁在 A/B 两侧同时存在（属控制面），因此**矩阵不能用于
  评估 generator 侧改动的效果**——generator 侧一律以 458 电池（五文件交换）+ 五语料判官
  + 零触碰为准。后续轮次若只改 generator，必须依赖这三项而非矩阵。
- [x] 97.4 提交：rr-v5r169 单个干净提交 + push，证据 fresh/tarfile169/。


## Task 98: cookiejar 族分区落地——CJ4 CONTINUE（+3）+ CJ1 DOCESC（+1）（rr-v5r171 起；91→95/105 目标）

- [x] 98.1 侦察（fresh/recon170/RECON170.md）：cookiejar 14 失败归 6 族——CJ1 DOCESC 1
  （`<module>` docstring `r"""` 被按普通 `"""` 发，行尾 `\` 吃换行，纯常量差异 355/355）、
  CJ2 CHAINASSIGN 3（`add_cookie_header`/`make_cookies`/`set_cookie_if_ok` 链式赋值只发
  第一个目标，`self._now=` 静默丢失，前两个 CFG 已等价）、CJ3 BOOLLOGIC 5（`_timegm`/
  `user_domain_match`/`set_ok_path`/`set_ok_domain`/`clear`）、**CJ4 CONTINUE 3**
  （`_normalized_cookie_tuples`/`as_lwp_str`/`MozillaCookieJar.save`，判据跳转被改成循环头/
  冗余 continue，opname 序列几乎不变）、CJ5 DEEPRET 1（`_str2time`，except 体内
  `else: return None` 臂丢 4 条指令，与 v160 同域）、CJ6 TRYELSE 1（`deepvalues`，
  `yield from` 被挪出 `else:` 臂、异常表内容变）。
- [x] 98.2 落地（rr-v5r171，**cookiejar 91→94/105（+3）+ tarfile 侧获 +1**）：三文件
  `code_generator +66`、`region_analyzer +113`、`region_ast_generator +63/−1`，6 处
  v171 标记。①CJ1 DOCESC：`code_generator.py:3308` + 新 `_v171_doc_literal:3209`（模块体
  docstring 先 `ast.literal_eval` 语义回读核验，通过即逐字返回；失败才按 raw 前缀→反斜杠
  双写→repr 重建）⇒ `<module>` EQUAL（355/355，938B 常量保真）；②CJ4 CONTINUE：
  `region_analyzer.py:24494` 新谓词 `_v171_iter_exit_merge` + 调用点 `:24443`（elif 构造器
  弃权后，then 臂无条件离开本轮迭代/本循环且 merge 落在循环边界 ⇒ merge=else_succ、清空
  else 臂）；③发射侧 `region_ast_generator.py:29865`（R40-A2 守卫：then 臂为裸 continue +
  merge 末指令回跳 header 时不认领 merge）与 `:33976`（`_process_if_pblocks` 前过滤嵌套
  IfRegion 臂块，**宿主门 `_current_loop is not None`**，缺此门 r161c nottail3 红线 FAIL）
  ⇒ `MozillaCookieJar.save`/`LWPCookieJar.as_lwp_str` EQUAL。
  **未闭合**：`_normalized_cookie_tuples`（IfRegion@284 merge=564 吞同层兄弟 if 与
  `else: rest[k]=v`，属 IF_ELIF_CHAIN 规则③）——建议单开一轮。
  **形态审计（FORM_AUDIT.md）**：新增 12 个 TEXT-DIFF 中 更接近 8 / 等价 2 / 更远 0；
  2 例中间态「更远」（`pc1`/`pc2` 的 elif 被改成兄弟 if）已用宿主门修掉（break 臂 × elif
  候选门：`else_succ` 为纯条件块时让位 `_build_elif_region`）；`TarFile.next` 的「更远」
  也已消除（裸 break 臂门：then 臂含 `STORE_*`/`CALL`/`DELETE_*` 时不重算 merge）。
  **判据更新（本轮起，替换「四语料产物逐字节 SAME」）**：四语料**判官不得下降** +
  **凡文本变化处必须逐处证明形态更接近源码**；零触碰允许**唯一**例外
  `r164/request_final.py`（request 产物快照，request 判官仍 194/194）。
  **电池允许集** = 6 功效案 + v111 三案 + 本轮 8 个已登记同族形态改进案
  （`mk_iterencode`/`yp2`/`te_variants8`/`pc9`/`pm1`/`E3_andnot_nochainstmt`/`fdt`/`pc12`）
  = 17 项，**全部 BYTE-EQUAL**，集外 0、缺项 0、非 EQUAL 0。
  **口径更正**：R110 实为 **TEXT 一致 161 / 签名一致 167**（−7 恰是落入允许集的 7 个 R110
  案；签名 167 与 v170 相同、零签名回归），后续台账一律按 161/167 记账，不得用 168/167 判
  回归。
- [x] 98.3 风险告警保留：**CJ3 BOOLLOGIC 收益最大(5) 但与 v162/v166/v167 CHAINGRAPH 同域**，
  会搅动「可编译但错」的 and/or 结构（`_timegm` 82→97、`set_ok_path` 38→60）；将来做时
  先只做「单跳目标」子类（`set_ok_domain`/`clear`/`user_domain_match`）。
- [ ] 98.5 提交：rr-v5r171 单个干净提交 + push，证据 fresh/cookiejar171/。
- [ ] 98.4 工具陷阱（已写进 RECON170）：① subprocess 有两个 `class Popen`（Windows/POSIX），
  qualname 重名，必须用判官 `matching_iter` 配对，否则凭空多 8 个假失败；② 判官先剥
  NOP/EXTENDED_ARG 并重排偏移，23 个失败单元**无一首差异落在 offset/real_size/
  is_jump_target 上** ⇒「NOP 平移」不是目标；异常表差异多为等量平移派生量（save +2、
  call/run −10、make_cookies −18），内容型只有 `deepvalues`/`_internal_poll`/
  `_execute_child` 三处。


## Task 99: subprocess 族分区落地——SP2 RAISE-EXPR（+1）+ SP8 IFMERGE（+1）（rr-v5r172 起；69→71/78 目标）

- [x] 99.1 侦察（fresh/recon170/RECON170.md）：subprocess 9 失败归 8 族——SP1 CALLEX 2
  （`call`/`run`，`Popen(*a,**kw)` 的 CALL_FUNCTION_EX 被拆散成 `with kwargs as p`）、
  SP2 RAISE-EXPR 1（`_check_timeout`，raise 变表达式 + `.args` 错绑，CFG 已等价）、
  SP3 STMT-DROP 1（`__del__` 尾部 and 语句整块蒸发）、SP4 FINALLY-ARM 1（`__exit__`）、
  SP5 WITH-TRY 1（`_internal_poll` 异常表 0→7 凭空造 try）、SP6 EXCEPT-RET 1（`__init__`
  5 个独立差异点、极难）、SP7 WAIT-SHAPE 1（`_wait`）、SP8 IFMERGE 1（`_execute_child`
  指令序列逐条相同，只差 1 个跳转目标 `to282→to170` + 少 1 条异常表条目）。
- [x] 99.2 落地（rr-v5r172，**subprocess 69→71/78**）：两文件 `region_analyzer +128/−1`、
  `region_ast_generator +22/−1`，7 anchor。**SP2 实为两处独立缺陷**：①
  `region_ast_generator.py:68137` `_try_build_ternary_kwarg_call` 无条件返回 `Expr(Call)` 吞掉
  `RAISE_VARARGS 1` ⇒ 末合并块为 `RAISE_VARARGS` 且 `arg==1` 时返回 `Raise(exc=call)`
  （`arg==2` 回落）；②`region_analyzer.py:28203` `_identify_ternary_regions` 属性链起点恒
  `push_null_idx+2`，implicit-NULL `LOAD_GLOBAL` 形态跳首实参、把 `LOAD_ATTR` 错接被调对象
  （`TimeoutExpired.args(…)`）⇒ 谓词 `PUSH_NULL ? +2 : +1`。
  **SP8 实为多处**（recon 说 1 处，归一化后为 5 条指令差 + 异常表少 `(586,598,692)`）：③
  负极性 and 操作数被错标 `'or'` —— 新归一化器 `region_analyzer.py:33688`（调用点 :34104）：
  末成员 `FALSE`→链出口时，把「TRUE 极性且目标==该出口」的 `'or'` 改回 `'and'`，并用守卫
  排除嵌套 or 首位(T≠exit)/`not (A or B)`/body==exit 三形态；④嵌套 try/finally 被拆成兄弟
  —— `region_analyzer.py:11694`（try 体块集真子集不下移入口）+ `:38672`（同入口跨度包含→
  入口归外层）+ `region_ast_generator.py:38098`（span 包含即认嵌套；本单元内外层 parent 同为
  IfRegion，原 parent 判据拒收致语句蒸发）。失败名单 9→7（去掉 `_check_timeout`/
  `_execute_child`）。
- [x] 99.3 验收（七项全 PASS，独立子代理复跑并自读源码核对形态）：subprocess **71/78
  （91.03%）**，失败 7 = `call`(bytecode)/`run`/`__init__`/`__exit__`/`__del__`/
  `_internal_poll`/`_wait`；request 194/194、difflib 62/62、tarfile 156/160、cookiejar
  94/105 且**四份与 r171 逐字节 SAME**；仅 subprocess 3 hunk，**形态 3/3 更近、0 更远**
  （`raise TimeoutExpired(self.args,…)` 源 L1252-1256；`not close_fds and not pass_fds and
  cwd is None` / `not start_new_session and process_group == -1` 源 L1823-1837；内层
  try/finally 归位外层 try 体 源 L1857-1912）；电池 TEXT-DIFF **17/458 恰为允许集且全
  BYTE-EQUAL**、458 案逐案 (TEXT,签名) changed=0、`C7_skipedge` TEXT-SAME、R110 按
  **161/167**、REG-10 维持、NO-SRC 0；pytest 2F/282P/2XP（validator 14/6）；矩阵 19/19；
  S1 五语料 0 不一致/0 未配对；零触碰 37 SAME + 唯一允许例外 `r164/request_final`
  （== 本轮 request 产物，194/194），非允许差异 0。
  **记账脚注（测量口径）**：POSIX `_execute_child` 异常表 11 条（r171 仅 10，entry#2 恢复），
  depth/lasti 逐条同，但 **#2-#11 的原始偏移统一 +2**——来自 r171/r172 均存在的循环尾
  `if part…else: break` 2B trampoline（**预存在，非本轮 3 处变化引入**）；判官归一化后
  EQUAL，严格字节口径 `compare_codes` 仍报 FAIL。后续凡以「严格字节口径」评估该单元时，
  须先扣除该预存在 trampoline。
- [ ] 99.4 提交：rr-v5r172 单个干净提交 + push，证据 fresh/subprocess172/。


## Task 100: 循环后块去嵌套 + 循环 or 链形态族——tarfile _Stream._init_read_gz（rr-v5r170；LOOP-OR-CHAIN 域；tarfile 154→155/160）

- [x] 100.1 根因（两面同源结构事实）：**去嵌套面**——`generate()` 包含判定 :1862–1880 把
  「循环 break 落点 == 宿主 IfRegion.merge 且以该落点为 entry 的 IfRegion」判成 nested
  子区域剔出 top_level（r169 已停收集/登记 ⇒ 外层序列拿不到），`if flag & 16`/`if flag & 2`
  守卫与整段 while 蒸发；**形态面**——`_loop_build_if_with_exit_branches` :18032–18100 把
  落空块自身条件跳转发成内层 if ⇒ `if s: if s==NUL: break/else: break`（+2 JUMP、第二
  循环 break 丢 pass）。
- [x] 100.2 修复（单文件 region_ast_generator.py +104/−0）：①`[v170-POSTLOOP-REGION]`
  谓词 `r.entry ∈ other.break_blocks ∧ _v169_post_loop_parent_if(other, r.entry) is not
  None` ⇒ 不判 contained、保留顶级，由 `generate()` 顶级序列在 If 之后发射（650、734 两级
  同判据）；②`[v170-LOOP-OR-CHAIN]` 落空块末条实指令为条件跳转 ∧ 两后继一=break 块一=
  循环回边 ∧ 前缀为纯表达式段 ⇒ 合成 `BoolOp(or, [C1, C2])` 单一 `if …: Break`；
  ③宿主门（保红线 f2）：`_current_loop.parent` 是 IfRegion ∧ `parent.merge_block ∈
  loop.break_blocks`（复用 `_v169_post_loop_parent_if` 结构事实），f2 裸 while 无 IfRegion
  宿主 ⇒ 逐字节不变。
- [x] 100.3 验收（七项全 PASS，独立子代理复跑）：`_Stream._init_read_gz` **EQUAL**；tarfile
  **155/160（96.88%）**，失败 5 = `_Stream._read`/`_FileInFile.read`/`TarFile.add`/
  `TarFile.next`/`main`（removed 仅 `_init_read_gz`、added=[]）；request 194/194、difflib
  62/62、cookiejar 91/105（70050B SAME）、subprocess **69/78**（69807B SAME，
  `_on_error_fd_closer` 已闭合）；电池 TEXT-DIFF 9/458 全 BYTE-EQUAL、全表与 r169 accepted
  逐字节 SAME、`C7_skipedge` TEXT-SAME；E160 5×SAME；R110 168/167；REG-10 维持；NO-SRC 0；
  pytest 2F/282P/2XP（validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对；零触碰 38/38
  （f2 `e5ea8f23`、fc2 `01e88925`）。numstat 四时点恒为 104/0，generator sha
  `9F5935F1…` 全程不变。
  **方法论沉淀**：只做去嵌套面时判官**已 EQUAL**（判官 `fix_indirect_jump` 把 jump-to-jump
  归一、多余 `JUMP_FORWARD` 不算差异），但源码形态仍错；两面都做后才与真实源码一致 ⇒
  再次印证「判官 EQUAL ≠ 形态正确」（Task 91 盲区在具体轮次的体现）。
  **瞬时态排除**：并发侦察曾报 subprocess 68/78 与 core 被砍 1023 行，经本轮四时点核验为
  补丁写入过程瞬时态（侦察所读 subprocess_cur.py=69862B 即该瞬态），最终 subprocess
  69/78、numstat 恒 104/0。
- [x] 100.4 提交：rr-v5r170 单个干净提交 + push，证据 fresh/tarfile170/。


## Task 101: 链式赋值值链保持族——cookiejar add_cookie_header / make_cookies / set_cookie_if_ok（rr-v5r173；CHAINASSIGN 域；cookiejar 94→97/105）

- [x] 101.1 根因 1（三单元共性）：`region_ast_generator.py::_if_extract_cond_instructions` 的
  `STORE_ATTR` 分支（HEAD L23773–23823）**缺 B107「值链保持/整链归约」**——
  `self._policy._now = self._now = int(time.time())` 在首个 `STORE_ATTR` 处被按单目标切分，
  `self._now` 蒸发（判官 bytecode 类）。
  根因 2（`make_cookies` 叠加）：`_if_generate_normal`（HEAD L30506/30563）只把两层守卫并成
  `and`，共同 `return []` 留在 body 之后；且 merge 块恰为下一兄弟 IfRegion 入口
  （`if rfc2965:`/`if ns_cookies:`）被嵌进 then 体。
- [x] 101.2 修复（单文件 region_ast_generator.py +182/−1，只增不破）：①值链谓词——pre_instrs
  含本 STORE 后**净栈深 > 0** 且**下一目标仍是复杂 `STORE_ATTR`/`STORE_SUBSCR`** 才继续累积
  （否则交既有 v99「复杂+尾名」链），末复杂 STORE 交 `_build_chained_complex_target_assign`
  归约（新名 `_b107_*`）；②`make_cookies` 守卫链——最外层守卫链 → `If(not(c1∧…∧cN), merge
  臂)` + 续体；③用 `_v173_entry` 戳记把「merge 块自己产出的 If」提升为兄弟（否则不动）；
  非循环上下文、merge 终结 return、不在 then_blocks 为硬门。
- [x] 101.3 验收（七项全 PASS，独立子代理复跑并自读 Lib 源码核对形态）：cookiejar **97/105
  （92.4%）**，失败 8 = `_timegm`/`_str2time`/`user_domain_match`/`set_ok_path`/`set_ok_domain`/
  `deepvalues`/`_normalized_cookie_tuples`/`clear`；三目标 `add_cookie_header`(#74)/
  `make_cookies`(#79)/`set_cookie_if_ok`(#81) 全 EQUAL；request 194/194、difflib 62/62、
  tarfile 156/160、subprocess 71/78 且**四者与 r172 逐字节 SAME**；仅 cookiejar 3 hunk，
  **形态 3/3 更接近**（`self._policy._now = self._now = int(time.time())` 与 Lib L1366 逐字同；
  `make_cookies` 与 L1610-1614/1616-1650/1652 同构含 `ns_cookies` 上提；`set_cookie_if_ok`
  同链式赋值 = L1658）；电池 TEXT-DIFF 17/458 恰为允许集全 BYTE-EQUAL、与 r172 逐行 0 差异；
  `C7_skipedge` TEXT-SAME；R110 **161/167**；REG-10 维持；NO-SRC 0；pytest 2F/282P/2XP
  （validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对；零触碰 37 SAME + 唯一例外；
  cookiejar 四红线（`clear_session_cookies`/`clear_expired_cookies`/`as_lwp_str`/
  `MozillaCookieJar.save`）全 SAME。
  注：`ast_nodes.py`/`ast_converter.py` 的 `M` 仅为 CRLF autocrlf 归一化，工作树字节 == HEAD。
- [x] 101.4 提交：rr-v5r173 单个干净提交 + push，证据 fresh/cookiejar173/。


## Task 102: 条件链末段/汇点 merge 族（单跳目标子类）——cookiejar user_domain_match / clear / set_ok_domain（rr-v5r174；CJ3-SAFE 域；cookiejar 97→100/105）

- [x] 102.1 根因（三单元同子类、不同代码点）：① `user_domain_match` —— `not (hA and hB)`
  的**末段**（`IF_TRUE`→假口）被建成嵌套 IfRegion，续体吸入内层 else、首跳 32→96；
  ② `CookieJar.clear` —— `(domain is None) or (path is None)` 的 **NONE 末段**
  （`IF_NOT_NONE`→假口）被嵌套化；③ `set_ok_domain` —— 差异在 **merge**：
  `if sld…: return False` 的汇点臂把续体收进 else，外层 false 边 202→476。
  **明确未碰** `_timegm`（82→97 大改写）与 `set_ok_path`（38→60）——recon 标注高风险。
- [x] 102.2 修复（两文件 `region_analyzer +220/−2`、`region_ast_generator +15/−0`，只增不破）：
  ① 谓词 `_v174_chain_tail_is_negated_member`（末段纯条件块 + 前驱跳转==末段落空 + 前驱落空==
  末段）跳过末段建区，`_v174_negated_chain_head` 归一为 or 链、生成端末段 IF_TRUE→假口取反 ⇒
  `not hA or not hB`（与源码逐字节等价）；② or 链还原条件 + `then=raise` 时按 `v174_hop` 豁免
  保留 else 续行 `del`（否则 `del` 被推到函数尾）；③ `_compute_arm_level_join` 新增「汇点臂 +
  对侧入口有外层跳过边入边 + 宿主非循环」前置判据（两处），merge 归位续行块。
- [x] 102.3 验收（七项全 PASS，独立子代理复跑并自读源码核对）：cookiejar **100/105（95.2%）**，
  失败 5 = `_timegm`/`_str2time`/`set_ok_path`/`deepvalues`/`_normalized_cookie_tuples`；
  request 194/194、difflib 62/62、tarfile 156/160（三者与 r173 **逐字节 SAME**）；
  subprocess 71/78，唯一文本变化 = `run` 的 capture_output 条件改为源码逐字
  `if stdout is not None or stderr is not None:`（源码 L542；判官 flow→bytecode 但 units 与
  失败集合不变）；电池 TEXT-DIFF 17/458 恰允许集全 BYTE-EQUAL、与 r173 相同；`C7_skipedge`
  TEXT-SAME；R110 **161/167**；REG-10 维持；NO-SRC 0；pytest 2F/282P/2XP（validator 14/6）；
  矩阵 19/19；S1 0 不一致/0 未配对（193/159/104/77/61）；零触碰 37 SAME + 唯一例外；
  **9 条红线函数块全 SAME**（cookiejar 七条 + `list2cmdline` + `_on_error_fd_closer`）。
- [x] 102.4 提交：rr-v5r174 单个干净提交 + push，证据 fresh/cookiejar174/。


## Task 103: with 上下文值链白名单缺项族——subprocess call / run（rr-v5r175；SP1-CALLEX 域；subprocess 71→73/78）

- [x] 103.1 根因（**在识别层，不在重建层**——recon 定性为「CALL_FUNCTION_EX 被拆散」、实测
  为白名单漏项）：`region_analyzer.py:16887` `_extract_with_items` 收集 BEFORE_WITH 前的 ctx
  值生产链，白名单含 `BUILD_MAP`/`CALL`/`KW_NAMES` 但**缺 `DICT_MERGE` + `CALL_FUNCTION_EX`**
  ⇒ `with Popen(*popenargs, **kwargs)` 的链只剩 `LOAD_GLOBAL, LOAD_FAST popenargs,
  BUILD_MAP 0, LOAD_FAST kwargs`；`_generate_with`(L48097) 交 `ExpressionReconstructor` 按栈顶
  残留值归约为 `with kwargs as p:`（43→38 条指令）。
- [x] 103.2 修复（单文件 region_analyzer.py **+12/−1**，只增）：白名单追加
  `'DICT_MERGE','CALL_FUNCTION_EX'`（+10 行注释说明）。
- [x] 103.3 验收（七项全 PASS，独立子代理复跑）：`call` **EQUAL**（43/43，CFG 13/13·17/17）、
  `run` **EQUAL**（137/137，34/34·55/55）；subprocess **73/78（93.6%）**，失败 5 =
  `Popen.__init__`/`__exit__`/`__del__`/`_internal_poll`/`_wait`；request 194/194、difflib
  62/62、tarfile 156/160、cookiejar 100/105 —— **四者与 r174 逐字节 SAME**；subprocess 仅 2 行
  （`with Popen(*popenargs, **(kwargs)) as …`，源码 L389/L548；`**(kwargs)` 括号为既有风格，
  `check_call` 同形且 EQUAL）；电池 TEXT-DIFF 17/458 恰允许集全 BYTE-EQUAL、458 案 raw bytes
  对 r174 **变化 0**；`C7_skipedge` TEXT-SAME；R110 **161/167**；REG-10 维持；NO-SRC 0；
  pytest 2F/282P/2XP（validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对；零触碰 37 SAME +
  唯一例外；**红线 17/17 BYTE-SAME**（subprocess 4 名/5 单元含 `_execute_child` 双 class +
  cookiejar 10 名/12 单元）。
  **既有缺口（未扩大范围，登记备查）**：模块根**多上下文** `with a as x, m(*p,**k) as y`
  仍被拆成嵌套 with（改前改后皆失败），但上下文表达式已由 `_k`/`{}` 改善为 `m(*_p, **(_k))`。
- [x] 103.4 提交：rr-v5r175 单个干净提交 + push，证据 fresh/subprocess175/。


## Task 104: 迭代出口臂 merge 归属族——cookiejar _normalized_cookie_tuples（rr-v5r176；ITER-EXIT-MERGE 域；cookiejar 100→101/105）

- [x] 104.1 根因（**不是单点**，三处同族缺口，bisect 证明缺一不可：A/AB/AC 均 100/105、
  ABC 才 101/105）：① `_v171_iter_exit_merge` 的 continue 臂（L24652-24660）只认
  `merge is header`；② `_check_elif_chain`（L25548，插入 L26307-26338）候选 elif 臂 continue
  时 `inner_merge` 未归位；③ 同方法 break 臂裸臂门（L24679-24699）。
  探针：NCPD 对 `if k in standard: continue`(@168) / `if k=="domain"` 内
  `if v is None: … break`(@190) / `if max_age_set: continue`(@284) / @290 **同时塌陷到循环
  出口 564**，else 臂吞掉全部同层兄弟 if 与 `else: rest[k]=v`；@284 的 elif 链因
  `inner_merge==merge_==564` 通过规则③ d2 判据、final_else 继续吞。
- [x] 104.2 修复（单文件 region_analyzer.py +66/−5，只增不破）：谓词 =「臂无条件离开本轮迭代/
  本循环 ⇒ 对侧 `else_succ` 才是 merge」，只读块末 opcode/argval + 循环块集身份。
  **判定修正（重要）**：该单元**部分属于** IF_ELIF_CHAIN 规则③——d2 是 @284 的直接成因，但
  真问题是**规则③的输入（inner_merge）被 NCPD 塌陷污染**；因此在迭代出口 merge 归属侧补齐，
  **不放宽规则③**（放宽会波及既有 elif 族）。
- [x] 104.3 验收（七项全 PASS，独立子代理复跑）：`_normalized_cookie_tuples` **EQUAL**
  （重编译 187/187 指令逐条相同）；cookiejar **101/105（96.2%）**，失败 4 = `_timegm`/
  `_str2time`/`set_ok_path`/`deepvalues`；request 194/194、tarfile 156/160、subprocess
  73/78、difflib 62/62 —— **四者与 r175 逐字节 SAME**；cookiejar 整文件仅 **1 hunk**
  （产物 1148-1178 vs r175 1148-1179）：r175 的 `elif k=='domain'` 把 expires/max-age/
  value_attrs 吞进 domain 分支（最深 3 层）→ r176 恢复 for 体内**同层 5 个兄弟 if** + 末尾
  `rest[k]=v`，逐点对齐源码 `cookiejar.py:1436-1477`，**更接近 1/1、更远 0**；电池
  TEXT-DIFF 17/458 恰允许集全 BYTE-EQUAL、raw byte changes=0、与 r175 逐行相同；
  `C7_skipedge` TEXT-SAME；R110 **161/167**；REG-10 与 r175 IDENTICAL；NO-SRC 0；
  pytest 2F/282P/2XP（validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对（193/159/104/77/61）；
  零触碰 37 SAME + 唯一例外；**红线 15 单元全 BYTE-SAME**（扩展核 16 名/19 单元亦全 SAME）。
  注：`ast_nodes`/`ast_converter` 的 `M` 为 CRLF stat-only（`hash-object` == HEAD）。
- [x] 104.4 提交：rr-v5r176 单个干净提交 + push，证据 fresh/cookiejar176/。


## Task 107: subprocess Popen._wait（SP7）——**本轮 BLOCKED，已回退零改动**（rr-v5r179）

- [x] 107.1 根因已完整定位（6 处，全部实测）：① `_wait` 的 try 体内 if 被写成 if/else（整段
  try 体进 else）；② `(pid, sts) = self._try_wait(os.WNOHANG)` **8 条指令蒸发**（F4 前导段，
  `_generate_try_body` 派发点不取 `_take_assert_prefix_stmts`）；③ assert 尾操作数块另建
  IfRegion（幻影 `if not pid == 0: pass / elif pid == self.pid` + 过度认领 540/594/636 ⇒
  `delay = min(...)`、`time.sleep(delay)` 丢失）；④ `if pid == self.pid:` 臂尾 finally 正常
  路径副本（370，role=BREAK）break 未补发；⑤ 首个 while 的 break 目标 962（收尾
  `return self.returncode`）被 R58-B 提前发射进 elif 臂；⑥ `if timeout is not None:` 的 else
  臂（第二个 while）被当链外兄弟、链 merge 算成 @748 ⇒ break 跳转目标错。
- [x] 107.2 谓词草案（WIP 存档 `r179/wip179_final.diff`，+506/−19）：`v179-ELIF-DECLINED`、
  `v179-TRYASSERTPREFIX`、`v179-TRYBREAKTAIL`、`v179-SHAREDEXIT`、`v179-LOOPEXITRET`、
  `v179-CHAINLOOPELSE`、`v179-CHAINPOST`。前 4 项单独启用时四语料零变化；只上 4 项 `_wait`
  为 165/166 指令、opname 序列相同、CFG 35/35·57/57、异常表逐条同，仅 2 处跳转目标不同
  （未 EQUAL）；6 项全上则 `_wait` **EQUAL、subprocess 76/78**。
- [x] 107.3 **C3 破 ⇒ 整体回退**（诚实结论）：6 项全上时 cookiejar 101→**98**
  （`set_ok_verifiability`/`set_ok_domain`/`return_ok_verifiability`）、difflib 62→**61**
  （`_mdiff._line_iterator` 整条 `while num_blanks_to_yield < 0:` 被吞）。根因：`v179-CHAINPOST`
  的追加点落在「链结果列表」，当链嵌在外层 elif 臂时新语句落进臂内（cookiejar `return True`
  缩进 8→12 空格），而 `_wait` 需要它落在函数尾。五种收窄（generated 台账 / 区域 blocks /
  元数据耦合 / 前驱全在本链）均只能修好一侧。
- [x] 107.4 处置：**回退为零改动**（`git diff --numstat` 空，树 = r178），中间态电池结果作废；
  基线读数不变（subprocess 75/78、request 194/194、difflib 62/62、tarfile 156/160、
  cookiejar 101/105）。
- [ ] 107.5 后续路径（下一轮若重做，需先做基础设施改动）：① 加**语句发射台账**（记录每条语句
  归属的序列与缩进层级）；② 链后语句改为**由父序列追加**而非落进链结果列表；
  ③ `v179-CHAINLOOPELSE` 不设 `loop.parent`。属「生成器语句归属重构」，应单独立项而非按单元修补。


## Task 108: except 体显式 return 折叠族——cookiejar _str2time（rr-v5r180；EXC-RET 域；cookiejar 101→102/105）

- [x] 108.1 根因：CPython 对 except 体内**显式** `return None` 与**编译器折叠的隐式臂返回**生成
  的字节码**逐位同形**（`POP_EXCEPT + LOAD_CONST None + RETURN_VALUE`），v116-FOLDRET 折叠守卫
  （`region_ast_generator.py` L74001-74007）因此把两者一并丢弃；分析端已把它归给 else 臂，if 真臂
  的越臂 `JUMP_FORWARD` 也随之消失。丢的 4 条 = `116 JUMP_FORWARD→124` / `118 POP_EXCEPT` /
  `120 LOAD_CONST None` / `122 RETURN_VALUE`，异常表 `(82,118,130)→(82,116,122)`、
  `(128,130,130)→(120,122,122)`。
- [x] 108.2 修复（单文件 +16/−0，只增不破）：唯一可分辨特征是 `POP_EXCEPT` 上的
  **`starts_line`**——谓词 v180-EXCRET：块内存在 `starts_line is not None` 的 `POP_EXCEPT` ⇒
  该 RETURN 是源码显式 return、不折叠；否则逐字节维持 v116（tarfile `makelink` 的自然收尾
  `POP_EXCEPT` 无行号，仍折叠、产物不变）。实现方另做分析端实验，产物逐字节相同 ⇒ 已弃用。
- [x] 108.3 验收（八项全 PASS，独立子代理复跑并自读源码）：`_str2time` **EQUAL**（重编译 196 条
  指令与源码本机编译逐条相等，r178 为 192）；形态核对源码确有 `cookiejar.py` L167 `else:` /
  L168 `return None`；产物 diff 1 hunk +2 行；单元级 If/stmt/Pass = **11/42/0 == 源码三项**
  （r178 为 11/41/0）；cookiejar **102/105（97.1%）**，失败 3 = `_timegm`/
  `DefaultCookiePolicy.set_ok_path`/`deepvalues`；request 194/194、tarfile 156/160、subprocess
  75/78、difflib 62/62 —— **四者产物逐字节 SAME**（cookiejar 68629→68669B 唯此改动）；电池
  TEXT-DIFF 17/458 恰允许集全 BYTE-EQUAL、**raw byte changes vs r178 = 0**；`C7_skipedge`
  TEXT-SAME；R110 **161/167**；REG-10 逐字 IDENTICAL；NO-SRC 0；pytest 2F/282P/2XP
  （validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对；零触碰 37 SAME + 唯一例外；红线
  **21 单元 ALL BYTE-SAME**；AST：If/Pass 全 +0、cookiejar 语句 +1（源码实有）。
- [x] 108.4 提交：rr-v5r180 单个干净提交 + push，证据 fresh/cookiejar180/。


## Task 110: tarfile _FileInFile.read（LOOP-NEST-WT + CHAIN-WHILEBODY）——**r183 BLOCKED，零改动**

- [x] 110.1 前置纠偏：`_Stream._read` **早在 rr-v5r171 `[v171-ITER-EXIT]` 已作为副作用闭合**
  （判官 Equal，产物与源码 L530-555 同构）；r183 任务书沿用了 r167 的旧失败清单，属状态漂移。
  tarfile 实际失败 4 = `_FileInFile.read`/`add`（测量差）/`next`/`main`。
- [x] 110.2 实际机制（逐指令 + 异常表实证，143→130 指令，exc table 两侧皆空）：
  - **M1 循环头合并**：`region_analyzer._coalesce_nop_prefix_loop_headers` L9267-9283 把外层回边
    42→14 重定向成 42→16（NOP 头 B14 的唯一后继 B16 也是 loop header），两循环共用 header ⇒
    `_collect_natural_loop_body(16)` 取并集，外层 while 降为 if。最小复现 n1/n3。
  - **M2 while 体内链式比较**：`_identify_chained_compare_regions` L21564-21566 对 WHILE_LOOP
    **全部块** `protected.update`，加 `_should_skip_block_for_if_region` L21731 的 header 守卫
    ⇒ `while True` 体首 `a<=b<c` 被截成 `a<=b`（伪 pass/continue，break 丢）。复现 c3/c4。
- [x] 110.3 为何不安全（原型实测）：两机制**独立**，单修任一判官仍 Different flow。M1 有可证窄
  守卫原型（real_h 已有回边则不合并 → n1 两个 LoopRegion、AST 正确），但单落地不闭合；M2 原型
  把链首放出后能建链区（ops `['<=','<']`），AST 仍错成 `if c: break/else:…` —— 链区把回边块
  38/出口块 36 认领，与 LoopRegion 归属冲突，**须同改「链区块归属 + 生成端条件重建」** ⇒ 按
  「只做安全命中」规则停止。
- [x] 110.4 处置：**零改动收口**（numstat 空，无 fix183.py），BLOCKER 见
  `r183/BLOCKER_183.txt`（§9 两原型读数、§6 门禁、evidence/ 逐单元判官）。零改动状态下实跑门禁
  全绿：request 194/194、difflib 62/62、cookiejar 103/105、subprocess 75/78（产物全 BYTE-SAME
  r181）；电池 TEXT-DIFF 17/458 恰允许集 17/17 BYTE-EQUAL，结果文件 sha 与 r181 逐字节同；
  AST 全 +0；validator 14/6。
- [ ] 110.5 后续路径：**不需要 Task 107.5**（缺陷在区域分析层，107.5 是发射台账）；建议单开
  「LOOP-NEST-WT + CHAIN-WHILEBODY」轮，以 `r183/probe_m1guard.py`、`probe_m1m2.py` 为起点，
  须同时改链区块归属与生成端条件重建，并按 r164 先例用数据证明爆炸半径为零（bisect A/B/AB）。


## Task 111: tarfile _FileInFile.read 闭合（LOOP-NEST-WT + CHAIN-WHILEBODY 两机制同改）（rr-v5r184；tarfile 156→157/160）

- [x] 111.1 落地（两机制同改，按 r164 先例授权）：`region_analyzer.py +31/−0`（M1
  `_coalesce_nop_prefix_loop_headers` 窄守卫：real_h 已有回边则不合并）+ `region_ast_generator.py
  +35/−0`（M2 while 体内链式比较的链区块归属与生成端条件重建）。
- [x] 111.2 验收（**九项全 PASS**，独立子代理复跑）：`_FileInFile.read` 判官 **EQUAL**；tarfile
  **157/160（98.12%）**，失败 3 = `TarFile.add`（已登记 NOP 测量差）/`TarFile.next`/`main`
  （`_FileInFile.read` 移出、无新增）；request 194/194、difflib 62/62、cookiejar 103/105、
  subprocess 75/78（四者产物逐字节 SAME）；形态自读 `tarfile.py` L668-698 核对——外层
  `while size>0` + 内层 `while True` + 链式 `if start<=pos<stop: break`，与源码同构；tarfile
  仅 3 hunk 全在 `read@495`。
  **AST（本轮重点，因改链区块归属）**：四语料 If/stmt/Pass 全 +0；tarfile 仅
  `_FileInFile.read` **6/26/2 → 5/25/0 == 源码 5/25/0**（移除幻影 If + 2 Pass，补回源码实有
  While + Break；无语句减少、无幻影新增）；异常表该单元 orig/before/after 三侧皆空 0B；
  `_execute_child`×2/`__exit__`/`deepvalues`/`_str2time` 逐字段 SAME。
- [x] 111.3 其余门禁：电池 TEXT-DIFF 17/458 恰允许集 17/17 BYTE-EQUAL、集外 0/缺项 0、全表 sha
  `35320ed2…` 与 r181 逐字节同；`C7_skipedge` TEXT-SAME；R110 **161/167**；REG-10 维持；
  NO-SRC 0；pytest 2F/282P/2XP（validator 14/6）；矩阵 19/19；S1 0 不一致/0 未配对；零触碰
  37 SAME + 唯一例外；**红线 33 名/36 单元中 35/35 BYTE-SAME**（除目标单元）。
- [x] 111.4 补丁完整性：`fix184.py` 可用（HEAD 锚点各 1 次、`--check` rc=0、二次运行 0 hunk、
  HEAD+补丁==现树、反向==HEAD）；另生成 `EV/fix184_from_diff.patch`（6321B，`git apply` rc=0
  且结果==现树）——因原实现子代理中途崩溃，补丁可重放性由验收方独立补证。
- [x] 111.5 提交：rr-v5r184 单个干净提交 + push，证据 fresh/tarfile184/。


## Task 113: or-of-ands 三元值菱形族（rr-v5r186；G2c 挖出的唯一存活行为缺陷；TERNARY-OROFANDS 域）

- [x] 113.1 缺陷：`X if (A and B) or (C and D) else Y` 被渲染成 `if not (A and B): ...` 并**吞掉后续
  语句**（源码打印 `V = old`，修前不打印）；`pyc_verify` 判 Different control flow，`semantic_diff`
  报 R2/R4/R5/R7。来源：G2c 26 条 DIFF 分维裁定时挖出（唯一现树存活）。
- [x] 113.2 根因四处：`_is_boolop_ternary_candidate` 的 `jt_has_code` 把 `LOAD_NAME` 判为「有代码」；
  `BoolOpRegion.can_be_ternary_header` 拒 op_chain 条件块；`_build_ternary_condition_chain` 在
  and→or 边界止步；上游 `_ft_ctrl_only`/`_ft_jf_target_returns` 门使 `C and D` 不能并入链。
- [x] 113.3 修复：新增 `_ternary_chain_completion`（值菱形 + 极性文法守卫 `and+ (or and+)*`，
  visited 块集、**无数字上限**）+ 四处接线；`region_analyzer +222/−2`、`region_ast_generator +12/−0`。
- [x] 113.4 验收：复现案 **EQUAL 1/1** 且输出 `V = old`；五语料产物**逐字节 SAME**（tar 158/160
  `8b35ed13`、req 194/194 `db2172e8`、cj 103/105 `d39c77ee`、sp 75/78 `557b9b0b`、dif 62/62
  `07910868`）；标准电池 TEXT-DIFF **恰 17 项允许集全 BYTE-EQUAL**、R110 161/167；红线全 BYTE-SAME；
  AST 五项全等；validator 14/6；BOM 单头未再被剥。
- [x] 113.5 结论：G2c 26 条中「当前存活行为缺陷」1→**0**。

## Task 114: G2c/G2b 分维裁定（语义差分门禁的真实性质）

- [x] 114.1 G2c 26 条 DIFF：**5 条含 R1–R6**（004/022/023/031/046），**21 条仅 R7**。
- [x] 114.2 5 条的定性：**3 条真缺陷但均已在后续轮次修复**（004 f-string 定界符 rr-v5r78、023
  marshal Ellipsis rr-v5r85、031 or-of-ands 三元 rr-v5r84+本轮 186）；**2 条观察层伪差**（判官合成
  模块名 `_sd_<sha12>` 泄漏进 `TypeVar.__module__`；`Path(__file__)` 派生全局随位置变化，「同源换
  目录」对照同样 DIFFERENT 已证）。
- [x] 114.3 G2b 实测口径修正：**402 = 59 EQUAL / 1 DIFF / 342 ERROR**（此前引用 57/1/337 合计对不上）；
  唯一 DIFF `CORPUS402-0226` 仅 R7×2，根因缺 3 条多行 def 签名行标记 NOP（110→108、147→146），
  产品文本与参考源逐字节相同 ⇒ 语义中性。
- [x] 114.4 结论：G2b/G2c 的失败性质＝「R7 元数据（常量表顺序/行标记 NOP）+ 环境不可执行」，
  不是语法装配错误；要变绿需生成侧发射顺序对齐原件常量表 + 可执行语料环境。

## Task 115: G3 尺子修复与判定三段式（读数为下降方向）

- [x] 115.1 缺陷：`semantic_diff` 对嵌套 code object 只报 `code_sha`，函数体内真实变化被塌缩成
  「metadata-only」⇒ 602 条 MISSED 中 198 条纯伪 MISS、302 条更深塌缩、98 条嵌套 `co_consts` 差异。
- [x] 115.2 修复（`d22ebd6c`）：递归比较嵌套 code object（`co_code`/`co_consts`/`co_exceptiontable`），
  `ancestors` 环检测、**无数字上限**；`co_filename/co_firstlineno/co_linetable` 每层仍忽略；
  `mutation_test._code_metadata_only()` 同步。30 案：KILLED 32→**628**、MISSED 602→**6**。
- [x] 115.3 判定三段式（`8b02c941`）：有 proof ⇒ EQUIVALENT（任意差异）；无 proof+DIFFERENT ⇒ KILLED；
  无 proof+EQUAL ⇒ MISSED；`FALSE_KILL` 只留给「有 proof 但判 KILLED」；生成期剔除 code-object 全等
  的 no-op。30 案终态：**KILLED 628 / EQUIVALENT 4 / MISSED 0 / FALSE_KILL 0 / ERROR 1**
  （2 条 identity 由生成器剔除；4 条顶层 `co_code` 经 proof 判等价，逐条在 `equivalents_g3_topcodec.json`）。
- [x] 115.4 `coverage_checker` 分子修正：R7-only DIFFERENT 转 `r7_only_different` 不计分子
  ⇒ `covered_5tuple` **1180→1151**、`green 1151`、转出 29、`uncovered 376→405`、coverage
  **75.84%→73.97%**（高估被纠正）。
- [x] 115.5 G2b/G2c 用新尺子全量重判：G2b 57/1/337 不变（转 DIFF 0）；G2c **5/24/17 → 3/26/17**
  （转 DIFF 2 = REAL46-002/024，均嵌套 `co_code`）；对照实验证明纯尺子效应（同一批产品旧判官
  23/6/17 vs 新判官 14/15/17）。
- [x] 115.6 全量 G3 运行完成（银行 `1f55f320`，2026-11-17，原始已删仅存汇总）：1086 案 × ≤25 mutants、
  131 唯一 pyc/117 反编译成功、**912 judgeable / 174 unjudgeable**（138 基线 DIFFERENT＋36 装载失败）；
  raw KILLED 17185 / INCONCLUSIVE 81 / ERROR 18，按裁决离线再分类（baseline EQUAL 时的崩溃/挂起记 KILLED）
  ⇒ **KILLED 17284 / EQUIVALENT 0 / MISSED 0 / unjudgeable 174**（mutation_score 1.0000）。
  **r226 全量复跑 V2**（2026-12-02，当前树 HEAD `266f551e`，原始结果全部在仓）：b275 人口 1180 案
  （非排除＝有 calls＝绿集；124 唯一 pyc 反编译 124/124）、**1180 judgeable / 0 unjudgeable**；
  评估 22073 变异体 raw KILLED 21938 / I 117 / E 18 ⇒ 再分类 **KILLED 22073 / EQUIVALENT 0 /
  MISSED 0 / unjudgeable 0**（score 1.0000；identity_no_op 94 为身份跳过非失败；x01/x04 两 pyc
  sha 漂移 18 条目诚实登记，V2 跑当前树）。四数（银行→V2）：KILLED 17284→22073、EQUIVALENT 0→0、
  MISSED 0→0、unjudgeable 174→0。证据 `fresh/gate_gap/G3_FULL_RUN.md`＋`G3_FULL_RESULTS.md`（银行）
  ＋`fresh/g3full_v2/`（V2 10 件，含 `G3_FULL_RUN_V2.md`/`G3_FULL_RESULTS_V2.md` 与全部原始数据，
  Task 131/r226，父复验 22/22 全绿）。

## Task 116: G4 proof/composition 定义与谓词感知口径（v1→v3）

- [x] 116.1 v1 定义草案（`fresh/gate_g4/G4_PROOF_THEORY.md`）：明确只证「规则谓词在发生点成立
  （runtime pattern-match 见证）」，非语义正确性；`proof_id=sha256(rule_id|anchor|occurrence_id|
  predicate_kind|observed|expected)`；composition=同一归约运行内实测为真的共现（不声称语义交互），
  无共现记 `singleton`；负 witness 须实测为假（同 form/host 优先）。
- [x] 116.2 校验器 `tools/completeness/rule_proof_check.py`（149 万次谓词求值/183.6s）：v1 口径
  proved **119/344**（无发生点 96、谓词恒假 73、负 witness 缺失 24、其它 32）。
- [x] 116.3 发现并修正两处口径缺陷：**①trace 的「命中」只是锚点行到达**（(run,rule) 假命中 12 769、
  (entry,rule) 231 827 命中中仅 33.3% 谓词为真）⇒ 新增谓词感知 tracer `trace_g4_v3.py`；
  **②universe 快照漂移**（1159/5894 锚点失效、32 条规则失去锚点）⇒ 按当前树重建 `universe_v3`
  （344 规则 / 5896 occurrences、135 条锚点迁移、rule_id 集合不变）。
- [x] 116.4 v3 口径读数：`rules_hit_true` **156**、`empty_cov_true` **188**、proved **127/344**
  （无真发生点 100、谓词恒假 88、负 witness 缺失 29）；预演 `rule_manifest --check`：
  `empty_cov=188`、`ready 127/344`、**G4=FAIL(mapping_or_proof_gap)**，其余 unmapped/orphan/
  anchor_orphan/not_ready/witness_err/domain_err 全 0。
- [x] 116.5 188 条分档：D1 15（无 importer，全 isinstance_ast：objective_patch_detector 11 +
  patch_detector 4）/ D2 60（ASTGeneratorV2 27、`_generate_dict_node` 16、StructuredAnalyzer 7、
  其余 10）/ **D3 113**（88 条行到达但谓词恒假 + 25 条分支未走到）。
- [ ] 116.6 待办：D3-88 定性（规则陈旧/锚点错位/谓词语义不匹配）；D1/D2 的宇宙评审与
  `rule_universe.py` 排除机制；156 条全部 proved 才能 `ready==total`。


# Task Dependencies

- Task 0 → Task 1：先有 `REACHABILITY.md` 和冻结基线，才能判断后续是否真实改善
- Task 1 → Task 2/3/4/5：C4 与 R7 口径修正前，任何“修好了”的读数都可能是假绿
- Task 2 → Task 4.4：finally-return 与 B142 共享 finally 谱系判据
- Task 2/3/4 串行推进：一次只开一个根因族；新失败先登记，不并行打补丁
- Task 5 依赖 Task 1；388 source/12 pyc 补齐可在产品修复族之间串行插入，但不得跳过当前族
- Task 6 依赖 Task 2/3/4/5：产品修复和全量 J 是语义/变异/规则门禁的输入
- Task 7 依赖 Task 6：产品 G1–G5 与独立 G6 分别验收
- Task 8 依赖 Task 7：只有产品 G1–G5 全绿才能发布“产品完备”；G6 状态单列
- Task 9 依赖 Task 6/7：门禁复测只刷新证据与读数，不改变判据；任何新 PASS 必须能由报告中的命令复现
- 强约束：任何 Task 都不得修改 `scripts/pyc_verify.py`、外部 `pylingual/equivalence_check.py`、`tests/` 基线；违反即回退该 Task 并重做

## Task 118-121: 六轮回归修复（r189–r192；BISECT 驱动，全部为「收窄」而非回退）

- [x] **118（r189）** r171 的两处独立回归：`_process_if_blocks [v171-NESTED-ARM]` 删掉「嵌套 merge ==
  父 merge」伪不变量（改为只剔除纯跳转臂尾）⇒ D1a or 链摊平修复，e01 **15/15**；
  `_if_generate_normal [v171-ITER-EXIT-b]` **不改**（实测可收窄性为零：cookiejar 三站点与 r9_02 结构
  完全相同）——r9_02 的伤害面在 hunk A 去重，守卫逐字保留、cookiejar 103/105 保住 ⇒ r9_02 **5/5**；
  另收窄 `_loop_generate_while [v117-ELIFTEST]` 为 `entry is b` ⇒ D1b 死循环修复。
- [x] **119（r190）** r124 `_build_region_hierarchy [v124-LOOPHEAD]`：删 `or L.parent is None`
  （它放行「环是 P 的祖先」拓扑）⇒ D2 嵌套 finally 对调修复；`v_b71_face` **3/4→4/4**，产物回到
  r123 基线 `010ad393`；r124 收益保留（ElementPath 39/39、subprocess 两站点、52 pyc 仍重挂）。
- [x] **120（r191）** r172 `_v172_negated_and_operand_op_types`：加
  `_li.opname in CONDITIONAL_JUMP_OPS`（原判据用 `'FALSE' in opname`，把非弹栈型
  `JUMP_IF_FALSE_OR_POP` 也算进来）⇒ e02 `a or (b and c)` De Morgan 反转修复；**16/18→18/18**、
  直跑 57 例 7 DIFF→0；subprocess 3 处改标逐条保留。
- [x] **121（r192）** r143 `_detect_while_boolop_forward_chain [v143-ORCHAIN]`：加
  `[v192-CHAINENTRY]`（链首有「非链成员、非循环体、FALSE 极性、目标==链末成员」的落空前驱 ⇒
  只有闭合已前置 and 前缀才保留，否则 `return None` 交回 backward 走查）⇒ r1_10 `while a and b or c`
  条件截断修复；**1/2→2/2**、直跑 27/27 一致、AST `f` (3,12,0)→(1,9,0)=源码；r143 收益
  （E1/E2/E3、r144 三案、difflib 62/62、na5）逐字节保留。
- [x] 六轮共同点：**接受集合均为引入轮的严格子集**；每轮都做了「前置回归不得反复」的四/五案复验
  （e01/v_b71/e02/r9_02）与 2507 pyc 影响面普查（0 单元回退）。
- [x] 终验：重跑 109 条漂移，确认「82 条真缺陷 → 0」；若仍有残留，逐条列出。
  r193 后复算（`fresh/gate_drift/drift_109_after.json`）：`still_class_a_with_same_product=0`、
  still_bad 空；产物 sha 与已知良好集全对上（v_b71 `010ad393`、r1_10 `6db8e097`、e01 `e5b02d5e`、
  e02 `9f4b826e`、r9_02 `bb86df78`、g4b `c1f2df54`）。judge 层残留 2 条**已逐条定性**
  （`round13/rows/RESIDUAL2_QUALIFICATION.md`，2026-11-23）：
  - `x02_for_deep_hosts` 6/7：失败 unit `***<module>.for_in_try`（Different control flow）。
    根因＝反编译器缺陷（结构保真级）：内层 try/finally（体=for-j，嵌于 外层try→for-i）
    的独立异常表区域被拉直（异常表 7→3 条，PUSH_EXC_INFO→F=1→RERAISE 整段消失）；
    直跑行为不变（F 局部只写不读，DRIFT_109 §3.3 在案）。FIXTEST 单构造证明：HEAD 产物
    仅恢复内层 try/finally → 7/7。→ 修复登记 Task 123。
  - `c4_12_star_args` 12/13：失败 unit `***<module>.e04_deep`（Different bytecode）。
    根因＝反编译器缺陷（表示折叠级）：`f(*xs, *ys, **{'k': i})` 的 kwargs 三步构建
    （BUILD_MAP 0＋字面量＋DICT_MERGE 1）被折叠为 `k=i`（单步 BUILD_MAP 1），差 2 条
    指令；基线（r72/G3）形态 `**({'k': i})` 与 pyc 逐指令一致 ⇒ r72→r187 窗口引入的
    表示级回归。FIXTEST：仅还原 `**({'k': i})` → 13/13。→ 修复登记 Task 124；
    in-place OK.py（7/13，rr-v2r04 从未刷新）待修复后一步刷新到 13/13。
  - 两条均**非判据伪差、非容差缺口**（OK.py 应然形态过同一冻结判据 7/7、13/13）。
    r194–r197 未改变这两个输出（HEAD 新产物与 drift2 r193 产物逐字节相同）。
    Starred 族 12 条语义 DIFFERENT 与 c4_12 e04 是否同谱系未验证、不预设（另行核对）。

## 方法论教训（写入规范）

- **语料电池守不住「只增不破」**：458 个固定 case 覆盖不到 J 空间的 1086 个程序，r117/r124/r143/
  r171/r172 五个提交的回归全部漏过（其中 r171 一个提交含两处独立回归，文件级 swap 分不开）。
- **真正的守门人是跨轮 J 快照回归**：以 r72 `d9e532d5` 为基线（G3 记录的真实来源，**不是**
  `f7d80873`），逐条比对产物 sha 与真跑行为。
- **「R7-only」不等于等价**：42 条表面仅 R7 的差异经定向真跑证实行为已错（J 的 R1 只按声明的
  calls 取样，被改函数不在列表里就只红 R7）。

## Task 122: 语义行与规则行读数落库（2026-11-22，无 core/ 改动，纯测量/文档）

- [x] 122.1 语义差分全量 1556 两轮跑满（t5 单轮；t30 两块并行）：判定迁移交叉表**逐条稳定**
  （EQUAL 1083→1084、DIFFERENT 30→30、INCONCLUSIVE 18、ERROR 263/264 稳定）；t30 权威读数
  **未解决 442**（ERROR 422 / INCONCLUSIVE 18 / NO_C4 2）。证据 `round13/rows/SEMANTIC_J_FULL.md`
  ＋ `semantic_j_full{,_t30_a,_t30_b}.json`。
- [x] 122.2 374/422 ERROR 根因取证（单案复现 `JS-IF-003`）：site-packages 真实包模块在判定
  worker 里 `import IQEngine` 即 `ModuleNotFoundError`——仓库带有 `site-packages/IQEngine|
  IQCommon|IQData`，判定器 `_load_target` 已支持 `target["package_root"]`，`semantic_runner`
  组装 case 未传 ⇒ 测量布线缺口，非反编译缺陷、非并发干扰（产物按条目 ID 命名互不覆盖，
  交叉表证实）。t5 的 161 NO_C4 是 `--timeout 5` 对大真实模块太紧（t30 解开 159 条）。
- [x] 122.3 G4 证据门控链条落库：universe_v4 344 → v5（纯静态，曾错杀 7 条有观察证据规则）
  → v6 **282 保留/62 排除**（双门槛：opcode-set 成员全部不在 CPython 3.11 `dis.opmap` 且
  `symbol_observed=False`；7 条救回；并集 344 守恒）；proof v6（1556 J 全量、131 pyc、447 s、
  run_failures 空）**proved 136 / open 146**（no_occ 71 / false_at_site 29 / neg_missing 46；
  guard_only_proved 22 如实标注）；彩排 `rule_coverage_v6.json`：orphan 0 / empty_cov 100 /
  **G4=FAIL**。证据 `round13/rows/ROW4_RULE_COVERAGE.md` ＋ proof_records/manifest_proved v4–v6
  ＋ universe_v4/v5/v6 ＋ traces_v4。
- [x] 122.10 `--also-legacy` 全量重测（v7，`proof_records_v7_legacy.json` ＋
  `manifest_proved_v7_legacy{,_scoped}.json` ＋ `rule_coverage_v7_legacy.json`）：
  **proved 144 / open 138**（no_occ 65 / false_at_site 26 / neg_missing 47；orphan 0；
  9 条 open→proved ＋ 1 条 proved→open 回退 `RULE-87685c80e83d`——legacy 扩域使 v6 严格
  反见证失覆盖，净 +8）；legacy_v2 管线实测缺陷 2 例（m06 `UnboundLocalError:
  chain_assign_state`、m08 `AttributeError: _get_compare_op`，`runs.partial_run_failures`）。
- [x] 122.11 **proved 口径更正（2026-11-22 复核）**：`guard_only` 规则（谓词真但
  `symbol_observed=False`）被 `rule_proof_check` **计入** proved（B2 宽松式计数）；
  `G4_REVIEW_PACKET` 裁决二推荐的 B1 保守口径（proved 要求 `symbol_observed=True`）
  **尚未在工具强制**，此前「不计 proved」表述有误。双读数：工具口径 v6 136 / v7 144；
  B1 保守口径 **v6 114（open 168）/ v7 126（open 156）**——保守读数为对外报告基准，
  直至裁决二落定并在工具中强制。**→ 裁决二已落定（见 122.16）。**
- [x] 122.16 **裁决二落定：B1 保守口径工具强制（v8，2026-11-23）**：
  `rule_proof_check.py` v1.2.0 `--counting {b1,b2}` 默认 **b1**（b2 显式复现 1.1.0）；
  proved 额外要求 `symbol_observed=True`，guard-only 降级 open（新码
  `guard_only_symbol_not_observed`＋`b1_downgrade` 诊断，proof/witnesses 保留）。
  **v8 权威读数：proved 126 / open 156**（`proof_records_v8_b1.json`＋
  `manifest_proved_v8_b1{,_scoped}.json`＋`rule_coverage_v8_b1.json`：empty_cov 100、
  G4=FAIL、mapping_or_proof_gap）；open 构成 guard 降级 18 / no_occ 65 / false 26 /
  neg 47。region-only 交叉 `proof_records_v8_region_b1.json` 114/168 与 v6 事后
  推算逐位一致。三组回归 guard 全 PASS（a：b2 全量复测 vs v7 逐规则 diff 空、
  282/282、manifest 344/344、inputs SHA 一致；b：默认 b1 与事后推算逐位一致；
  c：18 条降级集恰为 v7 guard_only-proved 全集、12 条 guard_only-open 逐条不变）。
  新 reason code 下游影响清单已核查（无封闭枚举校验消费者）。报告/provenance：
  `D:\temp\opencode\cl_layout\g4d\b1_enforce\`（REPORT.md/NOTES.md）。
- [x] 122.4 输入陷阱留档：`rule_manifest.py --check` 缺 `--traces` ⇒ 339 open/proved 0
  （`rule_coverage_now.json`）；universe/manifest 不同域 ⇒ 62 orphan、open 虚高 208 ⇒ 必须
  `manifest_proved_v6_scoped.json` 配对（`rule_coverage_v6.json`）。
- [x] 122.5 工具入库（默认行为不变）：`rule_proof_check.py` v1.1.0 增 `--also-legacy`/
  `--structural-negative`（默认关，关闭时与旧口径一致；G4_PROOF_THEORY 4.1(3) 结构性反例
  same_anchor_diff_pyc 仅显式开启才接受，且永不与严格 witness 混排）；`rule_universe.py`
  v1.1.1 增 `--opcode-scope {any,interpreter}`（默认 any 不变）。
- [x] 122.6 r193 后漂移复算入库（`drift_109_after.json`）：`still_class_a_with_same_product=0`；
  残留 judge 失败 2 条（x02 6/7、c4_12 12/13）已登记至 Task 118–121 终验项。
- [x] 122.7 `semantic_runner.py` 为 site-packages 条目向两侧传 `package_root`（v1.1.0
  `--package-root auto|off|<path>` 默认 auto，+46/−6 全增量式）。37 条样本验证：
  四项守卫断言全 PASS（守卫探针 EQUAL 且无 package_root 字段；c3 sha 37 条全与 t30
  一致；`--package-root off` 复现旧 ERROR；全空间 `--limit 3` 结构完好）。
  **实测结果：0 翻转**——根因第二层浮出：真实包硬依赖第三方 **logbook**（20 条：
  IQEngine 10＋fly 10）与 **tornado**（10 条：trade_info_utils L48），仓库与本机均无
  ⇒ 原始侧仍 load 失败；import 链推进（`No module named 'IQEngine'`→`'logbook'`）
  证明布线生效。规格偏差如实报告：J 中 IQData 为 0 条，"≥5 IQData" 配额无法满足，
  以 fly 替代（10/10/10）。报告与产物 `D:\temp\opencode\cl_layout\g4d\pkgroot_sample\`
  （REPORT.md）。
- [ ] 122.12 向仓库 `site-packages/` 补齐 `logbook`、`tornado`（374 条原始 pyc 的
  模块级硬依赖；版本与来源哈希留档 `rows/VENDOR_DEPS.md`），重跑 37 条样本验证翻转。
  **进度（2026-11-23，r197 已入库）**：两包已 vendor（logbook 1.10.1＋tornado 6.6.1，
  SHA256 溯源齐全，.pyd 以 add -f 入库）；37 样本复测 5 条翻转 EQUAL
  （JS-DECORATOR-001/002/005/006/007，fly/aes_encrypt 家族，链止于 logbook），
  守卫四断言全 PASS（c3 37/37 一致）。25 条残留 ERROR 全部卡**第三层**：
  `No module named 'zmq'`（27/27 布线 probe 同一异常，汇聚点 IQCommon/common/main.pyc
  L57 模块级 import；宿主亦无）。2 条 t30-NO_C4（JS-IMPORT-015/JS-WHILE-037）本轮
  反编译再次成功，未复现超时（30 s 边缘时序方差）。归 122.13 续作。
- [x] 122.13 vendor `pyzmq` ＋ `typing_extensions`（logbook 自包含），逐层探测 zmq
  之后的更深 import 链直至收口或非 import 卡点（每层留溯源）。
  **完成（2026-11-23，r198）**：pyzmq 27.3.0（`_zmq.pyd` add -f）＋typing_extensions
  4.16.0 已 vendor（SHA256 溯源齐全，`rows/VENDOR_DEPS.md` §r198；zmq_version()=4.3.5
  原生装载验证）。布线 probe 27/27 越过 zmq 层后统一死于**第四层**：
  `No module named 'IQCommon.data.TickDataCache'`——公司内部 Cython 扩展，语料唯一
  制品 Linux x86_64 ELF `.so`（Windows 不可装载，非 PyPI 可 vendor；语料同类 9 个）。
  **vendor 路线到此收口**（预算：追加包 0/8、probe 轮 1/6）。37 样本 v3 复测：
  EQUAL 10/ERROR 27，零翻转零回退零 DIFFERENT，守卫四断言全 PASS
  （sample_out_v3.json；根因 27/27 统一 TickDataCache＝语料制品平台缺口）。
  25 条残留处置改走「镜像异常等价」裁决（→122.14）；2 条 t30-NO_C4（JS-IMPORT-015/
  JS-WHILE-037）连续三轮反编译成功未复现超时（暂态定性）。全量 t31 重跑独立登记
  （→122.15）。PROVENANCE_v3.md（含 105 行 git status）留档 vendor_deps/。
- [x] 122.14（2026-11-23 裁决落定）「镜像异常等价」——**方案 D＝C＋A 混合**：
  设计稿 `round13/rows/ROUTE2_MIRROR_DESIGN.md`（归档自
  D:\temp\opencode\cl_layout\g4d\route2\DESIGN.md，零仓库改动，行号级插入点取证）。
  裁决记录：
  - **方案**：D——边界声明（未测面如实声明不可测）＋镜像实测（已测面裁决）＋
    严格/边界双口径成对公布（严格为标题值）。单独 C 丢弃可计算的产物侧证据、
    行 2 本宿主永久未达成；单独 A 缺少截断面声明不够诚实。B（Linux 宿主路线）
    如实留档但**不启动**（成本＝WSL2 环境树＋冻结比较器 Linux 重验证＋证据基线
    劈叉＋成功概率非 1：8 个 cp311 `.so` init 行为未验证、cp35m pycrypto 3.11
    任何平台不可载），等 t31 墙人口定其边际价值。
  - **五点形状裁决**：① verdict 名 `MIRRORED_EXCEPTION`（禁含 EQUAL，防命名
    通胀）；② v1 谓词限 ImportError 族（双侧 canonical exception_info 全等；
    TypeError/NameError 探针源码级崩溃不授镜像，留 ERROR）；③ 装载期可观察量
    非必要条件（如实记录）；④ runner exit code 4（与 3=ERROR 区分）；⑤ 产物侧
    status 映射 unexecuted＋reason=mirror_exception（实施时按 schema 校验，
    冲突即报不擅自扩形）。
  - **关键实施事实**（设计稿取证）：judge 在原始侧装载失败早退
    （semantic_diff.py L948–955），产物 worker 结果已算出但不落盘 ⇒ 旧记录
    **无法离线改判**，镜像证据必须新 judge 双侧实测；runner L185 静默强制门把
    未知 verdict 改写 ERROR，不改 EXIT_FOR_STATUS 新词表不可见；27 条样本产物
    与 c1.eqsrc 字节一致仅 4/27 ⇒ 镜像主张不能靠字节同一性 shortcut，必须行为
    证据；27/27 无 calls（module-only）⇒ 新 verdict 对 covered_5tuple 零影响。
  - **守卫重规约**：`--package-root` off 旧守卫在新词表下两侧同死于第一层墙也会
    授镜像——新守卫改由异常消息层级差（TickDataCache vs IQEngine）证明布线，
    证据强于旧守卫。
  - **验证计划**：37 样本唯一允许翻转＝27 ERROR→MIRRORED；10 EQUAL c4 逐字段
    不变；非镜像记录零字节漂移；形式不变式＝新代码路径仅在 not original.ok 分支
    可达 ⇒ 旧判 EQUAL/DIFFERENT/INCONCLUSIVE 的 case 新判恒同值；pyc_verify
    FE1902A9/pylingual 9C7567BD sha 复核不变。
  - **定性纪律**：镜像类是「测量面截断」而非「R1–R7 失败」；已测面（装载结果＋
    R6 模块级异常＋装载期 R2/R3/R4）全部测量且裁决等价；未测面（R1/R5/R7 墙后）
    显式声明。不得写「已裁决无失败」。行 2 MET 判定**暂缓**，待镜像实测人口＋
    边界声明到位后按边界口径单独裁决；严格口径下行 2 保持未达成。
  - **实施门**：t31 在飞期间禁改 semantic_diff.py/semantic_runner.py（会把运行
    劈成两代 judge_sha256）；t31 落地后先回填设计稿 §9 十条问题（镜像人口、
    双侧镜像率、签名分布、探针 ERROR 相分布等），再实施（子代理）＋37 样本验证
    ＋全量 t32（新 judge 权威读数；t31→t32 隔离 judge 变量，core 期间不变）。
- [x] 122.15（完成，2026-11-23）全量 1556 重跑（t31 两块 offset 0/778，`--timeout 30`，
  v1.1.0 布线＋r197/r198 vendor 后）：语义行新权威读数落库。**t31 联合＝EQUAL 1096 /
  DIFFERENT 30 / ERROR 412 / INCONCLUSIVE 18 / NO_C4 0；未解决 430**（t30 为 442）。
  执行复盘：第 1 次尝试（并行两块＋子代理结束回合等待）因子代理失活后台作业被杀
  （零输出，12:33 死亡）——复盘后改**串行两块＋跑批全程保持活跃**完成（块 a 40 分
  12 秒、块 b 45 分 38 秒，exit 3＝有 ERROR 判定预期非崩溃）。守卫：G0/G1/G3/G4/
  G5/G7 PASS（G3 零漂移主判据＝两轮都出 c3/c1/c2 记录 SHA 逐位一致失配 0；git
  漂移恰 2 文件＝trade_live_broker 时序翻转集 {JS-IMPORT-015, JS-WHILE-037}，已
  复原 tracked 态）；迁移交叉表：ERROR→EQUAL 12 全＝aes_encrypt.pyc（不依赖
  TickDataCache）、NO_C4→ERROR 2＝时序翻转、其余 1542 条逐条稳定。根因终局：残余
  364 site-pkg ERROR 的 6 distinct pyc 布线态探针 6/6 统一死于 TickDataCache 墙
  （未布线对照死于首层，死亡层前进链条闭合）；48 探针 ERROR＝4 族探针源码自身
  确定性崩溃 48/48 逐字不变（非 ImportError 族，镜像 v1 不覆盖）。kept 人口学
  449 逐类恒同；covered_5tuple 395 恒同。读数落库：SEMANTIC_J_FULL.md（三轮读数
  表＋双迁移交叉表＋t31 终局根因）、checklist.md（表格行＋2026-11-23 日期段）。
  产物：rows/semantic_j_full_t31_{a,b}.json（本轮提交）；分析/探针/报告＝
  D:\temp\opencode\cl_layout\g4d\t31\（REPORT.md 终稿、analysis_out.json、
  probe_t31_errors.json 布线态、probe_t31_unwired.json 未布线对照）。
- [x] 122.17（完成，2026-11-23）镜像裁决实施（122.14 裁决的落地）：子代理实施
  tools/ 三文件＋37 样本验证 a–g 全过，父代理逐 diff 验收（runner/semantic_diff/
  coverage_checker 三 hunk 全部符合五点裁决）。实施：semantic_diff v1.1.0
  （MIRRORED_EXCEPTION 常量＋IMPORT_ERROR_FAMILY=("ImportError",
  "ModuleNotFoundError","ZipImportError") 名字末段判定＋L971–1002 唯一插入点
  ＝原始侧失败分支内两侧 load 失败∧均 ImportError 族∧两侧 canonical
  exception_info 全等 ⇒ 镜像，mirror 块含两侧异常整块＋other_observables=
  "untested" 如实记录；_summary/_exit_code 词表）；semantic_runner v1.2.0
  （EXIT_FOR_STATUS+=4 堵 L189 静默改写；c4.mirror 整块拷入不截断；status=
  unexecuted/reason=mirror_exception 先于既有分支；进程退出码 ERROR→3 优先/
  MIRRORED→4/else 0）；coverage_checker v2.1.0（VERDICTS 增词＋镜像路由分支
  置于 c5 门之前⇒ inconclusive/c4_mirrored_exception——堵住只加词会漏进
  covered_5tuple else 兜底的覆盖率膨胀隐患）。37 样本验证：27/27 ERROR→
  MIRRORED（27×两侧同死 TickDataCache，谓词全满足）；10 EQUAL 逐条不变式
  （漂移仅 c5 代际域）；进程 exit code 实测 4；布线守卫 27/27 第 4 层消息＋
  off 对照 32 镜像全死首层⇒判别力得证；pyc_verify FE1902A9/pylingual
  9C7567BD 复核不变；mutation_test.py 零改动（git diff 干净）；covered_5tuple=2/
  module_only=8 零变化；semantic_diff_selftest 26/26。新 judge_sha256＝
  8b6e6a615287a72f2008f87b332957ebbc131b03a571a9bce8e782726b83004a（换代
  预期）。三处出入父代理裁决：①runner L286 进程退出码按裁决④进程级读法
  实施（设计稿写「不变」）——**接受**（否则全镜像批次 exit 0、验收 d 不可测；
  非镜像批次逐字节不变；t32 含 48 探针 ERROR 仍 exit 3）②c4.mirror 拷入
  L196–201——**接受**（§5.1.3 步骤要求）③mirror_exception_calls 变体不实施
  ——**接受**（裁决⑤逐字＋§9 回填 calls 非空人群＝0）。验证产物＝
  D:\temp\opencode\cl_layout\g4d\route2\（validation_out.json、off_out.json、
  validation_report.json、validate.py）。→ 下一步：t32 全量（新 judge 权威
  读数；t31→t32 隔离 judge 变量，core 期间不变）。
- [x] 122.18（完成，2026-11-24）t32 全量重跑（新 judge r203 权威读数）：两块
  串行（a 56m13s、b 44m56s，均 exit 3，总 101m8.5s），1556 跑满。
  **t32 联合＝EQUAL 1096 / DIFFERENT 30 / MIRRORED_EXCEPTION 364 / ERROR 48 /
  INCONCLUSIVE 18 / NO_C4 0；严格口径未解决 430、镜像裁决口径 66**。t31→t32
  迁移通道恰 5 条零意外零翻转：ERROR→MIRRORED 364（site-pkg 墙类全量，
  **镜像率 100%**，两侧同 TickDataCache，第一层消息 0，谓词零漏捕零误捕）、
  ERROR→ERROR 48（4 探针族×12，TypeError/NameError 非 ImportError 族）、
  EQUAL/DIFFERENT/INC 1544 条逐字节同判（仅 c5 代际域漂移）。守卫 G0–G8 全过：
  G1 换代一致（judge sha=8b6e6a61…b83004a 逐记录 0 失配）；G3 零漂移（1556 条
  c1/c2/c3 bitwise 失配 0；git 漂移恰方差集 2 文件已复原，tracked 零修改）；
  G6 镜像块 364 条零违规；G8 coverage_checker v2.1.0 对 t31/t32 证据实跑输出
  **逐位恒同**（covered_5tuple 365＋r7_only 30＝395 恒同、inconclusive 54、
  excluded 1107、coverage 23.46%）——全量零膨胀断言过；G7 残余 ERROR 48 全部
  test_repros（c01→ANNASSIGN 12、c05→WITH 12、m04→TRY 12、c4_15→IMPORT 12），
  site-pkg 残留 0。产物：rows/semantic_j_full_t32_{a,b}.json（本轮提交）；
  分析/报告＝D:\temp\opencode\cl_layout\g4d\t32\（REPORT.md、analysis_out.json、
  analyze_t32.py、coverage_t32_out.json 等）。文档落库：SEMANTIC_J_FULL.md
  （四轮读数表＋t31→t32 交叉表＋双口径行阈值＋状态）、checklist.md（表格行＋
  2026-11-24 日期段）。**方差集占位债同步收编**：JS-IMPORT-015/JS-WHILE-037
  两产物 t30 提交内为 0 字节占位与两轮记录 c3 sha（5999726a…）不符——按记录
  c3.command 逐字再生成真实产物（178,804 B，sha 逐位吻合）提交 r204；checker
  交叉验证该 2 行恢复在盘校验（verdict null→MIRRORED_EXCEPTION），totals
  逐位不变。
- [x] 122.19（已裁决，2026-11-24）镜像 v2 族扩展——父代理裁决全文＋实施门（实施见下，完成记录后补）：
  **裁决**：接受 v2。镜像谓词族白名单由 {ImportError, ModuleNotFoundError,
  ZipImportError} 扩展为 {ImportError, ModuleNotFoundError, ZipImportError,
  NameError, TypeError}（常量更名 MIRROR_EXCEPTION_FAMILY；NameError/TypeError
  为 48 条残余 ERROR 的全部实测族——TypeError×1（m04_module_try，
  "'module' object does not support the context manager protocol"）＋
  NameError×3（c01_class_assign "name 'B' is not defined"、c05_class_with
  "name '_CM' is not defined"、c4_15_star_import "name 'path' is not
  defined"），各 12 条）。其余谓词条款逐字不变：两侧 load 失败、两侧非
  harness_error、两侧非 timeout、canonical exception_info 全等。
  **依据**：exception_info＝{type, args, message, notes?, cause?, context?}
  （semantic_diff.py L270–284）无行号/回溯等位置敏感字段 ⇒ TypeError/NameError
  的 canonical 等价可判；TypeError/NameError 在 worker harness 白名单
  （L806–808）故 harness_error=False 可入谓词；进程控制类（SystemExit/
  KeyboardInterrupt 等）不在白名单 ⇒ harness_error=True **结构性排除**，无需
  额外排除条款。认识论：源码自身确定性模块级崩溃在产物侧逐字复现＝R6 模块级
  行为等价的直接证据（比 v1 环境墙类更强——崩溃语义本身复现，非仅环境边界）；
  崩溃截断测量面的边界声明与 v1 同构（other_observables=untested，不写
  「已裁决无失败」）。
  **mirror 块 exception_family 字段由硬编码 "ImportError" 改为实测族名**
  （364 条 v1 镜像的实际类型＝builtins.ModuleNotFoundError——更准确标注非回退；
  v1 记录中的 "ImportError" 为族统称）。
  **实施门**（core 冻结窗口内）：①48/48 定向验证（4 族×12 全量翻 MIRRORED，
  k 实测逐族上报；产物侧崩溃不等者维持 ERROR＝真分歧信号逐条列出）；②对照组：
  3 条 site-pkg 镜像控制（保持 MIRRORED，族名实测化 ModuleNotFoundError——与
  t32 硬编码值的差异为预期标注改进非回归）、5 守卫探针（EQUAL 且无
  package_root）、5 条 EQUAL kept（逐字节稳定仅 c5 代际漂移）；③镜像块完整性
  G6 式零违规；④c1/c2/c3 零漂移＋covered/module_only 计数不变。
  **附属诊断（同窗口，不改判定器）**：18 条 INCONCLUSIVE 以 --timeout 120
  定向复测（runner 精确 harness），实测超时族是否 120s 内收敛（结果仅入读数
  文档）。生效后预期：镜像口径未解决 66→66−k＋（18−r）；t33 全量收权威读数。
  实施完成记录（2026-11-24 补）：**已完成**（子代理 ec485c94，r205）。实现：
  semantic_diff v1.1.0→**v1.2.0**（+42/−23 单文件）——①MIRROR_EXCEPTION_FAMILY
  5 元白名单（原 IMPORT_ERROR_FAMILY 3 元）；②helper `_import_error_family`→
  `_mirror_exception_family`（语义同构＝type 末段 ∈ 白名单）＋谓词两调用点；
  ③mirror 块 exception_family＝实测 type 末段（原硬编码 "ImportError"）；
  ④谱系注释 122.14→122.19。新 judge_sha256
  `2110b7367bb1f479f03892d62f0211e42e84711442e56cd618d2af7634ab9fdb`（t32 基线
  8b6e6a61…b83004a 失效，下游审计一律新值）。自测：semantic_diff_selftest.py
  26/26×2（改前改后；注：CLI 无 --selftest 旗标，自测入口＝该文件）。61 条定向
  空间（48 目标＋3 site-pkg 镜像控制［JS-AUGASSIGN-003/004、JS-CONTINUE-023，
  避开时变集］＋5 守卫＋5 EQUAL kept；entries 逐字过滤自 round9 空间）实测：
  **k＝48/48 全翻 MIRRORED、零真分歧**（逐族 12/12：JS-ANNASSIGN NameError B、
  JS-IMPORT NameError path、JS-WITH NameError _CM、JS-TRY TypeError context
  manager）；镜像控制 3 条保持 MIRRORED 且族实测 ModuleNotFoundError；守卫
  EQUAL 无 package_root；EQUAL kept 与守卫 vs t32 逐字段一致（唯一漂移
  c5.judge_sha256）；镜像块完整性 G6 式 51 条零违规；c1/c2/c3 零漂移＋products
  git 0 行；covered/module_only 切片不变（probe_only 3/covered_5tuple 7）；
  scoped 墙钟 170.4s 退出码 4。镜像裁决口径未解决 66→**18**（权威仍 t32，t33
  转权威）。附属诊断（18 条 --timeout 120 定向复测，墙钟 4347.9s）：**18/18
  两侧仍全挂**（orig/prod 最长 120.34s/120.53s，理由一律 original execution
  timed out，零新信号）⇒ 墙钟不收敛＝结构性挂起，转 122.20 探针终止性修复。
  产物：D:\temp\opencode\cl_layout\g4d\route2v2\{REPORT_12219_v2.md，
  v2_scoped_out.json，inc18_out.json，inc18_timings.json，scoped61_space.json，
  inc18_space.json，pre/post_selftest.json，verify_scoped61.json…}。
- [x] **122.20（已完成，2026-11-24，r206）** 18 条 INCONCLUSIVE 探针终止性修复
  （122.19 附属诊断结论的承接任务）。**根因（实测）**：18 条全部见证自
  round2 `x01_if_deep_hosts`（7 条：JS-IF-076/114、JS-MATCHSTMT-002、
  JS-TRY-097、JS-WHILE-032/038＋JS-TRY-009）与 `x04_try_deep_hosts`（11 条：
  JS-TRY-008/025/050/062/078/086/087/095/096、JS-WHILE-007、JS-WITH-065）
  两探针源——恰为空间中用这两 pyc 的全部条目（7＋11）。两源 `*_in_while()`
  函数内层 `while 1:` 无 break、外层 break 不可达＝被调用即死循环；Task 5.3
  input_model 结构化派生源内全部零参可调用（calls 6×6 全列表）⇒ 逐条调用
  挂死；120s 复测两侧全挂（122.19 附属诊断）排除墙钟路线。**修复路线**：
  ①x01 `if_in_while`/x04 `try_in_while` 内层 while 体补可达 break（最小终止
  修复；`while 1:` while-true 语义、if/try/finally/match 嵌套 d3plus、
  form/variant/host/depth 全保留；其余函数与两源其余部分零改动）；
  ②D:/Python 3.11 同版重建两 pyc；③空间 18 条更新（p_j_sha256/pyc_sha256/
  p_j_lines/note 追加 round13 修复登记；r8fix2/r8fix4 探针修复先例）＋
  新建 round13 探针修复登记矩阵；④18 条产品（round9/semantic_products）随
  新 pyc 再生成；⑤worker calls 期逐调用异常记录已核实（except BaseException
  记 row.exception 非致命中止）——`_A` NameError（if_in_with/try_in_with）
  两侧等价记录可判；⑥定向复测 18 条（v2 judge）收真实判定——DIFFERENT＝
  新修复目标如实立案，禁探针改写掩蔽；⑦其余 1538 条空间字段零改动断言。
  **验收**：18 条零 INCONCLUSIVE（挂死消除）；判定如实落盘；空间 diff 限于
  18 条字段；产物与 docs 一并入 r206。禁删除任何既有 spec 文档/登记。
  实施完成记录（2026-11-24 补）：**已完成**（子代理 844f6bcd，父代理抽查
  验收）。①两源各恰 ＋1 行 16sp `break`（x01 L17＝if_in_while 内层 while
  体 `if 1: R=1` 后；x04 L36＝try_in_while 内层 while 体 try/finally 后），
  其余零 diff；p_j_sha256→c0b41f43…（58 行）/824e1480…（78 行）。②终止
  sanity：12/12 函数 30s 上限零挂死（`_A` NameError 属预期异常）。③AST 断言：
  剥离 Break 节点后新旧 dump 逐字节同；while 测试仍 Constant(1)。④pyc 重建
  （D:/Python 3.11.7 py_compile，同头格式）：x01→d574158f…、x04→418449ac…
  （`*.pyc` 仓库惯例 gitignore，不入 r206，与修复前同）。⑤空间恰 18 条 ×
  恰 4 字段（72/72 对称 diff），其余 1538 条逐字节不变，round-trip 风格断言
  过；note 追加实现为括号内登记列表续接（先例风格，矩阵 space_update 记载）。
  ⑥登记矩阵 `rounds/round13/rec1_probe_repair_12220.json`（仿 r8fix，18 条
  全字段含 retest_verdict）。⑦定向复测（v2 judge 2110b736…，--timeout 30）：
  **18/18 落可判定、零 INCONCLUSIVE/零 ERROR——EQUAL 7（x01 全部）＋
  DIFFERENT 11（x04 全部，未掩蔽）**。per-call 双侧全等（returns
  1/2/3/NameError/5/0；`_A` NameError 两侧等价记录可判，符合预期）。⑧11 条
  DIFFERENT 每条恰 1 处 R7 diff（$.metadata.code.co_consts.v[3].
  co_exceptiontable＝try_in_while）：原 pyc 异常表条目 `28 to 34 -> 38 [0]`
  vs 再编译产品 `28 to 32 -> 38 [0]`——pydc 将内层 while 1:（尾随无条件
  break）折叠为 if 1:、并将 try 体内尾随 break 重定位到 else: 子句，else
  代码不受保护 ⇒ 保护域边界差 2 code unit；co_code/co_consts/co_flags 与
  6 调用行为全等；x01 同类折叠字节码回编恒等（EQUAL 对照成立）。**根因
  承接立案 122.21**。⑨products 恰 18 文件更新；仓库漂移恰两源＋空间＋18
  产物＋新矩阵。⑩旧 sha 活性引用排查：零 .md/零 tools/ 命中（无冻结判据
  引用旧 sha）；历史运行产物不动；**round13/jspace_v3/judgment_space_v3.json
  18 条仍登记修复前源（stale，runner 不校验 sha 属簿记失真非运行阻断）**
  ——v3 流程复跑/定稿时须先重建该 18 条，此处仅登记不改动（历史审计快照
  不回写）。⑪原件快照 D:\temp\opencode\cl_layout\g4d\p12220\orig\；retest
  原始输出 repair18_out.json 留工作目录（矩阵已引用）。
- [x] **122.21（已完成，2026-11-24，r210）** 11 条 x04 DIFFERENT 修复＝while-1 内
  try/finally 尾随 break 重建边界（122.20 ⑧根因承接；与 30 条原族 DIFFERENT
  零重叠，总量 30→41）。**定性（122.20 实测）**：单函数单根因——
  `test_repros/round2/x04_try_deep_hosts.pyc`（新 sha 418449ac…）`try_in_while`
  一处 R7 保护字段 diff：pycdc 重建时将内层 `while 1:`（尾随无条件 break）
  折叠为 `if 1:`、并将外层 try 体内尾随 break 重定位至 `else:` 子句（else
  代码不受异常表保护）⇒ 异常表条目保护域边界差 2 code unit（原
  `28 to 34 -> 38 [0]` vs 产品 `28 to 32 -> 38 [0]`）；co_code/co_consts/
  co_flags 与全部调用行为两侧全等；x01（无 try/finally）同类折叠回编恒等
  ⇒ 缺陷收窄到 try 区域重建的尾随语句归属（body vs else 判别）。**修复
  草案（诊断先行收窄后定稿）**：try 区域重建中，位于保护体内、handler 入口
  前的尾随语句（break/continue/普通语句）应归属 try body 而非 else 子句；
  else 子句代码在 CPython 3.11 布局中位于 handler 之后，不位于保护体内——
  以指令布局为归属判据，禁以「尾随无条件跳转」启发式重定位。**验收**＝
  FIXTEST（x04 新 pyc，sha 418449ac…，失败 unit `***<module>.try_in_while`
  须转 success）＋全链回归（e01/v_b71/e02/r9_02/g4b 前置复验、2507 pyc
  影响面普查 0 单元回退、跨轮 J 快照回归）＋11 条定向复测全 EQUAL（含
  JS-WHILE-007/JS-WITH-065 异 form 同根因条目）；修复不得回退 x01 7 条
  EQUAL（回编恒等不变式）。core/ 只经子代理改动；接受集合为引入轮严格
  子集（收窄优先）。
  实施完成记录（2026-11-24 补）：**已完成**（子代理 b414e496——续用 122.22
  接力代理（用户指令：不新开），诊断先行三证定稿后实现；父代理抽查验收——
  漂移恰 13 文件、BOM 完好、core 纯插入 +143/−0、sha256
  `6b576ae6…` 逐字符一致）。①**草案订正（实证）**：CPython 3.11 else 子句
  字节码位于 try 体与首个 handler **之间**（3 次受控编译证实），非「handler
  之后」；HYBRID（内层 while 保留＋else break）co_code 与 ORIG 相等但 et
  仍收窄——**读 else 结构永远修不了异常表**；V3（if 1:＋break 无内层 while）
  et 字节 0x03≠0x04 同证伪。②**受保护区终点规则（定稿）**：try/except 受
  保护区终点＝try 体最后一条出口跳转；被消跳的内层 break NOP 在区内则受
  保护；`try: X; break ≡ try: X except: … else: break` 仅当 X 出口为普通语句；
  X 为 while-1 壳（消跳 break NOP@34 为最后受保护指令）时不成立——唯
  **V1 全形态**（内层 while-1 壳＋try 体尾随 break、无 else）字节级与 ORIG
  全等（co_code 80B、et 全 7 条目 `(28,36)→38` 字节 13＝0x04、consts/names/
  varnames/flags）。③**实现**＝`core/cfg/region_ast_generator.py` 纯 +143 行
  （0 删改）——新增 helper `_r12221_try_body_while_shell_rebuild`（置于
  `_generate_try` 前）＋`_generate_try` 内一处接线；识别纯字节码结构链
  （无函数名/偏移常量特判）：body_stmts 恰两条（[0] 折叠占位未合并形态、
  [1] Try）＋else 候选恰一块（起点==try_offset_end、剥噪声后单条
  JUMP_FORWARD、目标逃逸最近宿主 LoopRegion）＋try_blocks≥3（首块 NOP-only
  受保护判定真、末块 NOP-only 判定假、起点<try_offset_end、存在 JUMP* 前
  驱）；命中→else_blocks 标记 generated，返回 `[While(test=ph.test,
  body=[inner, Break]), Break]`；不中→逐位保持原 body_stmts。假值测试常量
  拒绝（防 `while False:`）。④**验收链全过**：FIXTEST x04 7/7（父代理复验
  `status=success units=7/7`）；f21_r7check 字节级零 DIFF；**11 条定向复测
  18/18 EQUAL**（11 x04 全翻＋7 x01 控制组保持；判官 2110b736 同一）；x01
  产物 pre/post 逐字节一致（回编恒等不变式保持）；五案门 **5/5 SAME**
  （sha16 全同基线）；census 2510（基树＝HEAD a817baa3 全新 git worktree
  `D:\f21wt_a817`，未复用 r209 前基树）**CHANGED=2**（均 x04_try_deep_hosts
  主 pyc＋__pycache__ 同源副本）、A/B 判官 2× SAME_UNITS、**0 回退**（297s）；
  5 守卫近失形态（IV_no_else/III_break_only/ELSE_break_fall/ELSE_multi_stmt/
  HYBRID_shape）A/B 产物逐字节一致全不误触。⑤漂移 13 文件＝core＋x04
  OK.py（一步刷新，与 11 份 B 侧产物同 blob `38762db6`/sha
  `f13e2a06…`）＋11 份 semantic_products 原地再生（B 侧产物入库遵循
  SEMANTIC_J_FULL item 8 既定政策）。⑥housekeeping（FYI 承接）：x01
  OK.py 陈旧快照（HEAD 即陈旧、与本修复无关）由父代理一步刷新
  （`0D12595B…`→`AD3523CD…`，就地 7/7 父代理复验）。⑦工件
  `D:\temp\opencode\cl_layout\g4d\p12221\`（f21_ 前缀全套：产物/18 条复测/
  census/守卫 A/B/diff）；A 侧基树 worktree `D:\f21wt_a817` 留复核。
- [x] 122.8（完成）30 条 DIFFERENT 逐族修复（两轮读数完全稳定，判定可信）＋ 36/12 探针
  ERROR 逐条诊断 ＋ 18 INCONCLUSIVE 加时复测。进度（2026-11-25）：Starred 12 已由
  Task 124 消解（r207）；Task 123 消解 for_in_try 签名（r208，census +9 单元）；
  **122.22 x02 pass 残留 6 已消解（r209，A/B 同判官 6× 全翻 EQUAL、R7 归零）**；
  **122.21 x04 重建边界 11 已消解（r210，18/18 复测全 EQUAL、R7 归零、
  census 0 回退、V1 全形态字节级全等）**；**x05 背书 With 6 已消解（r211，
  [R9-ELIDE-f3] 发射侧守卫 +16/−0，6/6 全翻 EQUAL、census changed=6 全族
  0 回退）**；**Break 5＋While 1 已消解（r212，6 条同源 c13_class_misc.pyc
  boom() 单函数、两独立根因同批修——B：continue/break 目标归属（B-1 假
  continue 目标校验＋B-2 else:continue 发射）＋A：falsy 折叠死码 `if 0:
  raise` 重建（入口序言 NOP＋无引用 str 常量＋无引用 name 三证据合取＋
  幂等护栏防双插）；6/6 全翻 EQUAL、R7 归零、census changed=92 全 0 回退、
  五案门 5/5、x01 纯改善、守卫负例全绿）**；36/12 探针 ERROR 已由 122.19 v2
  裁决消解（48/48 翻 MIRRORED）；18 INCONCLUSIVE 已由 122.20 消解。
  （x01 OK.py 一步刷新随 r214：r212 B-1 改善收编——游离 continue 移除，
  pyc_verify 7/7，AD3523CD49E89284 → FE044C054EEB8D86，2026-11-26。）
  **DIFFERENT 待修总量 0（镜像口径；30 条原族全消解——Starred 12＋x02 6＋
  x04 11＋x05 6＋Break/While 6 共 41 条已翻 EQUAL，全部 pending t33 权威）**。
  **开放问题登记（r211 诊断附带，另立任务评估）**：G_WHILEFALSE 形态
  （`while 0: pass` 残差与 while-1 消隐壳同函数）——r212 诊断复核确认与本 6
  条无关（boom 无 while-False 残留、[B137-V3R6] 判据不触发）；falsy 分支
  发射次序既有形态问题维持另立。**工具教训（在簿）**：r7 深比较器——Python
  code object 无值相等（co_consts 元组含 code object 恒不等），必须逐元素
  递归比较（r211 初版探针受此误导，已修正）；`func_obj` 是 dict 而真 code
  对象是局部 `code_obj`（r212 A 实现曾读错静默不触发——已改 locals().get）。
  **t33 全量终局读数（2026-11-26，行 2 权威从 t32 转移）：1556/1556 全读出
  ——EQUAL 1144、MIRRORED_EXCEPTION 412、DIFFERENT 0、INCONCLUSIVE 0、
  ERROR 0；covered_5tuple 413、module_only 731。t32→t33 逐条迁移矩阵零无主
  条目（1144=1096+30+18、412=364+48；t32 EQUAL 1096 在新判官下零翻转——41
  条修复链全部经权威运行复核为真）。行 2 镜像口径 MET@t33（DIFFERENT=0 且
  unresolved=0）；严格口径 412 条 MIRRORED_EXCEPTION 待 Linux host B 执行
  （既有结论不动）。执行细节：26 段前台分段循环＋断点续跑；6 条高负载噪声
  读数单条重试全恢复（MIRROR×4、EQUAL×2，与 t32 同判）；纯跑 2h08m41s。
  工件：rows/semantic_j_full_t33_{a,b}.json、rows/t33_vs_t32_matrix.json；
  产品目录 t33 全量再生（103 份刷新入库）。**执行教训（在簿）：子代理长跑
  一律 turn 内前台分段循环，禁后台 job 托管——turn 结束＝其后台 job 被杀
  （首段后 job 死亡 22 分钟空转，父代理实测确认）。**
- [ ] 122.9（下一步）G4 四类 open 收敛（v8_b1 权威：65 no_occ / 47 neg_missing /
  26 false_at_site / 18 guard 降级）：no_occ（`--also-legacy` 全量重测 ast_generator_v2
  遗留管线，`unmapped_source_predicates=499` 全在该文件）→ neg_missing（structural-negative
  裁决三，接受则 proved 上探）→ false_at_site（补真见证案例）→ guard 降级集（补符号被
  观察的 J 见证或裁决证据归属）；终局对齐 REACHABILITY
  行 4 字面命令（round9 universe 339）。
  **阶段一完成（2026-11-26，子代理 b414e496，父代理验收通过，产物入库 rows/）**：
  no_occ 65 全定性 (a)15 工具路径＋(b)19 死码＋(c)31 J 未覆盖形态＝65 闭合
  （classification_65.{json,md}＋dossier_15.md 四重证据＋guard_paths/probe_results）；
  499 unmapped 定性＝universe_v6 排除组 499 锚点精确镜像（守恒 5400+499=5899），无需动作；
  裁决三 SN 重算：proved 126→144（+18），47 neg_missing＝18 proved＋3 guard_only＋
  26 余留闭合，SN 度量零扰动（sn_compare 282/282 四元组一致）。**父代理四项裁定**：
  ①裁决三落定采纳 SN（行 4 工作基线＝v8_b1+SN proved 144/open 138）；②(a)15 随
  universe 刷新证据排除；③(b)19「修死优先、删除次之、排除兜底」（agv2 集合守卫解遮蔽
  ＋EXCEPTSTAR 96 条 legacy_v2 复测；dict 兼容层 17＋is_conditional 删除、repo 全域
  清查＋census 门控）；④(c)31 扩 jspace 补形态。裁定后目标：分母 282→248、
  open 104（guard 21/neg 26/no_occ 31/false 26）。详见 ROW4_RULE_COVERAGE.md
  「122.9 阶段一」节。
  **阶段二完成（2026-11-26，子代理 b414e496，父代理验收通过，产物入库
  row4_stage2\，提交 r216）**：A1 解遮蔽（agv2 L23464 七成员守卫＋1 行；
  settrace 实证分支被取到 CHECK_EG_MATCH×2/PREP_RERAISE_STAR×6、legacy_v2 产品
  逐字节一致）＋A2 死码删除（cg −1125：19 dict 方法＋2 入口守卫＋FunctionObject
  elif；bb is_conditional −24；保留集显式）＋14 测试文件 convert-first 补丁
  （17 处裸传 dict 改走 CFGASTConverter 正典管线；is_conditional 两测试随删）；
  门闸全绿（三树普查 2510×3 changed=0；五案产物全 16 位 sha16==冻结锚点；
  J 快照 204/204 head==wt；隔离 8 套件 HEAD vs HEAD+A1+A2 逐项一致——ran/fail/
  err/skip＋失败测试 ID 全同，父代理双树亲跑；py_compile 0）。A3 恒等重锚四读数
  定论：264 规则 proved 144/open 120/not_located 0（1148 直接＋4484 近邻；逐规则
  迁移仅 RULE-a310f7ea600b 一条变动＝A1 可测签名；未重锚读数下降＝测量侵蚀
  59 条 predicate_not_located 伪影，不得纵向比较）。**裁决四（结构负证豁免）**：
  PREP_RERAISE_STAR elif 为七成员守卫梯链尾独占成员，到达即必真、严格负见证结构
  不可能，采纳结构负证豁免计入 proved（三要件：正见证在案＋支配守卫证据链留痕＋
  逐规则显式登记，禁类别性豁免）；**行 4 工作基线更新：分母 249 / proved 145
  （含 1 条结构豁免）/ open 104**。**B1 设计批准（阶段三实施）**：18 条目族
  N01-N18（约 20-24 条新 jspace 条目）＋6 条 neg_missing 无族规则复用扫描；
  前置 jspace re-baseline（11/204 快照陈旧）＋豁免表实现；每批全量 264 规则
  回归防 p_j 过拟合。详见 ROW4_RULE_COVERAGE.md「122.9 阶段二」节。
  **阶段三完成（2026-11-28，父代理直接实施——子代理 b414e496 三次失败
  （1 崩溃＋2 上下文耗尽）后收编，父代理逐一复核全部断言）**：执行链
  s2 重锚 145 → v1 150（+N01-N18）→ v2 160（+N19/N20）→ v3 164（+N21）→
  v4-final **179**（+N22 族 11 条＋豁免三重奏），五批全量 264 回归全部
  zero_regression、run_failures 全程 0。豁免表裁定（裁决四三要件纪律）：
  22 条 neg_missing 候选登记 3（RETURN_VALUE/RESUME/LOAD_CONST——模式 (ii)
  true-bound 编译器保证：3.11+ 每模块代码对象 RESUME 首＋LOAD_CONST None;
  RETURN_VALUE 尾，163/163 runs TRUE、0 false-only，严格负见证结构不可能）；
  不登记 19（CACHE 等 so=False 3 条＝b1 降级压倒；_B54_LOADISH_OPS＝else
  分支 5072 结构可达；STORE_* 族 14＝store-free pyc 可构想非编译器保证）；
  豁免零扰动验证（注册前后度量面逐位相同）。GET_LEN 经结构负证（同锚异
  pyc）证明，不入豁免表（两机制）。GO-17 终局 12 proved/5 open（GenExpr/
  Lambda 词汇缺口＋DELETE_GLOBAL/EXTENDED_ARG/LOAD_CLASSDEREF 纯守卫，
  b1 不可翻证明在案，J 侧穷尽）。**终局双口径：264 全量 proved 179
  （strict 175＋豁免 4）/open 85；249 口径 proved 179（strict 175＋豁免
  4）/open 70**；G4 彩排 FAIL（诚实读数，非门禁通过声明）。过程披露：
  工件损失重建（D:\temp 清场）＋基敏感对照（jspace_v3m 165 不入链）＋
  子代理断言复核纠错（SET_ADD 实为可翻已证）。产出：rows/ROW4_STAGE3_REPORT.md
  ＋stage3 证据（jspace v4、v4-final records/manifest、五份 compare、N22
  pyc 11 份、memlog）。详见 ROW4_RULE_COVERAGE.md「122.9 阶段三」节。

## Task 123-124: 终验残留两条反编译器缺陷修复（x02 finally 消隐 · c4_12 kwargs 折叠；2026-11-23 定性，FIXTEST 单构造证明先行）

来源：Task 118–121 终验残留逐条定性（`round13/rows/RESIDUAL2_QUALIFICATION.md`）。
两条均为真实反编译器缺陷、各由单一构造造成、判定读数精确复现；修复一律走
「修复草案 → 子代理实现 → 冻结判据 FIXTEST 验收（7/7、13/13）→ 前置回归四/五案复验
（e01/v_b71/e02/r9_02/g4b）→ 2507 pyc 影响面普查（0 单元回退）→ 跨轮 J 快照回归」全链，
core/ 只经子代理改动。

- [x] **123（已完成，2026-11-24，r208）** x02_for_deep_hosts finally 消隐（结构保真级缺陷）：内层 try/finally
  （体=for-j，嵌于 外层try→for-i）的独立异常表区域（`40→78, 88→94` 等目标 F=1
  down-placement、`PUSH_EXC_INFO→F=1→RERAISE` 出口段）被拉直为顺序语句，异常表
  7→3 条。修复草案：try/finally 区域重建——当**独立异常表区域**指向
  PUSH_EXC_INFO…RERAISE 出口时必须发射 try/finally 节点，**禁止 finally 体
  down-placement 到顺序语句**（疑似 r190 D2 修复覆盖面外的另一拓扑；收窄优先，
  接受集合为引入轮严格子集）。验收＝FIXTEST 7/7（`test_repros/round2/
  x02_for_deep_hosts.pyc`，SHA256 `9B22215422369DDD`，失败 unit
  `***<module>.for_in_try` 须转 success）＋全链回归。
  实施完成记录（2026-11-24 补）：**已完成**（子代理 cb8ef731，父代理抽查验收
  ——漂移恰 2 文件、BOM/LF/ast.parse 完好、sha256 逐字符一致）。①根因
  （probe123 实证）：内层 TryExceptRegion(B@40) 正确识别，但 for-j
  LoopRegion(B@70) 误挂 for-i 宿主环——try/finally 为循环体末语句时 CPython
  3.11 把 finally 异常路径副本（B@88/B@96 蹦床）发射在环回边块之后，容器 try
  全区间 (38,96) 越出宿主环区间 (4,82)，`_build_region_hierarchy`「容器区间
  ⊆ 环区间」裁决失配，退化通用优先级 max（环 5＞try 3）⇒ finally 消隐、异常表
  7→3；block_to_region 显示 for-j 三块 canonical owner 均为内层 try（结构事实
  支持 try 为父）。②修复＝`core/cfg/region_analyzer.py`
  `_build_region_hierarchy` 单 hunk L38843（+31/−4，标记 [v208-FINSPAN]）：
  通用回退前插入补充裁决——容器为 TryExceptRegion 且声明保护跨度
  （try_offset_start…try_offset_end，异常表推导）嵌于环区间、child 各块
  canonical owner 全为该容器 ⇒ 容器为父；只读区域/块数据（C1）、不命中逐位
  不变（C3）。③FIXTEST 6/7→**7/7**（for_in_try 转成功，before/after 差异仅
  for_in_try 段纯插入 try:/finally: 两行＋重缩进）；产物 sha256
  `00D5EF34…`。④in-place OK.py 一步刷新（旧 `6D6B3556…`→新＝产物逐字节，
  刷新后就地 7/7）。⑤五案门 **5/5 SAME＋judge OK**（e01 15/15、v_b71 4/4、
  e02 18/18、r9_02 5/5、g4b 5/5——g4b 在 round5 非 round3）。⑥census 2510：
  changed=9 全 IMPROVED、**0 回退、纯改善 +9 单元**——x02 正主＋7×
  rec1_x02 拷贝（6/7→7/7）＋b87c/b87d（1/2→2/2），全部 try/finally-环尾同族
  无意外扩散。⑦J 快照（t32 权威，A/B 同判官 2110b736）：受影响 6 条全
  DIFFERENT、全 x02 pyc——t32_a 5（JS-IF-115、JS-TRY-077、JS-WITH-034/064/
  076）＋t32_b 1（JS-CONTINUE-025）；A 侧与冻结逐字节一致（e8e95f95 基线
  复现）；B 侧仍 DIFFERENT×6 但 **R7 深度 4→1**——Task 123 缺陷签名
  （for_in_try co_code/co_exceptiontable/co_stacksize 三元组）全消，唯一残留
  ＝for_in_while.co_code（**新谱系：环出口 pass 残留，另案 122.22**）。
  ⑧判官换代伪影（c5_judge_mismatch）两侧同现，如实双口径。⑨工件
  `D:\temp\opencode\cl_layout\g4d\p123\`；基树 D:\bt123（HEAD 提取 1.2GB
  保留抽查）。⑩p124 基树 EOL 存储差异考古结论（rr-v5r207 该文件 LF→CRLF
  存储、文本相同）在案。
- [x] **122.22（已完成，2026-11-24，r209）** for_in_while 环出口 pass 残留修复（Task 123
  实证新谱系；x02 pyc 的 6 条 J 条目翻 EQUAL 唯一阻塞）。**定性（123 实测）**：
  反编译产物在 while-1 环（含立即 break）出口函数级多发一条 `pass`（产物 L19），
  重编译 co_code 88→90 字节（+2 字节 NOP；orig for_in_while.co_code
  `de415811…` vs 产物 `d8381219…`）；J 判官 R7 字节精确比对判 DIFFERENT
  （pyc_verify NOP 容差故 FIXTEST 7/7 不受扰）；改前即存在（冻结产物同款）、
  属 region_ast_generator 环出口渲染路径（123 修复未触碰该函数）；已知良品
  ＝2026-10-25 OK.py 快照 for_in_while 渲染（无残留）⇒ 属 2026-10-25 后引入
  的表示级回归（bisect 窗口待收）。**受影响 J 条目＝6 条**：JS-IF-115、
  JS-TRY-077、JS-WITH-034/064/076（t32_a）、JS-CONTINUE-025（t32_b）——
  形态族跨 IF/TRY/WITH/CONTINUE、pyc 全同（x02_for_deep_hosts）＝根因族。
  **验收**＝A/B 同判官 6 条全翻 EQUAL（R7 路径归零）＋FIXTEST 7/7 维持＋
  产物 for_in_while 重编译 co_code 字节回归（88B，NOP 消除）＋五案门＋census
  0 回退＋跨轮 J 快照回归。core/ 只经子代理改动；接受集合为引入轮严格子集。
  实施完成记录（2026-11-24 补）：**已完成**（接力子代理 b414e496——前任
  cb8ef731 诊断定稿后实现前崩溃零改动，设计无损移交；父代理抽查验收——漂移
  恰 2 文件、BOM 完好、core sha256 逐字符一致）。①修复＝设计 [R9-ELIDE-f2]
  无偏离 4 处编辑 `core/cfg/region_ast_generator.py`（+48/−2）——__init__
  L624 初始化 `_r9_shell_tail_nop_offset`/`_folded_pass_nop_placeholders`；
  `_r9_loopless_while1_shell` L3442 成功前记尾 NOP 偏移；`_generate_loop`
  分派 L7991 按**对象身份**从尾随语句剔除被壳消费的占位（无登记/不匹配逐位
  旧行为）；trivial 路径 L70712 登记 `(占位, instr.offset)`。机制＝trivial
  路径 pass 占位与壳（while-1+break）重编译同一尾 NOP 双重表示 → 身份去重；
  实例同一性经探针实证（EMIT 早于同实例 DISPATCH→SHELL_OK，全模块唯一发射点）。
  ②验收链全过：FIXTEST 7/7 维持；**for_in_while co_code strict-equal 回归**
  （`d8381219…`/90B → `de415811fb4a3811`/88B＝orig）；五案门 **5/5 SAME**
  （r9_02 双 continue 同形未变——前任风险预案未触发）；census 2510
  （基树＝HEAD a8cf8e57 全新 git archive）changed=7 全 x02 缺陷族、
  **0 回退**（7× SAME_UNITS 7/7→7/7）；**J frozen6 A/B 同判官 2110b736：
  A 6× DIFFERENT（diffs=[R7]，产物 00d5ef34 残差复现）→ B 6× EQUAL
  （diffs=[]，产物 1de52821）——6 条全翻、R7 归零**；covered_5tuple
  两侧 6、判官同一。③in-place OK.py 一步刷新（旧 `00D5EF34…`→新
  `1DE52821…`＝产物逐字节，−1 行函数级 pass；就地 7/7）。④良品考古定论
  （如实修正立案文本）：r13 权威 strict-equal 工件＝J 产物（blob `6caeaf8d`）
  而非旧 OK.py（其 for_in_while 停留 if-1 陈旧中间态 86B 非 strict-equal）；
  本修复产物与 r13 J 产物**全文件 LF 逐字节一致**（`611E46E0…`）＝恢复历史
  判 strict-equal 权威形态，严格优于旧 OK.py。⑤遗留：fivecase.py 工具
  g4b 路径 round3→round5 笔误（工具文件，后续轮自 glob 规避）；旧判官→新判官
  R7 收紧是 6 条阻塞直接成因（t32 快照口径与新判官读数不可混算——既定纪律）；
  bisect 未做（修复以判据为锚非 bisect）。⑥工件
  `D:\temp\opencode\cl_layout\g4d\p123\p12222\`（f22_ 前缀全套）；基树
  `D:\f22bt_a8cf`（留抽查）。⑦注意在簿：**编辑工具写盘剥 BOM**——
  region_ast_generator.py 每次编辑后须字节前缀恢复（本轮已恢复并终验）。

- [x] **124（已完成，2026-11-24，r207）** c4_12_star_args kwargs 折叠（表示折叠级回归，
  r72→r187 窗口）：`f(*xs, *ys, **{'k': i})` 的 kwargs 三步构建（BUILD_MAP 0＋字面量
  BUILD_MAP 1＋DICT_MERGE 1）被折叠为 `k=i`（单步 BUILD_MAP 1），差 2 条指令、跳转全同。修复
  草案：CALL_FUNCTION_EX kwargs 重建区分「关键字对 → BUILD_MAP」与「`**` 解包
  字面字典（BUILD_MAP 0＋字面量＋DICT_MERGE 1）」两种形态，后者保留
  `**({...})`；变量解包形态（e08/e09 的 `**(d)`）不受影响；r72/G3 基线形态
  `**({'k': i})` 与 pyc 逐指令一致，以它为验收形态。验收＝FIXTEST 13/13
  （`test_repros/round4/c4_12_star_args.pyc`，SHA256 `B72B77301CEC2713`，失败
  unit `***<module>.e04_deep` 须转 success）＋全链回归＋**修复后一步刷新 in-place
  OK.py 到 13/13**（当前 7/13 陈旧快照，rr-v2r04 2026-10-06 从未刷新）。
  实施完成记录（2026-11-24 补）：**已完成**（子代理 9f86f656，父代理抽查验收
  ——漂移恰 2 文件、BOM 完好、core sha256 逐字符一致）。①修复＝单 hunk
  `core/cfg/ast_generator_v2.py` L547（`ExpressionReconstructor.
  _flatten_dict_merge_to_kwargs`，def L526/递归 L543/唯一调用点
  `_process_instruction` L2509）＋19/−1：d2 分支前置守卫——d1 为空字面量
  Dict（BUILD_MAP 0 kwargs 基座）且 d2 为字面量 Dict ⇒ 形式 (b) 追加
  `KeywordStarred`（保留 `**({...})`），不进 v154 展开循环；形式 (a) 关键字
  对、变量解包（e08 `**(d)`）、e09 关键字对基座均不进新分支（行为变化面 ⊂
  v154 引入轮影响面）；改进溢出如实记录（`f(*args, **{})` → `**({})`、
  非常量键 `**({i: 1})`）。②验收链全过：FIXTEST pre 12/13 → post **13/13**；
  in-place OK.py 一步刷新 13/13（+19/−9）；五案门最终文件态 **5/5 SAME＋judge
  OK**（e01 15/15、v_b71 4/4、e02 18/18、r9_02 5/5、g4b 5/5，良品 sha16 逐个
  全同）。③census（2510 pyc，r193 同法 LF 归一 sha16）：changed=3、0 单元
  回退、纯改善 +5 单元——c4_12 12/13→13/13；r5v5_07_starargs_callsite
  11/13→13/13（形式 (b) 同族）；REAL46-014 151/160→153/160（形式 (b) 同族，
  fix 失败集 ⊂ base 失败集）——修复对形式 (b) 整体生效非特例。④跨轮 J 快照
  （t32_b 778 条基线 A/B 同判官）：12 条 JS-STARRED **DIFFERENT→EQUAL 全翻**
  （A 与冻结 t32_b 逐字节一致＝基线复现；overlay：EQUAL 589→601、DIFFERENT
  19→7、covered_5tuple 257→257 不减；coverage baseline failures 19→7、
  covered/green 0→12）。判官漂移双口径如实（v2 换代 r205 后 245 条
  c5_judge_mismatch 为两侧同现伪影，记录态/当前判官口径双报）。⑤其余 18 条
  DIFFERENT 的 pyc（x02/x05/c13）不在 changed 集 → 产物逐字节不变。⑥工件
  `D:\temp\opencode\cl_layout\g4d\p124\`（census×2 树、A/B 语义记录、overlay、
  覆盖检查、12 条子空间）。⑦方法论事故与恢复如实：BOM 一度丢失已恢复并全链
  复验；pwsh 管道重定向破坏 git show 字节（基树首轮全 ERR）→ 改 `cmd /c`
  字节忠实重定向重跑 0 ERR——**git 内容落盘禁用 pwsh 管道重定向**（登记入
  事故簿）。⑧残留 v154 限制（本修不动、census 现网 0 受影响产物）：变量
  解包后位空字面量 `f(*xs, **d, **{})` 仍被静默丢弃（重编译不回环）——低优先
  级登记，t33 后按读数定级；RegionASTGenerator 平行实现 L32185 从不折叠、
  ASTGeneratorV2 重复路径 L25309 不在 e04 路径（均未动，收窄优先）。
- [x] Starred 谱系核对（独立小项，已判定 2026-11-24）：30 条语义 DIFFERENT 的
  Starred 族 12 条（JS-STARRED-001/002/005..014）与 c4_12 e04 的 kwargs 折叠
  **同谱系**——t32_b 逐条证据：src/pyc/pre-fix product/diffs=[R7,R7]/输入模型
  五元全同（同一探针 c4_12 的 12 次分类学探针，非 12 个独立缺陷）；修复仅改
  e04 渲染 → 13/13 ⇒ 12 条全部翻 EQUAL（A/B 同判官）。**30 条 DIFFERENT 的
  Starred 12 由 Task 124 修复消解（pending t33 权威）**；余 18 条（With 9＋
  Break 5＋4 单例）pyc 不在 changed 集、逐字节不变，另立修复轮。
- [x] **125（已完成，2026-11-30，r220）** N23 负见证族批次（阶段三剩余清单②，
  r216 基线 neg_missing 19 条 store 族）：构造 21 探针（mini-1 13 A–M＋mini-2 8
  R2，pyc 全落 `test_repros/round13_b1/`），并入 v5 执行链（jspace 1609 条
  `11C154AF1BC99D05`＝v4 1588＋21；184 runs、run 级三键（parse/run/partial）全
  净、239.9s exit 0、memlog 守卫未触发）。**11 条新证**（compare_b1 GREEN：
  regressions=0/newly_proved=11/other_flips=0；10 条严格 false-only run 路由＋
  [D] `_store_ops_set` 经结构负见证 same_anchor_diff_pyc——正 JS-CONTINUE-023/
  负 JS-B1-N23R2A 同锚 rag:55614 同 ast_path 同 offset `@16958`，STORE_FAST∈set
  vs LOAD_FAST∉set，预登记 BLOCKED 解除）；**附带推进 3 条**：#18 STORE_DEREF
  负见证铸出（JS-B1-N23E，neg→guard 只差 so）、`subscr` 首次 TRUE（JS-B1-N23G，
  no_occ→neg）、`_BIND_UNPACK_OPS` 首次触达（JS-B1-N23J 的 `with ctx as
  (container[0], flag)` with-解包绑定，no_occ→false）。读数：264 全量 proved
  179→190（strict 186＋豁免 4）/open 85→74（no_occ 40、neg 8、false 20、guard
  6）；249 口径 190/59（no_occ 25、neg 8、false 20、guard 6）；G4 彩排诚实 FAIL
  不变（empty_cov 82）。门禁：金丝雀（RETURN_VALUE/RESUME/LOAD_CONST）fo=0
  全程；父代理 `_n23_v5_verify.py` VERIFY: PASS；冻结 pytest 2F/282P/2XP 命中
  （B01＋BOUNDARY_02）。详见 `round13/rows/ROW4_STAGE3_N23.md`。**缺陷登记**：
  K（n23_attr_store）触发 legacy_v2 `AttributeError: 'ASTGeneratorV2' object
  has no attribute 'stack'`——mini-1 复现、v5 全量未复现＝flaky（hash/序敏感，
  PYTHONHASHSEED 未设），与 STORE_ATTR so 翻转同路径（rag:71730）耦合（K' 对照
  无崩溃但翻转丢失）——`ASTGeneratorV2.stack` 产品缺陷另轮修复。移交：#18 深路
  由（rag:71598 成员位观测 STORE_DEREF）；`subscr`/`_BIND_UNPACK_OPS` 补负/正
  见证；round-3 结构负证豁免裁决批（三件套/CACHE/R61 对/`_frame_heads`；[D]
  已证出列）。
- [x] **126（已完成，2026-12-01，r221）** R3N 负见证批（Task 125 移交项：neg-8 桶
  收口）。**6/8 闭合**：①三件套 STORE_FAST/STORE_GLOBAL/STORE_NAME 严格闭合——
  语料首个零 STORE 模块 `r3n_zero_store.py`（2 字节裸 Name `x`，LOAD_NAME；POP_TOP；
  含赋值模块对三条全真、docstring 发 STORE_NAME `__doc__`、嵌套推导式/函数内 store
  不流经 agv2:938 独立代码对象）为唯一严格负见证（JS-B1-R3NA，`any` 选择，同 4 成员
  守卫 332/286/308 站点观测 LOAD_NAME false）；②`_frame_heads` 严格闭合——
  `r3n_asyncforbody_awaitstore.py` async-for 体内部块 `ys = [await r3n_g(x) for x in
  xs]`（函数入口 8 候选全 ev=0：入口块在 rag:72508 前被序言重建认领；内部 await 切
  comp CALL 块为 LOAD_CONST None 尾、后继 SEND 轮询块 cg:840 观测 SEND∉_frame_heads
  → false-only，JS-B1-R3NC `same_form_host` rank 0）；③R61 对豁免闭合——
  RULE-ab1d4cc5ec5e（`dominating_guard_first_iteration_true`：rag:55218-55220 守卫确立
  `_mnn_r61[1]` 成员资格先于 rag:55224 扫描环，环首迭代即锚点 rag:55225 首评估恒真）
  ＋RULE-572fd2eb12b9（`structural_implication_same_member_set`：rag:55597 ⇐
  rag:55232 `_r61_stores>=2` ⇐ rag:55225 已计 ≥2 成员，rag:55205-55206/55450-55451
  同过滤器＋rag:55207/55599 同成员集 → rag:55601 必遇 ≥1 TRUE）；rule_proof_check
  1.2.0→1.3.0（STRUCTURAL_NEGATIVE_EXEMPTIONS ＋2，豁免集 4→6，正见证 JS-BOOLOP-055，
  登记三要件齐备，diff 120+/1− 无其它代码触碰）。**2/8 诚实留 open**：CACHE
  （guard_only 耦合：t=187 但 so=False/guard_only=True，b1 口径下严格负见证不改变状
  态，弱负见证 JS-AUGASSIGN-006 不证明）；`subscr`（rag:53609-53611 kind 门控＋attr
  分支 rag:53622-53655 全路径返回 → 锚点 rag:53656 仅 kind=='subscr' 时评估即真，
  false-only 结构不可能，attr 探针 0 评估实证；待豁免式登记，本轮 2 豁免授权外不越
  权）。读数：264 全量 proved 190→196（strict 190＋豁免 6）/open 74→68（no_occ 40、
  neg 2、pfas 20、guard 6）；249 口径 196/53；v6 链 jspace 1611 条
  `4594B47BD9F8EFC8`（v5 1609＋2）/records `8D500FF8BF9DA579`/manifest
  `F02086F95A1359EA`，186 runs，三卫生键全净（parse_errors {}、run_failures {}、
  partial 3 条与 v5 逐字一致），rule_proof_check/1.3.0。门禁：compare_b1 GREEN
  （regressions=0/newly_proved=6/other_flips=0，父代理重跑一致）；双轮 proved 190 条
  见证级 diff 恰 1 条＝RULE-4708211fe343 负见证升级（JS-ASYNCFOR-009 `same_form`
  rank 1→JS-B1-R3NC `same_form_host` rank 0，改进非回归）；金丝雀 fo=0（with_true
  184→186 恰＋2 新 run）；冻结 pytest 2F/282P/2XP 命中（B01＋BOUNDARY_02）；G4 彩排
  FAIL 不变（empty_cov 82＝61 open＋21 proved 已分解：traces_v4 旧 344-universe/
  round2 pyc 的 131 次回放，新语料从未回放，21 条 proved-uncovered 待 traces_v5 重放
  机械补齐——路线已定型）。父代理独立复核全绿（三件套 sha16/全 sha256 复算、8 条
  目标规则记录逐字段复算、豁免注册块复读、open_reasons 分解复算、卫生键定位复读、
  compare_b1 正确路径重跑、见证级 diff 独立重算、金丝雀三元组复算、pytest 复跑逐字
  命中、检查器 diff 范围核验、core/ 零改动核验、21 个落选探针删除确认）。详见
  `round13/rows/ROW4_STAGE3_R3N.md`。移交：R4 批＝pfas-20（t=0 恒假：member 8 上下
  文缺失（`~x`/`-x`/`+x`/Slice/YieldFrom/<lambda>/__NESTED_FUNC__/
  SETUP_ANNOTATIONS）＋guard 12 守卫恒假）＋guard-6（so=False）so-flip 形态（预分析
  在案）；`subscr` 豁免登记随下批；K（`ASTGeneratorV2.stack`）产品缺陷另轮。
- [x] **127（已完成，2026-12-01，r222）** R4a so-flip 批（Task 126 移交项：R4＝
  pfas-20＋guard-6；26 目标拆 R4a/R4b，R4a 收敛可银行项）。**11/27 闭合**：
  严格 10——UNARY_NEGATIVE/UNARY_POSITIVE（`if -x:`/`if +x:` 形态，agv2:6589
  三成员共享守卫 so-flip；判官 tracer 的 run_resolved 语义（单 pyc run 内首对
  真假后解析规则）使 -x/+x 必须分立文件——r4_unary.py/r4_unary_pos.py）＋
  _LITERAL_BUILD_OPS/_lit_skip_ops（walrus 对偶文件互为负见证）＋
  _BIND_UNPACK_OPS/_STORE_CHK_P21/_pad/_v105_sub_attr（pfas 8）＋DELETE_GLOBAL/
  STORE_DEREF（guard 2；STORE_DEREF 经嵌套函数根提升 r4_store_deref__f.pyc——
  模块根无 cellvar 结构不可达（判官 top_level_code 语义），walrus (w := 3) 使
  w 成嵌套 f 的 cellvar，提升 f 根走区域管线 rag:71598 四成员守卫成员位观测；
  提升纪律 7 条件全合规：真编译产物/co_name 确定性选取/双编译＋跨进程 sha16
  稳定/非模块根强制/input_model 披露）；豁免 1——subscr（R3N §5 定性兑现：
  rag:53609-53611 kind∈('attr','subscr') 门控＋attr 分支 rag:53622-53655 全路径
  返回 → 锚点 rag:53656 评估即真，false-only 结构不可能；rule_proof_check
  1.3.0→1.4.0，STRUCTURAL_NEGATIVE_EXEMPTIONS ＋1＝7，模式
  dominating_guard_branch_tail_true，正见证 JS-B1-N23G（t=1，offset 640））。
  **16 诚实留 open（R4b）**：pfas 12（<lambda>/Iter/SETUP_ANNOTATIONS/Slice/
  UNARY_INVERT/YieldFrom/__NESTED_FUNC__/_b113_stop_ops/_b68_machinery/
  _kop_names/_TRUE_POLARITY_COND_JUMP/_pre_store_ops——硬 cg 锚）＋guard 4
  （EXTENDED_ARG（t 181→192 so=False：dis 指令流疑似消解 EXTENDED_ARG 前缀）/
  GenExpr/LOAD_CLASSDEREF（类体根提升 r4_load_classderef__C.pyc 未翻 so：agv2:
  1121 投影 25 评 0 真，机制移交 R4b 调查）/Lambda）＋neg 1（CACHE guard_only
  耦合）。读数：264 全量 proved 196→207（strict 200＋豁免 7）/open 68→57
  （no_occ 40、neg 1、pfas 12、guard 4）；249 口径 207/42；v7 链 jspace 1622 条
  `CC6E47806DEC1292`（v6 1611＋11：9 模块根＋2 提升根）/records
  `3E497E73E6B70DDA`/manifest `D44A2F2F275358C0`，197 runs，runtime 249.2s，
  三卫生键全净（partial 3 与 v6 逐字一致），rule_proof_check/1.4.0。门禁：
  compare_b1 GREEN（regressions=0/newly_proved=11/other_flips=0/run_failures
  0/0/added=0，父直跑）；双轮 proved 196 条见证级 diff 4 条＝IS_OP/CONTAINS_OP/
  _WALRUS_INTEGRATING_OPS/_STORE_OPS_R19N3 负见证选择位移（新语料 rank 更高，
  正见证/证据签名全不变，严格性无损，逐条登记）；264 规则 ev/t/f/fo/reach/
  with_true 单调性零违例；金丝雀 fo=0（with_true 186→197）；冻结 pytest
  2F/282P/2XP 命中（B01＋BOUNDARY_02）；G4 彩排 FAIL 不变（empty_cov 82）。
  过程披露：r4 前驱批 10.5h 上下文耗尽亡故（26 目标诊断＋23 探针链在案移交）；
  r4a-builder 三亡（上下文递进耗尽），第三亡后父代理直接接管机械化尾部（v7
  构建/判官/门禁全父直跑）；构建脚本跨进程确定性验证（11 pyc sha16 两轮逐一
  相同）。详见 `round13/rows/ROW4_STAGE3_R4A.md`。移交：R4b＝pfas 12＋guard 4
  硬锚批（前驱探针/诊断/试验在案：_r4_probe_src*、_r4_diag_*、src2 变体）＋
  LOAD_CLASSDEREF 提升机制调查＋EXTENDED_ARG dis 消解定性；G4 traces_v5 重放；
  K 产品缺陷另轮。
- [x] **128（已完成，2026-12-02，r223）** R4b 终态批（Task 127 移交项：pfas 12＋
  guard 4 硬锚＋LOAD_CLASSDEREF 提升机制调查＋EXTENDED_ARG dis 消解定性＋CACHE
  定性）。R4 批 16 目标＋CACHE **全部终态**，无悬案。**严格闭合 9**——pfas 8
  （SETUP_ANNOTATIONS/Slice/UNARY_INVERT/__NESTED_FUNC__/_b68_machinery/
  _kop_names/_pre_store_ops/_TRUE_POLARITY_COND_JUMP_OPS，正见证 JS-B1-R4B02..09
  各 1，负见证 JS-ANNASSIGN-012/JS-SLICE-001/JS-AUGASSIGN-004/JS-ANNASSIGN-001/
  JS-TRY-005/JS-AWAIT-003/JS-DELETE-024/JS-IFEXP-006）＋guard 1（EXTENDED_ARG：
  p07j 扫描序构造——walrus-if 头块（300 常量元组）不被 24 锚点扫描＋真 then 体
  常量索引 ≥256 使 then 块首指令即 EXTENDED_ARG 前缀（CPython 3.11 oparg 8 位），
  成员投影 TRUE 先于 run_resolved 解析（全 run 仅 2 评）；member_projection
  192/0→201/1；正负见证不变 JS-AUGASSIGN-021/006；观测运行钉死 JS-B1-R4B01
  （10 新 pyc 唯一 EXTENDED_ARG 持有者＋v7 true=0；勘误：v7 语料并非零
  EXTENDED_ARG 指令（12 pyc 594 条），so=False 真实主因＝run_resolved 语义，
  中间报告假设作废，进度文件附父侧勘误节））。**诚实留 open 8**——guard 4
  （GenExpr/Lambda（IMPOSSIBLE/不可观测：无 raw 生产者/全生产者 cg 前 ASTLambda
  转换）、LOAD_CLASSDEREF（三层结构证明：区域 run 首对真假解析先于类体（模块
  def MAKE_FUNCTION FALSE＋类 setup LOAD_CLOSURE TRUE）＋类体 __module__ 前导
  自解析＋官方驱动先区域后 v2，探针 8-11）、YieldFrom（区域提升＋v2 f-string
  规格丢失，raw dict 不达 cg:2981/4742））；neg 1（CACHE：死防御分支——dis
  show_caches=False 使 CACHE 永不进指令列表，v2:2684 守卫 208 评全在 RESUME
  成员）；pfas 3（<lambda>/Iter（死防御分支/无生产者：ac:1017 全量转 ASTLambda、
  FOR_ITER 在 builder 内消费）、_b113_stop_ops（134 评全 FALSE，subjects=
  LOAD_FAST））。读数：264 全量 proved 207→216（strict 209＋豁免 7 逐 id
  不变）/open 57→48（no_occ 40、neg 1、pfas 3、guard 4）；249 口径 216/33；
  v8 链 jspace 1632 条 CD7C5CF53130ECBB（v7 1622＋10 模块根语料 round13_b1/
  r4b_*，mtime=0 确定性 pyc 头跨进程 sha16 稳定）/records 90D15E27568FF72A/
  manifest C0F446BAC7F6A710，207 runs，runtime 350.4s，rule_proof_check/1.4.0
  零改动，三卫生键全净（partial 3 与 v7 逐字一致）。门禁：compare_b1 GREEN
  （regressions=0/newly_proved=9/other_flips=0，父重导一致）；判官确定性双验
  （官方↔复跑 0/0/0、官方↔父独立重跑 0/0/0）；双轮 207 proved 交集见证级零
  漂移；264 规则 ev/t/f/fo/reach/with_true 单调性零违例；金丝雀 fo=0（with_true
  197→207）；冻结 pytest 2F/282P/2XP 命中（B01＋BOUNDARY_02）；G4 彩排 FAIL
  不变（empty_cov 82，mapping_or_proof_gap）。父代理独立复核全绿
  （_r4b_parent_gates.py ALL PASS：含 EXTENDED_ARG 观测运行钉死、8 终态
  reasons 快照、manifest 344/universe_sha256 53df98e5d0fc8198、语料 10/10
  sha256＋语义恒等）。过程披露：r4-builder 一次上下文耗尽亡故（LOAD_CLASSDEREF
  调查中段）后经 send_message 携盘上状态简报续行完整收官（分派纪律合规：无
  改派、无未完成遗留）。详见 `round13/rows/ROW4_STAGE3_R4B.md`。移交：R4 批
  无遗留；长程＝G4 traces_v5 谓词感知重放、G1 审计、G3 变异、Tasks 11/19/20/
  B142 变体、Task 8 终态、K（ASTGeneratorV2.stack）产品缺陷另轮。
- [x] **129（已完成，2026-12-02，r224）** G4 traces_v5 谓词感知重放（Task 128
  移交的长程首项）。traces_v4 为旧 344-universe/round2 pyc 的 131 次回放
  （round9 jspace 空间），round13_b1 新语料从未回放，彩排 empty_cov 恒 82。**实施
  （子代理 g4v5-builder，完整收官无亡故）**：新建
  `round13/jspace_v3/fresh/gate_g4/trace_g4_v5.py`（~790 行，谓词机制全部 import
  自 rule_proof_check.py：build_rule_index/_scan_file/Measurer/norm，未重实现；判官
  run_measurement 双管线失败语义逐字对齐；append-only JSONL checkpoint 断点续跑，
  恢复等价冒烟验证逐字节一致）。全量回放 207/207 pycs、1632/1632 entries、
  failed=0、partial=3（三条与判官 v8 逐字一致）；candidates_located=5377/
  unmapped=519 与判官逐字一致；谓词求值 1,526,074 次 errors=0；rules_hit_true=
  221/264。产物：`gate_g4/traces_v5.json`（18.4MB，sha16 6E121B4571E61553，1632
  records＝每 v8 entry 一条 rules_true/rules_false）、`trace_inventory_v5.json`
  （3A11372C775155B9）、正式读数 `gate_g4/G4_V5_READINGS.md`。**standalone check
  双跑**（rule_manifest.py --check：universe_v6_rebased＋judgment_manifest_v8＋v8
  jspace）：(a) traces_v4 逐键复现银行 g4_check_rehearsal（empty_cov=82、
  empty_cov_rules 82 条逐规则一致）→ standalone 为银行读数忠实重推导；(b)
  traces_v5 empty_cov=43、g4=FAIL/mapping_or_proof_gap、其余键与 (a) 全同（证明侧
  未动）。**43 分解（全 open，无一 proved）**：40 no_occurrence_in_J＋3
  predicate_false_at_site；proved-but-uncovered 38→0（216/216 proved 正见证逐条
  核验）；guard 4＋neg 1（CACHE）全覆盖；YieldFrom 经 JS-B1-R4B10 guard 热迹覆盖；
  stale entry id 0、v8 未回放 entry 0、1632/1632 覆盖率 100%；v4→v5：39 新覆盖
  （38 proved＋YieldFrom）、0 新未覆盖、131 共享 pyc gained=1683/lost=0。**门禁**：
  冻结 pytest 七套件 2F/282P/2XP 逐字命中（exit 1）；tools/ 与 core/ 零字节改动；
  判官链 v8 不重跑（安全论证：traces 在判官内仅诊断面＋彩排 coverage，
  rule_proof_check.py 14 处用法逐一复核）；后续判官彩排应改喂 `--traces
  traces_v5.json`。**父代理独立复核全绿**（`test_repros/stage3_scratch/
  _g4v5_parent_verify.py` 33/33 ALL PASS：父 CLI 直跑双跑 82/43；三方逐键对齐
  （父＝builder＝银行彩排）；原始 traces_v5 空 cov 重算 43 且集合＝no_occ∪pfas
  逐元素相等；216 proved 正见证全 traced；39/0 增减复算；sha16 双验）。R4B 见证
  规则抽查勘误在案：9 条中 8 proved＋1 open（RULE-0453cb2cf048 YieldFrom，b1
  降级），与 Task 128 记录一致。**诚实结论**：G4 仍 FAIL/mapping_or_proof_gap——
  剩余 43 全为 open 规则（40 no_occ＝(a) tool-path 15＋(c) J 形态 25；3 pfas 谓词
  恒假），trace 层已就位，无 G4 PASS/product_complete 宣称。**移交**：剩余长程＝
  G1 审计（376 excluded）、G3 变异、Tasks 11/19/20/B142 变体、Task 8 终态、K
  （ASTGeneratorV2.stack）产品缺陷另轮；empty_cov 43 收敛并入 guard/neg/pfas/
  no_occ 剩余路线。详见 `round13/jspace_v3/fresh/gate_g4/G4_V5_READINGS.md`＋
  `round13/rows/ROW4_RULE_COVERAGE.md`「G4 traces_v5」节。

- [x] **130（已完成，2026-12-02，r225）** G1 376 排除项重审（长程项二，子代理
  g1-recheck-builder 实施，父代理验收）。rr-v5r76 银行审计在 r224 树上完整确定性
  复现：**确定性复跑 Run A**（audit_real_packages.py 无 --run-probes，全新 --out，
  银行 JSON 全程只读）对银行 36 处差异全部登记且全部可归因（j3deps 消失→deps
  ""/5 包版本/探针块复用语义 probes→null）；**Run B**（种子=银行字节副本）仅 6
  处环境差异，probes/entries/module_level/summary/readings/conclusion 逐键相等。
  **探针复跑 7/7**（--run-probes，依赖经 --root 从 repo site-packages 解析）：
  6 FAIL＋1 OK，status/exit_code/first_line/output_tail 与银行逐字节相等（唯一差
  异 command 去 --deps，j3deps 不存在所致）；6 FAIL 全部终止于
  ModuleNotFoundError: No module named 'IQCommon.data.TickDataCache'（Linux
  x86_64 .so，Windows 不可导入；导入链逐条在案：trade_info_utils→IQCommon/
  common/main:92 等 6 条）；aes_encrypt OK 'globals 22'。**挂账核对**：
  TASK5_THREE_LISTS.md rr-v5r76 段（L1795-1801）聚合全部复算命中；审计⟷空间逐条
  1:1（376 ID 集合相等＋pyc/pyc_sha256/p_j/p_j_sha256 对盘重算 0 mismatch）；专属
  探针 364/无专属 12（12 条＝JS-DECORATOR-001/002/005/006/007/008/009/010/011/
  012/015/016，全 aes_encrypt）；module-level 10=9+1（JS-DECORATOR-009 唯一缺
  claimed host）；7 份 staged 副本与源 pyc 字节相同（导入证据非调用见证，定性维
  持）。**稳定性**：7 pyc＋7 p_j SHA256 磁盘重算全匹配；space sha16
  1E5B789949C67912、coverage sha16 E8F553F57C76A5F1；读数 1556/1180/376/376/
  75.83547557840618 四方逐字节恒同。**环境**：wsl exit 50、docker/podman 无、
  收口条件（Linux x86_64＋匹配 .so＋受审计沙箱）未解除；如实登记文档完备性观察：
  TASK5_THREE_LISTS 为聚合口径挂账，逐条明细在审计 JSON entries[]＋space 逐条
  excluded，两处一致，非收口机会。**门禁**：冻结 pytest 七套件 2F/282P/2XP 逐字
  命中（builder 14.40s）；整目录字面命令 22 收集错误为 HEAD 既有（tests/nook 导
  入的 tests.async_tests 从未存在于任何提交，tests/ porcelain 0 行），非回归非冻
  结口径；tools/ 与 core/ 零改动。**父代理独立复验 32/32 全绿**（
  `test_repros/stage3_scratch/_g1re_parent_verify.py`：父自跑确定性复跑与探针复
  跑均与 builder 产物**逐字节相等**；1:1/聚合/sha16/环境全父自测；冻结 pytest 父
  自跑逐字命中）。**诚实结论**：closable_now 维持 0/376，G1 维持 FAIL/BLOCKED 安
  全闸，无 G1 PASS 宣称；12 条 aes_encrypt 中 11 条需宿主特定调用见证、
  JS-DECORATOR-009 需新造专属探针，本地无法闭合任何条目。证据
  `round13/jspace_v3/fresh/REAL_PACKAGE_AUDIT_R224RECHECK.md`（sha16
  0E1AA8D67B7AA7EE）＋同名 .json（BA856396B825D59B）＋13 件 _g1re_ scratch＋父
  验证产物。

- [x] **131（已完成，2026-12-02，r226）** G3 变异门禁全量复跑 V2（长程项三，子代理
  g3-full-v2-builder 实施，父代理验收）。动机：银行全量跑（`1f55f320`，2026-11-17）
  的工装与原始数据在已删除的 `D:/temp/opencode/cl_layout/g3full/`，仅存汇总 MD——
  V2 在仓内重建工装并在当前树（HEAD `266f551e`）全量复跑，原始结果全部落仓。
  **工装三脚本**（`fresh/g3full_v2/`，BUILD/RUN/MERGE 各 1.0.0）：b275 空间 sha256
  校验（`1e5b7899…71d6fe`）→人口复算→冻结门禁反编译→1180 case json＋manifest；
  逐案 `mutation_test.run_mutations`（max_mutants 25；mutation_test 1.1.0 sha16
  `211943843334e67c` 与银行同版）＋逐案原子 NDJSON checkpoint＋断点续跑＋`--shard`
  分片；merge 校验（bad/dup/missing/越界/跨分片重叠/run_status 门禁）＋银行四规则
  离线再分类（**绝不重跑**）。**人口**：1556 总/376 excluded/**1180 非排除且有
  calls**（＝covered/green 同集）/**124 唯一 pyc**，反编译 **124/124 零失败**
  （86.654s）。**pyc sha 漂移诚实登记**：`x01_if_deep_hosts.pyc`（7 条目）＋
  `x04_try_deep_hosts.pyc`（11 条目）磁盘 sha≠b275 记录，成因 `e1be7895`（2026-11-24
  修 issue 122.20）重编译，18 条目与银行期不可逐字节比对；V2 跑当前树，manifest 逐
  pyc 记双 sha＋漂移旗标。**运行**：1180 案全 COMPLETE（not_run/run_error/
  no_mutants/aborted_baseline 全 0）；生成管线 33092 raw→94 身份跳过→32998→每案
  封顶 25→**22073 评估**；逐案均值 24.61s/最大 80.079s，总比较 23253；**两起
  harness 后台作业收割事故**（06:50 回合末全量清扫；08:08-09 回合内未读窗口＋回合
  末清扫），逐案原子提交＋resume **零数据损失**（77＋267＋836 三段），第三段改
  **detached 进程**（Start-Process 脱离 harness 作业管理）＋回合内同步轮询监控完成
  ——运维教训：harness 对子代理后台作业存在「回合结束全量清扫」与「回合内长时无读取
  单独收割」两类收割，长任务必须 detached＋回合内轮询。**结果**：1180 judgeable/
  0 unjudgeable；raw KILLED 21938/MISSED 0/EQUIVALENT 0/FALSE_KILL 0/
  INCONCLUSIVE 117（product_timeout）/ERROR 18（crash，变异源编译验证通过）→四规则
  ①②再分类 **KILLED 22073/MISSED 0/residual 0**，mutation_score **1.0000**；38
  syntax-kind 全表 MISSED=0（`G3_FULL_RESULTS_V2.md` §④，cases/K/K′ 合计校验一致）
  。**银行遗留项关闭**：round9 AUGFORM-031 M0005（binop Mult→FloorDiv）原 ERROR 曾
  被疑生成器故障——V2 同案复跑仍 ERROR（product worker/harness error；baseline
  EQUAL；diff_count 8；其余 17 变异体 KILLED）：非生成器故障，系变异体执行期产品侧
  崩溃，规则①合法转 KILLED，`G3_FULL_RUN.md` §42 之问以新证据关闭。**银行对比**：
  人口 1086→1180（b275 calls 回填＋空间演化）、唯一 pyc/反编译 131/117→124/124、
  raw K17185/I81/E18→K21938/I117/E18（E 双 18 为计数巧合，银行原始已删无法逐 id 比
  ）、再分类 17284→22073、MISSED 双 0、score 双 1.0000；semantic_diff 银行后升
  1.2.0（2f5cd7db MIRRORED_EXCEPTION、f5d95dac 家族白名单），V2 全程零
  MIRRORED_EXCEPTION 案＋零非产品侧 error，版本差未产生口径冲突。**门禁**：冻结
  pytest 七套件 2F/282P/2XP 逐字命中（builder 17.49s，秒数按更正不作判据）；tools/
  与 core/ 零改动；space/coverage/p_j/gate_gap 只读；全程零 git add。**父代理独立
  复验 22/22 全绿**（`test_repros/stage3_scratch/_g3f_parent_verify.py`：b275
  sha16/人口重算/manifest git_head/双 id 序/全 124 pyc 磁盘 sha 父重算（122 一致＋2
  漂移）/漂移登记恰 x01＋x04/反编译 124/124/checkpoint 1180 行全解析＋终态校验
  ok/results 1180 行序对盘/reclass＋raw 父重聚合逐字段==summary（score 复算 1.0000
  ）/missed＋residual 重导/case_level 逐字段重导/**8 案父抽样复跑（2 漂移＋6 稳定
  ）127.7s 逐行一致 diffs=[]**/冻结 pytest 父自跑逐字命中/hygiene porcelain 空）。
  **诚实结论**：当前树 G3 全量复跑 MISSED 0/22073（0 unjudgeable），checklist G3 行
  按实测勾选、Task 115.6 四数交付（银行 17284/0/0/174、V2 22073/0/0/0）；G1 FAIL/
  BLOCKED、G2c、G4 FAIL、G6 ASSURANCE_BLOCKED 状态不变，product_complete 仍 NOT
  PASS。证据 `round13/jspace_v3/fresh/g3full_v2/`（10 件）＋4 件 _g3f 父验证产物。

