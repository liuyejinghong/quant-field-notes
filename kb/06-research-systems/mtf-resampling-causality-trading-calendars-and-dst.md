---
id: sys-mtf-resampling-causality-trading-calendars-and-dst
title: "多周期重采样因果契约、全球交易日历与时区/DST 工程防线"
domain: 06-research-systems
subdomain: data-engineering
kind: architecture
markets: [equities, futures, currencies, crypto-perp]
tags: [mtf-resampling, lookahead-bias, pandas-resample, merge-asof, trading-calendars, dst-pitfall, timezone, exchange-calendars]
evidence: practitioner
sources:
  - "gerrymanoim/exchange_calendars（Apache-2.0，HEAD eb6e13dbd430ab3dfc9770d19a419defa99b626f @ 2026-11-29）源码审计：exchange_calendar.py、exchange_calendar_{xnys,cmes,xshg,xhkg}.py"
  - "rsheftel/pandas_market_calendars（MIT，HEAD 4d7203ee8f94345d74abd191eca4a066f4dd6d11 @ 2026-12-14）源码审计：market_calendar.py、calendar_utils.py、calendars/{nyse,forex}.py"
  - "quantopian/trading_calendars（Apache-2.0，HEAD 19c4b677f131 @ 2021-01-20，pushed_at 2023-07-17，archived=false）仓库元数据与 README 审计：README 自述 unmaintained"
  - "eggert/tz etcetera（HEAD 575a0b1a3863 @ 2026-12-15，public domain）源码审计：POSIX 正号表示西经时区，Etc/GMT+5 = UTC-5，Etc/GMT-8 = UTC+8"
  - "pandas 2.3.3 DataFrame.resample / merge_asof 本地 inspect 与行为探针：closed=None,label=None 对 1min/1h/1D 解析为 left/left、对 W/ME 解析为 right/right；merge_asof 默认 direction='backward', allow_exact_matches=True"
updated: 2026-12-17
summary: "日内/日频（min/h/D）的 resample 默认 left/left 会提前打标造成 1 根前视（W/ME 为 right/right）；须显式 closed/label 加 merge_asof 与前缀不变性验收，并审计日历库与 Etc/GMT 反转。"
---

# 多周期重采样因果契约、全球交易日历与时区/DST 工程防线

> **核心判断**：多周期特征失真有两条不报错的暗线：一是 `pandas.resample` 在日内与日频（`min`/`h`/`D`）默认把高周期 K 线时间戳盖在区间左端（`W`/`ME` 反而默认右端），HTF→LTF 连接时提前泄露整根未来；二是交易日历与时区默认值把未知开闭市、DST 切换和 POSIX 符号反转静默吸收。必须用显式 `closed`/`label` 契约、`merge_asof` 与前缀不变性验收，配合源码级日历审计和 IANA 地区时区名固化。

---

## 1. MTF 重采样因果契约：`pandas.resample` 默认陷阱与前缀不变性

### 1.1 可用时刻的形式化定义

把任意一根高周期 K 线写成左闭右开区间 $B_k = [t_k^{\text{open}}, t_k^{\text{close}})$。因为区间右端点本身不属于该根 K 线，其聚合摘要 $H_k$ 最早只能在收盘时刻确定：

$$t_{\text{avail}}(B_k) = t_k^{\text{close}}.$$

任何 HTF→LTF 的特征连接都必须满足因果可用约束：

$$t_{\text{avail}}(B_k) \le t_{\text{decision}}.$$

若把 K 线时间戳打在左端 $\ell_k = t_k^{\text{open}}$，再在 $t_{\text{decision}} = t_k^{\text{open}} + \delta$（$0 < \delta < \Delta_{\text{HTF}}$）做向后 as-of 连接，匹配条件只检查 $\ell_k \le t_{\text{decision}}$，于是把尚未收盘的 $H_k$ 挂到了提前决策上；泄露长度为 $\Delta_{\text{HTF}} - \delta$。以 1 分钟 LTF 接 1 小时 HTF 为例，在 `09:01` 决策即可拿到标着 `09:00`、实际由 `09:00–10:00` 全小时算出的值，凭空获得最多 59 分钟未来信息。

### 1.2 `pandas 2.3.3` 实测默认值

`DataFrame.resample(rule, axis=no_default, closed=None, label=None, convention='start', kind=no_default, on=None, level=None, origin='start_day', offset=None, group_keys=False)` 在 `closed=None, label=None` 时并非统一左闭左标，而是随频率分叉：

| `rule` | `closed` 解析结果 | `label` 解析结果 | 工程后果 |
| :--- | :---: | :---: | :--- |
| `1min` / `1h` / `1D` | `left` | `left` | 标签位于 bin 左端，早于 `t_close`；直接接入 LTF 即前视 |
| `W` / `ME` | `right` | `right` | 标签位于 bin 右端；仍须显式声明，且不能假设所有频率都是 `left/left` |

这意味着 `df_1m.resample('1h').agg(...)` 会把 `[09:00, 10:00)` 的整小时聚合值打上 `09:00` 时间戳。随后用默认的 `pd.merge_asof(..., direction='backward', allow_exact_matches=True)` 把它连接到 `09:01` 的 LTF 行时，`09:00 <= 09:01` 命中，于是 `09:01–10:00` 的 59 分钟未来全部泄漏。常见的“往后 `shift(1)`”补救只对规整连续 bar 近似成立，遇到缺失 bar、半天市或未闭合尾箱仍会错位；正确修法是让标签本身等于可用时刻。

| 时刻（UTC） | 发生事件 | 默认 `1h` 左闭左标的后果 | 因果契约下的可见性 |
| :--- | :--- | :--- | :--- |
| 09:00 | `[09:00,10:00)` 箱开始，仅 09:00 分钟已收盘 | 已生成占位行 | 尚未闭合，不可见 |
| 09:01 | LTF 决策 | 后向匹配标签 `09:00`，读到整点聚合 | 只能读到 `label <= 09:01` 的已闭合 HTF |
| 09:59 | LTF 决策 | 仍匹配标签 `09:00`，泄露最后 1 分钟 | 仍不可见，必须等 10:00 |
| 10:00 | HTF 箱收盘 | 标签仍在 `09:00`，此刻才真正完成 | `label='right'` 标为 10:00，自此刻起可见 |

### 1.3 因果连接与前缀不变性验收

以下片段给出最小可用契约：聚合阶段显式 `closed='left', label='right'`，连接阶段统一走 `merge_asof(direction='backward')`，并用截断未来数据后的逐值对比验收前缀不变性：

```python
import pandas as pd

def causal_features(df_1m):
    # 前提：ts 为 tz-aware UTC 的 bar-open/事件时间戳（若为 close 标需先统一口径）
    htf = (df_1m.set_index("ts")["px"]
           .resample("1h", closed="left", label="right")  # [09:00,10:00) -> 标签 10:00
           .last().rename("htf_close").reset_index()
           .rename(columns={"ts": "htf_ts"}))
    return pd.merge_asof(
        df_1m.sort_values("ts"), htf.sort_values("htf_ts"),
        left_on="ts", right_on="htf_ts", direction="backward",
        allow_exact_matches=True,  # 仅当 t_close 事件先于决策处理；否则 False
    )

t1 = pd.Timestamp("2026-03-10 10:30", tz="UTC")
full = causal_features(df_1m)
m = full["htf_ts"].notna()
assert (full.loc[m, "htf_ts"] <= full.loc[m, "ts"]).all()
trunc = causal_features(df_1m[df_1m["ts"] <= t1])
a = full.loc[full["ts"] <= t1, ["ts", "htf_close"]].reset_index(drop=True)
b = trunc[["ts", "htf_close"]].reset_index(drop=True)
pd.testing.assert_frame_equal(a, b)  # 前缀不变性 F(X_{1:T_1})[t] == F(X_{1:T_2})[t]
```

前缀不变性的正式表述是：对任意 $T_1 < T_2$ 与全部 $t \le T_1$，

$$F(X_{1:T_1})[t] \equiv F(X_{1:T_2})[t].$$

它一次性排除了 `bfill`、居中滚动窗口、全样本标准化、以及任何以未来数据端点决定过去分箱的写法。`allow_exact_matches` 不是纯 API 细节：当 `htf_ts == ts`（恰好等于 HTF 收盘时刻）时，`True` 表示该根 HTF 已先于决策事件完成，`False` 表示决策严格早于收盘事件。系统必须固定同一时间戳下“收盘事件先于信号计算”的处理顺序，否则同一时刻的边界行会随事件循环顺序漂移。另需注意：流式场景中当前尚未闭合的 HTF 箱只存在于内存重采样器中，只能读取 `htf_ts <= now` 的已闭合箱，不能直接取 `.iloc[-1]` 当最新特征。

重采样四个参数的业务含义需要一起固化，不能只改其中一项：

- `closed` 决定端点归属：`left` 表示 $[t, t+\Delta)$，`right` 表示 $(t, t+\Delta]$；与交易所日历的 `side` 对齐前必须先固定端点包含关系。
- `label` 决定行时间戳：`right` 让时间戳等于 $t_{\text{close}}$，天然等于可用时刻；`left` 把时间戳放在 $t_{\text{open}}$，需要额外延迟表才能补救。
- `origin` 与 `offset` 决定分箱锚点：保持 `origin='start_day'` 或显式固定锚点，禁止让锚点随数据末端漂移。
- `on`、`level` 与 `convention` 决定索引语义：对齐前统一为 UTC 时间戳列，避免 `Period` 与 `Timestamp` 混用或把时间索引留在两个不同层上。

---

## 2. 全球交易日历库源码审计：`exchange_calendars` vs `pandas_market_calendars`

### 2.1 三个库的源码级对比

下表只记录源码实读到的默认值与行为，不把 README 宣传当契约：

| 库（许可证 / HEAD） | 时间边界与 API 默认 | 覆盖市场、breaks 与特殊休市 | 选型结论 |
| :--- | :--- | :--- | :--- |
| **`gerrymanoim/exchange_calendars`**（Apache-2.0，`eb6e13dbd430` @ 2026-11-29） | `side` 默认 `'left'`：session open 与 `break_start` 计入交易分钟，session close 与 `break_end` 不计入；`adhoc_holidays` 基类默认返回空列表 | XNYS（`America/New_York`，09:30–16:00，`regular_early_close` 13:00，含 `September11Closings` / `HurricaneSandyClosings` / `USNationalDaysofMourning`）；CMES（`America/Chicago`，open 17:00、close 16:00、`open_offset=-1`，含 `USNationalDaysofMourning`）；XSHG（`Asia/Shanghai`，09:30–11:30 / 13:00–15:00，节假日硬编码 1999–2026）；XHKG（`Asia/Hong_Kong`，09:30–12:00 / 13:00–16:00，2011-03-07 前 10:00 开盘，早收 12:30、2011-03-07 起 12:00） | 社区活跃，交易所级 session/break 与临时休市覆盖更细；默认 `side='left'` 必须与重采样 `closed` 约定显式对齐 |
| **`rsheftel/pandas_market_calendars`**（MIT，`4d7203ee8f94` @ 2026-12-14） | `schedule` 默认 `tz='UTC'`、`start=market_open`、`end=market_close`、`force_special_times=True`、`interruptions=False`；`open_close_map` 为 `market_open=True`、`market_close=False`、`break_start=False`、`break_end=True`、`pre=True`、`post=False`；`date_range` 与 `date_range_htf` 默认 `closed='right'`，且两者不是同一 API | NYSE 常规 09:30–16:00 ET（`market_open` 自 1985-01-01 起），`pre` 04:00 ET、`post` 20:00 ET；`ForexExchangeCalendar` 用 `America/New_York`，`market_open` 17:00（`-1 day`）至 17:00，`weekmask Mon-Fri`（周日 17:00 ET 开盘） | 适合 pandas schedule 工作流、ETH/breaks 与 FX 17:00 rollover；默认 `closed='right'` 与 `side='left'` 在收盘端点天然差 1 分钟 |
| **`quantopian/trading_calendars`**（Apache-2.0，`19c4b677f131` @ 2021-01-20，pushed 2023-07-17，`archived=false`） | README 明示 `unmaintained`，HEAD 停在 2021-01-20，并指向上述两个替代库 | 不再跟进新交易所规则与临时休市 | **新项目禁用**：`archived=false` 不等于活跃维护，不可作为生产依赖 |

### 2.2 关键 API 契约解读

- **`side='left'` 的分钟集合语义**：XNYS 一个 09:30–16:00 常规交易日按左闭右开计 390 个分钟点（09:30 至 15:59），16:00 收盘点不计入；午休场景中 `break_start` 计入而 `break_end` 不计入。`pandas_market_calendars` 的 `date_range(..., closed='right')` 则把右端点纳入区间，两者拼在一起会让收盘边界与午休起止出现 1 分钟系统性错位，进而破坏 K 线数量、收盘竞价归属和缺口检测。
- **`adhoc_holidays` 是代码里的静态补救**：XNYS 的 `USNationalDaysofMourning`、`September11Closings`、`HurricaneSandyClosings` 都只能通过升级包或维护覆盖列表获得；`XSHG` 的节假日表硬编码到 1999–2026，并不意味着 2027 年及以后会自动跟随官方公告。
- **`pandas_market_calendars` 的 `open_close_map` 与 `date_range`/`date_range_htf` 不可混用**：前者决定 `schedule` 各时段的开闭映射（`pre` 04:00 ET、`post` 20:00 ET），后者分别产出单日区间与更高周期区间序列，默认 `closed='right'` 也需与下游 `resample` 的 `closed/label` 逐项核对，不能假定同签名同语义。

---

## 3. 时区、夏令时错位与 POSIX `Etc/GMT` 符号反转防线

### 3.1 美英/欧盟 DST 错位窗口

依据 IANA `tz` 规则，美国夏令时从 3 月第 2 个周日持续到 11 月第 1 个周日；英国与欧盟从 3 月最后一个周日持续到 10 月最后一个周日。两个切换日历不对齐，导致每年出现两段“纽约–伦敦偏移从 5 小时缩为 4 小时”的窗口：

| 窗口 | 错位时长 | 机制与工程影响 |
| :--- | :--- | :--- |
| 春季（3 月） | 约 2–3 周（14–21 天） | 美国已切 EDT（UTC-4）而英国仍为 GMT（UTC+0），纽约–伦敦由 5h 变 4h；固定偏移或固定 UTC 时刻的跨市场对齐整体错 1 小时 |
| 秋季（10–11 月） | 恰 1 周（7 天） | 英国已回 GMT（UTC+0）而美国仍在 EDT（UTC-4），同样出现 4h 偏移窗口；伦敦金/布伦特与美股指的跨场所时段映射最易错位 |

工程上唯一稳妥做法是存储带时区的 UTC 时间戳，展示与会话映射时再经 IANA 地区名转换（`America/New_York`、`America/Chicago`、`Europe/London`、`Asia/Shanghai`），并对每年 3 月、10–11 月的切换周做跨场所对齐单测。

### 3.2 POSIX `Etc/GMT` 符号反转

`eggert/tz` 的 `etcetera` 文件明确注明：POSIX 约定正号表示格林尼治以西，因此名称里的符号与直觉相反：

| IANA 名称 | 实际偏移 | 常见误解 | 源码事实 |
| :--- | :---: | :--- | :--- |
| `Etc/GMT+4` | UTC-4（缩写 `-04`） | 误当成 UTC+4 | POSIX 正号在西侧，比 UT 慢 4 小时 |
| `Etc/GMT+5` | UTC-5 | 误当成 UTC+5 | 与 `Etc/GMT+4` 同向，数值越大越偏西 |
| `Etc/GMT-8` | UTC+8 | 误当成 UTC-8 | 负号在东侧；`Etc/GMT-8` 到 `Etc/GMT-14` 对应 +8 至 +14 |
| `Etc/GMT` | UTC+0 | 误当成需要偏移的时区 | 本身是零偏移；但业务代码仍应直接使用 `UTC` |

**硬规则**：所有落盘与计算统一存储 tz-aware UTC；只允许通过 IANA 地区名转换本地时段；代码审查与 CI 永久禁止 `Etc/GMT±N`。把中国时区写成 `Etc/GMT+8` 实际得到 UTC-8，整份 A 股/港股时段表会反向偏 16 小时。

### 3.3 跨交易时段 K 线陷阱

- **CME 每日维护缺口**：CMES 在源码中定义为 17:00（`open_offset=-1`）开盘至次日 16:00 收盘；16:00–17:00 CT 是每日维护窗口。按自然小时直接 `resample('1h')` 会在 16:00–17:00 产生空箱或残缺箱，并把 17:00 恢复后的成交错误归到自然日，而不是新的 Trade Date。
- **FX 17:00 纽约滚动**：FX 交易日的 17:00 NY 边界在 EDT 时是 21:00 UTC、在 EST 时是 22:00 UTC；硬编码 `21:00 UTC` 或 `22:00 UTC` 做日切，会在冬令时（约 4 个月）或夏令时（约 8 个月）期间把 FX 日线切错 1 小时。`pandas_market_calendars` 的 `ForexExchangeCalendar` 已把边界编码为 `America/New_York` 的 17:00（`-1 day` 开盘至 17:00 收盘，周日 17:00 ET 开盘）。
- **A 股/港股午休截断**：XSHG 为 09:30–11:30 与 13:00–15:00，XHKG 为 09:30–12:00 与 13:00–16:00。以整点为锚的 `resample('1h')` 会把开盘半小时和 XSHG 的 11:00–11:30 切成半根残缺 bar，并在午休区间生成空箱；下游若直接计算指标，开盘半小时与午盘箱子的统计权重会失真。应按 session 内相对分钟分箱，或显式丢弃/标记不完整箱。

---

## 4. 失效边界与工程自检清单

### 4.1 必须防住的六类失效

1. **临时休市与静态日历漂移**：国丧、极端天气、交易所临时公告不会提前几个月进规则表（XNYS 以 `September11Closings`、`HurricaneSandyClosings`、`USNationalDaysofMourning` 硬编码补救）；`XSHG` 节假日只硬编码 1999–2026，超出该范围必须显式核验数据制品，不能凭“包会更新”假设开盘。交易日历应作为可版本化、可热更新的数据制品，启动时校验未来覆盖期并与独立参考源核对。
2. **DST 本地化异常**：对 naive 本地墙钟时间直接 `tz_localize`，春季缺失小时会触发 `NonExistentTimeError`，秋季重复小时会触发 `AmbiguousTimeError`。用固定偏移或静默 `shift_forward` 会把整段会话 K 线平移 1 小时；应先以 UTC 落盘，再仅在展示/会话映射层经 IANA 地区名转换，并对 `nonexistent`/`ambiguous` 显式声明策略。
3. **`side='left'` 与 `closed='right'` 差 1 分钟**：混用 `exchange_calendars` 与 `pandas_market_calendars` 时，收盘点、`break_start`/`break_end` 是否计入不一致；09:30–16:00 左闭右开为 390 分钟，若两端都计入则变 391。跨库连接前必须把时段边界统一到同一闭开约定，并对午休市场专门测边界。
4. **`origin='end'` 破坏前缀不变性**：该参数把分箱边界锚定到整段序列最后时刻（且 `pandas` 在 `origin='end'` 下默认采用右闭 `closed='right'`）。以 09:00–10:29 的 1 分钟序列为例，按小时重采样会锚到 `:29`（生成标签 09:29、10:29）；把数据截断到 09:49 后，锚点漂移为 `:49`（仅余标签 09:49），同一历史时点的分箱与聚合结果在追加新数据后会发生改变；应固定使用 `origin='start_day'` 并跑前缀不变性测试。
5. **频率默认值不一致与 API 混用**：`1min/1h/1D` 默认 `left/left`，`W/ME` 默认 `right/right`；任何“我记得 resample 永远左闭左标”的封装都会在周/月频静默失真。`date_range` 与 `date_range_htf` 也是不同 API，不能互相替代。
6. **未闭合尾箱当已确认值**：流式重采样器对当前未闭合箱持续改写；即使 `label='right'`，也不能在 `now < htf_ts` 时把当前箱当历史特征。读取路径必须过滤 `htf_ts <= now`，并固定同一时间戳下收盘事件先于决策的事件顺序。

### 4.2 上线前自检清单

- 每个 `resample` 调用显式传入 `closed='left'`、`label='right'` 与 `origin='start_day'`，并对 `1min`、`1h`、`1D`、`W`、`ME` 各跑一次标签语义单测。
- 所有 HTF→LTF 对齐收敛到单一封装：`merge_asof(direction='backward')` + 断言 `htf_ts <= ts`，并显式声明 `allow_exact_matches` 对应的事件顺序。
- CI 强制前缀不变性测试：随机截断未来 $T_1$，断言历史特征逐值一致；覆盖缺失 bar、午休、半天市三个边界。
- 存储统一 tz-aware UTC；仅通过 IANA 地区名转换会话时段；CI 禁止 `Etc/GMT±N` 与 naive `tz_localize`。
- 锁定日历库版本与数据快照，启动校验临时休市与节假日覆盖范围（如 `XSHG` 的 1999–2026 硬编码上限、国丧/天气休市公告）。
- 统一 `side='left'` 与 `closed='right'` 的边界计数；对 09:30–16:00、午休市场与 2011-03-07 前后 XHKG 时段切换做回归测试。
- 对 CME 16:00–17:00 CT 维护窗、FX 17:00 NY 滚动、A 股/港股午休使用 session 锚定分箱，显式丢弃或标记残缺箱。
- 每年 3 月与 10–11 月的美英/欧盟 DST 错位周执行跨场所对齐检查，确保纽约–伦敦 4h 窗口中所有时段换算不依赖固定偏移。

---

## 关联卡片

- [双时态 Feature Store 与定时调度 DAG：PIT As-Of Join 契约、回填不可变性与 DST 防线](pit-feature-store-asof-join-and-scheduling-dag.md)
- [实时行情接入、L2 订单簿重建、交易日历与特征同源工程](market-data-ingestion-lob-sync-and-trading-calendars.md)
- [轻量级回测-实盘同构架构、多周期 K 线闭合竞态与券商 API 实盘陷阱](backtest-live-isomorphism-and-clock-alignment.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](open-source-quant-projects-landscape.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
- [量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收](../03-backtesting-validation/automated-leakage-property-and-paper-live-testing.md)
- [跨资产日内季节性、宏观公告盘口抽离与周末跳空边界](../02-strategies/multi-asset/intraday-seasonality-macro-withdrawal-and-weekend-gaps.md)
- [ICT/SMC 量化形式化：FVG、PD Array、Killzone 与重绘审计](../09-indicators-factors/smart-money-concepts-fvg-ob.md)
