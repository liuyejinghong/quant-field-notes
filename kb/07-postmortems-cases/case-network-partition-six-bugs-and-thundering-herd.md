---
id: case-network-partition-six-bugs
title: "案例尸检：网络维护暴露的六重缺陷——超时不取消、非原子资源与惊群重连"
domain: 07-postmortems-cases
subdomain: reliability-incident
kind: case-study
markets: [multi-asset]
tags: [postmortem, network-partition, kafka, dns, glibc, thundering-herd, timeout, file-descriptor, socket-leak, resource-exhaustion]
evidence: empirical
sources:
  - "Jane Street Tech Blog, How recurring network maintenance exposed 6 bugs, https://blog.janestreet.com/how-recurring-network-maintenance-exposed-6-bugs/"
  - "glibc Bugzilla Bug 23005 (reported 2018-03-27, fixed in 2.28), Crash in __res_context_send after memory allocation failure, https://sourceware.org/bugzilla/show_bug.cgi?id=23005"
updated: 2026-12-20
summary: "网络分区 15–25 分钟触发六重缺陷链：glibc 半初始化崩溃、bind 失败漏关 UDP socket、Async 14 年 DNS 超时缺口、Kafka 重试不取消、bootstrap 重复查询与 FD 上限降 8 倍；预测 27,000 连接惊群与日志 27,898/27,786 吻合。"
---

# 案例尸检：网络维护暴露的六重缺陷——超时不取消、非原子资源与惊群重连

> **核心判断**：多步故障链的根因不是单个 bug，而是“超时不取消 + 非原子初始化 + 共享资源聚合耗尽 + 逐步暴露”叠加；修复必须在每一层闭环。

---

## 1. 事故背景与三幕时间线

Jane Street 周末网络维护时，单个机柜可能断网 15–25 分钟；内部 Kafka 基础设施本应在此后反弹并重连。连续数月出现进程 segfault、泄漏数十万 socket、恢复瞬间半百万 TCP 连接洪峰。

- **基础设施**：Kafka relays 与 consumer-group monitors 每台机器跑数十个（事故机 79 个），每个进程维持大量连接并持续刷新 broker metadata 与重解析主机名。
- **两条 DNS 路径**：glibc resolver 经 `{Core,Async}_unix`（`Unix.Host.getbyname` → `gethostbyname_r`，跑在 Async 线程池上）；内部 `dns-lib`（OCaml DNS 客户端，自建 UDP socket 直接访问 nameserver）。Async DNS 节流把 glibc 查询限制在池的一半，`dns-lib` 不走节流。
- **主流程**：4 月 segfault 潮（Act I）→ 5 月发现单进程 30,469 个未绑定 UDP socket 与 FD 逼近 32,768 上限（Act II）→ 7 月恢复瞬间 474,033 TCP 连接惊群、两个 relay 撞上 FD 上限（Act III）。
- **既有前兆**：2025-08 维护后已有一个 relay 残留 145k 未绑定 UDP socket，当时重启带过。
- **新增因素**：内部 job runner 迁到 systemd user services 后未应用 `/etc/security/limits.d` 覆盖，Kafka 支持进程 soft nofile 从 262,144 降到其主机上 systemd user service 的默认 soft limit 32,768（降为 1/8，因子 8）。迁移 3 月底先覆盖 10% 生产机、5 月全量。

---

## 2. 六重缺陷的因果链

1. **glibc 2015 年引入的 resolver 半初始化（影响 2.22–2.43）**：`__res_iclose` 清空 `nsaddrs[]` 却未清 `nscount`，而提交把缓存有效标志改用 `nscount`；`res_init()` 在 `fopen("/etc/resolv.conf")` 遇 EMFILE 或 malloc 失败时半初始化，留下 `nscount=3` 但 `nsaddrs[0..2]=NULL`；下一次同线程 `gethostbyname` 在 `sock_eq` 解引用 NULL segfault。它与 2018 年 glibc bug 23005（2.28 修复）崩溃形态相同但机制不同。本次 bug 由跨库同线程协作触发：`Async_unix` 成功查找初始化 `_res` → `dns-lib` 调 `res_init` 失败污染 `_res` → 同线程 Async 查找崩溃。50 线程池下靠概率撞上，单线程池可稳定复现；文章报告上游修复随 2.44 发布（glibc Bugzilla 34154，2026-05-15 报告）。同签名 coredump 在公司内部各系统（交易、研究、基础设施乃至 Chrome）多年出现。
2. **socket-then-bind 泄漏**：socket 库先 `socket(SOCK_DGRAM)` 再 `bind(0.0.0.0:0)`；若 bind 因 EADDRINUSE 失败，fd 未关闭，每次失败泄漏一个未绑定 UDP socket。用 `LD_PRELOAD` 注入 bind 失败即可复现（fd 20、21、22… 持续增长；修复后永远复用 fd 20）。
3. **Async `Tcp.connect_sock` 超时不覆盖 DNS（2012 年回归，潜伏 14 年）**：DNS 解析 `remote_address()` 先于 timeout/interrupt 启动；2012-01 为支持 Unix socket 拆分 `connect_sock_gen` 时把解析移到超时外，相邻提交中未讨论该语义变化。DNS 正常时无差异；分区时查询堵在 Async DNS 节流队列里。
4. **Kafka client retry loop 超时不取消底层 attempt**：`Timeout.with_timeout` 返回 `Timeout` 后底层 deferred 仍继续运行并等待建连，retry loop 却继续下一轮。
5. **Kafka bootstrap 并发查找重复**：内网 metadata server 负责定位 broker，同一 endpoint 的并发查询各做一次查找（含 DNS）；bootstrap 代码早有 `CR-someday` 注释要求缓存 pending 请求但未实现。
6. **job runner 迁移丢失 FD 上限覆盖**：见上，soft limit 从 262,144 降至 32,768。

**资源放大**：`net.ipv4.ip_local_port_range = 32768 60999`，全机共享 28,232 个临时端口；约 28k 端口分给 79 个进程仅约 358 端口/进程；`dns-lib` 并行向 3 个 nameserver 发查询，少量并发即可耗尽端口。端口耗尽期间 bind 持续失败并泄漏 socket，制造 FD 压力，反过来触发缺陷 #1 的 `res_init` 失败。

---

## 3. 数量闭环：让假设预测数字

- 分区持续 **1,435 秒**（07:22:19–07:46:14）；每请求失败周期约 80 秒 → 约 **18 个周期**；每个 relay 约 **1,500 个 consumer groups** → 预测 18×1,500 = **27,000 次连接尝试**。
- 日志实测：两个存活 relay 分别 **27,898** 与 **27,786** 次连接尝试；恢复后监控分别 **27,927** 与 **28,099** 个打开 FD。约 10 分钟后回落，匹配 Kafka broker 端 `connections.max.idle.ms` 默认 **600 秒**。
- Act III 恢复瞬间 TCP 从 **429** 升至约 30 秒内峰值 **474,033**；5 月也出现 TCP 惊群峰值 **249,288**、维持 >200,000 约 25 秒，但被 socket 泄漏掩盖。
- Act II UDP：单进程 `lsof` 显示 30,607 行、其中 UDP 30,469；整机口径（`sar`）下，分区期间已绑定 UDP 顶在 **24,835**（临时端口总量 28,232），总 socket 超 **580,000**；恢复两天后整机总 socket 仍停在 **354,195**，较最初 9,497 多约 345,000 泄漏。
- **UDP 激增的最佳解释（未直接证实）**：broker 主机名走受节流的 glibc 路径，而发现 metadata server 地址走不受节流的 `dns-lib` / service discovery，分区期间持续重试放量；日志抓到 `bind 0.0.0.0:0 EADDRINUSE`。

---

## 4. 修复与可迁移工程守则

**分层修复**：

- glibc：`res_init` 对失败重建做优雅处理，不再留下半初始化 resolver（上游修复随 2.44 发布）。
- socket 库：bind 失败时关闭已创建的 socket。
- Async：`Tcp.connect_sock` 的 timeout 覆盖 DNS 解析（下一个公开版本）；无法取消 glibc lookup，但迟到的结果不会再发起无人等待的连接。
- Kafka client：retry 取消过期 blocking attempt 并清理连接工作；bootstrap 缓存 in-flight endpoint lookup，让并发请求共享一次查询。
- job runner：补回受迁移影响的 FD 上限覆盖，并审计其他使用同一 runner 的系统。

**可迁移守则**：

1. **timeout 不等于 cancellation**：确认 timeout 覆盖会 hang 的操作，并检查晚到完成是否仍消耗资源或产生副作用。
2. **多步设置必须 failure-atomic**：用 `setrlimit` 逼 `res_init` 失败、`LD_PRELOAD` 逼 bind 返回 EADDRINUSE、单线程 Async 池固定跨库顺序，直接测试失败路径。
3. **让假设预测一个数字**：retry storm 理论预测约 27,000 次连接，与日志、FD 数与 10 分钟排空同时对上，才把故事提升为高置信解释。
4. **按资源共享作用域建模**：FD 上限是进程级，临时端口是全机级；单进程看似合理，聚合需求仍会打爆主机资源。
5. **广泛部署不等于正确**：2015 年的 glibc bug 与 2012 年的 Async 回归能在平稳条件下潜伏十余年；必要时读下一层源码。

---

## 5. 失效边界与审查清单

- UDP 分支是“最可能解释”，作者明确未在事后验证，不能当作已证实结论。
- 端口数、进程数、FD 上限、峰值连接数均为 Jane Street 内部环境与特定月份观测，不能外推为行业常数。
- `res_init` 崩溃复现需要 FD 或内存压力 + 同线程先后顺序；50 线程池下概率低，不能因线上难复现而忽略。
- 迁移审查清单：核对进程 `RLIMIT_NOFILE` 与 systemd 配置；计算全机共享 ephemeral port 预算；检查 DNS/连接 timeout 是否覆盖解析；检查 retry 是否取消底层 attempt；检查 bootstrap 是否去重并发查询。

---

## 关联卡片

- [整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂](../06-research-systems/host-failover-dr-and-single-writer-guard.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](../06-research-systems/trading-observability-alerting-and-dead-mans-switch.md)
