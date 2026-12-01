# REAL_PACKAGE_AUDIT_R224RECHECK — G1 376 排除项复审（r225）

- 轮次：r225（G1 gate 376-excluded re-review round）
- 规格：`.trae/specs/achieve-any-syntax-completeness`
- 仓库 HEAD：`80dc00b76d68431249bb0d3cb345c376a96d26a8`（工作树 `F:\Downloads\pythoncdc-main`）
- Python：`D:/Python/python.exe -X utf8`（3.11.7，Windows，pwsh 5.1）
- 银行（被复审对象，全程只读）：
  - `REAL_PACKAGE_AUDIT.json` — SHA256 `51f10b4acc687319876f65bcf0942755a7d786d7fbe4ed0fe1461da91dd0479f`（sha16 `51f10b4acc687319`，273927 B，8340 行）
  - `REAL_PACKAGE_AUDIT.md` — SHA256 `0af66a5b5190347e983b89e34b320ab26b693e6334498b4525c3f162d89a1e9e`
  - `judgment_space_v3m_b275.json` — SHA256 `1e5b789949c679122aa807e95340aeb7a6c59e0f187027e6c003496eaa71d6fe`（sha16 `1e5b789949c67912`，3274206 B）
  - `coverage_v3m_b275.json` — SHA256 `e8f553f57c76a5f1164b1a8922886f78e16c5c93db2697ebc76ef37e492ad750`（sha16 `e8f553f57c76a5f1`，2805168 B）
- 本轮新增交付物（均在本目录或 `test_repros/stage3_scratch/`，见 §8 清单）：
  - `REAL_PACKAGE_AUDIT_R224RECHECK.json` — SHA256 `ba856396b825d59ba0b5559272fa4f04b4b5b5cecc6d0cd84c00d5af5656e9a8`（sha16 `ba856396b825d59b`，256959 B）
  - `REAL_PACKAGE_AUDIT_R224RECHECK.md`（本报告）

**总结论（先说结论）**：376 排除项审计在本机**完整确定性复现**——确定性复跑（Run A/Run B）、探针复跑（7/7）、逐条挂账 1:1、聚合复算、覆盖率读数全部与银行一致；全部 diff 为环境派生（j3deps 目录已消失）或「无 `--run-probes` 时的确定性语义」且逐条登记在案；**closable_now = 0/376，与 r76 相比无任何变化；G1 维持 FAIL（未 PASS）**。判定空间零改动，银行文件零改动。

---

## ① 范围与结论总览

复审对象为 rr-v5r76 落账的 376 排除项审计（`REAL_PACKAGE_AUDIT.json`/`.md`）及其依赖的判定空间与覆盖率快照。复审内容：

1. 通读 `audit_real_packages.py`（SHA256 `7c8215bef51ce5e2c0483df4e16868a45cd47d9ced9364138c8c8a28d7d93394`，19333 B）与 `probe_real_package_module.py`（SHA256 `1a8fe23fcce6ae2972fefe667a8bbd2989d8435cb9590e7114d84d383fe150fe`，2847 B）——CLI 语义、`--out` 复用规则、探针子进程 sys.path 注入逻辑全量核对。
2. 确定性复跑 ×2（无 `--run-probes`：全新 `--out` 与「种子=银行副本」两种路径），对银行 JSON 逐键比较并登记全部差异。
3. 探针复跑（`--run-probes`），7 个 pyc 逐一复测并与银行探针记录比对（判定字段、`output_tail` 逐字节）。
4. 环境矩阵实测（wsl/docker/podman/j3deps/J3_DEPS/Python/site-packages git 清洁度）。
5. `TASK5_THREE_LISTS.md` rr-v5r76 挂账（L1795-1801）逐项复算 + 审计 JSON ⟷ 判定空间逐条 1:1 + 6 个专属探针 staged copy 字节同一性实测。
6. 冻结 pytest 复测（正典七套件口径）+ `tools/`、`core/` 卫生检查。

各项读数见 §②-§⑧。诚实结论见 §⑧。

## ② 环境矩阵实测 vs r76（环境差异表）

| 项 | r76（银行记录） | r225（本轮实测） | 归因 |
|---|---|---|---|
| deps | `D:\temp\opencode\j3deps` | `""`（`J3_DEPS` 环境变量为空；`Test-Path D:\temp\opencode\j3deps` = False） | j3deps 目录已消失，环境差异 |
| logbook | 1.10.1 | null | j3deps 消失；系统 Python 未装；repo `site-packages/` 内 vendor 副本（1.10.1）不进入审计进程的包元数据探测 |
| typing_extensions | 4.16.0 | 4.15.0 | j3deps 的 4.16.0 消失后回退到系统 Python 的 4.15.0；repo `site-packages/typing_extensions.py`（4.16.0，vendor）对探针子进程仍然生效 |
| tornado | 6.6 | null | 同 logbook（vendor 副本 6.6.1 在 repo site-packages，不进包元数据探测） |
| pyzmq | 27.2.0 | null | 同上（vendor dist-info 27.3.0） |
| jsonpickle | 4.1.4 | null | 同上（repo 无 vendor 副本） |
| six / pandas / numpy / pytz | 1.17.0 / 3.0.3 / 2.4.4 / 2026.2 | 1.17.0 / 3.0.3 / 2.4.4 / 2026.2 | 逐项相同 |
| Python | 3.11.7（`D:/Python/python.exe`） | 3.11.7（同一解释器） | 相同 |
| wsl | r76 收口条件记载无 Linux 运行时 | `wsl --status` exit 50（不可用） | 收口条件未解除 |
| docker / podman | —（未装） | `where.exe docker` / `where.exe podman` exit 1（不存在） | 收口条件未解除 |
| repo `site-packages/` | git 跟踪、干净 | 748 个跟踪文件、porcelain 0 行；vendor：logbook 1.10.1 / tornado 6.6.1 / pyzmq 27.3.0 / typing_extensions 4.16.0（`typing_extensions.py` + dist-info）+ IQCommon/IQData/IQEngine/fly/zmq | 与 r76 一致（git 跟踪态） |

关键点：包版本差异**不影响探针判定**——探针子进程恒定把仓库 `site-packages/` 注入 `sys.path`（`--root` 语义），被测模块的第三方依赖两轮都解析到同一 vendor 副本；§⑤ 的 7/7 判定与 `output_tail` 逐字节相等即为其行为等价的直接证据。

## ③ 7 pyc SHA256 稳定性（实测）

| pyc | 条目数 | 字节 | SHA256 | 银行⟺r225 |
|---|---|---|---|---|
| `site-packages/IQCommon/util/trade_info_utils.pyc` | 203 | 83014 | `5419f2a32c808d9bb23969dfb559e455609cd0408e6d65a0f43984cce7dc2595` | 一致 |
| `site-packages/IQEngine/plugins/plugin_system_trade/trade_live_broker.pyc` | 42 | 212327 | `34dbb235b6372e67d3098273006bb1ec1428b868252106d6faa19499c9f329d7` | 一致 |
| `site-packages/IQEngine/utils/scheduler.pyc` | 39 | 41237 | `9d6abeaad7a3e4aa517f3c7933e30523164c778cd8cff0ba2fdb62f5697db018` | 一致 |
| `site-packages/fly/data/quote_handler.pyc` | 28 | 73417 | `1bfaa1f6e75cc34e38d2558d92e0552dfaa4e94fc2aabc17a16223b0044e5aeb` | 一致 |
| `site-packages/IQEngine/plugins/plugin_system_trade/function.pyc` | 27 | 92306 | `b67c0b5dfb1e681d0999055add7b7843af6462c09c83f4eb6653e84a183f0e9b` | 一致 |
| `site-packages/IQEngine/plugins/plugin_system_simulation/live.pyc` | 25 | 21828 | `59cb762398a9ed5289dff9f5c3def994d8a1dbd80024f3119f3800a640f0ca4e` | 一致 |
| `site-packages/fly/common/aes_encrypt.pyc` | 12 | 6883 | `f8901bc60109b49bc2a27baad5a2658e94696fe99e7ed0c3488fb5b551759412` | 一致 |

7 个 p_j 等价源（`…/round9/jspace_sources/*__eqsrc.py`）SHA256 亦全部与银行一致（`dd1928cc…`、`e413aa7a…`、`6942a87d…`、`591f97c6…`、`d5a3a143…`、`d23799de…`、`3e2891d2…`）。条目数合计 203+42+39+28+27+25+12 = **376** ✓。

## ④ 确定性复跑 key-by-key 比较

**Run A（全新 `--out`，无 `--run-probes`）**——命令逐字：

```text
& D:\Python\python.exe -X utf8 .trae\specs\achieve-any-syntax-completeness\rounds\round13\jspace_v3\fresh\audit_real_packages.py --out F:\Downloads\pythoncdc-main\.trae\specs\achieve-any-syntax-completeness\rounds\round13\jspace_v3\fresh\REAL_PACKAGE_AUDIT_R224RECHECK.json
```

exit 0；stdout：`excluded=376 pyc=7 ok=0 blocked=7 module_level=10 claimed_host=9 closable=0`。
（未用默认 `--out`，银行 `REAL_PACKAGE_AUDIT.json` 全程只读、零改动。）

对银行 JSON 逐键比较（`_g1re_compare.py`，输出 `_g1re_compare_out.json`）：**36 处差异，全部登记且全部可归因**：

| 类别 | 数量 | 银行 → Run A | 归因 |
|---|---|---|---|
| `$.deps` | 1 | `"D:\temp\opencode\j3deps"` → `""` | 环境差异（§②） |
| `$.packages.{logbook,tornado,pyzmq,jsonpickle}` | 4 | 版本串 → `null` | 环境差异（§②） |
| `$.packages.typing_extensions` | 1 | `4.16.0` → `4.15.0` | 环境差异（§②） |
| `$.probes.<7 个 pyc>` | 7 | 探针记录 → `null` | 确定性语义：无 `--run-probes` 时探针块只从 `--out` 自身复用，全新文件无历史块 |
| `$.pycs[N].probe`（N=0..6） | 7 | 内嵌探针子记录 → `null` | 同上 |
| `$.summary.{pyc_ok,pyc_blocked,module_level_pyc_ok}` | 3 | `1/6/1` → `0/7/0` | 同上（无探针判定时 7 个 pyc 全按 blocked 计） |
| `$.entries[364..375].reason`（12 条 aes_encrypt 行）+ `$.module_level[9].reason` | 13 | `host_specific_call_witness_required`×11、`p_j_lacks_claimed_host`×2（entries 与 module_level 各一，同一 JS-DECORATOR-009）→ `pyc_import_blocked` | 同上（无 aes_encrypt OK 判定可用时按导入阻断归类） |

顶层键序、`readings`、`conclusion`、376 条 `entries` 的 id/pyc/form/host/depth/variant/p_j/dedicated_probe/module_level/closable_now、`module_level` 表其余字段：**全部逐键相等**。

**Run B（种子=银行副本，无 `--run-probes`）**：先把银行 JSON 字节复制为 `test_repros\stage3_scratch\_g1re_seeded_bankcopy.json`，再以同一命令 `--out` 指向该副本（复跑后 SHA256 `37837f1dd6ef59ae99c1cc4d8094c2e2db664d6195767b553bc3fa18f21432bd`）。stdout：`ok=1 blocked=6`。对银行比较：**仅 6 处差异**——`deps` + 5 个包版本（§② 环境差异）；探针块从种子文件复用，7 个探针记录、`summary`、全部 376 条 entries、`module_level`、`readings`、`conclusion` 逐键相等。

**结论**：两条路径共同证明确定性复现成立——Run A 的 30 处探针相关差异在种子路径下全部消失，剩余差异仅为环境派生元数据；判定空间（space/coverage 哈希、readings、376 条目归属与理由结构）零漂移。

## ⑤ 探针复跑结果（`--run-probes`，7/7）

命令逐字：

```text
& D:\Python\python.exe -X utf8 .trae\specs\achieve-any-syntax-completeness\rounds\round13\jspace_v3\fresh\audit_real_packages.py --run-probes --out F:\Downloads\pythoncdc-main\test_repros\stage3_scratch\_g1re_audit_rerun_probes.json
```

exit 0。7 个 pyc 逐一复测（j3deps 已消失，依赖经 `--root` 从 repo `site-packages/` 解析）：

| pyc | 银行 | r225 | 判定字段相等 | output_tail 逐字节相等 |
|---|---|---|---|---|
| trade_info_utils | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| live | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| function | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| trade_live_broker | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| scheduler | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| quote_handler | FAIL(1) ModuleNotFoundError | FAIL(1) ModuleNotFoundError | ✓ | ✓ |
| aes_encrypt | OK(0) | OK(0) | ✓ | ✓ |

唯一差异字段：探针记录中的 `command`（银行带 `--deps D:\temp\opencode\j3deps`，本轮 `J3_DEPS` 为空故无该参数）——环境派生，不影响判定。

**6 个 FAIL 的阻断导入链（全部终止于同一缺失模块）**：

- `trade_info_utils.py:51` → `IQCommon/common/__init__.py:8` → `IQCommon/common/main.py:92` → **`ModuleNotFoundError: No module named 'IQCommon.data.TickDataCache'`**
- `live.py:11` → `IQEngine/core/__init__.py:16` → `IQEngine/core/bar.py:17` → 同上
- `function.py:35` → `fly/data/__init__.py:6` → `fly/data/quote_handler.py:32` → 同上
- `trade_live_broker.py:54` → `IQCommon/common/__init__.py:8` → `IQCommon/common/main.py:92` → 同上
- `scheduler.py:17` → `IQCommon/common/__init__.py:8` → `IQCommon/common/main.py:92` → 同上
- `quote_handler.py:32` → 同上（直接）

根因与 r76 相同：`IQCommon/data/TickDataCache` 仅以 `TickDataCache.cpython-311-x86_64-linux-gnu.so`（Linux CPython 3.11 扩展）发布，Windows 的 `importlib.machinery.EXTENSION_SUFFIXES` 不含该后缀，导入必然失败。aes_encrypt OK 行：`OK fly.common.aes_encrypt globals 22`。

探针复跑产物与银行的顶层差异仅 4 键：`deps`/`packages`（§② 环境差异）+ `probes`/`pycs`（仅 `command` 字段）；`entries`（376 条 id/reason/dedicated）、`module_level`、`summary`、`readings`、`conclusion` **逐字节相等**（reason 计数恢复为 `pyc_import_blocked` 364 / `host_specific_call_witness_required` 11 / `p_j_lacks_claimed_host` 1）。

## ⑥ TASK5_THREE_LISTS 挂账核对

`TASK5_THREE_LISTS.md`（SHA256 `44ec13a8884186a9a93a86727a94d30310fa9ea9797d5d26559013a3ca021068`，224981 B）rr-v5r76 段（L1795-1801）聚合挂账逐项复算（`_g1re_three_lists_check.py`，输出 `_g1re_three_lists_out.json`）：

| 挂账声明 | 复算结果 |
|---|---|
| 376 排除 / 7 pyc | 376 / 7 ✓ |
| 6 FAIL（TickDataCache Linux .so）+ aes_encrypt OK | 6 + 1 ✓ |
| module-level 10 = 9 claimed-host（4 import + 3 decorator + 2 try）+ JS-DECORATOR-009（deco-on-class，p_j 无 claimed host） | 10 = 9 + 1 ✓（变体族逐一对上） |
| 非模块级 366 = 355（阻断 pyc 上）+ 11（aes_encrypt） | 366 = 355 + 11 ✓ |
| 364 专属探针 / 12 无专属（12 条 aes_encrypt：JS-DECORATOR-001/002/005/006/007/008/009/010/011/012/015/016） | 364 / 12 ✓（12 条 ID 逐一列出并核对） |
| closable_now 0 | 0 ✓ |
| reason 分布 364/11/1 | 364/11/1 ✓ |

**逐条 1:1**：审计 JSON `entries[]`（376 行，id 唯一）⟷ 判定空间 `status=="excluded"` 条目（376 条）——ID 集合相等；逐条核对 pyc、`pyc_sha256`（对磁盘实文件重算）、`p_j`、`p_j_sha256`（对磁盘实文件重算）、专属探针 note 标志：**376 × 6 项全一致，0 mismatch**。`module_level` 聚焦表（10 行）为 `entries[]` 子集视图，无重复计数。

**staged copy 字节同一性实测**（探针名 → staged 路径 → 源 pyc，SHA256 相等即字节相同）：

| 探针 | staged（`.trae/specs/attain-true-completeness/test_repros/…`） | 源 pyc SHA256 | 字节相同 |
|---|---|---|---|
| tiu | `round6/rec1_tiu_trade_info_utils.pyc` | `5419f2a3…dc2595` | ✓ |
| tlb（r6） | `round6/rec1_tlb_trade_live_broker.pyc` | `34dbb235…f329d7` | ✓ |
| tlb（r7） | `round7/rec1_tlb_trade_live_broker.pyc` | `34dbb235…f329d7` | ✓ |
| sched | `round6/rec1_sched_scheduler.pyc` | `9d6abeaa…db018` | ✓ |
| qh | `round6/rec1_qh_quote_handler.pyc` | `1bfaa1f6…44e5aeb` | ✓ |
| fn | `round7/rec1_fn_function.pyc` | `b67c0b5d…83f0e9b` | ✓ |
| live | `round6/rec1_live_live.pyc` | `59cb7623…40f0ca4e` | ✓ |

登记（与 r76 定性一致）：这 7 份 staged 副本与其源 pyc 字节相同，是「导入证据」的固化，不构成任何条目的调用级见证。

**文档完备性观察（如实登记，非收口机会）**：`TASK5_THREE_LISTS.md` 的 rr-v5r76 挂账为**聚合口径**（无 376 条逐条 ID 清单）；逐条明细存在于 `REAL_PACKAGE_AUDIT.json` `entries[]`（376 行）与判定空间逐条 `status=="excluded"` 登记及其 `pyc`/`pyc_sha256`/`p_j`/`p_j_sha256`/required_evidence note 字段中。本轮逐条核对已证明两处明细与聚合声明完全一致。

## ⑦ 覆盖率读数稳定性

- 判定空间：SHA256 `1e5b789949c67912…`（3274206 B）——与银行记录一致；条目重数 1556、排除 376（重数复核）。
- 覆盖率：SHA256 `e8f553f57c76a5f1…`（2805168 B）——与银行记录一致；`coverage_judge` SHA256 `dbcb1e246dd549f2c66a1d779f31eba0506f9c99364db02a679523dde84d8174`。
- readings（银行 = Run A = Run B = 探针复跑，四处逐字节相等）：`J_total` 1556、`covered_5tuple` 1180、`excluded` 376、`uncovered` 376、`semantic_failures` 0、`green` 1180、`coverage_pct` 75.83547557840618。
- 覆盖率文件 totals 重读：1556 / 1180 / 376 / 376 / 0 / 1180 / 75.83547557840618 —— 与银行 readings 相等。

## ⑧ 诚实结论

**冻结 pytest（正典七套件口径）**——命令逐字：

```text
& D:\Python\python.exe -X utf8 -m pytest -q tests/test_algorithm_correctness.py tests/test_deep_nesting_pressure.py tests/test_control_flow_completeness_matrix.py tests/test_complete_syntax_coverage.py tests/test_boundary_cases.py tests/test_core_functional.py tests/test_repo_tool_hygiene.py -p no:cacheprovider --tb=no
```

exit 1；读数逐字：**`2 failed, 282 passed, 2 xpassed in 14.40s`**；失败恰为冻结对：
1. `tests/test_algorithm_correctness.py::TestDominanceFrontierIf::test_B01_simple_if_then_else_merge`
2. `tests/test_deep_nesting_pressure.py::TestBoundaryConditions::test_BOUNDARY_02_large_function`

无漂移。

如实补记：整目录字面命令 `& D:\Python\python.exe -X utf8 -m pytest tests -q` 在本 HEAD 实测为 **22 个收集错误、exit 2**（`tests/nook/test_*.py` 导入 `tests.async_tests`，该模块从未存在于任何提交——`git log --all -- tests/async_tests` 为空；`tests/nook` 自身在 HEAD 干净入库，末次相关提交 889a0417/d4aa888f）。这是 HEAD 既有状况与本轮无关（`git status --porcelain -- tests/` = 0 行，本轮零改动），且不是冻结口径——冻结基线定义在七套件范围上（`final_state/G5_READINGS.md` §2.4(c)、`g5_rerun/G5_RERUN.md`），七套件读数与基线逐字一致。

**卫生检查**：`git status --porcelain -- tools/ core/` = **空**；`tests/` porcelain 0 行；判定空间/覆盖率/银行审计文件零改动；checklist.md L157 未触碰；无 git add/commit。

**结论**：376 排除项审计确定性复现成立，全部差异（deps、5 包版本、探针 command 字段、无探针路径的 summary/reason 语义）均为环境派生或确定性语义且逐条登记；**closable_now 仍为 0/376，无任何新可闭合条目；G1 维持 FAIL（未 PASS）**。收口条件与 r76 相同且本轮实测仍未满足：9 条模块级 claimed-host 条目（及 355 条阻断 pyc 上的宿主特定条目）需要 Linux x86_64 运行时 + 匹配的 `TickDataCache` .so + 受审计沙箱（本机 wsl/docker/podman 均不可用）；12 条 aes_encrypt 条目中 11 条需宿主特定调用见证、JS-DECORATOR-009 的 p_j 缺 claimed host 需新造专属探针。本地不具备上述条件，无法在本轮闭合任何条目。

**本轮新增文件清单（含 SHA256 前 16 位）**：

| 文件 | sha256 前 16 |
|---|---|
| `…\round13\jspace_v3\fresh\REAL_PACKAGE_AUDIT_R224RECHECK.json`（256959 B） | `ba856396b825d59b` |
| `…\round13\jspace_v3\fresh\REAL_PACKAGE_AUDIT_R224RECHECK.md`（本报告） | 见文件落成后实测（发送给父代理的终报中给出） |
| `test_repros\stage3_scratch\_g1re_compare.py` | `11ebd904fdd91733` |
| `test_repros\stage3_scratch\_g1re_compare_out.json`（780 行） | `609bb880b1f25b14` |
| `test_repros\stage3_scratch\_g1re_seeded_bankcopy.json`（Run B 种子，复跑后） | `37837f1dd6ef59ae` |
| `test_repros\stage3_scratch\_g1re_audit_rerun_probes.json` | `b23d90171c726105` |
| `test_repros\stage3_scratch\_g1re_probe_report.py` | `7c33fcd2abf60add` |
| `test_repros\stage3_scratch\_g1re_probe_report_out.json`（285 行） | `b4f4d4fc79222bba` |
| `test_repros\stage3_scratch\_g1re_env_matrix.py` | `bcb8e56393ac7abf` |
| `test_repros\stage3_scratch\_g1re_env_matrix_out.json`（224 行） | `2f410abe0cfc371f` |
| `test_repros\stage3_scratch\_g1re_three_lists_check.py` | `2d69d261c397dc56` |
| `test_repros\stage3_scratch\_g1re_three_lists_out.json`（164 行） | `360f8a4cb8dd87cd` |
| `test_repros\stage3_scratch\_g1re_proberun_payload_check.json` | `ce601466975df4d6` |
| `test_repros\stage3_scratch\_g1re_pytest_out.txt`（整目录字面命令日志） | `fd023c5a8a948164` |
| `test_repros\stage3_scratch\_g1re_pytest7_out.txt`（七套件日志） | `ae86f6b547ed319d` |

（所有 scratch 文件均在 `test_repros\stage3_scratch\`、`_g1re_` 前缀；银行与判定空间文件零改动。）
