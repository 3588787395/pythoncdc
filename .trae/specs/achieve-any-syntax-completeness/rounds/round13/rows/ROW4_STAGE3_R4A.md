# ROW4 阶段三 Round-4a（R4a）so-flip 批 — r4a

- 日期：2026-12-01；r4 前驱批（10.5h 上下文耗尽亡故，26 目标诊断＋23 探针链在案移交）→ 子代理 `r4a-builder` 构建（三亡，工作递进移交）→ 父代理直接接管机械化尾部（v7 构建/判官/门禁全父直跑）后提交。
- 目标：Task 126 移交的 R4 批——pfas-20（t=0 恒假）＋guard-6（so=False）so-flip 形态＋`subscr` 豁免登记；26 目标＋登记共 27 项，拆 **R4a**（可收敛项，本批）＋**R4b**（硬 cg 锚项，下批）。
- 前置：`ROW4_STAGE3_R3N.md`（r221，v6 基线：264 全量 proved 196（strict 190＋豁免 6）/ open 68（no_occ 40、neg 2、pfas 20、guard 6））。

## 1. 逐条结果（v7 实测，全部经父代理独立复算）

| # | rule_id | 符号 | v6 → v7 | 结果 |
|---|---|---|---|---|
| 1 | RULE-da070a431a90 | UNARY_NEGATIVE（agv2:6589） | t 0→2、f 313、fo 50、so F→T | **严格闭合**（pos JS-B1-R4A02，neg JS-IF-003 `same_form_host`） |
| 2 | RULE-b85ddfe6b1a8 | UNARY_POSITIVE（agv2:6589） | t 0→2、f 313、fo 50、so F→T | **严格闭合**（同上；so 由 JS-B1-R4A03 提供） |
| 3 | RULE-b6cb0f6833d9 | _LITERAL_BUILD_OPS（rag:74270） | t 0→1、f 40、fo 5、so F→T | **严格闭合**（pos JS-B1-R4A04，neg JS-B1-R4A05） |
| 4 | RULE-8b54bff8cdbb | _lit_skip_ops（rag:74263） | t 0→1、f 59、fo 5、so F→T | **严格闭合**（pos JS-B1-R4A05，neg JS-B1-R4A04——两 walrus 文件互为负见证） |
| 5 | RULE-a6c5590d7e93 | _BIND_UNPACK_OPS（ra:16990） | t 0→5、f 1、fo 1、so F→T | **严格闭合**（pos JS-B1-R4A06，neg JS-B1-N23J） |
| 6 | RULE-4982a763071c | _STORE_CHK_P21（rag:54888） | t 0→1、f 51、fo 7、so F→T | **严格闭合**（pos JS-B1-R4A07，neg JS-ASYNCFOR-009 `any`） |
| 7 | RULE-51cc986d9724 | _pad（cg:6301） | t 0→2、f 6、fo 2、so F→T | **严格闭合**（pos JS-B1-R4A08，neg JS-DICTCOMP-003 `same_form`） |
| 8 | RULE-048e69dc7408 | _v105_sub_attr（rag:56262） | t 0→1、f 17、fo 2、so F→T | **严格闭合**（pos JS-B1-R4A09，neg JS-B1-N13 `any`） |
| 9 | RULE-8a6101820c9d | DELETE_GLOBAL（ra:23701） | t 10→11、f 15494、fo 185、so F→T | **严格闭合**（pos JS-AUGASSIGN-004（rank 首），so 由 JS-B1-R4A01 提供） |
| 10 | RULE-5949b5021f68 | STORE_DEREF（rag:71598） | t 186→197、f 518、fo 2、so F→T | **严格闭合**（pos JS-AUGASSIGN-021，neg JS-B1-N23E；so 由提升根 JS-B1-R4A10 提供） |
| 11 | RULE-e255ab564575 | subscr（rag:53656） | t 1、f 0（不变） | **豁免登记闭合**（见 §3） |
| 12 | RULE-9b74da19b3e2 | EXTENDED_ARG | t 181→192、so=False | **诚实留 open**（R4b） |
| 13 | RULE-b620fe7fb512 | LOAD_CLASSDEREF | t 198→209、so=False | **诚实留 open**（类体根未翻 so，见 §4） |
| 14-27 | 其余 14 条 | `<lambda>`/Iter/SETUP_ANNOTATIONS/Slice/UNARY_INVERT/YieldFrom/__NESTED_FUNC__/_b113/_TRUE_POLARITY/_b68/_kop/_pre_store/GenExpr/Lambda | t=0 或 t 不变、so=False | **诚实留 open**（R4b 硬 cg 锚） |

严格闭合 10（pfas 8＋guard 2）＋豁免 1＝**11/27 闭合**；16 条诚实留 open。

## 2. 新语料（round13_b1 11 文件：9 模块根＋2 提升根；pyc 纪律同 N23/R3N）

- **模块根 9**（JS-B1-R4A01–R4A09）：`r4_delete_global.py`（del-global 四形态）、`r4_unary.py`（函数体 `if -x:` IfStructure）、`r4_unary_pos.py`（`if +x:` 伴生形态）、`r4_literal_build.py`（字面量内 walrus）、`r4_lit_skip.py`（walrus＋调用链）、`r4_bind_unpack.py`（with-as 元组/列表/星号解包）、`r4_store_chk_p21.py`（t=1 后 boolop sink）、`r4_pad.py`（dictcomp 条件/or 键）、`r4_v105_sub_attr.py`（下标/属性存储后三元）。
- **提升根 2**（JS-B1-R4A10/R4A11，裁决授权的最后手段，7 条件全合规）：`r4_store_deref__f.pyc`（`r4_store_deref.py` 嵌套函数 f——walrus `(w := 3)` 使 w 成 f 的 cellvar，f 根含 STORE_DEREF；真编译产物，按 co_name 确定性选取，非模块根强制，input_model 披露 `promoted-root`/`root_co_name`/`root_firstlineno`/`root_cellvars`）；`r4_load_classderef__C.pyc`（`r4_load_classderef.py` 类体 C——引用外围参数 x 使 C 有 co_freevars ('x',)、LOAD_CLASSDEREF×2，同法提升）。
- 确定性：每 pyc 双编译字节比对＋写回读校验；**跨进程重建 sha16 稳定**（迷你构建 16:02 与 v7 构建 16:44 两轮 11 pyc sha16 逐一相同，前四位 `5697…`/`5d05…`/`abe3…`/`0b81…`/`2134…`/`64f3…`/`d728…`/`efda…`/`2c3f…`/`70ac…`/`f71b…`）。
- src2 试验变体（p05b/c lambda、p07b–i Iter）全部未翻目标（Iter t=0、Lambda t=0），按设计仅限迷你验证链，**不入 v7**。

## 3. subscr 豁免登记（rule_proof_check 1.3.0→1.4.0，STRUCTURAL_NEGATIVE_EXEMPTIONS ＋1＝7）

- R3N §5 定性兑现：rag:53609-53611 `kind = getattr(region,'augassign_target_kind',None)` / `if kind not in ('attr','subscr'): return None`——锚点 rag:53656 `if kind == 'subscr':` 仅 kind=='subscr' 时被评估 → **评估即真，false-only 结构不可能**（attr 分支 rag:53622-53655 全路径返回，attr 探针 0 评估实证）。
- 登记：模式 `dominating_guard_branch_tail_true`，正见证 JS-B1-N23G（t=1，offset 640，rag:53656 观测 `'subscr'`），锚点匹配注册，结构证据（支配守卫＋attr 全路径返回＋measured_v6 1/1/1/0）。豁免集 6→**7**（＋RULE-e255ab564575）；检查器 diff ＋66/−1 仅豁免表＋版本号，裁决逻辑零改动。v7 实测：subscr proved（exempt），neg_missing 2→1（仅剩 CACHE）。

## 4. LOAD_CLASSDEREF 类体根未翻的定性

- 提升根 JS-B1-R4A11（C 根，LOAD_CLASSDEREF×2 在根指令流）在 v7 中 so 仍 False：agv2:1121 成员投影 25 评估 0 真（迷你链实测），v7 t 198→209（守卫真评估＋11）但成员从未被观测。
- 判官证据侧：区域管线（rag:71598 类四成员守卫）不含 LOAD_CLASSDEREF；legacy_v2（agv2:1121 LOAD 族守卫）对提升根的指令处理未到达该成员投影——机制未解（子代理独立 settrace 跟踪在 agv2 锚点零命中与判官读数一致，判官记录权威）。
- 处置：条目保留（合法测量、提升纪律合规、卫生干净），规则诚实留 open（guard_only），机制调查移交 R4b。

## 5. v7 执行链与卫生

- jspace 1622 条（v6 1611＋11），sha16 `CC6E47806DEC1292`；records `3E497E73E6B70DDA`；manifest `D44A2F2F275358C0`；判官 `rule_proof_check/1.4.0`，197 distinct runs（v6 186），runtime 249.2s。
- 卫生：`records.runs.parse_errors = {}`、`run_failures = {}`、`partial_run_failures` 3 条与 v6 **逐字一致**（`round13_b1/n23_attr_store.pyc`、`round2/m06_module_loops.pyc`、`round2/m08_module_stmts.pyc`——全为已知 legacy_v2 flaky，K 产品缺陷另轮），11 条新 pyc 双管线干净。
- 新条目 `source` 指向构建脚本 `test_repros/stage3_scratch/_r4a_build_v7.py`（已提交，可复现）。

## 6. compare_b1 与见证稳定性

- `compare_b1 v6→v7`：**regressions=0、newly_proved=11、other_flips=0、run_failures 0/0、added=0、zero_regression=True**（父代理直跑，`_r4a_compare_v6_v7.json`）。新证恰为 §1 的 1-11。
- 见证级 diff（compare_b1 只比状态，另做双轮 196 条 proved 交集的 witnesses＋witness_evidence＋member_projection 逐条对比）：恰 **4 条**，全为**负见证选择位移**——RULE-179dc43c132e（IS_OP）/RULE-5987163c79c9（CONTAINS_OP）/RULE-ed8fb9b7beae（_STORE_OPS_R19N3）负见证→JS-B1-R4A02、RULE-eb09655713ec（_WALRUS_INTEGRATING_OPS）→JS-B1-R4A04；正见证全部不变，证据签名（file/line/offset/predicate/observed_value）不变——新语料在同站点以更高 rank 提供 false-only 负评估，严格性无损。196 条正见证零漂移；264 规则 ev/t/f/fo/reach/with_true 单调性零违例。

## 7. 门禁读数

- 264 全量：**proved 207（strict 200＋豁免 7）/ open 57**（no_occ 40、neg 1、pfas 12、guard 4）；249 口径 207/42；drift 228、`rules_not_located=0` 不变。
- 冻结 7 套 pytest（父代理复跑）：`2 failed, 282 passed, 2 xpassed`（B01、BOUNDARY_02）——逐字命中冻结基线。
- 金丝雀单调安全：RETURN_VALUE/RESUME/LOAD_CONST with_true 186→197（恰＋11 新 run）、fo=0、proved 不变。
- G4 彩排：FAIL（empty_cov 82，`mapping_or_proof_gap`）——与 v6 同读数，已知分解（82＝61 open＋21 proved-uncovered；traces_v4 为旧 344-universe/round2 pyc 回放，traces_v5 重放路线已定型）。彩排非 G4 PASS。
- K（`ASTGeneratorV2.stack`）：v7 全量未复现（flaky 属性维持，卫生键 partial 3 与 v6 逐字一致）。

## 8. 设计转折（失败形态的原因）

1. **run_resolved per-pyc skip**：判官 tracer 在单 pyc run 内首对真假评估后即解析规则（run_resolved），`-x` 与 `+x` 共享模块文件时后到形态被跳过——UNARY 对必须分立文件（`r4_unary.py`/`r4_unary_pos.py`），probe23 中 `+x` 投影被跳过即此因。
2. **UNARY 对共享守卫语义**：两规则主模式同为 `opname in ('UNARY_NOT','UNARY_POSITIVE','UNARY_NEGATIVE')`（agv2:6589，predicate_scope=guard）——t/f 计守卫；区分靠 member_projection（`opname=='UNARY_NEGATIVE'` vs `'UNARY_POSITIVE'`，各 1 真 1 假），so 门为规则级。正见证＝rank 首个守卫真条目（R4A02），UNARY_POSITIVE 的 so 由 R4A03 提供——与 R3N STORE 三元组同一 b1 语义。
3. **STORE_DEREF 走区域管线非 agv2**：判官对提升根跑区域管线（judge rag:1075-1102 `top_level_code=None` 路径）——f 根的 STORE_DEREF 经 rag:71598 `_generate_block_statements_body` 四成员守卫成员位观测（so=True），非子代理原假设的 agv2:938（其独立 trace 在 agv2 锚点零命中之谜由此解释：观测本就不在 agv2）。
4. **LOAD_CLASSDEREF 类体根未翻**：agv2:1121 投影对提升根 0 真——机制未解（§4），不硬造。
5. **EXTENDED_ARG**：守卫真评估增（181→192）但成员 EXTENDED_ARG 从未被观测——疑似 dis 指令流消解 EXTENDED_ARG 前缀使成员不可见，R4b 定性后定处置。
6. **src2 试验全败**：p05b/c（Lambda）、p07b–i（Iter）均 t=0——迭代器/lambda 的 cg 锚形态需更深构造，R4b 硬锚批。

## 9. 父代理独立复核清单（全绿）

v7 三件套 sha16/全 sha256 复算（`_r4a_lead_gates.py` 直跑）；11 条闭合规则 v7 记录逐字段复算（witnesses/witness_evidence/member_projection/ev/t/f/fo）；subscr 豁免注册块复读＋豁免消费代码键匹配核验（rag:1521-1522 pos_bound/true_bound）；26 目标 v6→v7 全表复算；卫生三键定位复读（partial 3 与 v6 逐字一致）；compare_b1 正确路径重跑（0/11/0）；双轮 196 条 proved 见证级 diff 独立重算（恰 4 条负见证位移）；264 规则单调性零违例复算；金丝雀三元组复算；冻结 pytest 复跑逐字命中；检查器 diff 范围核验（＋66/−1 仅豁免表＋版本）；core/ 零改动核验（git status 干净）；构建脚本 v7 模式复读（v6 全量复制＋追加、dict 语义）；跨进程 pyc sha16 稳定比对（两轮逐一相同）。

## 10. 剩余与移交

- open 57：**pfas 12**（`<lambda>`/Iter/SETUP_ANNOTATIONS/Slice/UNARY_INVERT/YieldFrom/__NESTED_FUNC__/_b113_stop_ops/_b68_machinery/_kop_names/_TRUE_POLARITY_COND_JUMP/_pre_store_ops——硬 cg 锚）｜**guard 4**（EXTENDED_ARG（dis 消解疑似）/GenExpr/LOAD_CLASSDEREF（提升机制调查）/Lambda）｜**neg 1**（CACHE guard_only 耦合）｜**no_occ 40**（tool-path 15＋J 形态 25）。
- R4b：pfas 12＋guard 4 硬锚批（前驱探针/诊断/试验在案：`_r4_probe_src*`、`_r4_diag_*`、src2 变体）＋LOAD_CLASSDEREF 提升机制调查＋EXTENDED_ARG dis 消解定性。
- 长程：G4 traces_v5 重放（21 proved-uncovered 机械补齐）；G1 审计（376 excluded）；G3 变异；Tasks 11/19/20/B142/Task 8 终态；K（`ASTGeneratorV2.stack`）产品缺陷另轮。
