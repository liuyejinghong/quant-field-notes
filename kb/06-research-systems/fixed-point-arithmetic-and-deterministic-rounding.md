---
id: sys-fixed-point-arithmetic-and-deterministic-rounding
title: "定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账"
domain: 06-research-systems
subdomain: numerical-kernel
kind: architecture
markets: [crypto-perp, crypto-spot, futures, equities, defi]
tags: [fixed-point, float64, decimal, overflow, bankers-rounding, deterministic, rounding-variance, ingestion]
evidence: practitioner
sources:
  - "IEEE Std 754-2019, Standard for Floating-Point Arithmetic, https://standards.ieee.org/standard/754-2019.html"
  - "David Goldberg (1991), What Every Computer Scientist Should Know About Floating-Point Arithmetic, ACM Computing Surveys 23(1):5-48, https://perso.ens-lyon.fr/jean-michel.muller/goldberg.pdf"
  - "FIX Simple Binary Encoding v2.0 RC1, 02FieldEncoding.md (decimal / decimal64 / decimal32), https://github.com/FIXTradingCommunity/fix-simple-binary-encoding/blob/master/v2-0-RC1/doc/02FieldEncoding.md"
  - "nautechsystems/nautilus_trader (LGPL-3.0), crates/model/src/types/fixed.rs & price.rs：HIGH_PRECISION_MODE、FIXED_PRECISION=9/16、defi WEI_PRECISION、PRICE_UNDEF/PRICE_ERROR、bankers_round、mantissa_exponent_to_fixed_i128"
  - "paupino/rust-decimal (MIT), src/decimal.rs：96-bit mantissa、MAX=2^96-1、scale 0..=28、RoundingStrategy"
  - "Python Documentation, decimal 模块（ROUND_HALF_EVEN 默认）, https://docs.python.org/3/library/decimal.html"
  - "Java Documentation, java.math.RoundingMode, https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/RoundingMode.html"
  - "Binance Spot API Symbol Filters（PRICE_FILTER / LOT_SIZE 取模校验）, https://developers.binance.com/en/docs/products/spot/filters"
  - "Modern Treasury (2026), Why Sub-Account Reconciliation Breaks（suspense 余额持续增长即系统性 bug 信号）, https://www.moderntreasury.com/journal/why-sub-account-reconciliation-breaks-at-100-accounts-and-how-to-design-it-so-it-doesn-t"
updated: 2026-12-13
summary: "交易数值层的正确性不靠“小心处理浮点”，而靠三条结构约束：金额只走整数或十进制定点、乘除先加宽再回缩、每次取整的残差进独立方差科目。"
---

# 定点算术与确定性舍入：float64 失效、加宽溢出证明与 RoundingVariance 记账

> **核心判断**：`float64` 不是"精度不够"，而是**语义不对**：它连 0.1 这种十进制数都无法精确表示，因此所有"价格/数量必须落在 tick 的整数倍上""平仓后数量必须恰好等于 0""分录借贷必须零和"这类精确性断言，在 `float64` 上都不是可靠性问题而是概率问题。可审计的数值层只有一种结构：金额用整数或十进制定点表示，乘法先加宽到更宽位宽再回缩，每次取整的残差显式记账。

---

## 1. `binary64` 在生产系统中的五种失效机制

IEEE 754-2019 的 `binary64` 是 2 进制浮点（53 位有效位），它对 2 的幂次分数精确，对十进制分数不精确。以下五种失效都在真实链路上可复现，且**都有确定的数学原因**，不是"偶尔的浮点误差"。

### 1.1 十进制不可表示踩碎交易所过滤器

`0.1 + 0.2 = 0.30000000000000004`。这不是误差积累，而是单次加法的正确 IEEE 结果。当交易所过滤器要求

$$\texttt{(price - minPrice)} \bmod \texttt{tickSize} = 0,\qquad \texttt{(qty - minQty)} \bmod \texttt{stepSize} = 0$$

浮点价格上的取模会留下 ULP 量级的残差（随数值量级放大，例如 $0.3$ 附近约 $10^{-17}$、$60{,}000$ 附近约 $7.3 \times 10^{-12}$），于是“看起来完全合法”的 tick 被本地判为非法，或者更糟：本地校验通过、交易所拒单。Binance 的 `PRICE_FILTER` / `LOT_SIZE` 正是按上述取模语义定义，这意味着**本地必须用定点整数复现交易所的整数取模**，而不是“用浮点算完再格式化”。

### 1.2 累加尘埃让状态机无法归零

十次累加 0.1 得到 `0.9999999999999999`，与 1 的差为 `1.1102230246251565e-16`。于是：

- `qty == 0` 的平仓判定永远不成立，幽灵仓位留在内存与账本里；
- 持仓状态机（见 [实时 PnL 状态机](../05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md)）在“应当恰好平仓归零”的路径上多出一个 `1e-16` 的残仓，导致全平/翻仓分支判断错乱；
- 一致性校验 `sum(position) == sum(fills_delta)` 在长会话中逐渐失效。

这条最危险的地方在于**它只在长时运行后出现**，回测与单元测试常常覆盖不到。

### 1.3 大数相消吞噬有效位

`(1e9 + 1e-6) - 1e9` 在 `binary64` 上得到 `9.5367431640625e-07`，相对误差约 4.6%。原因是 $10^9$ 附近的 ULP 已达 $1.19 \times 10^{-7}$，加法把 $10^{-6}$ 量化到最近的可表示点。交易系统里的等价形态是"大额总资产减去大额总负债求净值"、"含抵押品的总额减去抵押品"——差额本身很小，但它承载了全部信息量。

### 1.4 非结合性与 FMA / 快速数学破坏位级重放

`(0.1 + 0.2) + 0.3 = 0.6000000000000001`，而 `0.1 + (0.2 + 0.3) = 0.6`。同一笔账，换个求和顺序就换个结果。再叠加 `-ffast-math`（允许重排、融合、假设无 NaN/Inf）或平台差异化的 FMA（`a*b+c` 单次舍入而非两次），同一份 tick 数据在不同编译产物上会产出**不同却都合法**的 PnL。对需要事后重放事故的系统，这是致命的：你无法证明"重放结果 = 当时结果"。

### 1.5 除法与按比例分摊破坏零和守恒

手续费按比例分摊、成本按数量比例释放、多币种换算，全都含除法。两次独立取整的和不等于总和的取整：

$$\operatorname{round}(a) + \operatorname{round}(b) \neq \operatorname{round}(a + b)$$

在双分录账本里这直接表现为"借贷差 1 个最小单位"。复式记账要求逐币种借贷严格相等（见 [事件溯源复式记账交易账本](../06-research-systems/event-sourced-double-entry-trading-ledger.md)），所以按比例分摊必须用**补数法**（一侧取整、另一侧取差）或把差额显式记入残差科目——绝不能让守恒断言"差不多通过"。

---

## 2. 三种数值表示的架构定位

| 维度 | 定标整数定点 | 十进制库 | `float64` |
|---|---|---|---|
| 表示 | 整数 + 固定标度 $S$，值 $= \text{raw} / S$ | 整数尾数 + 变标度 | 二进制浮点，53 位有效位 |
| 交易线格式 | FIX SBE `decimal`（9 字节：`int64` 尾数 + `int8` 指数）、`decimal64`、`decimal32` | 字符串 / 二进制编码 | 交易所 JSON 里的裸数字 |
| 典型实现 | NautilusTrader `FIXED_PRECISION=9`（`i64`）/ `high-precision` 16（`i128`）/ `defi` 18 dp；TigerBeetle `u128` | `rust_decimal`（16 字节、96 位尾数，`MAX` $= 2^{96}-1 \approx 7.9228 \times 10^{28}$，scale `0..=28`）、Python `decimal.Decimal`、Java `BigDecimal` | 任意 |
| 加法成本 | 单条 ALU 指令（`i64`），零堆分配 | 软件多字运算（`rust_decimal` 为 16 字节栈上 `Copy` 结构；Python `Decimal`/Java `BigDecimal` 涉及堆对象分配） | 硬件指令 |
| 乘法成本 | 需加宽（`i64*i64 -> i128`）后回缩 | 多字乘法 + 标度归一 | 硬件指令 |
| 溢出 | 必须显式检查（`i64` 约 $9.22 \times 10^{18}$） | 尾数上限 + 标度溢出降级 | 饱和到 Inf |
| 可重放性 | 位级确定 | 位级确定（同实现同版本） | 受编译选项/平台影响 |
| 合适位置 | 撮合、风控、账本、PnL | 报表、对账、慢路径计价 | 研究、回测特征、ML |

一句话定位：**`float64` 属于研究沙盒的边界内侧**，跨过边界进入账本或撮合即失效。十进制库适合"低频但要精确、且需要可变标度"的场景（对账、报表、发票式金额），整数定点适合"高频且要求位级确定"的场景。二者的共同点是都**禁止 `float` 中转**，区别只在标度是否可变。

---

## 3. 乘法溢出证明与加宽规则

### 3.1 `int64` 乘法定点法的溢出边界

`int64` 上界 $2^{63} - 1 \approx 9.223 \times 10^{18}$。取标度 $S = 10^9$（NautilusTrader 默认 `FIXED_PRECISION=9`），价格 $P = 100{,}000$：

$$P_{\text{raw}} = P \cdot S = 100{,}000 \times 10^9 = 10^{14},\quad Q_{\text{raw}} = 0.0001 \times 10^9 = 10^{5}$$

$$P_{\text{raw}} \cdot Q_{\text{raw}} = 10^{14} \times 10^{5} = 10^{19} > 9.223 \times 10^{18}$$

即一张名义金额仅 10 美元的 0.0001 BTC 订单，用 `i64` 直接算 $P_{\text{raw}} \times Q_{\text{raw}}$ 就溢出。C/C++ 中有符号溢出是未定义行为（优化器可任意重排），Rust release 构建默认回绕成错误的正负号——两种结果都比"报错"糟糕得多，因为它们产出**看起来合理的错误金额**。

### 3.2 加宽到 `int128` 的正确写法

$$\text{notional}_{\text{raw}} = \frac{\text{i128}(P_{\text{raw}}) \times \text{i128}(Q_{\text{raw}})}{S}$$

`int128` 上界 $2^{127} - 1 \approx 1.7014 \times 10^{38}$，对 $S = 10^9$ 的加宽绰绰有余（$10^{19}$ 距上界还有 19 个数量级）。注意除法必须在乘法**之后**，且中间结果必须真的用 128 位类型：先除后乘会丢精度（$\lfloor P/S \rfloor$ 直接把价格打回整数），用 `f64` 中转则前功尽弃。

### 3.3 高精度与 `wei` 标度下的二次溢出

标度上升会把 128 位的余量吃光。$S = 10^{16}$（`high-precision`）：

$$P_{\text{raw}} = 100{,}000 \times 10^{16} = 10^{21},\quad Q_{\text{raw}} = 100 \times 10^{16} = 10^{18}$$

$$P_{\text{raw}} \cdot Q_{\text{raw}} = 10^{39} > 1.7014 \times 10^{38}$$

即使是"名义 1,000 万"的普通订单也溢出了 `int128`。同类更极端的是 ERC-20 `wei`（$S = 10^{18}$）：价格 $100{,}000$ 得 $P_{\text{raw}} = 10^{23}$，数量 $10^{13}$ wei（即 $10^{-5}$ token）得乘积 $10^{36}$，只剩约 $1.7 \times 10^{2}$ 倍余量（仅约 2 个数量级余量，名义稍大即越界）。

结论是分层的：

| 标度 | 安全乘加位宽 | 备注 |
|---|---|---|
| $10^{9}$（默认） | `i64 -> i128` 加宽 | 常规交易量足够，务必加宽 |
| $10^{16}$（高精度） | 需 `i128` 内部再拆或 `U256` | 单次乘法定点法已不够 |
| $10^{18}$（`wei`） | 必须 `U256` `mulDiv`（先乘后除，带溢出检查） | 链上生态标准形态 |

`mulDiv` 的核心是“把 $a \times b / c$ 当作一个不可拆的原子运算”，对两个 `U256` 操作数保留 512 位中间乘积并做 512 位带余除法再回缩至 `U256`，从而同时避免“先除后乘”的精度损失与中间乘积溢出。

### 3.4 摄入解析不变量：禁止 `float` 中转

最隐蔽的溢出与精度损失都不在算术里，而在**解析**阶段：

```python
# 反模式：先经 binary64 中转，再转精确类型或截断为整数
value = Decimal(float("0.1"))   # 0.1000000000000000055511151231257827021181583404541015625
bad   = Decimal(str(0.1 + 0.2)) # "0.30000000000000004"（先算后转字符串同样已被污染）
raw   = int(0.29 * 100)         # 28.999999999999996 -> 28，少一个 tick
```

`0.29 * 100` 在 `binary64` 上等于 `28.999999999999996`，`int()` 截断得 28。NautilusTrader 的源码文档明确记录了早期 V2 wrangler 用 `int(value * FIXED_SCALAR)` 引入同类浮点误差、并在后续改为纯整数换算的修复。同类反模式还包括 `Decimal(float)`（把已污染的二进制值精确展开成 55 位十进制小数并固化入账）与“JSON 先反序列化为 `float64` 做算术再转字符串/decimal 列”。

正确路径是把十进制文本或 `(mantissa, exponent)` 整数对直接换算成目标标度 $10^{S_{\text{exp}}}$ 下的定点整数：设指数差 $d = \text{exponent} + S_{\text{exp}}$，当 $d \ge 0$ 时执行带溢出检查的纯整数乘法 $\text{mantissa} \times 10^{d}$；当 $d < 0$ 时截除多余 $-d$ 位并执行整数银行家舍入：

$$\text{raw} = \begin{cases} \text{mantissa} \times 10^{d}, & d \ge 0 \\ \operatorname{bankers\_round}(\text{mantissa},\ -d), & d < 0 \end{cases}$$

全程整数乘除，中途不出现任何浮点类型；`mantissa_exponent_to_fixed_i128` 与 `bankers_round` 就是这一形态的实现（用 `checked_mul` 在溢出时显式失败，而不是回绕）。配套的哨兵值也要显式：`PRICE_UNDEF` / `PRICE_ERROR` 用 `PriceRaw::MAX` / `MIN` 表示“无价”与“错价”，避免用 `0` 或 `NaN` 兼职。

---

## 4. 上下文相关的确定性舍入矩阵

"用哪种舍入"不是全局配置，而是**每个工作流的语义决定的**。同一系统里同时存在多种舍入模式是正确的，前提是每种都有书面理由且被测试固定。

| 工作流 | 舍入模式 | 理由 | 数值校验（tick / step / 精度） |
|---|---|---|---|
| 会计聚合、PnL 汇总、报表合计 | `HALF_EVEN`（banker's） | 无系统性偏置：0.5 交替向上/向下，长期漂移期望为 0 | 0.125 与 0.135 各舍到 0.12 与 0.14（末位偶数方向） |
| 对手方对账单核对 | 由对手方合约规定（常见为 `HALF_UP` 或 `HALF_EVEN`） | 与对手方规则不一致就永远差 1 个最小单位 | 复制对手方规则后再比对，而非“更精确地”重算 |
| 买方向限价（Bid Limit） | `FLOOR`（向 $-\infty$） | 约束是 $p \le p_{\text{limit}}$，向下取整恒满足且不超付 | limit 100.126、tick 0.01 → 100.12 |
| 卖方向限价（Ask Limit） | `CEILING`（向 $+\infty$） | 约束是 $p \ge p_{\text{limit}}$，向上取整恒满足且不贱卖 | limit 100.121、tick 0.01 → 100.13 |
| 下单数量 | `DOWN`（向 0 截断） | 绝不超出请求量；`UP` 会造成超买/超卖与风控穿透 | 0.123456789、step 0.001 → 0.123 |
| 预估保证金 / 预估费用 | `UP` / `CEILING` | 保守估计；低估保证金会导致事后强平 | 1,000.001 → 1,001 |
| 手续费按比例分摊 | 一侧 `round`、另一侧取补数 | 保证两条腿之和等于总额（见第 1.5 节） | `Fee=5.00`、比例 $2/3$ → 3.33 + 1.67 = 5.00 |

**有符号价格的陷阱**：`FLOOR` 与 `DOWN` 在正数上相同、在负数上不同。`FLOOR(-1.234) = -1.24`，`DOWN(-1.234) = -1.23`。基差、跨期价差、期货负价格、资金费率为负的场景里，选错一个就系统性多付或少收一个 tick。规则是：**先写出约束方向，再选舍入模式**——执行约束用 `FLOOR`/`CEILING`（对全体实数成立），"不超过请求量"用 `DOWN`（对全体实数成立），只有"四舍五入到最近"才涉及 `HALF_*` 之争。

---

## 5. `RoundingVariance` 吸收协议与漂移告警

无论舍入规则多正确，只要存在除法与取整，残差就会产生。正确做法不是消除残差，而是**让它必须落地**：

1. 每笔涉及取整的经济事件，理论精确值（高精度中间量）与实记账面值之差记为 $\varepsilon$；
2. $\varepsilon$ 全额记入 `5040 Expense:RoundingVariance`（正负残差均归口至这一唯一专用科目，避免散落到多处或被手工冲抵）；
3. 账本层面的守恒断言仍然严格成立——残差走科目，不走“容差”；
4. 按日/按账户监控 `5040` 的**累计借/贷发生额净流向**（而不是定期核销清零后的时点余额），做**单调性检查**：持续单向增长不是随机噪声，而是系统性 bug 的早期信号（同一判断在子账户对账的悬疑余额上成立：Modern Treasury 实务指出稳定增长的 suspense 账是设计缺陷的症状而非无害尘埃）；
5. 阈值告警：单笔残差超过 1 个最小单位、或日累计超过名义额的若干 bps，直接阻断而非仅记录；
6. 定期把 `5040` 余额核销（结转费用/收入）并留存凭证，避免该科目变成第二个"什么都往里塞"的垃圾桶。

| 残差来源 | 是否该进 5040 | 说明 |
|---|---|---|
| 数量/金额除以 step 或 tick | 是 | 典型取整残差 |
| 手续费按比例拆腿 | 否（若用补数法） | 补数法本身零残差；独立取整才进 5040 |
| 汇率折算到最小货币单位 | 是 | 小额货币（如 JPY 整数元）尤其明显 |
| 跨币种兑换的汇率差 | 否 | 属于汇兑损益（权益/收入），不是取整方差 |
| 对账差异 / 未匹配项 | 否 | 属于悬疑账（suspense），与取整方差必须分科目 |

---

## 6. 数值边界

```mermaid
flowchart TD
    A["Wire / JSON Decimal String"] --> B["Strict Parser (mantissa, exponent) -> integer"]
    B --> C{"Fixed-Point Core (widened i128 / U256 mulDiv)"}
    C --> D["Directional Execution Rounding (FLOOR / CEILING / DOWN)"]
    C --> E["Double-Entry Ledger + 5040 RoundingVariance"]
    D --> F["Venue Order (tick / step compliant integer)"]
    E --> G["Deterministic Replay + EOD Snapshot"]
    H["float64 Research Sandbox (features / ML / backtest)"] -. "never crosses inward except as decimal string" .-> B
```

边界只有一条：**`float64` 只能往内送字符串，不能往里送浮点值**。研究侧用 `float64` 算因子完全合理，但它的输出必须以十进制文本或整数最小单位的形式穿越边界，由严格解析器重新构造定点值。任何"内部的 `float64` 对象"出现在账本、撮合、风控路径上，都是设计缺陷而非优化。

---

## 7. 失效边界与误区

| 误区 | 为什么诱人 | 实际后果 |
|---|---|---|
| "用 `float64` 但只在输出时格式化" | 改动最小 | 内部比较、取模、归零判定全部已错，格式化只是掩盖 |
| "统一用 `HALF_UP` 最直观" | 符合人类直觉 | 大量 .5 边界上产生单向漂移，聚合量越大偏差越系统性 |
| "先除后乘省溢出" | 避免溢出 | 精度直接损失到整数级，价格被打回整元 |
| "溢出很少见，不必检查" | 常规订单确实不溢出 | 一次极端价格/小额数量组合即触发 UB 或回绕，产生看似合法的错误金额 |
| "容差 1e-9 可以接受" | 实务上确实常这么写 | 容差会掩盖守恒破坏；一旦有容差，"借贷相等"就不再是不变量 |
| "十进制库没有精度问题" | 甩掉浮点即安全 | 十进制库仍有 96 位尾数与 scale 上限（`rust_decimal` 约 $7.9 \times 10^{28}$、scale 28），超限需显式失败 |
| "换库就够，不用改算术顺序" | 库本身精确 | 非结合性在定点上仍然存在（除法先后的结果不同），必须固定运算顺序 |
| "哨兵值用 0 表示无价" | 省一个枚举 | 0 是合法价格（尤其负价格与价差品种），语义冲突必然导致脏数据静默通过 |

还有两条结构性限制：定点标度一旦确定就难以变更（改标度等于全库数据迁移，必须版本化标度并写进每条记录的元数据）；以及"确定性"只是必要条件而非充分条件——同一个定点实现，若上游输入顺序不同（行情乱序、并发归并顺序不同），结果仍会不同，确定性必须覆盖**输入顺序**这一维度。

## 关联卡片

- [实时 PnL 状态机：成本基础法、Zero-Crossing 双腿分解与多币种 FX 归因](../05-risk-portfolio/real-time-pnl-cost-basis-and-multi-currency-fx-attribution.md)
- [事件溯源复式记账交易账本：科目表、逐币种守恒、双时态与 TigerBeetle/PostgreSQL 落地](./event-sourced-double-entry-trading-ledger.md)
- [连续权重到可成交离散组合：整手、最小名义额、最低佣金与保证金联合取整](../05-risk-portfolio/discrete-portfolio-rounding-and-lot-constraints.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](./multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [撮合引擎三代演进：按市场分片写线程、状态变更 binlog 组提交与热路径低分配内核](./exchange-matching-engine-architecture.md)
