# R4b 进度 — EXTENDED_ARG 正向见证构造成功（p07j）

时间: 2026-12-01T18:10 (+08)
作者: r4-builder
状态: **EXTENDED_ARG (RULE-9b74da19b3e2) 已翻 so — 正向见证 p07j_extarg_flip.pyc 构造完成，判官实测 projection_true=1，2 次重跑稳定。**

## 一、机制链（为什么 v6/v7 语料里 so=False）

1. **run_resolved 语义**: 判官每 run（每 pyc）内一旦守卫真+假都出现即解析，后续投影求值跳过；计数器跨语料累积。v6 实测 333 评 / 24 run，EXTENDED_ARG 从未在守真位被观测（t=181→192 全是 RESUME/NOP 等噪声指令贡献）。
2. **CPython 3.11 oparg 是 8 位**（`_Py_CODEUNIT`=uint16, op 高 8 位 / oparg 低 8 位）：**EXTENDED_ARG 前缀出现在 arg≥256**（不是 65536）。实测：`def f(a0..a299): z = 1` → `[LOAD_CONST 1, EXTENDED_ARG 1, STORE_FAST 300]`（300 个形参吃掉 varname 0..299，z=索引 300）。v6/v7 语料全部是小 pyc（索引<256），**根本没有任何 EXTENDED_ARG 指令**——这是 so=False 的第一层原因。
3. **扫描顺序**（实测判官复刻，见 _r4_diag_judge.py 日志）：
   - 模块入口块 [RESUME, ...] 会被漏斗（rag:69525）/handler(69572)/swap(77450) 扫描：RESUME(真) + 首条非噪声(假) → **立即解析** → 之后同 run 全部跳过。任何把 EXTENDED_ARG 放在函数体/循环体里且模块入口先扫的形态都在解析窗口之外。
   - **walrus-if 头块从不被 24 个锚点扫描**（p07_walrus_if / p07f / p07g / p07i 四探针验证：头块 0 评）。
   - **then 分支块是全 run 第一个被扫描的块**（p07f 实测：eval 0-2 全在 then 块上）。
   - **空 then（`pass`）+ 非 walrus 条件**会触发 rag:49274 `_generate_match` 对入口块的兜底匹配扫描（p07d/p07e 实测：RESUME(真)+LOAD_NAME(假) 提前解析）——**必须用真 then 体**。

## 二、p07j 构造（正向见证）

```python
c = 1
if (x := (c, 's0', 's1', ..., 's299')):   # 300 个不同常量引用藏在 walrus-if 头块
    y = 'zfinal'                           # 常量索引 301 ≥ 256 → EXTENDED_ARG 前缀
z = 3
```

- 源: test_repros/stage3_scratch/_r4_probe_src2/p07j_extarg_flip.py（2334 字节，构建脚本 _r4b_build_p07j.py）
- pyc: test_repros/stage3_scratch/_r4_probe_pyc2/p07j_extarg_flip.pyc（7029 字节，_r4_build_one.py 构建）
- 字节码关键段（dis 实测）:
  - 头块（不被扫描）: `[RESUME, LOAD_CONST 0, STORE_NAME 0, BUILD_LIST, LOAD_NAME 0, LIST_APPEND, ...(300 个 LOAD_CONST/LIST_APPEND), LIST_TO_TUPLE, COPY 1, STORE_NAME 1, POP_JUMP_FORWARD_IF_FALSE]`——注意 300 元组字面量被编译器展开为 BUILD_LIST+LIST_APPEND+LIST_TO_TUPLE
  - **then 块: `[EXTENDED_ARG 1, LOAD_CONST 301, STORE_NAME 2]`** ← 全 run 第一评的指令
  - 汇合块也以 EXTENDED_ARG 开头（POP_JUMP 目标位）
- **判官实测（3 次运行一致）**:
  ```
  eval 0: rag:69525@_rag_is_pure_exception_protocol_block subj='EXTENDED_ARG' -> TRUE proj=T   ★翻
  eval 1: rag:69525 subj='LOAD_CONST' -> FALSE proj=None
  projection_true total: 1
  ```
- 全 run 仅 2 评：头块 0 评（walrus 头不被扫），then 块首指令 EXTENDED_ARG 即守真+投影真，随后 LOAD_CONST 假才解析——**投影测量发生在解析窗口关闭之前**。

## 三、待办（R4b 剩余）

- [ ] EXTENDED_ARG: 语料纪律化（round13_b1/ r4b_ 前缀、双编译比对、写回读校验、跨进程 sha16）→ mini 链 → v8 官方链全流程
- [ ] LOAD_CLASSDEREF: 按主代理线索（类体前导 __name__/__qualname__ 在 agv2:1121/3205 六成员 LOAD 守卫先完成首对真假解析）→ 读锚点成员集与投影逻辑定性
- [ ] GenExpr / Lambda: 前期已锁 IMPOSSIBLE（机制链在案：GenExpr 'GenExpr' 串从未被任何生产者写成 dict type；Lambda dict-only 5 步链）→ 正式登记
- [ ] pfas 12: `<lambda>`, Iter, SETUP_ANNOTATIONS, Slice, UNARY_INVERT, YieldFrom, __NESTED_FUNC__, _b113_stop_ops, _b68_machinery, _kop_names, _TRUE_POLARITY_COND_JUMP, _pre_store_ops
- [ ] 可选: CACHE

## 四、关键文件

- _r4_diag_judge.py — 判官复刻（用法不变，恒 exit 1 属正常）
- _r4b_build_p07j.py — p07j 源生成+构建入口
- _r4b_test_8bit.py — 8 位 oparg / v11 结构验证脚本
- p07 系探针（_r4_probe_src2/ p07d..p07j）— 扫描顺序经验事实集

## 五、父代理复核勘误（lead，2026-12-02T01:45 +08）

对第 10 行「v6/v7 语料全部是小 pyc（索引<256），**根本没有任何 EXTENDED_ARG 指令**——这是 so=False 的第一层原因」的勘误：**该主张不成立**。父代理全量扫描 v8 jspace 全部 207 个 pyc（`_r4b_parent_gates.py` §7b，dis.get_instructions 递归含嵌套 code object）：v7 语料中已存在大量 EXTENDED_ARG 指令——n06_bigfunc_extended_arg.pyc 135 条、n21_guard17_operands.pyc 13、n19_spec_battery.pyc 11、n14_store_shapes.pyc 1、round3/e07 2、round4/c4_04 1、site-packages trade_live_broker 164/trade_info_utils 42/function 40/quote_handler 19/aes_encrypt 3/scheduler 2，共 12 个 pyc 594 条。v7 member_projection true=0/pyc_runs_with_true=0 证明这些指令从未在解析窗口关闭前被投影——**so=False 的真实唯一主因是本文件第 7 条 run_resolved 语义，「指令缺失」层不存在**。p07j 翻转因此并非「补上缺失指令」，而是凭扫描序构造（第 11-15 行经验事实：walrus 头块不被扫＋then 块首指令即 EXTENDED_ARG）在解析窗口内完成成员投影——判官 v8 member_projection 201/1/200/1 与观测运行钉死（R4B01＝10 个新 pyc 中唯一 EXTENDED_ARG 持有者，且 v7 true=0 ⇒ pyc_runs_with_true=1 必为新 pyc 运行）已复核确认。机制链 1（run_resolved）与 3（扫描序）及全部经验事实不变；仅「第一层原因＝指令缺失」表述作废。本勘误已并入 `ROW4_STAGE3_R4B.md` §2 与最终笔记引用。
