**English** · [简体中文](README.zh-CN.md)

# Quant Field Notes — An Institutional Quant Brain for AI Agents

**505 primary-source quantitative research modules + 4 zero-dependency Python skills.**  
Pure Markdown + Python stdlib (0 dependencies). Works with DeepSeek / Gemini / Qwen / Cursor / Codex / Pi — no closed-model lock-in.  
**Free forever · No paywall · MITNC-1.0 (No Claude) default (46 adapted upstream portions retain CC BY 4.0).**  
*Part of [QuantPort](https://quantport.cloud) — companion to [ChartLoom](https://chart.quantport.cloud) ([live demo](https://chart.quantport.cloud/demo)).*

> ### Two Ways to Use
> - **Online Web Edition (Human Reading):** Open **[Quant Field Notes Web](https://liuyejinghong.github.io/quant-field-notes-web/)** — no install needed, with interactive knowledge graph, hover term previews, backlinks, KaTeX math, and instant search. *(Note: the 505 field notes on the live site are currently written in Chinese.)*
> - **AI Agent Extension (This Repo):** Plug into **Antigravity / Cursor / Codex / Pi** (or any Markdown-capable agent) in 30 seconds. Your agent pulls only the top 1–3 relevant modules on demand instead of blowing up the context window.

**Quick Navigation:** [Live Web Edition](https://liuyejinghong.github.io/quant-field-notes-web/) · [Glossary (90+ Terms)](kb/01-foundations/glossary.md) ([Web](https://liuyejinghong.github.io/quant-field-notes-web/01-foundations/glossary)) · [Style Playbooks](STYLES.md) · [Full Index](INDEX.md) · [llms.txt](https://liuyejinghong.github.io/quant-field-notes-web/llms.txt) · [Changelog](CHANGELOG.md) · [Schema](SCHEMA.md) · [Sources & Licenses](sources/README.md)

**4 Runnable Agent Skills (Python stdlib, zero dependencies):**
- **[Ask Ethan](skills/ask-ethan/SKILL.md)** *(Agent Skill)* — gives your AI an on-demand quant library so it answers with cited notes and limitations.
- **[Ethan Scan](skills/ethan-scan/SKILL.md)** *(Agent Skill)* — inspects real GitHub source code and primary papers before adding anything to the library.
- **[Ethan Audit](skills/ethan-audit/SKILL.md)** *(Agent Skill)* — checks your backtest results for overfitting before you risk real money.
- **[Ethan Diagnose](skills/ethan-diagnose/SKILL.md)** *(Agent Skill)* — reads your trade log to pinpoint why a strategy lost money (slippage, stops, regimes).

---

## Why Quant Field Notes?

AI makes solo quantitative research practical — until you hit three real bottlenecks:

1. **Fragmented primary evidence, noisy wrappers:** Real market microstructure, factor economics, exchange specs, and open-source engine internals live across academic journals, exchange docs, and hundreds of repos. Feeding raw README summaries or blog posts to an LLM produces fluent fiction. Every module here is built from **primary sources** (papers, exchange/regulatory specs, and line-level code reads), cross-checked across models, and written with **explicit assumptions, formulas, and failure boundaries**.
2. **Model-agnostic, zero-dependency infrastructure:** You do not need expensive closed-model subscriptions or heavyweight frameworks to run rigorous quant checks. Everything runs on **pure Markdown + Python 3.11+ standard library** (`0` third-party packages). Pair it with DeepSeek, Gemini, Qwen, GLM, or local models to dramatically raise research reliability.
3. **Research-to-production discipline in one loop:** Before changing a strategy rule, diagnose actual trade logs. After tuning a rule, run a 6-layer statistical audit. Feed verified insights right back into your searchable brain.

```mermaid
flowchart LR
    A["Research & Idea Vetting<br/>ask-ethan"] --> B["Source-Code & Domain Sweep<br/>ethan-scan"]
    A --> C["Live / Backtest Trade Forensics<br/>ethan-diagnose"]
    C -->|"Falsifiable hypothesis"| D["6-Layer Overfitting Audit<br/>ethan-audit"]
    D -->|"Fail: inspect trades"| C
    D -->|"Verified insight"| A
```

---

## 4 Zero-Dependency Python Skills (Plain-English Guide)

One clone unlocks the full solo-quant workflow:

| Skill | What it does (in plain English) | Technical backing |
| :--- | :--- | :--- |
| **[`ask-ethan`](skills/ask-ethan/SKILL.md)** *(Agent Skill)* | **Give your AI a full-market quant brain.** Answers questions using only the 1–3 most relevant research notes on demand, always listing assumptions and limitations. | Keyword search with built-in quant synonyms (`scripts/kb.py`), optional `tobi/qmd` hybrid search |
| **[`ethan-scan`](skills/ethan-scan/SKILL.md)** *(Agent Skill)* | **Read real source code and papers, not README hype.** Inspects GitHub repos, licenses, and primary docs before proposing any new module or merge. | 3-stage triage (New / Merge / Reject) + citation lock + independent review |
| **[`ethan-audit`](skills/ethan-audit/SKILL.md)** *(Agent Skill)* | **Check for overfitting before going live.** Feed exported backtest returns and parameter grids to test whether results reflect real edge or lucky tuning. | 6-layer stdlib audit (consistency, outlier checks, DSR/PBO/SPA, plateau stability, friction stress, cross-market transfer) |
| **[`ethan-diagnose`](skills/ethan-diagnose/SKILL.md)** *(Agent Skill)* | **Import your trade ledger to dissect real losses.** Separates slippage, wick sweeps, bad fills, and losing regimes before you tweak strategy rules. | Pure-stdlib forensics (execution shortfall, MAE/MFE, regime breakdown, purged validation) |

---

## 30-Second Quick Start

> **Fastest path (let your agent install it):** Paste this into Antigravity, Cursor, Codex, or Pi:  
> *"Clone `https://github.com/liuyejinghong/quant-field-notes.git`, follow its README to symlink all 4 skills under `skills/` (`ask-ethan`, `ethan-scan`, `ethan-audit`, `ethan-diagnose`) for this agent, and verify with `python3 scripts/kb.py map`."*

### 1. Clone & Link Skills (macOS / Linux)

```bash
git clone https://github.com/liuyejinghong/quant-field-notes.git
cd quant-field-notes

# Verify Python 3.11+
python3 -c 'import tomllib' && echo "Python 3.11+ OK"

# Register zero-dependency CLI
mkdir -p ~/.local/bin
ln -sfn "$(pwd)/scripts/kb.py" ~/.local/bin/quant-kb

# Link all 4 skills into your agent's skill directory (pick the line you use)
# Antigravity / Gemini
mkdir -p ~/.gemini/config/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.gemini/config/skills/$s; done
# Cursor
mkdir -p ~/.cursor/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.cursor/skills/$s; done
# Codex / Pi / generic .agents ecosystem
mkdir -p ~/.agents/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.agents/skills/$s; done
```

<details>
<summary>Windows (PowerShell) & Agents Without Skill Directories</summary>

- **Windows (PowerShell):** Keep the full cloned repository intact (do **not** copy only a single skill subfolder), then create junctions:
  ```powershell
  mkdir "$HOME\.agents\skills" -Force
  foreach ($s in "ask-ethan","ethan-scan","ethan-audit","ethan-diagnose") {
    New-Item -ItemType Junction -Path "$HOME\.agents\skills\$s" -Target "$PWD\skills\$s" -Force
  }
  ```
  If copied elsewhere, set `$env:QUANT_KB_ROOT = "<absolute path to quant-field-notes>"` and run `python scripts\kb.py`.
- **Plain System Prompt / Rules:** Add [skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md) (or the top Entry Points block of [llms.txt](llms.txt)) to your project `AGENTS.md` so the agent queries `scripts/kb.py` on demand.

</details>

### 2. Try Built-in Live Demos (60 Seconds, No External Data Needed)

```bash
# 1) Full 9-domain map
python3 scripts/kb.py map

# 2) 6-layer overfitting audit on bundled 20-variant × 600-day trial pool
(cd skills/ethan-audit && python3 scripts/overfit_guard.py --config examples/overfit-guard.toml --markdown /tmp/demo-audit.md) && head -n 18 /tmp/demo-audit.md

# 3) Trade loss forensics on bundled 240-trade ledger + OHLCV bars
(cd skills/ethan-diagnose && python3 scripts/trade_autopsy.py --config examples/trade-autopsy.toml --markdown /tmp/demo-autopsy.md) && head -n 18 /tmp/demo-autopsy.md
```

### 3. Direct CLI Retrieval & Quality Gate

```bash
# Bilingual search (built-in quant synonyms + field-weighted BM25)
python3 scripts/kb.py query "funding rate basis squeeze" --top 5
python3 scripts/kb.py query "overfitting DSR PBO" --top 5
python3 scripts/kb.py query "止损 跳空 滑点" --domain 03-backtesting-validation --top 5

# Read a single module or specific section
python3 scripts/kb.py show bt-engine-realism-pitfalls
python3 scripts/kb.py show strat-funding-rate-basis --section "失效方式"

# Rebuild generated indexes and run strict checks
python3 scripts/kb.py build && python3 scripts/kb.py lint --strict
```

### 4. Optional Local Hybrid Vector Search (`tobi/qmd`)

Want natural-language semantic search offline with MCP support? Pair with [`tobi/qmd`](https://github.com/tobi/qmd) (Node.js >= 22 or Bun):

```bash
npm install -g @tobilu/qmd
qmd collection add "$(pwd)/kb" --name quant-field-notes
qmd embed -f
qmd query "how to reduce adverse selection when market making" -c quant-field-notes -n 5
```

`ask-ethan` automatically prefers `qmd` when installed and falls back cleanly to `quant-kb`. Keep everything fresh anytime with `git pull` (plus `qmd update && qmd embed` if enabled).

---

## The 9 Research Domains (505 Modules)

Looking for end-to-end learning tracks by quant style (Systematic CTA, Stat Arb, Market Making, Options & Vol, Crypto & Prediction Markets, Fixed Income, Multi-Factor EMN)? Open **[STYLES.md](STYLES.md)**.

| Domain | Scope | Modules | Read Online |
| :--- | :--- | ---: | :--- |
| **Strategy Library** | Cross-market playbooks across **US Equities, China A-Shares, Crypto, Options & Vol, Futures CTA, Fixed Income, FX, Commodities, and Polymarket** — cash-and-carry, basis & arb, dispersion, 0DTE, trend/TSMOM, event-driven, factor timing, and altcoin/pre-market squeeze defense | 160 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/02-strategies/) |
| **Execution, Microstructure & On-Chain** | Market-maker inventory & GLFT/AS quoting, SOR, EMS state machines, latency & D-Limit races, markout/adverse selection, perp funding/mark/ADL engines, HIP-3, US equities T+1/LULD/shorting, HKEX/China futures rules, DeFi lending IRM & looping, LVR/MEV, and prediction market mechanics | 80 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/04-execution-microstructure/) |
| **Research Systems, Models & Data** | Solo-to-pod architecture, raw-first market data capture, kdb+/object storage TCO, live OMS reconciliation races, virtual subaccounts, event-sourced ledgers, pre-trade risk gateways (15c3-5), capacity ceilings, RL/TSFM empirical boundaries, open-source engine audits (Nautilus, LEAN, HftBacktest, VectorBT, Passivbot, vnpy), and K-line/Pine v6 specs | 78 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/06-research-systems/) |
| **Indicators & Alpha Factors** | WQ101/Alpha158/GTJA Alpha191, factor neutralization & combination, GP/RL/LLM alpha mining & AST dedup, OFI/Hawkes/Queue-Reactive, Ehlers DSP, Lee-Ready/BVC trade classification, crypto positioning & taker flow, and empirical audits of popular chart patterns & indicators | 49 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/09-indicators-factors/) |
| **Risk & Portfolio Construction** | Kelly & probabilistic Kelly with withdrawals, volatility drag & rebalancing premium, multi-period MPC convex optimization, discrete lot rounding, HRP/NCO/RMT denoising, prime brokerage portfolio margin & OCC STANS, drawdown circuit breakers, adaptive breakeven/time-decay exits, return stacking, and shared-margin concurrency | 42 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/05-risk-portfolio/) |
| **Backtesting & Validation** | 12 engine pitfalls, phantom fills & execution-model bias (CME MBO L3 FIFO), WFO & CPCV (Purging/Embargo), DSR/PBO/SPA 6-layer audit, trade loss forensics, A-share & LLM PIT temporal contamination, NAV smoothing/unsmoothing, event-study methodology, outlier-dominated right-tail checks, and PEG-Bench forecast-to-action auditing | 30 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/03-backtesting-validation/) |
| **Foundations & Glossary** | Statistics, time series, VAR/BVAR, Fama-MacBeth/HAC/panel SEs, cointegration/OU/Kalman/GARCH, fractional differentiation, option pricing & rough vol, online learning & concept drift, causal factor investing, and a 90+ term bilingual quant glossary | 28 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/01-foundations/) |
| **Postmortems & Empirical Case Studies** | Knight Capital, LTCM, Volmageddon, 2010 Flash Crash, Archegos, WTI negative oil, LME nickel, 2022 UK LDI, Crypto 3·12/FTX/LUNA, 2025 JELLY & 10·11 USDe cascade, July 2026 AI momentum crash, Drift V1 vault drain, and falsification logs | 27 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/07-postmortems-cases/) |
| **AI Agent Workflows & Safety Guardrails** | 7-step research pipeline, independent devil's-advocate review, pre-trade discipline gates, live trading safety guardrails, data-quality SOPs, and objective-hacking defenses | 11 | [Browse](https://liuyejinghong.github.io/quant-field-notes-web/08-agent-workflows/) |

---

## Ecosystem

| Project | Role |
| :--- | :--- |
| **[quant-field-notes](https://github.com/liuyejinghong/quant-field-notes)** (this repo) | Pure Markdown knowledge base + zero-dependency CLI/gate + 4 `ethan-*` quant skills |
| **[quant-field-notes-web](https://github.com/liuyejinghong/quant-field-notes-web)** · [Live](https://liuyejinghong.github.io/quant-field-notes-web/) | Decoupled Quartz 4 static web reader with auto-linked concepts, interactive graph, backlinks, and `llms.txt` |
| **[QuantPort](https://quantport.cloud)** | Official QuantPort home for quantitative research tools and products |
| **[ChartLoom](https://chart.quantport.cloud)** · [Demo](https://chart.quantport.cloud/demo) | Cross-asset AI charting and market research tool |
| **[ethan-audit](skills/ethan-audit/README.md)** (bundled) | 6-layer overfitting audit engine (merged from standalone `overfit-guard`) |
| **[ethan-diagnose](skills/ethan-diagnose/README.md)** (bundled) | Trade loss forensics engine (merged from standalone `trade-autopsy`) |

---

## License & Upstream Attribution

- **Default License (Code, Original Docs, Cards, Compilation & All Future Changes):** [MIT + NO CLAUDE License (MITNC-1.0)](./LICENSE) — Source-Available, free forever, no paywall. Covers all code, ~439 original knowledge cards, generated indexes (`INDEX.md`, `STYLES.md`, `llms.txt`, `index.json`), `skills/` (code + docs), all original additions/rewrites in adapted cards, and the repository compilation as a whole.
- **Upstream Exception (46 adapted cards):** Solely the underlying pre-existing portions originating from [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading) by `@RitOnchain` retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All original additions and restructuring in those 46 cards are licensed under `MITNC-1.0`.
- **Upstream Attribution:** Adapted and synthesized in full compliance with upstream licenses from [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading) (CC BY 4.0), [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) (MIT), [stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading) (MIT), [nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest) (MIT), [je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading) (Apache-2.0), [rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks) (MIT), [pst-group/pysystemtrade](https://github.com/pst-group/pysystemtrade) (GPL-3.0), and others listed in [sources/README.md](sources/README.md).
