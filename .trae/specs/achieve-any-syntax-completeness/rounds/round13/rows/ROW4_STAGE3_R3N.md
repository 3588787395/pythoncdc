# ROW4 阶段三 Round-3（R3N）负见证批 — r3n

- 日期：2026-12-01；子代理 `r3n-builder` 构建，父代理独立复核后提交。
- 目标：neg-8 桶（`negative_witness_missing`）8 条 open 的收口——真正可构造的严格负见证（4.1(3) false-only run）＋R61 对经裁决四豁免登记；不做 pattern-(ii) 泛化，不改判官裁决逻辑（仅豁免表＋版本号）。
- 前置：`ROW4_STAGE3_N23.md`（r220，v5 基线：264 全量 proved 190（strict 186＋豁免 4）/ open 74，neg 8）。

## 1. 逐条结果（v6 实测，全部经父代理独立复算）

| # | rule_id | 符号 | v5 → v6 | 结果 |
|---|---|---|---|---|
| 1 | RULE-4f50e56b6e25 | STORE_FAST（agv2:938） | ev 646→674、t 188→189、f 458→485、fo 0→1 | **严格闭合**（负见证 JS-B1-R3NA） |
| 2 | RULE-e77fbe9ddbee | STORE_GLOBAL（agv2:938） | ev 639→667、t 188→189、fo 0→1 | **严格闭合**（同上） |
| 3 | RULE-840c719d57c6 | STORE_NAME（agv2:938） | ev 646→674、t 188→189、fo 0→1 | **严格闭合**（同上） |
| 4 | RULE-87685c80e83d | CACHE（agv2:2684） | ev 516→520、t 185→187、fo 0、so=False | **诚实留 open**（见 §5） |
| 5 | RULE-e255ab564575 | subscr（rag:53656） | ev 1、t 1、fo 0（不变） | **结构支配证实，留 open**（见 §5） |
| 6 | RULE-103bb62f62c8 | _frame_heads（cg:840） | ev 2→3、t 1、f 1→2、reach 1→2、fo 0→1 | **严格闭合**（负见证 JS-B1-R3NC） |
| 7 | RULE-ab1d4cc5ec5e | _STORE_TYPES_R61（rag:55225） | ev 2、t 1、fo 0（不变） | **裁决四豁免闭合** |
| 8 | RULE-572fd2eb12b9 | _STORE_TYPES_R61_chk（rag:55601） | ev 2、t 1、fo 0（不变） | **裁决四豁免闭合** |

正见证全部维持（1-3 JS-AUGASSIGN-021；6 JS-ASYNCFOR-001；7/8 JS-BOOLOP-055）；负见证选择：1-3 `any`（同 4 成员守卫 332/286/308 声明锚点之一观测非 store 成员 false）、6 `same_form_host`（rank 0）。

## 2. 新语料（round13_b1，pyc 纪律同 N23：MAGIC＋`<III`(0,0,len)＋marshal，dont_inherit）

- **JS-B1-R3NA**＝`r3n_zero_store.py`（2 字节：`x`）＋.pyc——**语料首个零 STORE 模块**。构造依据：任何含赋值的模块对三件套全真（模块级必有 STORE_NAME/STORE_FAST 类），文档字符串发 STORE_NAME `__doc__`，字面量模块被 peephole 清空；嵌套推导式/函数内 store 不流经 agv2:938（独立代码对象不被模块级守卫站点访问）。裸 Name 表达式是唯一单行零 store 形态（LOAD_NAME；POP_TOP）。
- **JS-B1-R3NC**＝`r3n_asyncforbody_awaitstore.py`＋.pyc——`async def` 内 async-for 体的内部块放 `ys = [await r3n_g(x) for x in xs]`：await 把 comp CALL 块切分为 `LOAD_CONST None` 尾（无块内 store、非跳转尾），cg:728-731 判定触发，cg:840 观测后继 SEND 轮询块首指令 SEND∉`_frame_heads` → false-only；模块无 with/try，`_find_returns` 唯一调用链封闭。

## 3. R61 对豁免登记（rule_proof_check.py 1.2.0→1.3.0，STRUCTURAL_NEGATIVE_EXEMPTIONS ＋2）

- RULE-ab1d4cc5ec5e，模式 `dominating_guard_first_iteration_true`：rag:55218-55220 支配守卫（`len(_mnn_r61) >= 3` ∧ `[0]`=='COPY' ∧ `[1].opname in _STORE_TYPES_R61`）先于扫描环 rag:55224 `for _ci in _mnn_r61[1:]:` 成立，环首迭代绑定 `_ci = _mnn_r61[1]`——其成员资格已被守卫合取项确立 → 锚点 rag:55225 首次评估恒真，false-only run 结构不可能（v5/v6：1/1 到达 run 真，单次 false 评估落真拥有 run 内部）。
- RULE-572fd2eb12b9，模式 `structural_implication_same_member_set`：rag:55597 `if _chained_targets_r61:` ⇐ rag:55232 `_r61_stores >= 2` ⇐ rag:55225 已计数 ≥2 个 `_STORE_TYPES_R61` 成员；rag:55205-55206 与 rag:55450-55451 对 region.merge_block.instructions 用**同一过滤器**构建 `_mnn_r61`/`_merge_instrs`，rag:55207 与 rag:55599 成员集**逐字相同** → 扫描 rag:55600-55601 必遇 ≥1（实为 ≥2）链 store → false-only 不可能。
- 登记三要件齐备：正见证 JS-BOOLOP-055（measured owner，t=1 ≥ min 1）、锚点匹配注册、结构证据（dominating_guard／implication_chain＋measured_v5）。豁免集 4→6（`structural_negative_exemptions`：ed5bec7d7a05/a310f7ea600b/e7701666d7b5/2b6f0dcd703d＋ab1d4cc5ec5e/572fd2eb12b9）。验证块随记录落库（`positive_witness_is_measured_owner: true`、`true_evaluations_measured: 1`、`anchor_matches_registration: true`）。检查器其余代码零改动（diff 120+/1−）。

## 4. v6 执行链与卫生

- jspace 1611 条（v5 1609＋R3NA＋R3NC），sha16 `4594B47BD9F8EFC8`；records `8D500FF8BF9DA579`；manifest `F02086F95A1359EA`；判官 `rule_proof_check/1.3.0`，186 distinct runs（v5 184），runtime 182.7s（记录）/191.8s（墙钟）。
- 卫生：`records.runs.parse_errors = {}`、`run_failures = {}`、`partial_run_failures` 3 条与 v5 **逐字一致**（n23_attr_store 的 K `ASTGeneratorV2.stack`、m06、m08——全为已知 legacy_v2），两条新 pyc 双管线干净。
- 新条目 `source` 指向构建脚本 `test_repros/stage3_scratch/_r3n_build_v6.py`（N23 惯例指轮次文档；字段无校验、路径可解析，为不动已验证链不重跑，特此注明）。

## 5. 两条诚实留 open 的定性

- **CACHE**（RULE-87685c80e83d）：agv2:2684 `elif opname == 'CACHE': pass` 无操作臂。v6：t=187（+2 新 run）但 `symbol_observed=False`、`guard_only=True`（`guard_true_without_symbol_observed`）——CACHE 成员从不是任何 run 的被观测成员，b1 口径要求 so=True，故严格负见证也不改变其状态；存在弱负见证（JS-AUGASSIGN-006，`same_form_host`，weak）但弱负见证不证明。reasons：`negative_witness_missing + anchor_source_drift`。不force-close。
- **subscr**（RULE-e255ab564575）：rag:53609-53611 `kind = getattr(region, 'augassign_target_kind', None)` / `if kind not in ('attr', 'subscr'): return None`——其下代码仅在 kind∈('attr','subscr') 时运行；attr 分支（rag:53622-53655）全路径返回（:53629/:53638/:53648 return None，:53650-53655 返回 Attribute 字典）→ 锚点 rag:53656 `if kind == 'subscr':` 仅在 kind=='subscr' 时被评估 → **评估即真，false-only 结构不可能**；attr 形态探针给 0 评估。留 open，待豁免式登记（本轮 2 豁免授权之外，不越权）。

## 6. compare_b1 与见证稳定性

- `compare_b1 v5→v6`：**regressions=0、newly_proved=6、other_flips=0、run_failures 0/0、added=0、zero_regression=True**（父代理重跑复核一致，`_r3n_compare_v5_v6.json`/`_r3n_compare_v5_v6_reverify.json`）。新证恰为 §1 的 1/2/3/6/7/8。
- 见证级 diff（compare_b1 只比状态，另做双轮 190 条 proved 的 witnesses＋witness_evidence 逐条对比）：恰 **1 条**——RULE-4708211fe343 负见证 JS-ASYNCFOR-009（`same_form`，rank 1）→ JS-B1-R3NC（`same_form_host`，rank 0），R3NC 以 false-only 跑该站点且 form/host 双匹配，严格更优的 rank-0 负见证取代旧 rank-1——改进非回归；其余 189 条见证与选择稳定，无 open 规则变状态。

## 7. 门禁读数

- 264 全量：**proved 196（strict 190＋豁免 6）/ open 68**（no_occ 40、neg 2、pfas 20、guard 6）；249 口径 196/53。`b1_downgraded_from_b2_proved=6`、drift 228、`rules_not_located=0` 不变。
- 冻结 7 套 pytest（父代理复跑）：`2 failed, 282 passed, 2 xpassed`（B01、BOUNDARY_02）——逐字命中冻结基线。
- 金丝雀单调安全：RETURN_VALUE/RESUME/LOAD_CONST with_true 184→186（恰＋2 新 run）、fo=0、err=0、proved 不变。
- G4 彩排：FAIL（empty_cov 82，`mapping_or_proof_gap`）——与 v5 同读数，属**已知分解**（82＝61 open＋21 proved；traces_v4 为旧 344-universe/round2 pyc 的 131 次回放，新语料从未回放，旧 id 空间重基后 29 个 trace id 陈旧）；修复路线已定型：74-open 收敛后用 universe_v6_rebased＋当前 jspace 重放生成 traces_v5，21 条 proved-uncovered 机械补齐。彩排非 G4 PASS，manifest 重定基属父代理职责，非回归。

## 8. 设计转折（失败形态的原因）

1. **三件套**：含任何赋值的模块对三条全真；docstring 发 STORE_NAME `__doc__`；listcomp 的 STORE_FAST 不流经 agv2:938——唯一严格负见证是零 STORE 模块（裸 Name `x`）。
2. **_frame_heads**：函数入口布置（await_comp/for_await_comp/tryfin_comp 等 8 候选）ev=0——入口块在 rag:72508 声明前已被 loop/coroutine 序言重建认领；内部块（async-for 体）是最小形态。
3. **attr 探针对 subscr 给 0 评估**＋代码细读证明评估即真 → 结构不可能，转豁免路线而非硬造。
4. 零 store 模块的唯一性：字面量模块被 peephole 消解（模块级无指令）、`...` 同理；`x`（LOAD_NAME；POP_TOP）是唯一单行零 store。

## 9. 父代理独立复核清单（全绿）

v6 三件套 sha16/全 sha256 复算；8 条目标规则 v6 记录逐字段复算（ev/t/f/fo/so/witnesses/selection）；`structural_negative_exemption` 注册块与理由全文复读；`structural_negative_exemptions` 集合＝6 复算；`open_reasons` 分解复算；卫生键（records.runs 三键）定位与复读；compare_b1 正确路径重跑（0/6/0）；双轮 proved 见证级 diff 独立重算（恰 1 条）；金丝雀三元组独立复算；冻结 pytest 复跑逐字命中；rule_proof_check.py diff 范围核验（120+/1−，无其它代码触碰）；core/ 零改动核验；新语料 4 文件与 21 个探针删除逐一确认。

## 10. 剩余与移交

- open 68：**neg 2**（CACHE guard_only 耦合＋subscr 结构支配待登记）｜**pfas 20**（谓词恒假：member 8 条上下文缺失（`~x`/`-x`/`+x`/Slice/YieldFrom/<lambda>/__NESTED_FUNC__/SETUP_ANNOTATIONS）＋guard 12 条守卫恒假（`_BIND_UNPACK_OPS`/`_LITERAL_BUILD_OPS`/`_STORE_CHK_P21` 等），全部 t=0，需 so-flip 形态）｜**guard 6**（so=False：DELETE_GLOBAL/EXTENDED_ARG/GenExpr/LOAD_CLASSDEREF/Lambda/STORE_DEREF）｜**no_occ 40**（tool-path 15＋J 形态 25）。
- 下一批（R4）候选：pfas-20＋guard-6 so-flip 形态（设计数据已在案）；subscr 豁免登记可随下批。
- 长程：G4 traces_v5 重放；G1 审计（376 excluded）；G3 变异；Tasks 11/19/20/B142/Task 8 终态；K（`ASTGeneratorV2.stack`）产品缺陷另轮。
