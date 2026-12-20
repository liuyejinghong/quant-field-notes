---
id: micro-uniswap-tokenjar-firepit-and-decaying-threshold-auction
title: "Uniswap TokenJar / Firepit 与 X Layer 衰减阈值：协议费公开账本的固定行权价套利"
domain: 04-execution-microstructure
subdomain: onchain-mev
kind: architecture
markets: [crypto-spot, defi]
tags: [uniswap, tokenjar, firepit, xlayer, mev, protocol-fees, decaying-threshold, onchain]
evidence: practitioner
sources:
  - "Uniswap, Uniswap Fee Collection README (Uniswap/protocol-fees, HEAD f8cf4fa; GitHub API license=null 且无 LICENSE 文件，但 README 末尾明示 AGPL-3.0-only，按 AGPL-3.0-only 对待) — 仅记录架构、函数名、机制与公开地址，零源码摘录"
  - "Uniswap Developers, X Layer Decaying Release Threshold guide (2026-12), https://developers.uniswap.org/docs/protocols/protocol-fee/guides/x-layer-decaying-threshold"
  - "Uniswap, TJAR README (Uniswap/tjar, HEAD 30f2ddc, AGPL-3.0) — 仅记录机制与许可，零源码摘录"
  - "SlowMist (2026-12-18), 以小搏大：揭秘 Uniswap TokenJar 价差套利机制, ME News / 鉅亨網转载, https://www.me.news/contents/338557（二手转载，未独立解码链上交易）"
  - "X Layer TokenJar / Releaser 区块浏览器截图快照（2026-12，image-derived/unverified；未独立 RPC 复核精确余额、startTime、总供应与池流动性）"
updated: 2026-12-20
summary: "Uniswap 协议费经 TokenJar 汇集，Releaser 按固定/衰减门槛赎回销毁；Base 2000 UNI 换 13 项资产净赚 33.35 WETH；X Layer 400,000→2,000 UNI、2 天半衰期拍卖，受 wrapped UNI 与池深约束。"
---

# Uniswap TokenJar / Firepit 与 X Layer 衰减阈值：协议费公开账本的固定行权价套利

> **核心判断**：Uniswap 协议费经每链 TokenJar 汇集，由 Releaser 按公开的固定或衰减 UNI 门槛换出指定资产并销毁，本质是一份**公开固定行权价的看涨期权**。Base 案例中 2000 UNI 换出 13 项资产净赚约 33.35 WETH，不是合约漏洞，而是固定 threshold 与浮动态净值错配下的设计内 MEV；X Layer 用 400,000→2,000 UNI、半衰期 2 天的衰减曲线拍卖这份盈余，但受 wrapped UNI 可得性、跨链路径与退出池深度硬约束。

> **合规与证据口径**：`Uniswap/protocol-fees` 的 GitHub API 返回 `license=null` 且无 `LICENSE` 文件，但 README 末尾明示 `AGPL-3.0-only`，按 `AGPL-3.0-only` 对待；`Uniswap/tjar` 为 AGPL-3.0；本卡只记录架构、函数名、机制、衰减数学与公开地址，**依然零 Solidity 源码摘录**。官方文档核验参数与单点截图快照严格分列，截图数字均标注 `[image-derived/unverified]`，未独立 RPC 复核。

## 1. 机制架构：Fee Sources → TokenJar → Releaser / Firepit / TJAR

- **Fee Sources**：V2 采用推式、V3/V4 采用拉式适配器，把协议费送入每链 TokenJar。
- **TokenJar**：不可变合约，仅 `releaser` 可原子转出指定资产的全量余额；调用者自选资产与 `recipient`，单次 release 最多 20 种资产（`MAX_RELEASE_LENGTH=20`）；`release` 不校验资产价值与白名单。
- **Releaser 路径**：Mainnet 的 Firepit 直接烧 UNI；OP Stack L2 的 `OptimismBridgedResourceFirepit` 走 7 天挑战期桥到 L1 `0xdead`；X Layer 的 `XLayerReleaser` 走 unified bridge，无挑战期但需 L1 `claimAsset`。
- **TJAR 通用原语**（仅机制记录）：Factory 无状态、无残留权限，`CREATE2` 的 salt 为 sender-scoped `keccak(msg.sender, salt)`，jar 地址可预测；顺序递增 nonce（Sequential）防抢跑；`setConfig` 原子更新 `resource` / `resourceRecipient` / `threshold` / `maxReleaseLength` 且每次 bump nonce；`FeeController` 每链同地址 `CREATE2`，`feeBps` 默认 0、上限 1000（10%），fee 在 threshold 之上由 searcher 另付；send-denominated，fee-on-transfer token 只到账 `threshold*(1-f)`，需 operator gross-up；`withdrawalMinGas` 可在 `[200,000, 10,000,000]` 调整且不 bump nonce。
- **配置与预注资风险**：TJAR 可分三档——可治理改配置、加 timelock、trustless（`owner=0xdead` + `configSetter=0`）；trustless 冻结 threshold，价格漂移会永久错价。先部署 jar 再让费用流入，否则跨链或合约账户可被抢注；rotate releaser 需 `factory.deployReleaser` + `jar.setReleaser`。
- **V4FeeAdapter**：作为 PoolManager 的 `protocolFeeController`，fee policy 为分段线性桶/家族费率；仓库含多份 audit PDF 与提案脚本。

```mermaid
flowchart LR
    V2["V2 Fee Source<br/>推式"] --> TJ["每链 TokenJar<br/>不可变 · 单次最多 20 种资产"]
    V3["V3 / V4 Fee Source<br/>拉式适配器"] --> TJ
    TJ -->|"release(assets, recipient)<br/>全量转出指定资产"| R1["Firepit<br/>Mainnet 直接烧 UNI"]
    TJ -->|"7 天挑战期桥"| R2["OptimismBridgedResourceFirepit<br/>L2 → L1 0xdead"]
    TJ -->|"unified bridge · 无挑战期"| R3["XLayerReleaser<br/>L2 烧 wrapped UNI → L1 0xdead"]
    TJ -->|"固定或衰减 threshold"| R4["ExchangeReleaser / TJAR<br/>通用原语"]
    S["Searcher"] -->|"支付 threshold 的 resource<br/>+ 可选 feeBps"| R4
    R3 --> L1["Ethereum 0xdead<br/>需 permissionless claimAsset"]
```

## 2. Base 案例：2000 UNI 换出 13 项资产的固定门槛套利（2026-12-16）

- **交易路径**：Base 链 2026-12-16 区块 70909834，交易 `0xc23404ffdafb1c303db965ad165188089e922d7584d6cf081b7ebe3918d7839d`。调用者经 Morpho 闪电贷 8 WETH，在 Uniswap V3 WETH/UNI 1% 池买入 2000 UNI 花约 5.628 WETH，读 nonce 1925 调 `release(1925, assets, recipient)`。
- **释放资产**：TokenJar 释放 13 项资产（7 个 V2 LP + 少量 WETH/USDC/cbBTC），核心 GDDPHP/GDD LP 约 22,966.76 份。
- **退出与兑现**：赎回 LP 得约 100,758.80 GDDPHP + 5,267.32 GDD，归集兑换共得 10,404.54 GDD，卖入 WETH/GDD 池得约 38.98/38.99 WETH。（注：文章分项 `5,267.32 + 5,136.81 + 0.054 = 10,404.184` GDD，与文中总数 `10,404.54` 相差 `0.356 GDD`，照录原文未擅改）
- **名义与实收落差**：按 AMM 边际价该 LP 名义约 1,313.59 WETH，但池深仅约 40.24 WETH——名义/池深为 32.64×，按名义/实收为 33.69×（文章称约 33.7×，对应名义/实收口径）；实收约 38.99 WETH，扣 5.628 WETH 成本净赚约 33.35 WETH（算术 33.362，约 \$46,700.38）。
- **定性**：nonce、门槛支付、`onlyReleaser`、资产数上限全部通过，不是代码漏洞，而是固定 threshold 与浮动态净值错配 + 调用者自选资产 + 先到先得 MEV；合约注释已预见 RESOURCE 价格变化与大额入账会让调用者额外获利。
- **证据边界**：该案例来自 SlowMist 文章的 ME News / 鉅亨網转载页，未回原站或独立解码链上交易；名义 LP 价值不能当可提取收益。

## 3. X Layer（chain ID 196，提案 103 后）官方参数与衰减整数数学

官方文档核验参数：`START_THRESHOLD = 400,000 UNI`、`FLOOR_THRESHOLD = 2,000 UNI`、`HALF_LIFE = 172,800` 秒（2 天）；约 1,334,016 秒（15.44 天）到达 floor。

| 自 startTime 起 | 0 天 | 1 天 | 2 天 | 4 天 | 6 天 | 8 天 | 10 天 | 12 天 | 14 天 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 阈值（UNI） | 400,000 | 300,000 | 200,000 | 100,000 | 50,000 | 25,000 | 12,500 | 6,250 | 3,125 |

整数衰减公式（`elapsed` 为自 `startTime` 起的秒数）：

$$
e = t - t_{\text{start}}, \qquad b = \mathrm{START} \gg \left\lfloor \frac{e}{L_{1/2}} \right\rfloor
$$

$$
T(e) = \max\left(\mathrm{FLOOR},\; b - \left\lfloor \frac{b \cdot (e \bmod L_{1/2})}{2 L_{1/2}} \right\rfloor \right)
$$

其中 `START = 400,000 × 10^18`、`FLOOR = 2,000 × 10^18`、`L_{1/2} = 172,800`。每 2 天基准减半，半衰期内从当前基准线性下降至下一档，到 floor 后封底。

- **release 语义**：release 收取上次写入的 threshold 而非实时 `currentThreshold`；release 后曲线不重置；衰减只依赖时间，桥暂停也继续，不能暂停（`protocol-fees` README）；与 WormholeReleaser 不兼容。
- **到 floor 后**：首次 poke 后 `controlReturned=true`，再次调用 poke 会 revert，需直接调用 release。
- **跨链退出**：release 后经 unified bridge 烧 L2 wrapped UNI 并发到 Ethereum `0xdead`，无挑战期，但 L1 需 permissionless `claimAsset` 才完成；可先桥 UNI 到 X Layer 备足 threshold；generic multicall 不行，需自定义合约/7702 batch 或两笔交易。

### 地址清单（官方文档核验）

| 角色 | 地址 | 备注 |
| :--- | :--- | :--- |
| X Layer TokenJar | `0x8Dd8B6D56e4a4A158EDbBfE7f2f703B8FFC1a754` | 仅 releaser 可原子转出指定资产全量余额 |
| TokenJar.releaser() | `0x6d01c9682925CfffC483872F27135Bfcec839f68` | X Layer Releaser |
| DecayingThresholdSetter | `0xeaa9e5a405F65C49A19bE5C2B02A3Eb2a0E63A13` | 衰减阈值设置器 |
| wrapped UNI | `0x2548C94A3092494dB3aF864cc2cF781a72f55678` | unified bridge 包装，非旧 OP 桥 `0x57FB37d035e6Ad0E687E0a50dC3F515691deB815` |
| Ethereum / X Layer unified bridge | `0x2a3DD3EB832aF982ec71669E178424b10Dca2EDe` | X Layer network ID = 3 |

## 4. 跨链预置弹药公开账本博弈

### 官方文档已核验

- `developers.uniswap.org` 指南页：X Layer chain ID 196，治理提案 103 执行后启用上述 400,000 → 2,000 UNI、半衰期 2 天参数；TokenJar、Releaser、Setter、wrapped UNI 与 unified bridge 地址见上表。
- `protocol-fees` README：wrapped UNI 由 unified bridge 包装，退出路径无挑战期但需 L1 `claimAsset`；衰减不可暂停，桥暂停期间仍继续。

### 单点截图快照 [image-derived/unverified]（未独立 RPC 复核）

- TokenJar 识别 2,007 种代币约 \$407.9k，前 20 项约 \$383.7k（单次 release 上限 20 种）；资产结构稳定币 54.3%、蓝筹 18.2%、xStocks 27.5%。
- Releaser `startTime=1797514528`（= 2026-12-17 13:35:28 UTC / 21:35:28 CST，与提案 103 执行日吻合）。
- 截图衰减速率 0.2894 UNI/s `[image-derived/unverified]`，对应 4–6 天段（隐含截图时间窗在 `startTime` 后第 4–6 天，斜率每 2 天减半：`1.157/0.579/0.289/0.145` UNI/s），与官方曲线 4–6 天段斜率 `(400,000 >> 2) / (2 × 172,800) = 0.28935185 UNI/s` 内部一致。
- X Layer wrapped UNI 全链总供应仅 137,051.10 UNI `[image-derived/unverified]`，DEX 零流动性池、无法闪电贷；L1 Agglayer Unified Bridge 的 `destNet=3` 历史事件显示 99.99% 弹药在 3 个 `0x666666…` 合约（81,044 + 30,004 + 26,000 = 137,048 UNI `[image-derived/unverified]`，占 137,051.10 的 99.998%，内部自洽）。

### 公开账本博弈含义

- **门槛与弹药约束**：wrapped UNI 现有总量 137,051.10 UNI `[image-derived/unverified]` 低于起始门槛 400,000 UNI，但供应量不是硬上限（可先桥 UNI 入 X Layer）；`t=0` 无人触发的真正约束是经济性：`400k × $4 ≈ $1.6M` 远超 TokenJar 资产 \$383.7k `[image-derived/unverified]`；SlowMist 取整约 90,000 UNI，按截图 V = \$383.7k、P ≈ \$4 计算的 V/P 为 95.9k UNI，随时间衰减会出现获利窗口。
- **无法闪电贷**：DEX 零池意味着不能现借 wrapped UNI，参与者必须提前跨链或备足弹药；3 个 `0x666666…` 合约构成公开账本上的预置仓位。
- **SlowMist 文章时点口径**：threshold 400,000 UNI（约 \$1.6M），TokenJar 识别 27 种资产约 \$382k、前 20 项约 \$379k；12-17 起逐天衰减约 15 天到 2,000 UNI，阈值降到约 90,000 UNI（按 V/P 计算为 95.9k UNI）时出现获利窗口。
- **竞争焦点**：一旦 `threshold(t) × P ≤ V`，先到先得者可支付 threshold UNI 换出 TokenJar 当前资产；竞争围绕“预测何时越过盈亏平衡 + 退出池深度”展开，而不是单纯等最低门槛。

## 5. Python 衰减曲线、Base 算术与 (V, P) 敏感度脚本

```python
SCALE = 10**18
START = 400_000 * SCALE
FLOOR = 2_000 * SCALE
HALF_LIFE = 172_800  # 2 days

def threshold(elapsed_s):
    if elapsed_s <= 0:
        return START
    base = START >> (elapsed_s // HALF_LIFE)
    rem = elapsed_s % HALF_LIFE
    val = base - (base * rem) // (2 * HALF_LIFE)
    return max(FLOOR, val)

# 1) 官方时间表 0/1/2/4/6/8/10/12/14 天
days = (0, 1, 2, 4, 6, 8, 10, 12, 14)
expected = (400_000, 300_000, 200_000, 100_000, 50_000, 25_000, 12_500, 6_250, 3_125)
got = [threshold(d * 86_400) // SCALE for d in days]
assert got == list(expected)

# 2) floor 到达秒数与 4–6 天段斜率
lo, hi = 0, 2_000_000
while lo < hi:
    mid = (lo + hi) // 2
    if threshold(mid) == FLOOR:
        hi = mid
    else:
        lo = mid + 1
floor_s = lo
assert floor_s == 1_334_016
assert abs(floor_s / 86_400 - 15.44) < 0.01
slope_4_6 = (START >> 2) / (2 * HALF_LIFE) / SCALE
assert abs(slope_4_6 - 0.28935185) < 1e-6
assert abs(slope_4_6 - 0.2894) < 1e-3  # 0.2894 为截图值 [image-derived/unverified]

# 3) Base 案例算术
cost_weth, recv_weth = 5.628, 38.99
net_weth = recv_weth - cost_weth
nominal_lp, pool_depth = 1_313.59, 40.24
assert abs(net_weth - 33.362) < 1e-9
assert abs(recv_weth / cost_weth - 6.928) < 0.001
assert abs(nominal_lp / pool_depth - 32.64) < 0.01
assert abs(nominal_lp / recv_weth - 33.69) < 0.01

# 4) 预置弹药约束（以下截图输入均为 image-derived/unverified）
total_wrapped = 137_051.10  # [image-derived/unverified]
three_contracts = 81_044 + 30_004 + 26_000  # 截图分项 [image-derived/unverified]
assert three_contracts == 137_048  # [image-derived/unverified]
assert abs(three_contracts / total_wrapped - 0.99998) < 1e-4  # 99.9977% [image-derived/unverified]
assert total_wrapped < 400_000 and total_wrapped > 90_000

# 5) (V, P) 盈亏平衡阈值出现时间（start 后秒/天）
def breakeven_day(V_usd, P_usd):
    target_wei = int((V_usd / P_usd) * SCALE)
    if target_wei >= START:
        return 0.0
    if target_wei < FLOOR:
        return None
    lo, hi = 0, 2_000_000
    while lo < hi:
        mid = (lo + hi) // 2
        if threshold(mid) <= target_wei:
            hi = mid
        else:
            lo = mid + 1
    return lo / 86_400

print("table:", got)
print(f"floor_s={floor_s} ({floor_s/86400:.2f}d), slope_4_6={slope_4_6:.8f} UNI/s")
print(f"base: net={net_weth:.3f} WETH, mult={recv_weth/cost_weth:.3f}x, nominal/pool={nominal_lp/pool_depth:.2f}x, nominal/recv={nominal_lp/recv_weth:.2f}x")
# 输出中的 137048/137051.1 与 99.9977% 均来自截图数字 [image-derived/unverified]
print(f"ammo: {three_contracts}/{total_wrapped} = {three_contracts/total_wrapped:.4%}")
print("breakeven days (V rows, P cols):")
for V in (350_000, 383_700, 420_000):
    cells = []
    for P in (3, 4, 5):
        d = breakeven_day(V, P)
        cells.append(f"P={P}: {d:.2f}d" if d is not None else f"P={P}: none")
    print(f"  V=${V:,}: " + ", ".join(cells))
print("90k threshold day:", round(breakeven_day(90_000 * 4, 4), 2))
```

运行输出：

```text
table: [400000, 300000, 200000, 100000, 50000, 25000, 12500, 6250, 3125]
floor_s=1334016 (15.44d), slope_4_6=0.28935185 UNI/s
base: net=33.362 WETH, mult=6.928x, nominal/pool=32.64x, nominal/recv=33.69x
ammo: 137048/137051.1 = 99.9977%
breakeven days (V rows, P cols):
  V=$350,000: P=3: 3.67d, P=4: 4.50d, P=5: 5.20d
  V=$383,700: P=3: 3.44d, P=4: 4.16d, P=5: 4.93d
  V=$420,000: P=3: 3.20d, P=4: 3.90d, P=5: 4.64d
90k threshold day: 4.4
```

- **官方时间表与斜率**：0/1/2/4/6/8/10/12/14 天阈值为 400k/300k/200k/100k/50k/25k/12.5k/6.25k/3.125k UNI；4–6 天段斜率为 `(400,000 >> 2)/(2 × 172,800) = 0.28935185 UNI/s`，与截图 0.2894 UNI/s `[image-derived/unverified]` 吻合。
- **floor 到达**：1,334,016 秒 = 15.44 天，与官方约 15.4 天一致；`threshold(1,334,015)` 仍略高于 floor，下一秒封底。
- **Base 算术**：实收 38.99 − 成本 5.628 = 33.362 WETH（文章取 33.35），倍数 6.928×；名义 LP / 池深 = 32.64×，名义 LP / 实收 = 33.69×，说明文章“约 33.7×”按实收口径计算，而池深落差约 32.6×。
- **(V, P) 敏感度**：盈亏平衡阈值 `V/P` 越高，窗口越早打开；以 SlowMist 口径 `P ≈ $4/UNI`、截图 `V = $383.7k` 计，`V/P = 95.9k UNI` 在 start 后约 4.16 天出现；90k 阈值对应 4.40 天。
- **弹药自洽**：3 个 `0x666666…` 合约合计 137,048 UNI，占 137,051.10 UNI 的 99.9977% `[image-derived/unverified]`，四舍五入为 99.998%；总量小于起始门槛 400k 但大于 90k 平衡点。

## 6. 失效方式与风险边界

1. **零源码摘录合规边界**：`Uniswap/protocol-fees` 的 GitHub API 返回 `license=null` 且无 `LICENSE` 文件，但 README 末尾明示 `AGPL-3.0-only`，按 `AGPL-3.0-only` 对待；`Uniswap/tjar` 为 AGPL-3.0；本卡只记录架构、函数名、机制、衰减数学与公开地址，不复述或再分发 Solidity 源码；复用代码须遵守 AGPL-3.0-only / AGPL-3.0。
2. **固定门槛 vs 浮动态净值**：固定 threshold 与资产价值漂移错配是设计内 MEV，不是代码漏洞；trustless 档冻结 threshold 后价格漂移会永久错价。
3. **退出池深度硬约束**：Base 案例名义 LP 1,313.59 WETH 对池深 40.24 WETH 的落差说明名义价值不可当收益；实际兑现受池深、滑点与路径约束。
4. **费用与转账细节**：`feeBps` 默认 0、上限 1000 bps，fee 在 threshold 之上由 searcher 另付；fee-on-transfer token 只到账 `threshold*(1-f)`，需 gross-up；failed withdrawal message 记录可能失败导致不可重放；Glamsterdam 后 L1 桥调用 gas 上升（作者 fork 实测），`withdrawalMinGas` 可在 `[200,000, 10,000,000]` 调整。
5. **预注资与部署状态**：先部署 jar 再让费用流入，否则跨链或合约账户可被抢注；README 地址表可能落后于最新治理提案，部署状态须以链上 `TokenJar.releaser()` 与官方 docs 为准；当前 `startTime`、余额与 `controlReturned` 未独立 RPC 复核。
6. **X Layer 衰减不可暂停**：衰减只依赖时间，桥暂停也继续；与 WormholeReleaser 不兼容；到 floor 首次 poke 后 `controlReturned=true`，poke 再调用 revert，需直接 release。
7. **截图数字不得当实时事实**：\$407.9k/\$383.7k、`startTime=1797514528`、0.2894 UNI/s、137,051.10 UNI、3 个 `0x666666…` 合约均为单点截图快照 `[image-derived/unverified]`，未独立 RPC 复核；只能作为情景与敏感度输入。
8. **二手来源与不可外推**：SlowMist Base 交易未独立解码 RPC，转载页非原文；官方参数只适用 X Layer 196 与提案 103 后部署，不可外推其他链或旧 Releaser；不构成投资建议。

## 关联卡片

- [Uniswap v3 LVR 与 JIT](uniswap-v3-lvr-and-jit.md)
- [MEV 供应链与 OFA](mev-supply-chain-ofa-and-scaling-limits.md)
- [MEV / PBS 与订单流保护](mev-pbs-and-orderflow-protection.md)
- [链上钱包、稳定币、预言机与跨链桥风险](onchain-wallet-stablecoin-oracle-and-bridge-risks.md)
- [链上数据：链上指标、资金流与地址标签](onchain-data.md)
