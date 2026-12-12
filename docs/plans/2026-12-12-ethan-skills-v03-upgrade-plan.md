# `ethan-diagnose` + `ethan-audit` 完整优化与重构执行方案

> **制定日期**：2026-12-12  
> **制定依据**：整合两轮独立只读审查（全量缺陷盲审 45/45 文件 + 四维架构效能咨询）、源码复核与 demo 实测数据。  
> **适用范围**：`skills/ethan-audit`（当前 v0.2.0）、`skills/ethan-diagnose`（当前 v0.2.1）、`skills/ask-ethan`。  
> **硬约束**：纯 Python 3.11+ 标准库（仅 `.parquet` 按需延迟导入 `pyarrow`）、两套 Skill 保持独立软链可运行、不合成单一总分/星级、严格 fail-closed。

---

## 一、核心诊断与重构目标

1. **正确性与因果漏洞仍在主路径上**：
   - `ethan-audit`（15 项 P0）：DSR 在 $N_{\mathrm{eff}}\to 1^+$ 反向奖励、Hansen HAC 截断漏环形尾项、White RC 错误复用 SPA 零方差过滤、双表配对并集补零、显式权益列静默回退、重复 `trial_cols`/重复表头/布尔值漏洞、L2 切分点缺口顺延、L3/L4/L5/L6 缺关键检验仍放行 `clear`、L6 `1.9x` 盖掉真实 `2.0x` 等。
   - `ethan-diagnose`（18 项 P0）：显式列映射静默失效、时间戳精度与无时区默认 UTC 破坏严格因果、M0b 缺逐笔会计守恒与部分金额误展、M0c top-16 裁边破坏最大匹配却标 `exact_mcmf`、价格窗口缺内部断档检测与非整根污染、演示 CSV 存在 `close > high` 非法 K 线、M1 过首盈大亏误归摩擦、M2 删失前候选笔数算门槛、M3 未触价止损计入扫损与重复 buffer 救回率超 100%、M4 重叠持仓未来标签泄漏与全亏误否决冷静期、M5 缺列报 `clear`、M6 合法 10 笔配置 `IndexError` 崩溃与 `noise_feature` 误入复现线索等。
2. **统计裁决过于积极**：把描述性观察直接包装为策略否决/仓位指令（`cooldown_likely_harmful`、`near_noise_ceiling`、`replicated_same_sign`）。
3. **计算热点与模块冗余并存**：`diagnose` 存在 $O(LR)$ 对账笛卡尔积、亿级区间切片扫描与多份全表内存对象；`audit` 默认两套 Jacobi 全谱分解且 HAC 为 $O(TH)$；两套顶层同名 `io_formats.py`/`io_loaders.py` 注入 `sys.path`，同进程联合跑 `pytest` 直接 `ImportError`。
4. **Agent Token 成本偏高**：常规调用需读长 `SKILL.md` + 示例 TOML + 表头、手写长配置、面对 30–53 KB JSON（含每次重复 ~7.6 KB 的静态定义正文），跨 Skill 交接契约停留在文档层。

### 量化验收目标（v0.2 → v0.3）

| 维度 | 当前基线 | v0.3 验收目标 |
| :--- | :--- | :--- |
| **正确性与误报** | 33 项 P0；demo `noise_feature` 误入复现 | 33 项 P0 全配独立回归测试转绿；5% 零假设 Monte Carlo 1,000 次单侧 95% 上界 $\le 7.5\%$ |
| **联合测试与隔离** | 同进程联合 `pytest` 导入冲突 | 同进程任意导入顺序 100% 通过；单 Skill 独立复制/软链/任意 CWD 可运行 |
| **核心计算效率** | M0c $O(LR)$；HAC $O(TH)$ 截断漏项；K 线多份驻留 | M0c 稀疏候选 $\ge 20\times$；HAC 精确 $O(T)$ 递推 $\ge 10\times$（相对误差 $<10^{-12}$）；长视野窗口 $\ge 5\times$；大表峰值内存 $\le 60\%$ |
| **结构精简度** | 23 文件 ~8,746 行 | 核心代码收拢至 ~7,000–7,700 行（删重复定义/双套渲染/冗余抽象，不靠压密代码） |
| **Agent Token 成本** | 常规 3.5k–9.2k tokens（读 JSON 13k–26k），5–8 轮调用 | 必读 1 份 35–45 行薄 `SKILL.md`；已知口径 $\le 2$ 次调用；`brief.json` 中位 $\le 800$ / P95 $\le 1,200$ tokens；总成本降耗 $\ge 60\%$ |

---

## 二、四维优化设计摘要

1. **效率更高**：
   - `inspect` 探查（输出 `required_answers` + 带 `unresolved` 锁不可误执行的草稿）+ 零 TOML 严格直跑模式（汇聚到唯一 `resolve_config() -> validate_config()`）。
   - 四项“修 Bug + 提速”合一改动：**Hansen HAC $O(T)$ 精确环形递推**（已与 $O(T^2)$ oracle 数值验证相对误差 $2.1\times 10^{-16}$）、**M0c 分桶 + `bisect` 时间索引**、**统一 `BarIndex`（分块极值 + 内部缺口前缀计数 + 列数组）**、**SPA 按列流式累计 & 取消默认 Jacobi 全谱分解**。
2. **测得更准**：
   - 冻结三正交裁决维度：`signal`（`supports | contradicts | inconclusive | null`）、`coverage`（`full | partial | unavailable` + 分子/分母/单位）、`evidence`（`none | descriptive | exploratory | confirmatory`）+ 稳定枚举 `reason_codes`。
   - 外部 CLI 兼容（保留脚本名与 `--config`/`--json`/`--markdown`/`--embed`），内部直接清退误导判词（删除 `cooldown_likely_harmful`、`near_noise_ceiling`，`replicated_same_sign` 改名 `direction_consistent` 且不授予复现）。
   - L4 引入联合经验零分布候选 maxT 校正与 Sharpe 影响函数 + HAC 稳健标准误；M6 建立发现→验证三层证据 + 时间块不确定性 + Holm/FDR 校正；M4 改为入场/离场事件流。
3. **结构更简单**：
   - 包命名空间隔离：`skills/ethan-audit/scripts/ethan_audit/` 与 `skills/ethan-diagnose/scripts/ethan_diagnose/`。
   - 仓库开发态极薄同源副本：`tools/skill_core/{records.py, contract.py}` + `tools/sync_skill_core.py --check`，运行时零跨目录依赖。
   - 合并冗余模块、外置静态定义至 `references/metrics.json`、合并中英文共享事实视图、精简最小示例至 6–12 行。
4. **Agent Token 更少**：
   - 三层产物：`brief.json`（默认 stdout，按错误码分组防静默丢异常）、`report.json`/`report.md`/`handoff.json`/`provenance.json`/`resolved-config.json`、`details/<module>.json`；新增免重跑 `show` / `explain`；薄 `SKILL.md` 35–45 行。

---

## 三、分阶段执行路线图

- **Phase 0（基线与反例测试）**：固化全部 P0 确定性复现用例、修复 `generate_demo_data.py` 非法 OHLC 与细粒度→anchor 一致性并补实盘配对演示数据、建立规模化 benchmark 生成脚本。
- **Phase 1（命名空间隔离 + 全量 P0 修复，v0.2.x）**：迁移至 `ethan_audit/` 与 `ethan_diagnose/`、落地 `tools/skill_core/records.py` + `sync_skill_core.py --check`、修复全部 15+18 项 P0（含 $O(T)$ 精确 HAC、M0c 二分索引与精确 MCMF 声明、统一 `BarIndex`、撤销 M6 弱复现与 M4 冷静期否决、品牌名统一），验收同进程联合测试、无 `pyarrow` 与独立复制运行全绿。
- **Phase 2（冻结 v2 契约与血缘，v0.3.0-alpha.1）**：统一 `schema_version=2`、三维状态、`provenance`/`handoff`/`resolved-config`、外置 `references/metrics.json`、统一中英文事实视图渲染与原子写盘。
- **Phase 3（剩余等价性能优化，v0.3.0-alpha.2）**：补齐流式列式加载、SPA 按列累计、取消默认 Jacobi 谱分解、CSCV 组合预算，在 8 组 benchmark 上分别验证等价计算提速与默认 profile 缩减提速。
- **Phase 4（统计升级与 Monte Carlo 校准，v0.3.0-beta.1）**：L4 联合 maxT + Sharpe 影响函数 HAC + 累计试错入判；M6 三层复验与时间块 CI + Holm/FDR；M4 精确小样本游程；M7 因果波动率桶与 `period_basis`；建立 `tests/calibration/` 12 类合成校准测试。
- **Phase 5（Agent 入口与正式交付，v0.3.0）**：`inspect` / 零 TOML `run` / `show` / `explain`、`brief.json` 三层产物、薄 `SKILL.md` 与 `ask-ethan` 同步、12 个端到端 Agent Token 评测任务验收。
- **Phase 6（暂缓，v0.4 按需评估）**：`batch`、跨进程内容寻址缓存、M6 分桶非单调挑战模型、多进程并行、HTML 视觉模板改造。
