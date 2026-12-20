---
id: sys-host-failover-dr-and-single-writer-guard
title: "整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂"
domain: 06-research-systems
subdomain: reliability
kind: architecture
markets: [crypto-perp, crypto-spot, equities, futures, multi-asset]
tags: [failover, disaster-recovery, rto, rpo, split-brain, fencing-token, single-writer, high-availability]
evidence: practitioner
sources:
  - "Kleppmann, M. (2017), Designing Data-Intensive Applications (O'Reilly) & How to do distributed locking (2016) — GC pauses, lease expiry, split-brain, Raft/Paxos majority quorum, and fencing tokens"
  - "Complementary to kb/06-research-systems/live-oms-reconciliation-and-recovery.md (host-level DR & single-writer invariants)"
updated: 2026-12-12
summary: "给交易系统盲目加一台“心跳超时自动接管的热备机”往往比单机更危险——网络分区或 GC 停顿会触发双写脑裂、杠杆瞬间翻倍；单人/小团队应坚持单一执行实例与 Fencing Token / API Key 吊销隔离，明确 RTO/RPO 并定期演练整机丢失恢复。"
---

# 整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂

> **核心判断**：进程级重启与查单对账解决的是“单台机器上程序崩了怎么办”（见 [实盘 OMS 对账与恢复卡](live-oms-reconciliation-and-recovery.md)），而本卡解决的是更危险的**整机级故障（VPS 宕机、磁盘损坏、机房断网、主备切换）**。对实盘交易系统而言，**双写脑裂（两台机器同时向交易所发单）的灾难远大于停机几分钟**——宁可短暂不可用，绝不可出现两个并发写入者。

---

## 1. 为什么“纯心跳租约热备”会制造致命脑裂（Kleppmann 故障时序）

Martin Kleppmann（2016/2017）指出：在异步网络与真实操作系统中，存在三类无法消除的延迟——**进程停顿（Stop-the-World GC / 宿主机虚拟机热迁移 / CPU 节流）、任意网络分区、以及宿主机时钟漂移**。因此任何只依赖“Redis TTL 租约 / 心跳超时”的自动故障转移都会按以下时序击穿交易风控：

```mermaid
sequenceDiagram
    participant P as 原主节点 (Host A)
    participant L as 租约服务 (TTL Lock)
    participant S as 备节点 (Host B)
    participant E as 交易所网关 (External)
    P->>L: 持有租约 (TTL=15s)
    Note over P: Host A 遭遇长 GC 停顿或出站网络分区 20s
    L-->>S: 租约过期，Host B 抢占成为“新主”
    S->>E: 发送策略开仓单 (目标 1x 仓位)
    Note over P: Host A 恢复，仍以为自己持有租约！
    P->>E: 补发停顿前已生成的同一笔开仓单
    Note over E: 交易所无法区分租约归属 → 实际成交 2x 仓位（脑裂双写！）
```

**关键死穴**：即便协调层用上了 Raft / Paxos 多数派共识（$N/2 + 1$ 节点防止双主选举），**外部交易所 API 并不校验你内部的分布式锁**！只要旧主节点在失联后恢复并仍持有有效的交易所 API Key，它发出的陈旧订单依然会被交易所照单全收。

---

## 2. 单一执行实例（Single-Writer）的两种正确防线

1. **防线 A（有控制面/网关层时的 Fencing Token）**：
   - 共识服务（etcd / ZooKeeper / 关系库条件写）每次租约切换颁发严格单调递增的整数 **`fencing_token`（epoch）**（例如 `33 -> 34`）；
   - 所有下单请求必须经由单一有序订单网关（或带条件校验的本地存储/风控代理），网关记住已受理的最高 token，**直接拒绝任何携带旧 token（`33 < 34`）的迟到指令**。
2. **防线 B（无共享网关、个人/小团队实盘首选：冷备 + API Key 物理隔离吊销）**：
   - **禁止无 Fencing 的全自动热切**：实盘仅运行**一台主执行机**，搭配另一地域的一台已预装镜像但**不存放活跃下单 API Key** 的冷备机（Cold Standby）；
   - 发生整机失联时，必须严格按顺序执行“**先在交易所/券商侧吊销旧主节点的 API Key**（或触发硬件/IP 级 STONITH 断电）→ **再向冷备机注入新 Key 启动恢复**”——利用交易所原生鉴权机制充当最高权威的 Fencing 层，物理根绝旧主幽灵下单。

---

## 3. 量化 RTO 与 RPO 目标分级（按策略频率取舍）

| 策略类型 | 推荐 RPO（可容忍数据丢失） | 推荐 RTO（恢复耗时目标） | 推荐灾备拓扑 | 为什么不追极限 RTO |
| :--- | :--- | :--- | :--- | :--- |
| **中低频 CTA / 多因子（1h / 1d）** | `≈ 0`（关键在途 ID 与台账每次落盘后异步/准实时异地复制） | `5–30 分钟`（人工确认后冷切） | 单机主跑 + 异地冷备 + 独立只读监控告警机 | 停机 10 分钟几乎无 Alpha 损失，但自动热切一次脑裂就会双倍爆仓 |
| **中频永续 / 跨所套利（1m–5m）** | `≈ 0`（WAL 同步复制至对象存储/托管 DB） | `1–5 分钟`（一键脚本：先吊销旧 Key + 全撤挂单，再冷备拉起） | 主跑 + 预热镜像冷备 + 交易所侧条件保护单（独立于本机存活） | 靠交易所原生条件止损兜住宕机窗口的尾部风险，不靠危险的自动双活 |
| **高频做市（秒级/毫秒级）** | 内存态可丢失，**交易所侧 Cancel-on-Disconnect（断线自动全撤）必须开启** | 秒级撤单优先于秒级拉起 | 交易所原生断线撤单（CoD / Dead Man's Switch）+ 独立风险监控 | 做市停机的首要安全动作是**瞬间撤光所有报价防毒流扫穿**，而非盲目重连 |

---

## 4. 整机丢失灾备恢复 Runbook 与演练验收清单

把“主 VPS 彻底销毁（模拟整机盘坏/失联）”做成每季度一次的实操演练（在测试网或极小资金子账户执行）：

1. **前置资产隔离（常态化）**：
   - 代码与配置全部在 Git 版本控制中（凭 commit SHA 可 100% 重建运行镜像）；
   - 只追加审计日志（订单意图、`client_order_id` 映射、不可变决策快照）每分钟或每次交易后同步至独立对象存储/异地托管库；
   - 交易所 API Key 严格绑定单机出口 IP 白名单，且主/备使用**不同 Key**，离线加密保存在密码管理器中。
2. **故障切换 5 步硬顺序（严禁颠倒）**：
   - **Step 1 隔离旧主**：在交易所后台或 API 立即**吊销旧主节点的 API Key**（或在云控制台强制关闭旧实例）；
   - **Step 2 冻结新单**：以只读对账模式（禁用策略下单开关）启动备机；
   - **Step 3 同步真相**：从异地备份拉取最新状态快照，执行全量启动对账，核对交易所真实持仓、活单与保护止损单（详见[实盘 OMS 对账卡](live-oms-reconciliation-and-recovery.md)）；
   - **Step 4 补齐护栏**：确认每笔裸露持仓均绑定有效保护单且账户保证金缓冲达标；
   - **Step 5 解除冻结**：人工核对无异议后切回正常交易模式并记录实测 RTO/RPO。
3. **演练验收指标**：实际耗时 `<= 目标 RTO`、零重复下单、零无人认领在途单、备份台账与交易所成交记录 `100%` 闭合。

---

## 5. 失效方式与反面证据

1. **从未演练过的备份等于没有备份**：常见实盘事故是“每天定时备份了 SQLite，但主盘真坏那天发现拷贝的是锁住损坏的 WAL 文件，或恢复脚本缺少最新环境变量”；每次架构升级后都必须实测从零冷备拉起；
2. **把监控告警部署在同一台主交易机上**：主 VPS 宕机或网络中断时，部署在同机上的告警进程一并失声，直到数小时后人工看盘才发现断线——必须用 **外部独立心跳探测**（Dead Man's Switch）监控主节点；
3. **在主备机共享同一把未绑 IP 的 API Key**：一旦人为误操作或云主机自动重启拉起旧实例，旧机就能静默复活并并发下单，彻底破坏单一写入者不变量；
4. **过度工程化引入自建 K8s / 多活集群**：对单人/小团队而言，运维分布式共识集群本身引入的配置故障概率远高于云单机年宕机概率；简单可靠的“单机 + 交易所原生保护单 + 吊销旧 Key 冷切”才是帕累托最优解。

---

## 关联卡片

- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [生产策略与参数灰度变更控制规范](../08-agent-workflows/production-strategy-change-control.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](trading-observability-alerting-and-dead-mans-switch.md)
- [案例尸检：网络维护暴露的六重缺陷——超时不取消、非原子资源与惊群重连](../07-postmortems-cases/case-network-partition-six-bugs-and-thundering-herd.md)
