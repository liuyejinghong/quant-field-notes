---
id: sys-jane-street-trading-systems-engineering-and-incremental-dag
title: "Jane Street 工程范式：类型边界、Incremental DAG 与尾延迟/测试纪律"
domain: 06-research-systems
subdomain: institutional-architecture
kind: architecture
markets: [equities, futures, options, multi-asset]
tags: [type-system, incremental-computation, dependency-graph, tail-latency, gc, expect-tests, trading-infrastructure]
evidence: practitioner
sources:
  - "Yaron Minsky (2011), OCaml for the Masses, Communications of the ACM, 54(11), 53–58, https://plv.mpi-sws.org/plerg/papers/minsky-ocaml-masses.pdf"
  - "Yaron Minsky, Effective ML (2010) 与 Effective ML Revisited (2011), Jane Street Tech Blog, https://blog.janestreet.com/effective-ml/ 与 https://blog.janestreet.com/effective-ml-revisited/"
  - "Umut A. Acar (2009), Self-Adjusting Computation: an Overview, Proc. ACM SIGPLAN Workshop on Partial Evaluation and Program Manipulation (PEPM '09), pp. 1–6, DOI 10.1145/1480945.1480946"
  - "janestreet/incremental（MIT License）src/incremental_intf.ml 接口文档：stabilize 按 height 非降序遍历 recompute heap 保证每个必要节点至多算一次、necessary 子图仅含可达观察者的节点、默认 cutoff 为 phys_equal 且可用 set_cutoff 替换、bind 带来额外 height 约束、depend_on 说明图含环时 stabilization 抛异常、max_height_allowed 默认 128, https://github.com/janestreet/incremental/blob/master/src/incremental_intf.ml"
  - "Jane Street Tech Blog (2026-10-13), Flex Model: an event-driven feature engineering system, https://blog.janestreet.com/flex-model-an-event-driven-feature-engineering-system/"
  - "Jane Street Tech Blog (2015-04-10), Building a lower-latency GC, https://blog.janestreet.com/building-a-lower-latency-gc/"
  - "Jane Street Tech Blog (2023–2024), Oxidizing OCaml: Locality & Data Race Freedom（local 栈分配与 shareable 模式）, https://blog.janestreet.com/oxidizing-ocaml-locality/"
  - "Jane Street Tech Blog (2017), Ironing out your development style, https://blog.janestreet.com/ironing-out-your-development-style/；(2023), The Joy of Expect Tests, https://blog.janestreet.com/the-joy-of-expect-tests/；(2025-12), Getting from tested to battle-tested, https://blog.janestreet.com/getting-from-tested-to-battle-tested/"
  - "Signals & Threads Podcast (2026-09), Wrestling the World into Rows（把市场描述为 anti-inductive 环境）, https://signalsandthreads.com/wrestling-the-world-into-rows/"
updated: 2026-12-13
summary: "四套可跨语言迁移的硬工程原则：用和类型与穷尽匹配删掉非法状态、用带 cutoff/coalescing 的增量 DAG 删掉重复计算、用切片 GC 与栈分配压平尾延迟、用行为快照与混沌测试锁住回归；但 DAG 一旦用于有状态事件流即静默丢事件。"
---

# Jane Street 工程范式：类型边界、Incremental DAG 与尾延迟/测试纪律

> **核心判断**：交易系统的可靠性不是靠"更小心地写代码"，而是靠把三类错误从结构上变得不可能发生——非法状态在类型层没有构造入口、重复计算在依赖图层没有执行机会、不可预期停顿在运行时层没有预算缺口。这四条原则与语言无关，Rust、C++、Python 都能落地；真正致命的部分恰好在它们管不到的地方：外部协议的语义变更，与"把有状态事件流塞进纯函数缓存"的误用。

| 原则 | 解决的问题 | 迁移载体 | 管不到的边界 |
| :--- | :--- | :--- | :--- |
| 类型驱动边界 | 非法状态可被构造并静默执行 | 和类型 + 穷尽匹配 | 交易所协议在既有字段内改语义 |
| 增量计算 DAG | 任一输入变动触发全量重算 | 依赖图 + 高度最小堆 + cutoff | 有状态的事件流特征 |
| 尾延迟控制 | GC 停顿与热路径分配尖峰 | 切片 GC + 编译期栈分配 | 分配率长期高于切片推进速率 |
| 测试与审查 | 回归被当成新特性合入 | 行为快照 + 小变更链 + 混沌仿真 | 机械接受新输出、快照固化错误 |

---

## 1. 类型驱动边界：把 $M \times 2^K$ 的状态空间压回合法子集

订单与连接状态最容易被写成一张扁平表：一个 `state` 枚举加 $K$ 个可空字段（会话号、最近心跳时刻、重连次数、错误码、待确认报单号……）。若枚举有 $M$ 个取值，该结构体可表示的状态数是 $M \times 2^K$，而业务上合法的组合通常只有 $M$ 个。多出来的那些组合不会报错，它们以空值检查、默认值和"这个字段这时候应该是空的"这类口头约定，散落在代码评审与值班手册里。

举个说明性的账：$M = 6$ 个连接状态、$K = 8$ 个可选字段，可表示状态 $6 \times 256 = 1536$ 种，合法状态 6 种——约 99.6% 的可表示状态是垃圾。这类系统的典型故障不是崩溃，而是"用未初始化的会话号发了撤单"、"在 Connecting 阶段读取了上一轮的 ping 超时"。

Minsky 在 *Effective ML* 与 *CACM* 的那篇 OCaml 论述里给的两条口号，正是针对这个账：**Make Illegal States Unrepresentable**（让非法状态无法表示）与 **Code for Exhaustiveness**（为穷尽性而写）。做法是把每个状态专属的字段绑定进构造子内部，而不是留在外面做可选字段：

```rust
enum Conn {
    Connecting { started_at: Instant },
    Connected { session_id: SessionId, last_pong: Instant },
    Disconnected { since: Instant, reason: DisconnectReason },
}

fn can_send(c: &Conn) -> bool {
    match c {
        Conn::Connecting { .. } => false,
        Conn::Connected { .. } => true,
        Conn::Disconnected { .. } => false,
    }
}
```

关键不在语法，而在**新增状态时编译器会不会叫**。假设交易所上线一个新的终态 `StpCanceled`，把它加进枚举后，上面每个 `match` 都会编译失败，工程师被迫逐个决策点复核语义。而一旦有人图省事写了 `_ -> 0`，编译器立刻认为该分支已被覆盖：新状态落进兜底分支，返回一个数值上完全合法、业务上完全错误的 0（0 股、0 敞口、0 风险），既不 panic 也不报警。这就是通配符分支的真实危害——它不是"少写几行"，而是把编译期穷尽性检查换成了运行时的静默默认值。

| 能力 | OCaml | Rust | C++ | Python |
| :--- | :--- | :--- | :--- | :--- |
| 和类型（可携带各自字段） | variant | `enum` | `std::variant` | `Union` 数据类 |
| 穷尽性检查 | 编译器强制 | `match` 强制 | `std::visit` 半自动，需静态断言兜底 | 无编译期检查，靠 `assert_never` 与严格类型检查器 |
| 空值表达 | `option` | `Option<T>` | `std::optional` | `Optional` 加运行时校验 |

Python 没有编译期穷尽性，只能把状态转移收口到单一入口函数、在兜底分支调用 `typing.assert_never` 并跑严格类型检查，把"漏分支"从静默降级为测试期报错。

**边界**：类型系统约束的只是**进程内**数据模型的自洽性。它能保证你不会把 Disconnected 当成 Connected 使用，却无法阻止交易所升级后在既有字段值内改变撮合语义（例如 IOC 局部成交的回报顺序调整），也无法阻止行情源推送一笔价格合理的错价。类型安全的系统会"类型正确地"做出错误决策。因此类型防线必须与运行时不变式断言、日终对账、以及回放/影子仿真并联使用，参见[确定性事件回放与影子镜像](deterministic-event-replay-and-shadow-mirroring.md)。

---

## 2. 增量计算 DAG：把重算范围收缩到受影响子图

`Incremental` 的学术源头是 Acar 的自调整计算（self-adjusting computation）：输入发生局部扰动时，只需重算依赖图中受影响的部分，而不是整体重算。Jane Street 的实现把这套理论工程化为一个可用的库，其接口文档把机制写得比任何二手介绍都清楚，值得逐条对照：

- **节点两极**：输入是 `Var`，观测根是 `Observer`。只有位于某个已观察节点的上游可达子图里的节点才是 **necessary**，死分支不参与计算——这与"惰性求值"不同，它省掉的是整棵永远不会被读的子树。
- **拓扑高度与稳定化**：每个节点带一个整数 `height`，对任意边 $u \to v$ 满足 $h(u) < h(v)$。输入变更后，脏节点进入 **recompute heap**，`stabilize()` 反复取出高度最小的节点重算，因此任意节点被计算时其所有上游都已稳定，且**同一稳定化周期内每个必要节点至多计算一次**。这一条就是"消除 glitch"的完整证明：不是靠去重表，而是靠全序调度。
- **复杂度**：通用最小堆口径为 $O(|V_{\text{dirty}}| \log |V_{\text{dirty}}|)$，而 `janestreet/incremental` 利用小整数高度桶数组把单次出堆均摊至接近 $O(1)$；相较全量重算的 $O(|V| + |E|)$，差距随图变宽而放大。一个说明性的规模感：两万节点的组合风险图里，单个 mid 变动若只牵动 30 个下游节点，重算次数从两万次降到 30 次。
- **Cutoff（截断传播）**：默认 cutoff 是 `phys_equal`——新旧值物理相等即终止向下游传播。这就是"价格没跨 tick 就不重算 Greeks"的实现方式，可用 `set_cutoff` 换成自定义谓词（按 tick 舍入、或相对容差 $\lvert \Delta \rvert < \epsilon$）。注意 `phys_equal` 对浮点节点是偏弱的判据：它不看业务意义上的"相等"，因此浮点抖动、`0.0` 与 `-0.0` 的位模式差异都会击穿截断，实际项目里几乎总要自定 cutoff。
- **Coalescing（更新合并）**：两次 `stabilize()` 之间对同一 `Var` 的多次写入只保留最终值。这正是"行情 10 微秒内来了 5 个 tick，风险只按最新盘口算一次"的机制。
- **动态 `bind` 与环检测**：切换左值会让右侧构造的整段子图失效并按新配置重建；文档明确建议能用静态 `map` 就不要用 `bind`，并给 `bind` 追加了额外的高度约束以保证稳定化顺序；接口文档在 `depend_on` 处同时明确，一旦依赖图出现环路，`stabilize` 会直接抛异常。
- **高度上限**：`max_height_allowed` 默认 128，高度越大堆数组越长，接口文档直接提醒"高度要小"，调大需自行承担性能退化。

把这几条串起来，`Incremental` 的真实定位就清楚了：它是一个**纯函数映射的增量缓存层**。"纯"不是风格偏好，是正确性前提。

---

## 3. 根本失效边界：当 DAG 遇上事件流，丢失是静默的

2026 年 10 月的 *Flex Model* 文章记录了这套架构的一次关键演进：Jane Street 替换了自 2012 年上线、主文件膨胀至约 1.7 万行的旧单体特征系统（直接动因是缺乏可组合性、新增一个比率特征竟需改动 19 个文件）；而在设计新框架时明确**不选用 `Incremental`**，核心原因正是**语义错配**。

```mermaid
flowchart LR
    subgraph SNAP["状态快照 DAG：只关心当前值"]
        A1["Var: 当前 mid"] --> A2["map: 组合 Greeks"]
        A2 --> A3["Observer: 风险面板"]
    end
    subgraph EVT["事件流图：关心每一条事件"]
        B1["逐笔成交事件"] --> B2["有状态聚合: 最近 10 笔 (成交价 - 当时 mid)"]
        B2 --> B3["特征输出"]
    end
```

设目标特征是"最近 10 笔成交的成交价与当时 mid 之差的均值"。若把它实现为依赖"当前成交价"这个 `Var` 的 `map` 节点：

1. 连续两笔成交价都是 100（同一价格档位连续吃单，现实里非常常见），第一笔触发重算，第二笔被 `phys_equal` cutoff 判定"值没变"而终止传播——**第二笔事件直接从特征里消失**，滚动窗口停留在 9 笔有效事件上；
2. 两次 `stabilize()` 之间来了 4 笔成交，coalescing 只保留最后一笔——**中间 3 笔事件被丢弃**。

最危险的地方在于它不抛异常：特征值仍然是"最近 10 笔"的形状、量级正常、分布正常，回测里没人看得出来，实盘里表现为因子与成交强度脱钩。这类特征的正确载体是事件驱动流图：事件入队、逐条累积状态、每次事件后产出新特征值，绝不允许任何"值未变即跳过"的优化。

判断一个节点属于哪一类，只需问三个问题：

| 判定问题 | 是 → 快照 DAG | 否 → 事件流图 |
| :--- | :--- | :--- |
| 输出是否只依赖当前输入集合？ | 是 | 否，依赖事件顺序与重数 |
| 是否需要"每一条"事件都影响结果？ | 否 | 是，同价事件也必须计入 |
| 丢掉任意一条中间事件后结果是否不变？ | 是 | 否 |

三问只要有一个落在右列，就不能放进纯映射 DAG。这条分界也与内存布局相呼应：`Incremental` 的节点是带多字段的堆记录，维护 necessary 状态与高度堆本身有开销，它适合"输入多、观测点少、重算贵"的风险与特征聚合，不适合纳秒级逐笔热路径，后者请走[中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)里的定长结构路线。

---

## 4. 尾延迟：均值和 P50 是给汇报用的，P99 才是给风控用的

GC 语言做低延迟系统的核心矛盾是停顿分布，而不是吞吐。Jane Street 披露的两条做法都能跨语言迁移。

**工作量平滑（Major GC 切片）**：不把整堆标记-清扫压成一次长停顿，而是把 GC 工作量拆成小片，投进环形缓冲区跨周期分摊；应用还可以在空闲窗口主动推进切片，提前"预支"掉未来的一段延迟预算。原文披露，该机制在真实生产应用中几乎无需调参即可**将尾延迟降低约 3 倍**。必须记住它的成立前提：**切片推进速率要长期高于分配速率**。一旦分配速率反超，切片在缓冲区里积压，最终还是要在某次 `stabilize` 或某次分配上一次性还清，尾延迟会以更难看的方式回归。

**编译期局部性（`local` 模式与栈分配）**：OCaml 侧引入的是一套轻量 Mode 系统，用类型标注静态证明某个值不会逃逸出当前栈帧，于是它可以直接栈分配、随栈帧弹出即回收，热路径做到零堆分配；同一 Mode 系统还通过 `shareable` 模式提供静态无数据竞争保证（并配合 uniqueness/linearity 约束可变共享）。其他语言的等价手段：

| 语言 | 零分配热路径手段 | 常见误用 |
| :--- | :--- | :--- |
| Rust | 生命周期约束、`SmallVec`、栈上固定容量缓冲、预分配 arena | 在逐笔路径上 `clone()` `Arc`、用 `Box` 装箱临时值 |
| C++ | 栈对象 + `std::pmr` 单调资源、`reserve` 预留、SBO | 热路径 `new`、`std::string` 拼接日志、`shared_ptr` 引用计数抖动 |
| Python | 预分配 NumPy 缓冲、复用对象池、避免逐 tick 建字典 | 每个 tick 新建 dict/list、字符串格式化进热路径 |

原则一致：**热路径不产生垃圾，冷路径才允许 GC 收拾**。这与类型边界、DAG 边界是同一思路的三个投影：把不确定性从执行期赶回设计期。

---

## 5. 测试、审查与反归纳文化

工程纪律在海量小变更的场景里最容易崩，Jane Street 公开的三件工具分别对应三个失效点。

**Expect Tests（行为快照）**：把函数执行的行为轨迹（输入、输出、副作用序列）直接写进源码作为可审阅文本，测试失败时 diff 展示"行为变了什么"，而不是只报一个断言号。它的价值在于让评审看见行为差异；它的风险也在这里——重构时最省事的动作是"接受新输出"，一旦机械接受，快照就从护栏变成错误的固化器。防线是把它与属性测试、确定性混沌仿真配对：快照锁住已知路径，属性测试覆盖未枚举输入，混沌仿真验证状态机在异常序列下的不变式。

**Iron（小变更高速审查）**：把改动切成几十到几百行的小块，链式审查，并明确"审查优先于写新代码"。小变更让缺陷的搜索空间与变更规模同阶，而不是让审查者在一个三千行 diff 里靠体力找逻辑错误。

**夜间混沌测试**：*Getting from tested to battle-tested* 里记录了一类典型缺陷——某个 bug 只在"进程重启、从快照恢复状态、且环形缓冲区尚未填满"的时间窗内触发。单测覆盖不到，常规回放也覆盖不到，因为两者都不会构造"恢复后未预热"这个中间态。这类缺陷提示一条通用检查项：**所有依赖"缓冲区已有 N 条数据"的指标，都必须显式定义 $N$ 不足时的行为**，而不是让除零、读空或读到上一轮残值来决定。

**反归纳（anti-inductive）市场观**：*Wrestling the World into Rows* 将市场定性为会针对观察者动态调整的反归纳环境——历史规律一旦被发现即会被套利消耗，因此研究与培训须将逆向选择与对手方基准率置于首位（关于该范式与机构组织架构的映射，详见[顶级量化机构架构对比：多经理 Pod Shop、Center Book、单一大模型池与结构化做市](multi-manager-pod-shop-vs-single-book-architecture.md)）。

---

## 失效边界与反面证据

1. **类型安全不等于业务正确**。和类型能删掉非法状态组合，却删不掉"合法但语义错误"的路径：状态机自洽、字段全部有值、枚举全部覆盖，而决策依据本身就错。类型系统不替代对账、不变式断言与影子仿真。
2. **外部协议语义静默变更**。交易所可以在不改字段名、不改枚举值的前提下改变撮合或回报顺序；上游行情源可以推送结构合法、数值异常的报文。此时强类型系统会"安全地"执行错误决策，唯一防线是运行时校验与跨源比对。
3. **DAG 误用于有状态事件流**。这是本节最贵的一类错误：cutoff 吞掉同价事件、coalescing 丢弃中间事件，且没有任何异常抛出。凡特征语义包含"每一条"或"顺序"的，必须走事件流架构。
4. **切片 GC 只平滑不移除**。总 GC 工作量不变；当分配速率长期高于切片推进速率时，积压终将以更差的形态一次性结算。切片化改善的是分布形状，不是容量上限。
5. **快照测试的自我欺骗**。Expect Tests 的便利性与其风险同源：批量接受新输出可以让一个真实回归以"测试通过"的形式入库。任何"更新快照"的操作都应视为行为变更，需要与代码变更同等强度的评审。
6. **通用增量框架不适合纳秒级热路径**。节点是重量级堆记录，高度堆与 necessary 状态维护都有常数开销；把逐笔撮合逻辑塞进通用 DAG，通常比手写定长结构慢一个量级以上。
7. **不要把工程原则读成语言布道**。三种语言都有对应实现，差别在保证强度，不在可行性。

---

## 关联卡片

- [中高频交易工程基础：零拷贝、无锁队列、时钟同步、WebSocket 断线重连与幂等状态机](low-latency-cpp-rust-quant-basics.md)
- [确定性事件回放与影子镜像：五类非确定性根因、四支柱状态机与意图差分](deterministic-event-replay-and-shadow-mirroring.md)
- [Mock 交易所混沌测试与不变量断言：十二类故障注入矩阵、DST 架构与安全/活性对偶](mock-venue-chaos-testing-and-invariant-assertions.md)
- [多交易所统一抽象层的语义泄露与能力矩阵架构](multi-venue-adapter-semantic-leaks-and-capability-matrix.md)
- [顶级量化机构架构对比：多经理 Pod Shop、Center Book、单一大模型池与结构化做市](multi-manager-pod-shop-vs-single-book-architecture.md)
- [双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线](pit-feature-store-asof-join-and-scheduling-dag.md)
- [盘中实时组合风险引擎：双速增量 Greeks、二维压力网格与自动去杠杆防振荡](realtime-portfolio-risk-greeks-and-stress-streaming.md)
- [Jane Street 高性能工程：消息总线索引、IPT 追踪剖析、分配器权衡与零分配热路径](jane-street-performance-engineering-profiling-allocators-and-message-bus.md)
- [Point72/csp 反应式流式 DAG 架构评析：回测实盘同构、事件时钟对齐与边界陷阱](point72-csp-reactive-dag-architecture.md)
