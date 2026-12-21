---
id: case-drift-v1-abandoned-refund-vault-2026
title: "案例尸检：Drift V1 废弃退款金库被抽空（2026，状态不变量破缺与退役入口盲区）"
domain: 07-postmortems-cases
subdomain: defi-security
kind: case-study
markets: [crypto-spot, defi]
tags: [postmortem, defi, solana, refund-vault, accounting-invariant, state-machine, upgrade-authority, abandoned-contract, onchain-forensics]
evidence: empirical
sources:
  - "[D1] Solana Mainnet RPC 直查（2026-12-21，slot 484221619–484221621；公开主网 RPC 端点 https://api.mainnet-beta.solana.com）"
  - "[D2] Ben | Circular.fi（@bencirc），Drift V1 退款金库事件时间线与机制分析（2026-12-17），原帖 https://x.com/bencirc/status/2133603439007666499 与 https://x.com/bencirc/status/2133651105376796874"
  - "[D3] Anceta Research (2026-12-17), Two sets of wallets emptied Drift's old vault. Neither has moved the money since, https://anceta.com/research/drift-v1-refund-vault-540k-traced"
  - "[D4] PandaSecurity (2026-12-17), Drift v1 Exploit: Refund Bug Drains 540,096 USDC, https://www.panda-security.xyz/blog/drift-v1-refund-claim-balance-drain"
  - "[D5] AiCoin/BlockBeats (2026-12-15), Drift, which will be shut down in five years, and Solana..., https://www.aicoin.com/en/article/562857"
updated: 2026-12-21
summary: "Drift V1 停运约四年半后，未关闭的退款入口叠加领取后内部余额未清零，使约 54 万 USDC 遗留金库被反复申领抽空；退役合约同样受会计守恒与升级权限治理约束。"
---

# 案例尸检：Drift V1 废弃退款金库被抽空（2026，状态不变量破缺与退役入口盲区）

> **核心判断**：这不是“考古套利策略”，而是一起**退役合约状态不变量破缺 + 写入口未关闭 + 升级权限治理盲区**叠加的链上安全事故。Drift V1 在 2022 年停运后，退款金库仍保留真实 USDC 与可调用入口；领取动作只记录“已领取”却没有同步清零内部交易余额，使虚拟账面余额可转入新账户再次兑换真金，最终把约 54 万 USDC 的遗留资金抽至接近归零。对协议方和量化交易者的共同教训是：**停运或下线不等于合约退役**；遗留金库必须按“关入口、清状态、验守恒、处置权限、长期监控”闭环处理。

---

## 1. 事件与链上时间线

### 停运背景与资金规模

- Drift V1 于 2021-11 上线，2022-05 LUNA 崩盘后停运（D2、D3、D4、D5），后更名 Velocity；Velocity 于 2026-12-14 宣布有序关闭（D3、D5）。
- 约 540k USDC 无人领取、在退款金库留存约 4.5 年，底层合约从未关闭（D2）。
- 金库余额从 2026-12-16 至 2026-12-17 由 540,258.53 USDC 降至 162.10 USDC，共流出 540,096.43 USDC；链上分析列出 100,118 笔触碰金库的交易（D3；精确版为 540,258.530896 → 162.100896 USDC，见 D4）。

### 关键时间线（UTC）

| 时间 | 可核验事件 | 来源 |
| :--- | :--- | :--- |
| 2021-11 | Drift V1 上线 | D5 |
| 2022-05 后 | LUNA 崩盘后 V1 停运，退款金库留存约 540k USDC 且合约从未关闭；后更名 Velocity | D2、D3、D4、D5 |
| 2026-12-14 | Velocity 宣布有序关闭 | D3、D5 |
| 2026-12-16 23:58:16 | 首笔触碰金库的交易；同时被描述为首次失败尝试 | D2、D4 |
| 2026-12-17 00:50 | 约 \$0.30 的测试性操作 | D2 |
| 2026-12-17 07:13 | 进入工业化模式，单区块最高约 190 笔交易 | D2 |
| 2026-12-17 16:41 | 公开警告发出；8 分钟后第三钱包尝试并取走 3 USDC 后停止 | D3 |
| 2026-12-17 19:30:24 | 最后提款时间；金库降至约 \$162（精确 162.100896 USDC） | D2、D3、D4 |
| 2026-12-17 19:32 | 快照余额 162.10 USDC | D3 |
| 2026-12-21 | Solana 主网 RPC 直查退款金库余额 0.003021 USDC（3,021 raw units） | D1 |

**两个余额快照必须区分**：2026-12-17 19:32 的快照为 162.10 USDC，只说明事件主段结束时的残留；2026-12-21 RPC 直查为 0.003021 USDC，说明之后余额继续被抽至近零。两份快照之间的具体交易序列未单独核验，只能确认余额差为 162.096979 USDC，不能据此补写交易细节（D1、D3）。

### 两套归集钱包 vs 单一剧本叙事

Anceta Research 给出两套钱包的分工与去向（D3）：

- 第一套约 \$379,631（约 70%）：196 笔付款、单笔最高 \$4,995（均来自 Anceta 研究页顶部汇总卡）、约 54,000 轮，其中买入 SOL 花费 \$79,972；至 2026-12-18 01:54 UTC，5,178.64 SOL 停留在一个 Solana 钱包。
- 第二套约 \$160,463（约 30%）：约 16,000 笔 \$9.99 的小额操作（Anceta 研究页顶部汇总卡）；至 2026-12-18 01:54 UTC，113,426 USDT 停留在 BNB Chain 地址，且曾于 18:54:11 UTC 从 Light Protocol 共享 SOL 池取走 230.73 SOL（约 \$13,299）。
- 两套钱包之间没有付款记录，但 Anceta 明确表示**无法证明是两个人**；Ben 记录的两个归集钱包为 9ZmkAjchWmsX6gbGzHCf1uqVF47vpjAyHacsq1SsggRe、7rNoUxJ8cfqV8L83fE9URPXVzUoqGC2BtokHe2AnULL1。
- 因此不能把报道压缩成“单一攻击者剧本”，也不能断言两套钱包已证实属于同一运营者；资金归属与操作者身份都停留在链上观察层。

### 链上直查状态与升级权限冲突

2026-12-21 Solana 主网 RPC 直查结果（D1）：

- Drift V1 Program：`dammHkt7jmytvbS3nHTxQNEcP59aE57nxwV21YdqEDN`；owner 为 `BPFLoaderUpgradeab1e11111111111111111111111`；`executable = true`。
- ProgramData：`BAwuiM5RM6GomgGsNRFH2q5HGgMiSpQVYccgc5kArbQM`；slot 134493573；`authority = FdtiepBtP98oU2uPNgAzUoGwggUDdRXwJH2KJo3oUaix`（非 null）。
- 该 authority 账户为 system-owned，余额 4.437322246 SOL；其私钥控制权未独立确认。
- Refund Vault：`6W9yiHDCW9EpropkFV8R3rPiL8LVWUHSiys3YeW6AT6S`；2026-12-21 余额 0.003021 USDC（3,021 raw units）。

**报道直接冲突**：PandaSecurity 称该程序 executable 且“无 upgrade authority”（D4）；但主网 RPC 直查显示 ProgramData 的 authority 非 null（D1），Anceta 亦独立陈述 "an upgrade key is still set. Who can use it, we cannot say"（D3），形成 D1 + D3 与 D4 的对照。本卡只记录该差异，**不得写成升级权限已置空、已冻结或已放弃**，也不推断 authority 私钥由谁持有；是否仍可升级属于未独立确认项。

### 公开回应与警告

Anceta Research 与 PandaSecurity 均称，在各自发稿时未找到 Drift 或 Velocity 就 V1 退款金库事件发布官方声明（D3、D4）；原退款人能否获得补偿未知。16:41 UTC 的公开警告发出 8 分钟后，仍有第三钱包尝试并取走 3 USDC（D3）——这证明仅靠公告提醒无法替代链上关闭写入口。

---

## 2. 机制解剖：退款状态机的不变量破缺

本卡只做概念层机制解剖，不复述交易指令、账户参数或可复制操作步骤。公开链上分析描述的三要素如下（D2）：

1. 任何人仍可新开 V1 账户、存入 USDC 并结算进入退款队列；
2. 每个账户仅可领取一次，但领取后内部 trading balance 未清零且仍可转出；
3. 过期单清理费可把虚账余额转移至新账户，新账户再结算并领取真 USDC。

### 状态机与资金流示意

```mermaid
flowchart TD
    A["停运后的 V1 退款金库：真实 USDC 长期沉淀"] --> B["未关闭写入口：新账户仍可存入 USDC 并结算进入退款队列"]
    B --> C["首次退款领取：金库转出真实 USDC"]
    C --> D["缺陷状态：领取后内部 trading balance 未清零"]
    D --> E["虚拟账面余额可转移至另一新账户"]
    E --> F["新账户再次结算并领取真金"]
    F --> G["金库真实 USDC 持续净流出"]
    G --> H["会计守恒不变量破缺：账面权益之和超过金库余额"]
    H --> C
```

### 正确的会计守恒不变量

把每个账户对金库的权益记为 $\mathrm{ledger}_i$（包含可领取退款与内部交易余额），金库真实 USDC 余额记为 $\mathrm{vault\_balance}$。健康的协议状态必须始终满足：

$$
\sum_i \mathrm{ledger}_i \le \mathrm{vault\_balance}, \qquad \mathrm{ledger}_i = \mathrm{claimable}_i + \mathrm{balance}_i
$$

并且每次领取动作必须在同一原子操作内执行：

`claimable = 0; balance = 0`

- **错误版**：领取只支付 `claimable` 并记录账户已领，却不把内部余额清零；虚拟余额仍可转移给新账户并再次形成可领取权益。每次领取都减少 `vault_balance`，却没有同步减少系统总权益，最终 $\sum_i \mathrm{ledger}_i > \mathrm{vault\_balance}$，金库被超额掏空。
- **正确版**：领取支付后原子清零 `claimable` 与 `balance`，系统总权益随支付等额下降，守恒不变量在所有状态下成立；新账户即使再存入，也只能按新存入的真实资金形成负债。
- PandaSecurity 观察到单笔 claim 为 9.99 USDC，并推测与 10 的 0.01 差额是手续费，但该推测未确认（D4）；上述不变量论证不依赖 0.01 差额的解释。
- **失效边界**：只要金库仍持有真实资产且存在任一可写入的存款、结算、领取、订单清理入口，退役时长本身不会自动消除风险；“已经停运四年半”不是安全控制。

---

## 3. 与存量案例的边界对比

| 事件 | 失效层 | 关键机制 | 规模或后果 | 与本案的边界 |
| :--- | :--- | :--- | :--- | :--- |
| Drift V1 废弃退款金库（2026，本案） | 退役合约状态不变量、入口与权限治理 | 退款领取未清零内部余额 + 未关闭写入口 + 虚拟余额转移重复申领 | 540,258.53 → 162.10 USDC（12-17 19:32 快照），12-21 RPC 仅 0.003021 USDC；流出 540,096.43 USDC | — |
| 2026-04 Drift 新版本被盗事件 | 新版本协议安全事件 | TRM Labs 归因朝鲜黑客；公开分析称与本案未见关联 | 规模口径不一：Anceta 引 TRM Labs 为 \$285M，AiCoin/BlockBeats 写作 \$295M | 与 V1 退款金库事件不同；不得混为一谈，也不得声称两案存在关联 |
| Knight Capital 2012 | 运维部署与废弃功能开关复用 | 旧代码被新开关唤醒、8 台路由服务器漏部署 1 台、缺硬熔断，45 分钟内狂发错单 | 亏损 4.4 亿美元，公司濒临破产并被收购 | 同属“废弃逻辑未清理”，但发生在股票做市路由系统，不是链上资金会计不变量与重复领取 |
| JELLY 预言机围猎 HLP 与 10·11 USDe 抵押品级联（2025） | 市场结构与预言机/抵押品估值 | 碎片化现货污染标记价，损失转嫁共享抵押池；盘内薄订单簿给生息抵押品估值引发被动加杠杆 | 2025-03 JELLY 迫使验证者投票强制结算；2025-10 全网爆仓约 \$190–200 亿、Binance 赔付 \$2.83 亿 | 核心是价格输入失真与共享清算池风险，不是退役合约的账面状态残留；本案无可操纵预言机环节 |
| LUNA/UST 脱锚（2022） | 稳定币内生抵押反身性与预言机延迟 | 铸销机制在挤兑中增发 LUNA 形成死亡螺旋，锚定失效 | 一周蒸发逾 400 亿美元市值 | 仅提供 Drift V1 在 2022-05 后停运的时间背景；本案死因不是稳定币脱锚或算法抵押 |

**结论边界**：本案不是可长期复刻的“考古套利策略”。它是特定合约在退役后留下的会计状态机缺陷被重复利用；将其包装成策略会同时忽略法律风险、不可复制性与资金归属未定的事实。

---

## 4. 工程防护：协议退役与遗留资金检查清单

1. **盘点休眠程序与金库**：列出全部 program ID、ProgramData 地址、升级 authority、Token Vault 余额、最后活跃时间与关联前端/域名；把“已停运但仍有余额”的合约纳入高危资产台账。
2. **关闭全部写入口**：在退役时链上关闭或权限门控存款、结算、领取、下单与过期单清理等所有写路径；不得只关闭网页前端、删除文档或发布停运公告。
3. **领取动作原子清零**：任何支付动作必须在同一原子交易内同时清零 `claimable` 与内部 `balance`，并拒绝“已领取但仍有余额”的状态迁移；为状态机编写守恒不变量单元测试与模糊测试。
4. **按链上实况处置升级权限**：在退役窗口内明确选择将 ProgramData authority 置空（不可变）或移交带时间锁的多签托管，并在主网 RPC 核验 authority 实际值；不得把“无升级权限”当成文档默认值，必须直查 ProgramData。
5. **账实守恒核对与告警**：定期汇总所有账户的 `claimable + balance` 与金库真实 Token 余额比较，$\sum_i \mathrm{ledger}_i \le \mathrm{vault\_balance}$ 一旦破缺立即阻断领取并告警；未领取负债清偿后，剩余资金应迁移、销毁或公告处置。
6. **长期静默余额与异常指令监控**：对超过阈值且长期无正常业务流量的休眠金库设置持续监控；对存款、结算、领取、下单、过期清理指令量突增（例如单区块交易数骤升）建立页级告警和自动限速，而不是只发邮件通知。
7. **预留应急熔断与退役后审计**：在撤销升级权限前，确保存在可用的应急暂停或止付机制并演练；退役完成后保留可验证的链上状态快照、源码/接口归档与定期复查任务，避免“下线即遗忘”。
8. **隔离遗留退款与在营业务**：遗留金库与在营协议金库分开记账、分权限管理；关闭前设定明确的退款截止期与无人认领资金归属，避免无限期开放领取窗口。

---

## 5. Python 验算：守恒不变量单元测试与资金对账

以下代码只用标准库，以极简抽象状态机对比错误版与正确版，并复算公开资金数字；不包含任何真实链上指令或操作参数。

```python
from decimal import Decimal

ZERO = Decimal("0")
INITIAL_VAULT = Decimal("1000")


class Account:
    """显式区分可领取退款 claimable 与内部交易余额 balance。"""

    def __init__(
        self,
        claimable: Decimal = ZERO,
        balance: Decimal = ZERO,
        claimed: bool = False,
    ):
        self.claimable = Decimal(claimable)
        self.balance = Decimal(balance)
        self.claimed = claimed


class RefundVault:
    """极简抽象：只建模退款账面权益与金库真金。"""

    def __init__(self, balance: Decimal, accounts: dict[str, Account]):
        self.balance = Decimal(balance)
        self.accounts = accounts

    def ledger_sum(self) -> Decimal:
        return sum((a.claimable + a.balance for a in self.accounts.values()), ZERO)

    def solvency_holds(self) -> bool:
        return self.ledger_sum() <= self.balance

    def claim(self, account: str, atomic_zero: bool) -> Decimal:
        acct = self.accounts[account]
        if acct.claimed or acct.claimable <= 0 or self.balance <= 0:
            return ZERO
        payout = min(acct.claimable, self.balance)
        self.balance -= payout
        acct.claimable -= payout
        if atomic_zero:
            # 正确版：只按已支付金额核销，未付清的 claimable/balance 不被静默清零
            acct.balance = max(ZERO, acct.balance - payout)
            if acct.claimable == 0:
                acct.claimed = True
        else:
            # 错误版：只扣 claimable 并置已领取，内部 balance 未清零
            acct.claimed = True
        return payout

    def transfer_virtual_balance(self, src: str, dst: str) -> None:
        # 错误版：把未清零的内部余额转给新账户，重复形成 claimable 与 balance
        moved = self.accounts[src].balance
        self.accounts[dst] = Account(claimable=moved, balance=moved)
        self.accounts[src].balance = ZERO


def simulate(buggy: bool, cycles: int = 10):
    vault = RefundVault(
        balance=INITIAL_VAULT,
        accounts={"A": Account(claimable=Decimal("100"), balance=Decimal("100"))},
    )
    total_paid = ZERO
    holder = "A"
    cycle_sums = []
    first_violation = None
    for i in range(cycles):
        total_paid += vault.claim(holder, atomic_zero=not buggy)
        cycle_sum = vault.balance + total_paid + vault.ledger_sum()
        cycle_sums.append(cycle_sum)
        if cycle_sum != INITIAL_VAULT and first_violation is None:
            first_violation = (
                i + 1,
                vault.balance,
                total_paid,
                vault.ledger_sum(),
                cycle_sum,
            )
        nxt = f"N{i + 1}"
        if i + 1 < cycles:
            if buggy:
                vault.transfer_virtual_balance(holder, nxt)
            else:
                vault.accounts[nxt] = Account()
        holder = nxt
    return (
        total_paid,
        vault.balance,
        vault.ledger_sum(),
        vault.solvency_holds(),
        cycle_sums,
        first_violation,
    )


buggy_paid, buggy_balance, buggy_ledger, buggy_solvent, buggy_sums, buggy_first = simulate(buggy=True)
fixed_paid, fixed_balance, fixed_ledger, fixed_solvent, fixed_sums, fixed_first = simulate(buggy=False)

# 错误版：第 1 周期即触发守恒恒等式失败，随后循环至金库近干、超额支付
assert buggy_first == (
    1,
    Decimal("900"),
    Decimal("100"),
    Decimal("100"),
    Decimal("1100"),
)
assert all(s == Decimal("1100") for s in buggy_sums)
assert buggy_paid == Decimal("1000")      # 超额支付：合法权益仅 100
assert buggy_balance == Decimal("0")
assert buggy_ledger == Decimal("100")
assert not buggy_solvent                 # 账面权益 100 > 金库 0

# 正确版：每个周期结束都满足守恒恒等式，只支付合法退款一次
assert fixed_first is None
assert all(s == INITIAL_VAULT for s in fixed_sums)
assert fixed_paid == Decimal("100")
assert fixed_balance == Decimal("900")
assert fixed_ledger == Decimal("0")
assert fixed_solvent

# 部分支付保护：金库余额不足时不得静默核销未付权益
partial = RefundVault(
    balance=Decimal("40"),
    accounts={"P": Account(claimable=Decimal("100"))},
)
assert partial.claim("P", atomic_zero=True) == Decimal("40")
assert partial.accounts["P"].claimable == Decimal("60")
assert not partial.accounts["P"].claimed
partial.balance = Decimal("60")
assert partial.claim("P", atomic_zero=True) == Decimal("60")
assert partial.accounts["P"].claimable == Decimal("0")
assert partial.accounts["P"].claimed

# 公开资金数字按分精确对账
outflow = Decimal("540258.53") - Decimal("162.10")
assert outflow == Decimal("540096.43")
assert Decimal("3021") / Decimal("1000000") == Decimal("0.003021")
assert Decimal("162.10") - Decimal("0.003021") == Decimal("162.096979")

exact_wallets = Decimal("379630.72") + Decimal("160462.71")
third_wallet = Decimal("3.00")
assert exact_wallets == Decimal("540093.43")
assert exact_wallets + third_wallet == outflow == Decimal("540096.43")

rounded_wallets = Decimal("379631") + Decimal("160463")
assert rounded_wallets == Decimal("540094")
assert outflow - rounded_wallets == Decimal("2.43")
rounding_over = (Decimal("379631") - Decimal("379630.72")) + (
    Decimal("160463") - Decimal("160462.71")
)
assert rounding_over == Decimal("0.57")
assert third_wallet - rounding_over == Decimal("2.43")

print(
    f"buggy: paid={buggy_paid}, vault={buggy_balance}, ledger={buggy_ledger}, "
    f"solvent={buggy_solvent}, first_cycle_sum={buggy_first[-1]}"
)
print(
    f"fixed: paid={fixed_paid}, vault={fixed_balance}, ledger={fixed_ledger}, "
    f"solvent={fixed_solvent}, all_cycle_sums=1000"
)
print(
    f"exact: {Decimal('379630.72')} + {Decimal('160462.71')} + {third_wallet} = "
    f"{exact_wallets + third_wallet} USDC (outflow={outflow})"
)
print(
    f"rounded: {rounded_wallets} USDC, shortfall={outflow - rounded_wallets} = "
    f"{third_wallet} - {rounding_over}"
)
```

**对账说明**：按分精确对账，`379,630.72 + 160,462.71 + 3.00 = 540,096.43` USDC，与 `540,258.53 − 162.10 = 540,096.43` 的金库流出到分一致（与 Anceta 原文 "add up to what left, to the cent" 一致）：两套钱包精确额分别为 379,630.72 与 160,462.71 USDC，另加第三钱包在 16:41 公开警告后取走的 3.00 USDC。若改用取整整数 379,631 + 160,463 = 540,094，少计 2.43 USDC = 3.00 − 0.57，其中 3.00 是漏计的第三钱包，0.57 是两套钱包向上取整多出的 0.28 + 0.29；因此不能把 2.43 称为纯取整差。2026-12-21 余额 0.003021 USDC 与 12-17 19:32 快照 162.10 USDC 的差额来自后续流出，具体交易未单独核验。

---

## 6. 边界、未独立确认项与反面证据

- **升级权限状态未确认**：D1 直查 ProgramData authority 非 null，且 D3 亦独立陈述 "an upgrade key is still set. Who can use it, we cannot say"，与 PandaSecurity 的“无 upgrade authority”直接冲突（D1、D3 对 D4）；authority 私钥由谁控制、协议是否仍可升级均未核实。任何“权限已置空”的表述都缺乏证据。
- **源码与停运公告原件缺失**：未找到 Drift V1 公开源码仓或 2022 年停运公告原件，机制描述依赖 Ben 的公开分析与二手报道（D2、D5）。
- **官方回应与赔付未知**：截至 D3、D4 发稿，未找到 Drift 或 Velocity 就 V1 事件的官方声明；是否会补偿原退款人未知。
- **钱包归属未证实**：两套钱包之间无付款记录，但无法证明是两人或同一团队（D3）；不能把多钱包链上行为写成已证实的单一主体叙事。
- **Light Protocol 池取款机制未公开**：第二套钱包于 18:54:11 UTC 取走 230.73 SOL（约 \$13,299）仅有链上观察，公开来源未说明机制，本卡不展开。
- **手续费推测未证实**：9.99 与 10.00 的 0.01 差额是否手续费只是 PandaSecurity 的推测（D4）。
- **2026-04 事件金额口径冲突**：\$285M（Anceta 引 TRM Labs）与 \$295M（AiCoin/BlockBeats）不一致；公开分析称未见与本案关联，本卡并列保留口径且不做因果归并。
- **链上证据层级**：Program、ProgramData、authority 与 12-21 余额来自 RPC 直查（D1）；资金流、两套钱包与时间线来自多源链上分析（D2–D4），未在本卡逐笔重放全部交易，事件定性应保留“未获官方确认”的边界。

---

## 关联卡片

- [案例尸检：Knight Capital 2012（废弃开关复用与漏部署致 45 分钟亏 4.4 亿美元）](case-knight-capital-2012.md)
- [2025 加密永续引擎双尸检：JELLY 预言机围猎 HLP 与 10·11 USDe 抵押品级联](case-2025-jelly-oracle-and-usde-collateral-cascade.md)
- [案例尸检：LUNA/UST 死亡螺旋（算法稳定币套利失效与链上预言机延迟教训）](case-defi-luna-ust-depeg-2022.md)
- [链上交易基础设施防坑手册：授权钓鱼、稳定币脱锚/冻结、预言机、L2 排序器与跨链桥风险](../04-execution-microstructure/onchain-wallet-stablecoin-oracle-and-bridge-risks.md)
