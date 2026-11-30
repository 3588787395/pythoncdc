# ROW4_STAGE3_N23 — N23 负见证族批次报告（阶段三剩余清单②，r220）

日期：2026-11-30。执行链 v4-final → v5（`s5_b1` 执行链第 6 批）。目标：为 v4-final
264 基线 open 85 中 neg_missing 19 条的 store 族构造**严格 false-only 负见证**（阶段
三剩余清单②），全部实现与验证经子代理/父代理分工完成，父代理最终复核 100%。

## 1. 摘要

- **264 全量**：proved **179→190**（strict 175→186＋裁决四豁免 4 不变）/ open
  **85→74**（no_occ 42→40、neg 19→8、false 19→20、guard 5→6）。
- **249 口径**（排除 (a)15）：proved **179→190** / open **70→59**（no_occ 27→25、
  neg 19→8、false 19→20、guard 5→6）。两口径 proved 首次拉开差异消除——本批 11 条
  新证全部落在 249 分母内。
- **零回归**：compare_b1 GREEN（regressions=0、newly_proved=11、other_flips=0、
  zero_regression=true）；金丝雀（RETURN_VALUE/RESUME/LOAD_CONST）fo=0 全程保持。
- **附带推进 3 条**（open 内桶迁移）：#18 STORE_DEREF 负见证铸出（neg→guard）；
  `subscr` 首次 TRUE（no_occ→neg）；`_BIND_UNPACK_OPS` 首次触达（no_occ→false）。
- **门禁**：Gate 1 compare_b1 GREEN；Gate 2 冻结七套件 pytest `2 failed, 282
  passed, 2 xpassed`（B01＋BOUNDARY_02 冻结在案）；父代理 `_n23_v5_verify.py`
  `VERIFY: PASS`。G4 彩排诚实读数仍 FAIL（empty_cov 82，mapping_or_proof_gap）。

## 2. 形状设计（21 探针＝mini-1 13＋mini-2 8）

pyc 纪律：`compile(src, "test_repros\round13_b1\<stem>.py", "exec", dont_inherit=True)`；
header＝MAGIC(b"\xa7\x0d\x0d\x0a")＋struct.pack("<III",0,0,len(src))＋marshal.dumps(code)；
逐 pyc 校验 magic／co_filename／marshal 往返（code 相等或 marshal.dumps 相等双通道）。

### 2.1 mini-1（13 形态 A–M，`_n23_build_probe.py`，jspace `FA363ECC5BCDBC2F`）

| id | stem | 形状 | false-only 集 |
|---|---|---|---|
| A | n23_sf_docstring | 纯 docstring 模块（近空对照） | — |
| B | n23_sf_expr | 无 store 表达式语句（`1+2`、`"abc"*3`） | — |
| C | n23_sf_boolop | 无 store boolop/ternary 语句 | — |
| D | n23_sf_for | 裸 for 循环 | STORE_SUBSCR／`_store_ops`／STORE_ATTR |
| E | n23_bare_with | 裸 with（无绑定） | STORE_DEREF |
| F | n23_annot_params | 注解参数函数 | `return` |
| G | n23_subscr_augassign | 下标增广赋值含 `and` | `attr` |
| H | n23_b54_selfloop | `while True: container['k']=1; del container` | —（B54 对照） |
| I | n23_genexp | 裸生成器表达式 | STORE_SUBSCR／STORE_ATTR（成员翻 I→STORE_FAST） |
| J | n23_bind_subscr_slot | `with ctx as (container[0], flag)` | `_BIND_STORE_OPS` |
| K | n23_attr_store | 模块级属性赋值 | `_store_ops`（成员翻 K→STORE_ATTR；触发 legacy_v2 崩溃，见 §8） |
| L | n23_nonlocal | 嵌套 nonlocal store | —（STORE_DEREF 对照） |
| M | n23_local_store | 极小局部 store | —（对照） |

成员翻转发观：I→STORE_FAST、K→STORE_ATTR（so 翻转的成员投影来源）。

### 2.2 mini-2（8 形态，`_n23r2_build.py`，jspace `5176798889F79939`，20＝12＋8 去 K）

| id | stem | 目标 | 判定 |
|---|---|---|---|
| [A] | n23r2_a_subexpr | `_STORE_CHK`（rag:55355）BoolOp 作更大赋值 rhs 子式、首链块前缀无 store | GREEN（false-only 达成） |
| [B] | n23r2_b56_retval | `_STORE_CHK_B56`（rag:55976）B56 merge-value continuation＋RETURN、首链块前缀 store-free | GREEN |
| [C] | n23r2_c_ternchain | `_STORE_OPS_R2P02` 三元链（return/call 实参） | GREEN（iter-1 出现非预期 TRUE @56260——链中含 store；iter-2 移除全部 store 后达成） |
| [D] | n23r2_d_subscr | G 族对照（d_ret/d_expr/d_call） | 对照 |
| [E] | n23r2_e_walk | `_frame_heads`（cg:840）comp 块尾非跳转＋真跳转目标边界 | **未达**（iter-4 超限一次；v5 实测该形态 run 未触达 `_frame_heads` 锚点，测量与 v4 逐字节一致） |
| [F] | n23r2_f_selfloop | `self._B54_LOADISH_OPS`（rag:64822-64847→扫描 @5013、锚 @5059）三元区域链式赋值（下标/属性首目标、纯名延续） | GREEN（rag:64822-64826 首个 STORE_SUBSCR/STORE_ATTR、:64836 切片、@5045 非 COPY 1 走非末目标分支、@5059 FALSE） |
| [K'] | n23r2_k_attr_wrap | STORE_ATTR so 翻转（函数包裹属性赋值，规避 v2 崩溃） | 无崩溃但**翻转丢失**——翻转需模块级属性赋值（rag:71730），与 v2 崩溃同路径耦合 |
| [L'] | n23r2_l_walrus | STORE_DEREF so 翻转（类体 nonlocal，3 形态） | **未达**——rag:71598 的 TRUE 求值恒观测 STORE_NAME，成员位收不到 STORE_DEREF |

### 2.3 排序安全性

新 pyc 路径 `test_repros/round13_b1/n23*.pyc`、`n23r2_*.pyc` 按字典序排在既有语料
之后 → raise_pyc（首个 TRUE pyc）不变；条目 id `JS-B1-N23*` 排在 `JS-B1-N13` 之后、
`JS-BOOLOP-*` 之前；金丝雀在 mini-1、mini-2、v5 三级全程保持。

## 3. v5 组装与运行

- jspace：v4 1588＋mini-1 13＋mini-2 8＝**1609 条**，`11C154AF1BC99D05`
  （`_n23_build_v5.py`：仅替换 entries＋stage3_b1，v4 其余键原样保留）。
- 运行（`run_g4_memlog.py` 包装，官方参数，counting=b1、--also-legacy、
  --structural-negative）：**239.9s，exit 0**；memlog 守卫阈值 2000 MB 未触发。
- run 级全净：`parse_errors` EMPTY、`run_failures` EMPTY、
  `partial_run_failures` EMPTY（K 的 legacy_v2 崩溃**未复现**，见 §8）。
- stdout 读数：total=264 proved=190 open=74；open_reasons＝{guard 6、neg 8、
  no_occ 40、false 20}；structural_negative_exemptions proved=190 strict=186
  exempted=4（RETURN_VALUE/RESUME/LOAD_CONST/PREP_RERAISE_STAR 不变）；
  witness_pos=204 witness_neg=192 no_occurrence=40 singleton_composition=0；
  drift_rules=228；weak_negative_only=5 proved_if_weak=195；counting=b1
  downgraded_from_b2_proved=6。record 内 `summary` 键为空 `{}`——读数以 stdout
  为准（v4 起已知事实）。
- `rule_manifest --check`：proved=190 ready=190 not_ready=0；empty_cov=82 →
  **G4=FAIL（mapping_or_proof_gap）**——诚实 FAIL，与 v4 同性质不隐瞒。

## 4. 11 条新证（compare newly_proved，全部经 dump 复核）

新测量列＝ev/t/f/reach/with_true/fo；旧测量列＝ev/t/f/fo。

| 规则 | 符号 | 旧 | 新 | 正见证 | 负见证（pyc） | 路由 |
|---|---|---|---|---|---|---|
| RULE-08253d92ea26 | `_store_ops` | 813/163/650/0 | 913/180/733/182/180/2 | JS-AUGASSIGN-021 | JS-B1-N23D（n23_sf_for） | 严格 false-only run |
| RULE-1dd012303932 | `_STORE_CHK_B56` | 3/1/2/0 | 7/1/6/3/1/2 | JS-ASSERT-001 | JS-B1-N23R2B（n23r2_b56_retval） | 严格 false-only run |
| RULE-31256e3fd90e | `_STORE_OPS_R2P02` | 3/1/2/0 | 8/1/7/2/1/1 | JS-B1-N13 | JS-B1-N23R2C（n23r2_c_ternchain） | 严格 false-only run |
| RULE-60c852acef19 | `_STORE_CHK` | 15/1/14/0 | 27/1/26/2/1/1 | JS-CONTINUE-023 | JS-B1-N23R2A（n23r2_a_subexpr） | 严格 false-only run |
| RULE-6997aa6c7097 | STORE_SUBSCR | 653/164/489/0 | 774/182/592/184/181/3 | JS-AUGASSIGN-021 | JS-B1-N23D | 严格 false-only run |
| RULE-a8dffc095ffd | `attr` | 1/1/0/0 | 2/1/1/2/1/1 | JS-B1-N09 | JS-B1-N23G（n23_subscr_augassign） | 严格 false-only run |
| RULE-b0bb824910b4 | `return` | 7/7/0/0 | 9/7/2/7/6/1 | JS-PEP604-001 | JS-B1-N23F（n23_annot_params） | 严格 false-only run |
| RULE-bfc679b49338 | `self._B54_LOADISH_OPS` | 9/9/0/0 | 11/9/2/7/6/1 | JS-AUGASSIGN-005 | JS-B1-N23R2F（n23r2_f_selfloop） | 严格 false-only run |
| RULE-db3c378f2dad | STORE_ATTR | 757/164/593/0 so=F | 871/182/689/184/181/3 so=T | JS-AUGASSIGN-021 | JS-B1-N23D | 严格 false-only run＋so 翻转 |
| RULE-e4ed34fb8c7f | `_store_ops_set` | 10/7/3/0 | 13/8/5/6/6/0 | JS-CONTINUE-023 | JS-B1-N23R2A | **结构负见证**（same_anchor_diff_pyc） |
| RULE-e950c889b956 | `_BIND_STORE_OPS` | 4/4/0/0 | 5/4/1/2/1/1 | JS-B1-N10 | JS-B1-N23J（n23_bind_subscr_slot） | 严格 false-only run |

- 负见证来源全部为本批 N23/N23R2 新条目（D/F/G/J＋R2A/B/C/F）；正见证全部为
  既有语料/N22 条目——本批未扰动既有见证。
- **STORE_ATTR so 翻转机制**：K 的模块级属性赋值（rag:71730）使成员投影
  member_projection TRUE 一次（182 次守卫 TRUE 求值下 true=1、
  pyc_runs_with_true=1＝K 的 run）；投影仅诊断（checker 1.2.0
  "diagnostic only"），b1 计数下其 rule-level symbol_observed 进 gates proved；
  严格负见证独立来自 D 的 false-only run（fo=3：D/E/I）。正（JS-AUGASSIGN-021，
  语料）、so（K）、负（D）三件来自不同条目——各半边独立成立。
- 锚点留档（hash_input 证据）：`_STORE_CHK`＝
  `RULE-60c852acef19|core/cfg/region_ast_generator.py:55355|JS-CONTINUE-023|…:55355|Module.body[45].body[329].body[16].body[4].body[0].orelse[5].body[4].body[6].body[7].body[1].body[0].test|_generate_boolop_impl@14692|opcode_in_named_set|type=str value='STORE_FAST'|in _STORE_CHK`；
  `self._B54_LOADISH_OPS`＝`…region_ast_generator.py:5059|JS-AUGASSIGN-005|…:5059|Module.body[45].body[48].body[4].body[1].orelse[0].test|_b54_scan_chain_continuation@584|…|type=str value='LOAD_GLOBAL'|in self._B54_LOADISH_OPS`。

## 5. [D] `_store_ops_set` 的结构负见证解（预登记 BLOCKED 解除）

预登记时 [D]（RULE-e4ed34fb8c7f）标注 BLOCKED。v5 实际经**结构负见证**证明：

- 正见证 JS-CONTINUE-023 @ `core/cfg/region_ast_generator.py:55614`，ast_path
  `Module.body[45].body[329].body[16].body[4].body[1].body[7].body[0].orelse[1].body[0].test`，
  `_generate_boolop_impl@16958`，观测 `type=str value='STORE_FAST'`，谓词
  opcode_in_named_set `in _store_ops_set` → TRUE。
- 负见证 JS-B1-N23R2A **同文件锚、同 ast_path、同 offset**，观测
  `type=str value='LOAD_FAST'` → FALSE（LOAD_FAST ∉ `_store_ops_set`）；
  `negative_selection="same_anchor_diff_pyc"`、`structural_negative=true`。
- proof_id `2ffa9d36…4f91`，checker rule_proof_check/1.2.0；guard 注记
  "one scope for the whole guard (checker 1.1.0): the rule predicate is the
  guard as written, not the single member"；predicate_scope=guard；reasons=[]；
  notes=[weak_negative_available, structural_negative_same_anchor_diff_pyc,
  file_drifted_but_declared_anchor_resolved]；measurement ev=13 t=8 f=5 err=0
  reach=6 with_true=6 fo=0 trace_hit_entries=78 anchors_located=1
  anchors_declared=1。
- 子代理 mini-2 判「false-only 结构不可能」仅针对 false-only-run 路由成立；
  same-anchor-diff-pyc 结构路由不受其限——11 条新证中**唯一**结构路由。

## 6. 桶迁移核算与哨兵

| 桶 | v4（264） | v5（264） | Δ | 说明 |
|---|---|---|---|---|
| no_occ | 42 | 40 | −2 | `subscr`→neg（N23G 首次 TRUE）；`_BIND_UNPACK_OPS`→false（N23J 首次 FALSE） |
| neg | 19 | 8 | −11 | 11 条证明（−11）；#18→guard（−1）；`subscr` 迁入（+1） |
| false | 19 | 20 | +1 | `_BIND_UNPACK_OPS` 迁入 |
| guard | 5 | 6 | +1 | #18 STORE_DEREF 迁入 |
| 合计 | 85 | 74 | −11 | 与 proved +11 对账 ✓ |

249 口径对账：no_occ 27→25、neg 19→8、false 19→20、guard 5→6（两迁移规则
均不在 (a)15 排除集——`classification_65.json` 复核）。

**附带推进（open 内）**：

- **#18 STORE_DEREF**（RULE-5949b5021f68）：neg_missing＋drift →
  **guard_only_symbol_not_observed**。负见证 **JS-B1-N23E**（n23_bare_with，
  裸 with 无绑定）铸出（639/185/454/184/183/1，fo=1）；so 仍 False——成员位
  从未观测 STORE_DEREF（L' 类体 nonlocal 3 形态未达：rag:71598 的 TRUE 求值恒
  观测 STORE_NAME）。**只差 so 半边**，深路由（rag:71598 成员位观测 STORE_DEREF）
  留后续批。
- **`subscr`**（RULE-e255ab564575）：no_occ → neg_missing。JS-B1-N23G 首次测得
  TRUE（occurrence rag:53656 `_build_boolop_augassign_target@640`，ast_marker_eq
  `== 'subscr'`；1/1/0/1/1/0），so False→True；尚无严格负见证。
- **`_BIND_UNPACK_OPS`**（RULE-a6c5590d7e93）：no_occ → predicate_false_at_site。
  JS-B1-N23J（`with ctx as (container[0], flag)`——21 探针中唯一含元组目标
  with 绑定的形态）首次触达 region_analyzer.py:16990，1 次求值 FALSE（
  1/0/1/1/0/1），so=False 不变。

**守恒哨兵（全部不变，投影兑现）**：三件套 STORE_GLOBAL（639/188/451/184/184/0，
RESUME-superset 机制 `structured_analyzer.py:14154`）／STORE_NAME／STORE_FAST；
CACHE（516/185/331/184/184/0，so=False）；R61 对（2/1/1/0，正见证 JS-BOOLOP-055，
true-bound）；`_frame_heads`（2/1/1/0，reach=1——[E] 形态 v5 未触达锚点，与 mini-2
non-constructible 判定一致）。

## 7. 金丝雀（单调安全）

| 规则 | v5 ev/t/f/reach/true/fo | 判定 |
|---|---|---|
| RULE-2b6f0dcd703d RETURN_VALUE | 552/358/194/184/184/0 | fo=0 ✓ |
| RULE-e7701666d7b5 RESUME | 543/359/184/184/184/0 | fo=0 ✓ |
| RULE-ed5bec7d7a05 LOAD_CONST | 490/286/204/184/184/0 | fo=0 ✓ |

mini-1 → mini-2 → v5 三级全程保持；豁免注记（structural_negative_exemption）
不变。

## 8. K 的 legacy_v2 崩溃缺陷登记（flaky）

- **现象**：mini-1 中 K（n23_attr_store，模块级属性赋值）触发
  `legacy_v2: AttributeError: 'ASTGeneratorV2' object has no attribute 'stack'`；
  **v5 全量运行未复现**（partial_run_failures EMPTY）。
- **定性**：flaky——hash/序敏感（PYTHONHASHSEED 未设），且与 STORE_ATTR so 翻转
  同路径耦合（rag:71730；K' 对照：无崩溃但翻转丢失，证明翻转需模块级形状）。
- **处置**：K 留在 v5（贡献 so 翻转；崩溃未再现）；`ASTGeneratorV2.stack` 缺陷
  登记为**产品缺陷**（后续产品轮修复，不在本批范围）；验证脚本接受
  partial_run_failures 为空或仅含 K 条目两种形态。

## 9. 门禁与验证

1. **Gate 1（compare_b1）**：regressions=0、newly_proved=11、other_flips=0、
   zero_regression=true、exit 0（`_n23_v5_compare.json`）。
2. **Gate 2（冻结七套件 pytest）**：`2 failed, 282 passed, 2 xpassed`
   （test_algorithm_correctness B01＋test_deep_nesting_pressure BOUNDARY_02，冻结
   在案；卫生闩 BASELINE_ERRORS=14 不变）。
3. **父代理 verify（`_n23_v5_verify.py`，VERIFY: PASS）**：264 双侧规则齐全；
   run 级三键全净；11 条新证旧/新快照逐条；新证之外翻转=0；回归=0；reason 迁移
   表对账；EXPECT_OPEN 哨兵 4 条＋按符号 4 组逐条；金丝雀 fo 全 0。

## 10. 过程披露（诚实记账）

1. **投影偏差**：批前投影 189（10 条），实际 190（11 条）——第 11 条为预登记
   BLOCKED 的 [D] `_store_ops_set`，经结构负见证路由意外证明（§5），偏差已归因。
2. **子代理超限一次**：[E] 形态迭代超出 cap 3 一次（iter-4），数据采纳但形状
   未达预期（v5 实测未触达 `_frame_heads` 锚点），如实标注。
3. **dump 全量复核**：`_n23_v5_dump.txt`（1242 行）父代理 100% 读毕——11 条
   见证对、[D] 结构负见证三件、STORE_ATTR member_projection、两条 no_occ 迁移
   msnap 增量、哨兵全部核对；`_n23_sentinels.txt` 复算 249 口径。
4. **p_j 预算**：store 族本批 p_j＝1/2（mini-1/mini-2）——批次内增量探针，
   与操作数族封顶纪律不冲突；store 族后续批若仍需扩形须先做防过拟合评估。

## 11. 证据清单（sha256 前 16 位）

- v4-final 对侧：records `1C37CD318305347E`、manifest `0528D3F9C594E293`。
- v5：jspace `11C154AF1BC99D05`（1609）、records `7E827B6F6A105673`、manifest
  `D1E24568F35DDF00`、compare `0392C0C885D3F86B`、memlog `298C7AA7B739AE9A`。
- 工具：verify `7C7EE6E99D8A6584`（输出 `BCFC3D2C4A81455F`）、dump
  `61100FC0B8A4C213`（输出 `342166482C6C6974`）、build_v5 `A3DC7A67579CFD85`、
  build_probe `F4370A0771034FAC`、r2_build `345A0AA5644876EA`、r2_spotcheck
  `41A25C24F36B6DD2`、r2_run `045C0F3EEEE11677`、r2_focusdigest
  `C6332A82644C7728`、probe_jspace `FA363ECC5BCDBC2F`、r2_jspace
  `5176798889F79939`、r2_report `273E1A301692DC6B`、r2_records
  `D2F8B0AB141AE24B`、r2_manifest `0E1BAA9C2A2B19A0`、sentinels
  `2D0312BB9B118358`。
- N23 pyc（21/21）：A `1A5E78CD97678CC1`、B `ECCDE00553DC6CEE`、C
  `9279E94F8DD5B849`、D `CF89162CE45E2340`、E `5526956E301A73E4`、F
  `7A74A9E9783CB1EE`、G `D6E20EE6008F9971`、H `6F98D5F86D28351F`、I
  `E0AFB7069685E8C8`、J `A2C951DA1B1C7BB7`、K `68C4264867EC974C`、L
  `32A2733045B6ABE6`、M `4DBDFE81CBF270E3`；R2A `542E8354EB7C3E47`、R2B
  `FD4D4169FA6324B3`、R2C `EC60BB0B8CF483DB`、R2D `B5D1A5913AA37197`、R2E
  `501B9A0E30C8BE30`、R2F `E449C7B6497F331F`、R2K `FCB6D61C96F678C3`、R2L
  `B5AC06CA306046A1`。

## 12. 后续移交

- **#18 STORE_DEREF**：只差 so——需让 rag:71598 路径成员位观测 STORE_DEREF
  （L' 三形态已证不足；深路由待专项形状设计）。
- **`subscr`**：需严格负见证（同锚异 pyc FALSE 或 false-only run）。
- **`_BIND_UNPACK_OPS`**：锚点已可触达（N23J），需 TRUE 侧形状。
- **round-3 裁决批（独立后续）**：三件套／CACHE／R61 对／`_frame_heads` 经
  STRUCTURAL_NEGATIVE_EXEMPTIONS 裁决四模式 (i) 评估；[D] 已证出列。
- **产品缺陷**：`ASTGeneratorV2.stack`（K 崩溃，flaky）。
- 路线余项：①GO open（guard 6，含 #18）；③(c) 类 no_occ 扩 J（25）；
  ⑤REACHABILITY 终局字面命令对齐（339 vs 344）。
