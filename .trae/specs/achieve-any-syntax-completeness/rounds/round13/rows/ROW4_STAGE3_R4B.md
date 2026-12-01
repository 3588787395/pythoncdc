# ROW4 阶段三 Round-4b（R4b）终态批 — r223

- 日期：2026-12-01~02；执行：子代理 `r4-builder`（R4b 批全部实现与验证；一次上下文耗尽亡故后经 send_message 携盘上状态简报续行，完整收官）；lead（独立复核：判官重跑、compare 重导、门禁全量重算、提交）。
- 范围：§12 移交清单全落定——pfas 12＋guard 4 硬锚批＋LOAD_CLASSDEREF 提升机制调查＋EXTENDED_ARG dis 消解定性＋CACHE 定性（追加）。R4 批 16 目标＋CACHE 全部给出**终态**：严格闭合 9、诚实留 open 8（无新增豁免、无规则集/检查器变动）。
- 前置：`ROW4_STAGE3_R4A.md`（r222，v7 基线：264 全量 proved 207（strict 200＋豁免 7）/ open 57（no_occ 40、neg 1、pfas 12、guard 4））。

## 1. 逐条终态（v8 实测，全部经父代理独立复算）

| # | rule_id | 符号 | v7 → v8 | 终态 |
|---|---|---|---|---|
| 1 | RULE-9b74da19b3e2 | EXTENDED_ARG | t 192→201、成员真 0→1、so F→T | **严格闭合**（pos JS-AUGASSIGN-021 站点主不变，neg JS-AUGASSIGN-006；so 观测运行＝JS-B1-R4B01，见 §2） |
| 2 | RULE-bed4750b6923 | SETUP_ANNOTATIONS | t 0→1、f 730、so F→T | **严格闭合**（pos JS-B1-R4B02，neg JS-ANNASSIGN-012） |
| 3 | RULE-1dc9e2f98754 | Slice | t 0→1、f 385、so F→T | **严格闭合**（pos JS-B1-R4B03，neg JS-SLICE-001） |
| 4 | RULE-097f2c50ba6b | UNARY_INVERT | t 0→1、f 91、so F→T | **严格闭合**（pos JS-B1-R4B04，neg JS-AUGASSIGN-004） |
| 5 | RULE-938087af729e | __NESTED_FUNC__ | t 0→1、f 23989、so F→T | **严格闭合**（pos JS-B1-R4B05，neg JS-ANNASSIGN-001） |
| 6 | RULE-aca0cb9d01d5 | _kop_names | t 0→1、f 209、so F→T | **严格闭合**（pos JS-B1-R4B06，neg JS-AWAIT-003） |
| 7 | RULE-1ebd3fdc3786 | _pre_store_ops | t 0→1、f 12、so F→T | **严格闭合**（pos JS-B1-R4B07，neg JS-DELETE-024） |
| 8 | RULE-d0e49b29cc07 | _TRUE_POLARITY_COND_JUMP_OPS | t 0→1、f 3、so F→T | **严格闭合**（pos JS-B1-R4B08，neg JS-IFEXP-006） |
| 9 | RULE-e4932ccfc508 | _b68_machinery | t 0→1、f 204、so F→T | **严格闭合**（pos JS-B1-R4B09，neg JS-TRY-005） |
| 10 | RULE-b620fe7fb512 | LOAD_CLASSDEREF | 守卫真 209→219、成员真 0/219 | **诚实留 open**（三层结构证明，§3） |
| 11 | RULE-0453cb2cf048 | YieldFrom | t 0→1（守卫热）、成员真 0/1 | **诚实留 open**（区域提升＋v2 f-string 规格丢失，§3；r4b_yieldfrom_flip.py 留作守卫热条目） |
| 12 | RULE-4773744d80c4 | `<lambda>` | 成员评估 1938(v6)→2012 全假 | **诚实留 open**（死防御分支，§3） |
| 13 | RULE-d46e58a97d98 | Iter | t=0、476 评全假 | **诚实留 open·IMPOSSIBLE**（无 {'type':'Iter'} 生产者，§3） |
| 14 | RULE-014265ded990 | GenExpr | 成员真 0/3 | **诚实留 open·IMPOSSIBLE**（无 {'type':'GenExpr'} 生产者，§3） |
| 15 | RULE-bfbc22d0d1e3 | Lambda | 成员真 0/3 | **诚实留 open**（不可观测：全生产者 ASTLambda 前置转换，§3） |
| 16 | RULE-4743f0da62f0 | _b113_stop_ops | 134 评全假、subjects=LOAD_FAST | **诚实留 open**（comp_gen:2379 停止条件不真，§3） |
| ＋ | RULE-87685c80e83d | CACHE | 守卫 208 评全在 RESUME 成员、成员真 0/208 | **诚实留 open**（死防御分支：show_caches=False，§3；§12 豁免裁定的「不登记」维持） |

严格闭合 9＝pfas 8＋guard 1（EXTENDED_ARG）；YieldFrom pfas→guard 平移（t 0→1 守卫热，so 仍 False）。16 目标＋CACHE 全部终态，无悬案。

## 2. EXTENDED_ARG 机制（本轮核心发现）

- **勘误前置**：r4-builder 中间报告的「v6/v7 语料根本没有 EXTENDED_ARG 指令」为错误假设——父代理全量扫描 v8 jspace 全部 207 个 pyc（`_r4b_parent_gates.py` §7b，dis 递归含嵌套 code object）：v7 语料已有 12 个 pyc 共 594 条 EXTENDED_ARG 指令（n06_bigfunc_extended_arg 135、site-packages trade_live_broker 164/trade_info_utils 42/function 40/quote_handler 19 等）。**so=False 的真实唯一主因是 run_resolved 语义**（R4A §8.1 已披露）：每 run 内守卫真假首对即解析，解析窗口关闭后成员投影被跳过（v7 member_projection 192/0/192/0——指令在、投影从未发生）。
- **p07j 扫描序构造**（正见证翻转）：walrus-if 头块（300 常量元组，实测不被 24 锚点扫描）＋真 then 体 `y = 'zfinal'`（常量索引 ≥256 → **then 块首指令即 EXTENDED_ARG 前缀**；CPython 3.11 oparg 8 位，arg≥256 即前缀）。then 块是全 run 第一个被扫描的块 → eval 0 成员投影 subj='EXTENDED_ARG' TRUE（先于解析），eval 1 LOAD_CONST FALSE 才解析——**投影测量发生在解析窗口关闭之前**，全 run 仅 2 评。空 then＋非 walrus 条件会触发 rag:49274 兜底匹配提前解析（p07d/e 实测），必须真 then 体。
- **判官 v8 读数**：member_projection 201/1/200/1（v7 192/0/192/0）；witnesses 正负不变（JS-AUGASSIGN-021/JS-AUGASSIGN-006，站点主 rag:69525 `_rag_is_pure_exception_protocol_block@36` 证据签名不变）。
- **观测运行钉死**（父侧独立推导）：10 个新 pyc 中唯一含 EXTENDED_ARG 指令的是 r4b_extarg_flip.pyc（48 条）＋v7 true=0/pyc_runs_with_true=0 ⇒ v8 pyc_runs_with_true=1 必为 JS-B1-R4B01（r4b_extarg_flip.py）——与 r4-builder 逐运行重放（`_r4b_witness_run_check.py`：10 新语料累计 projection_true 恰在 R4B01 处 0→1 后恒 1）双径一致。

## 3. 8 终态证据链（诚实 open）

- **LOAD_CLASSDEREF**（三层结构证明，探针 8-11）：①实测每形状——区域 run 在类体前解析规则：模块 def 语句 [LOAD_CONST, MAKE_FUNCTION] 线性重建 → 守卫 FALSE，类语句 setup [LOAD_BUILD_CLASS, PUSH_NULL, LOAD_CLOSURE, ...] → LOAD_CLOSURE 守卫 TRUE → 首对真假即 run_resolved（rpc:1027-1028），类体 LCD 守卫评估全被 local_trace 跳过（rpc:956）；②结构性——即使无①，类体合成前导 __module__（[COPY_FREE_VARS, LOAD_NAME, STORE_NAME]）走同一线性路径自解析（probe11 store_stmt 实测），CPython 在每个类体用户语句前发 __module__/__qualname__；③实测——v2 管线隔离跑干净观测（链比较形状 3 守卫真于 line=3205，projection_true=3），但官方驱动按 pyc 先区域后 v2 单 run（rpc:1143-1168），区域解析封锁 v2。结构绑定：LOAD_CLASSDEREF 只出现在读外围函数 cell 的类体，此类体前导必在模块 def（MAKE_FUNCTION FALSE）之后——诚实 open。
- **YieldFrom**：区域管线把 inline yield-from 提升为语句（yf21：`yield from w` 提升＋`return f"{''}"` 规格清空）；v2 丢 f-string 规格（yf15: pass）——raw {'type':'YieldFrom'} 从未达 cg:2981/4742。
- **`<lambda>`**（死防御分支）：cg:1419 的 node 为 ASTFunctionDef（name 可为 '<lambda>'）；唯一 '<lambda>' 命名源 co_name（ac:1087-1089）被 ac:1017 全量先转 ASTLambda；v2 FunctionDef 生产者用真标识符。v8 成员 2012 评全假。
- **Iter·IMPOSSIBLE**：无 {'type':'Iter'} 生产者达 cg:2775（probe4：ITER CONSUME CHAIN=0，FOR_ITER 在 builder 机器内消费，从不物化为 dict）。
- **GenExpr·IMPOSSIBLE**：无 {'type':'GenExpr'} 生产者；推导式经 ac 物化为 ASTGeneratorExp/ASTListComp 等，raw dict 不达 cg。
- **Lambda**（不可观测）：全部 raw Lambda 生产者（rag:4209、v2:4998、v2:24232、ac:1077）cg 前转 ASTLambda；线性重建器为 lambda 发射 FunctionObject（v2:2789-2905）；唯一 raw-dict 进 cg 通道 `_generate_formatted_value_from_dict:4255` 只携带线性重建 dict。
- **_b113_stop_ops**：134 评全 FALSE、subjects=LOAD_FAST；comp_gen:2379 停止操作条件从不真。
- **CACHE**（死防御分支）：cfg 指令列表排除 CACHE（dis.get_instructions `show_caches=False` 永不产出 CACHE）；v2:2684 守卫 208 评全在 RESUME 成员。负见证缺失＝诚实 open（b1 降级压倒，§12「不登记」裁定维持）。

## 4. 新语料（round13_b1 10 文件，全模块根）

`r4b_extarg_flip.py`（p07j 构造）、`r4b_setupann_flip.py`、`r4b_slice_flip.py`、`r4b_invert_flip.py`、`r4b_nested_func_flip.py`、`r4b_kop_flip.py`、`r4b_pre_store_flip.py`、`r4b_truepol_flip.py`、`r4b_b68_flip.py`、`r4b_yieldfrom_flip.py`（YieldFrom 守卫热/条目）。pyc sha16：85545c0065e9b029/c71ae0dba8c6d579/3e65a84d26e075ea/fb9ef281f3bb35d4/b91ceeddde21af0f/11237b9e2e8a9deb/0b4293fc8fd8d3cf/aa3a7cd208e33e9f/bd1726de8d95d2c9/8c48d28506c022c4。确定性：构建器写 **mtime=0 确定性 pyc 头**（跨进程 sha16 稳定）；父侧 10/10 sha256 匹配构建报告＋10/10 pyc↔源语义字节码恒等（naive py_compile 嵌真实 mtime 故 sha256 异、语义同——非缺陷）。

## 5. v8 执行链与卫生

- jspace 1632 条（v7 1622＋10，全量复制＋追加），sha16 `CD7C5CF53130ECBB`；records `90D15E27568FF72A`；manifest `C0F446BAC7F6A710`；判官 `rule_proof_check/1.4.0`（与 r222 逐字节一致，零改动），207 distinct runs，runtime 官方 350.4s。
- 卫生：`parse_errors={}`、`run_failures={}`、`partial_run_failures` 3 条与 v7 **逐字一致**（n23_attr_store/m06_module_loops/m08_module_stmts——已知 legacy_v2 flaky，K 产品缺陷另轮）。

## 6. compare_b1 与见证稳定性

- `compare_b1 v7→v8`：**regressions=0、newly_proved=9、other_flips=0、run_failures 0/0、added=0、zero_regression=True**（r4-builder 与父代理重导双跑一致）。新证恰为 §1 的 1-9。
- 见证级 diff（双轮 207 条 proved 交集的 witnesses＋witness_evidence＋member_projection 逐条对比）：**零漂移**（R4a 的 4 条负见证位移本轮无同类——新语料未提供更高 rank 负评估）。EXTENDED_ARG 正负见证不变（站点主语义）；264 规则 ev/t/f/fo/reach/with_true 单调性零违例。

## 7. 门禁读数

- 264 全量：**proved 207→216（strict 209＋豁免 7，豁免集逐 id 不变）/ open 57→48**（no_occ 40、neg 1、pfas 3（`<lambda>`/Iter/_b113_stop_ops）、guard 4（GenExpr/LOAD_CLASSDEREF/Lambda/YieldFrom））；249 口径 216/33；drift 228、`rules_not_located=0` 不变。
- 判官确定性：官方↔复跑 compare_b1 0/0/0（runtime 350.4s vs 250.4s，仅时长差）；官方↔父重跑 0/0/0（301.0s）。
- 金丝雀单调安全：RETURN_VALUE/RESUME/LOAD_CONST with_true 197→207（恰＋10 新 run）、fo=0、proved 不变。
- 冻结 7 套 pytest（父代理复跑）：`2 failed, 282 passed, 2 xpassed`（B01、BOUNDARY_02）——逐字命中冻结基线。
- G4 彩排：FAIL（empty_cov 82，`mapping_or_proof_gap`）——v6→v8 恒 82（traces_v4 未动）；彩排非 G4 PASS。
- K（`ASTGeneratorV2.stack`）：v8 全量未复现（flaky 属性维持，卫生键 partial 3 与 v7 逐字一致）。

## 8. 父代理独立复核清单（全绿）

v8 三件套 sha16/全 sha256 复算；v7 三件套不变复核（`CC6E47806DEC1292` 等）；官方判官独立重跑（scratch 出口，301.0s）264/216/48 逐位一致＋同豁免 7；compare_b1 官方↔父 0/0/0；compare_b1 v7→v8 父侧重导 newly_proved=9 恰为 §1 的 1-9；父侧门禁脚本 `_r4b_parent_gates.py` **ALL PASS**（计数/开放理由精确/卫生三键/金丝雀三元组/264 规则六字段单调性零违例/207 交集见证零漂移/新证 9 逐字段 so+witnesses/EXTENDED_ARG member_projection 201/1/200/1 逐位/观测运行钉死＝R4B01/8 终态 reasons 快照逐条/manifest 344＋universe_sha256/G4 彩排不变）；语料 10 pyc sha256 全匹配＋语义恒等 10/10；冻结 pytest 复跑 30.11s 逐字命中；tools/ 与 core/ 零改动核验（git status 干净）；v7 jspace 未触碰复核（父判官复跑读官方 v7 输入）。过程勘误：中间报告「语料零 EXTENDED_ARG 指令」假设被父侧 207-pyc 全扫描证伪（§2），最终笔记/判官记录未携带该错误主张，进度文件已附父侧勘误节。

## 9. 剩余与移交

- open 48 终态结构：no_occ 40（tool-path 15＋J 形态 25）｜guard 4（GenExpr/Lambda（无生产者/ASTLambda 前置转换）、LOAD_CLASSDEREF（三层结构证明）、YieldFrom（提升＋规格丢失））｜neg 1（CACHE 死防御分支）｜pfas 3（`<lambda>`/Iter（死防御分支/无生产者）、_b113_stop_ops（停止条件不真））。**R4 批全部终态落定，无进行中项**。
- 长程：G4 traces_v5 谓词感知重放（empty_cov 82）；G1 审计（376 excluded）；G3 变异；Tasks 11/19/20/B142 变体、Task 8 终态；K（`ASTGeneratorV2.stack`）产品缺陷另轮。
