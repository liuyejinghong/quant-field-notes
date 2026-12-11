#!/usr/bin/env python3
"""quant-field-notes: zero-dependency CLI for building, querying, and linting the quant KB."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
KB_DIR = REPO_ROOT / "kb"
INDEX_JSON = REPO_ROOT / "index.json"
INDEX_MD = REPO_ROOT / "INDEX.md"
LLMS_TXT = REPO_ROOT / "llms.txt"

DOMAIN_META: dict[str, tuple[str, str]] = {
    "01-foundations": ("数理基础与术语", "Foundations & Glossary"),
    "02-strategies": ("策略家族百科", "Strategy Library"),
    "03-backtesting-validation": ("回测验证与反过拟合", "Backtesting & Validation"),
    "04-execution-microstructure": ("执行微结构与链上机制", "Execution, Microstructure & On-Chain"),
    "05-risk-portfolio": ("风控与仓位组合", "Risk & Portfolio Construction"),
    "06-research-systems": ("量化系统与模型架构", "Research Systems, Models & Data"),
    "07-postmortems-cases": ("外部案例与实证尸检", "Postmortems & Empirical Case Studies"),
    "08-agent-workflows": ("AI 辅助量化工作流与护栏", "Agent Workflows & Safety Guardrails"),
    "09-indicators-factors": ("技术指标与量化因子库", "Indicators & Alpha Factors"),
}

REQUIRED_FIELDS = ("id", "title", "domain", "kind", "tags", "evidence", "updated", "summary")
ALLOWED_KINDS = {
    "strategy",
    "concept",
    "pitfall",
    "case-study",
    "architecture",
    "checklist",
    "glossary",
    "tooling",
    "indicator",
}
ALLOWED_EVIDENCE = {"peer-reviewed", "empirical", "practitioner", "heuristic"}

CLAUDE_RESIDUE_PATTERNS = [
    "claude.ai/new",
    "claude.ai/code",
    "Ask Claude",
    "Open in Claude Code",
    "让 Claude 来写",
    "让Claude来写",
    ".claude/commands",
    "quants.md/hooks",
    "quants.md/settings",
    "quants.md/commands",
    "quants.md/brokers",
    "hft.md",
    "仅供学习，不构成投资建议",
    "img.shields.io/badge/Follow-@RitOnchain",
]

SESSION_RESIDUE_PATTERNS = [
    "本会话",
    "本轮未",
    "本轮审计",
    "本轮只核对",
    "未在会话",
    "未在本会话",
    "本次扫描",
    "本次审计",
]

PRIVACY_PATTERNS = [
    r"/Users/",
    r"\bproduction-01\b",
    r"\bproduction-02\b",
    r"\bedison-01\b",
    r"\bdual-01\b",
    r"\bhub-01\b",
    r"\bmix-v3\.5\b",
    r"\bsoxl_trend_v1\b",
    r"quantport\.cloud",
    r"\bAItrading\b",
    r"\bQuantPort\b",
    r"\bKronos\b",
    r"\bnoesis-agent\b",
    r"\bghp_[A-Za-z0-9]{20,}\b",
    r"\bgho_[A-Za-z0-9]{20,}\b",
    r"\bsk-[A-Za-z0-9]{20,}\b",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"BEGIN [A-Z ]*PRIVATE KEY",
]

SYNONYM_GROUPS: list[list[str]] = [
    ["sharpe", "sr", "夏普", "夏普比率"],
    ["drawdown", "mdd", "回撤", "最大回撤", "崩盘"],
    ["slippage", "friction", "cost", "滑点", "摩擦", "交易成本", "手续费", "费率"],
    ["lookahead", "leakage", "未来函数", "前视", "前视偏差", "数据泄露"],
    ["overfitting", "overfit", "过拟合", "数据窥探", "多重检验"],
    ["dsr", "psr", "pbo", "spa", "cscv", "deflated", "通缩夏普", "过拟合概率"],
    ["kelly", "凯利", "凯利公式", "半凯利"],
    ["funding", "basis", "carry", "资金费率", "资金费", "基差", "套息"],
    ["maker", "taker", "limit", "挂单", "吃单", "限价单", "被动成交"],
    ["momentum", "trend", "动量", "趋势", "趋势跟踪"],
    ["reversal", "mean-reversion", "反转", "均值回归", "回归"],
    ["stop", "stoploss", "止损", "硬止损", "保护止损"],
    ["gap", "gap-through", "跳空", "穿价", "隔夜跳空"],
    ["capacity", "impact", "容量", "市场冲击", "冲击成本"],
    ["survivorship", "幸存者", "幸存者偏差"],
    ["walk-forward", "walkforward", "滚动前推", "样本外", "留出"],
    ["volatility", "vol", "atr", "波动率", "波动率目标"],
    ["microstructure", "orderbook", "obi", "微结构", "盘口", "订单簿", "逆向选择"],
    ["amm", "defi", "mev", "onchain", "链上", "无常损失", "流动性"],
    ["prediction", "polymarket", "py-clob-client", "poly-market-maker", "clob", "预测市场", "预测市场做市"],
    ["negrisk", "neg-risk", "negriskadapter", "kalshi", "uma", "dvm", "optimistic-oracle", "预言机", "多结局", "荷兰账本", "跨平台套利"],
    ["managed-futures", "managed-futures-cta", "crisis-alpha", "cta", "cta-replication", "管理期货", "危机", "carry-trend", "carry-plus-trend"],
    ["vnpy_ctastrategy", "ctastrategy", "ctatemplate", "tinycta", "国内期货", "ctp", "夜盘", "涨跌停", "流控"],
    ["pairs", "cointegration", "stat-arb", "配对", "配对交易", "协整", "统计套利"],
    ["options", "gamma", "vrp", "vix", "期权", "隐含波动率", "波动率溢价", "离散度"],
    ["skew", "skewness", "偏度", "厚尾", "尾部"],
    ["qlib", "rd-agent", "rdagent", "因子", "因子层"],
    ["transformer", "gbdt", "lightgbm", "树模型", "机器学习"],
    ["guardrail", "guardrails", "kill-switch", "护栏", "风控", "熔断", "安全"],
    ["postmortem", "autopsy", "falsification", "复盘", "尸检", "证伪", "亏损"],
    ["wiki", "knowledge", "progressive", "disclosure", "知识库", "上下文", "渐进式披露"],
    ["position", "sizing", "仓位", "仓位管理", "杠杆"],
    ["portfolio", "parity", "组合", "风险平价", "分散", "相关性"],
    ["ablation", "消融", "消融阶梯"],
    ["mae", "mfe", "edge-ratio", "插针", "扫损", "游程"],
    ["r-breaker", "rbreaker", "突破", "日内"],
    ["indicator", "指标", "技术指标", "alpha158"],
    ["alpha101", "worldquant", "公式因子", "公式化因子", "formulaic-alpha"],
    ["vwap", "cvd", "delta", "主动买卖", "量价"],
    ["rsi", "macd", "adx", "supertrend", "donchian", "bollinger", "布林", "唐奇安", "均线"],
    ["turtle", "海龟", "dual-thrust", "orb", "开盘突破"],
    ["grid", "grid-trading", "martingale", "网格", "马丁", "马丁格尔", "passivbot"],
    ["dca", "dollar-cost-averaging", "dollar-cost", "定投", "分批建仓", "摊平", "摊低成本", "补仓"],
    ["anti-martingale", "pyramiding", "pyramid", "反马丁", "金字塔加仓", "加仓"],
    ["rebalancing-premium", "volatility-harvesting", "rebalancing", "再平衡", "再平衡溢价", "波动率收割", "diversification-return", "shannon"],
    ["gambler", "ruin", "gambler-ruin", "赌徒破产", "破产"],
    ["hrp", "mvo", "black-litterman", "层次风险平价", "均值方差", "协方差"],
    ["lob", "queue", "latency", "hft", "订单簿", "队列", "延迟", "做市", "glft", "avellaneda"],
    ["zero-fee", "ufr", "lead-lag", "零费率", "免手续费", "未成交率", "公允价", "usdc"],
    ["cointegration", "kalman", "hurst", "ou", "garch", "协整", "卡尔曼", "赫斯特", "半衰期"],
    ["triple-barrier", "meta-labeling", "fracdiff", "cpcv", "三栏位", "元标签", "分数阶差分"],
    ["knight", "ltcm", "volmageddon", "xiv", "ftx", "崩盘", "暴雷", "清算"],
    ["barra", "toraniko", "风格因子", "中性化"],
    ["breadth", "cot", "市场广度", "派发日", "持仓报告"],
    ["smc", "fvg", "ict", "订单块", "流动性扫荡"],
    ["ehlers", "dsp", "supersmoother", "roofing", "mama", "hilbert", "巴特沃斯", "信号处理", "希尔伯特"],
    ["nadaraya", "kernel", "lorentzian", "knn", "核回归", "洛伦兹", "近邻", "重绘", "repainting"],
    ["volume-profile", "poc", "vah", "val", "footprint", "筹码分布", "成交量分布", "足迹图"],
    ["nautilus", "hftbacktest", "pysystemtrade", "ml4t", "hummingbot", "freqtrade"],
    ["markout", "adverse-selection", "toxic-flow", "逆向选择", "毒流", "成交后漂移", "asof"],
    ["mlofi", "hawkes", "queue-reactive", "deeplob", "tlob", "多档", "自激过程", "分支比", "队列反应"],
    ["github", "open-source", "开源", "vectorbt", "quantlib", "riskfolio", "skfolio", "ccxt", "lean", "vnpy", "openbb", "akshare", "abides", "edgartools", "order-flow-mcp"],
    ["event-driven", "事件驱动", "merger", "并购", "spin-off", "分拆", "index-rebalancing", "指数调仓", "form-4", "内部人", "buyback", "回购", "13d", "8-k"],
    ["fomc", "cpi", "nfp", "opex", "iv-crush", "钉扎", "波动率塌缩", "宏观日历", "gamma墙"],
    ["token-unlock", "cliff-unlock", "代币解锁", "断崖解锁", "delisting", "下架", "fee-switch", "费用开关", "upbit"],
    ["event-study", "car", "bhar", "事件研究", "聚簇", "日历时间组合", "异常收益"],
    ["lean", "quantconnect", "qcalgorithm", "insight", "algorithm-framework", "fill-model", "execution-model", "portfolio-construction", "五阶段框架", "执行模型", "撮合模型"],
    ["vectorbt", "vectorbt-pro", "commons-clause", "commons_clause", "cash-sharing", "cash_sharing", "call-seq", "call_seq", "partial-fill", "partialfill", "收盘撮合", "现金复用", "拒单码"],
    ["free-stockdb", "stockdb", "finrl-x", "finrl-trading", "finrl", "alpaca", "占位价", "镜像分发", "复权因子库"],
    ["alphagen", "gplearn", "formulaic", "符号回归", "公式化因子", "因子挖掘", "gtja-191", "遗传规划"],
    ["noise-area", "concretum", "concretum-bands", "beat-the-market", "噪声区", "噪声边界", "动态噪声带"],
    ["imom", "intraday-momentum", "日内动量", "首半小时", "尾半小时"],
    ["orb", "opening-range", "stocks-in-play", "rvol", "开盘区间", "开盘突破"],
    ["overnight-drift", "disappearing-overnight-drift", "nightshares", "nspy", "niwm", "隔夜漂移", "隔夜收益", "欧洲开盘"],
    ["fill-conditioned", "fail-to-fill", "order-failure", "slippage-vs-return", "exploratory-trading", "成交条件化", "成交失败", "吃单延迟"],
    ["liquidity-rewards", "maker-rebates", "taker-rebates", "rewards-min-size", "rewards-max-spread", "流动性奖励", "做市返佣", "奖励评分"],
    ["logit-space", "avellaneda-logit", "bs-p", "logit-jump-diffusion", "poly-maker", "logit空间", "有界价格做市", "binary-market-making"],
    ["favorite-longshot", "longshot", "flb", "optimism-tax", "maker-taker-gap", "wealth-transfer", "热门冷门偏差", "冷门偏差", "乐观税", "做市者吃单者"],
    ["failure-library", "kill-test", "failure-taxonomy", "jsonl-regression", "失败案例库", "失败机制", "杀伤测试", "反向信号测试"],
    ["opensourceap", "crosssection", "open-source-asset-pricing", "signaldoc", "openassetpricing", "开源资产定价", "因子复现基准", "异象复现"],
    ["rmt", "random-matrix", "marchenko-pastur", "rie", "rotational-invariant", "covariance-cleaning", "随机矩阵", "协方差去噪", "旋转不变估计量"],
    ["metaorder", "propagator", "llob", "latent-liquidity", "impact-decay", "ancerno", "母单", "传播子", "潜在流动性", "冲击衰减"],
    ["closing-auction", "closing-cross", "noii", "far_price", "near_price", "moc", "loc", "收盘集合竞价", "收盘竞价", "集合竞价失衡"],
    ["pod-shop", "multi-manager", "center-book", "internal-crossing", "pass-through", "single-book", "多经理", "中央账本", "内部撮合", "单一大模型池"],
    ["basket-options", "reg-t", "senate-psi", "renaissance", "rentech", "medallion", "一篮子期权", "篮子期权", "税务套利"],
    ["heston", "sabr", "shifted-sabr", "little-heston-trap", "quantlib", "lazyobject", "pricingengine", "随机波动率", "波动率微笑", "分支割线"],
    ["arcticdb", "bsl", "gs-quant", "timestamp9", "jane-street", "aqr", "cfm", "optiver", "man-institute", "机构研究"],
    ["information-diffusion", "momentum-spillover", "economic-links", "supply-chain", "customer-momentum", "shared-analyst", "complicated-firms", "信息扩散", "动量溢出", "供应链动量", "共享分析师"],
    ["lazy-prices", "limited-attention", "distraction", "friday-earnings", "text-similarity", "懒惰价格", "有限注意力", "财报文本变动", "分心日", "周五财报"],
    ["option-to-stock", "iv-spread", "volatility-spread", "volatility-smirk", "os-ratio", "put-call-parity", "期权到现货", "平价偏离", "波动率偏斜", "期权成交量比"],
    ["credit-to-equity", "equity-to-bond", "cds", "merton-model", "cross-asset-spillover", "股债溢出", "信用债动量", "资本结构传导"],
    ["t-plus-1", "pdt", "pattern-day-trader", "finra-4210", "gfv", "luld", "mwcb", "wash-sale", "美股结算", "洗售", "美股熔断", "组合保证金"],
    ["occ", "exercise-by-exception", "pin-risk", "early-assignment", "ex-dividend", "soq", "am-settlement", "box-spread", "期权行权", "提前指派", "钉扎风险", "箱式价差"],
    ["covered-call", "cash-secured-put", "wheel-strategy", "collar", "pmcc", "0dte", "bxm", "备兑看涨", "现金担保看跌", "车轮策略", "领口保护"],
    ["eip-2612", "permit-phishing", "erc20-approval", "stablecoin-depeg", "sequencer-downtime", "escape-hatch", "honeypot", "授权钓鱼", "稳定币脱锚", "排序器停机", "跨链桥", "蜜罐代币"],
    ["effective-spread", "realized-spread", "quoted-spread", "eq-ratio", "rule-605", "price-improvement", "有效价差", "已实现价差", "报价价差", "价格改善"],
    ["pfof", "wholesaler", "internalization", "make-take", "rule-606", "rule-612", "sub-penny", "bjzz", "订单流付费", "批发商", "内部化", "次美分"],
    ["qmt", "miniqmt", "xtquant", "xtdata", "xttrader", "vnpy_xt", "迅投", "券商终端", "broker-terminal", "ptrade"],
    ["program-trading", "程序化交易", "程序化交易报告", "高频认定", "高频交易", "hft-threshold", "报告制度", "异常交易行为", "瞬时撤单", "流量费", "撤单费", "csrc", "证监会"],
    ["bse", "北交所", "北京证券交易所", "价格笼子", "price-cage", "涨跌停", "price-limit", "印花税", "stamp-duty", "过户费", "集合竞价", "a-share-rules"],
    ["dma", "多空收益互换", "贴水", "negative-basis", "backwardation", "雪球", "snowball", "微盘", "micro-cap", "指数增强", "index-enhancement", "market-neutral", "市场中性", "中性产品", "china-quant"],
    ["factor-preprocessing", "因子预处理", "再标准化", "restandardization", "robust-zscore", "robustzscorenorm", "去极值", "winsorize", "中性化", "icir", "ic_ir", "rank-ic", "rankic", "因子合成", "factor-composite", "fillna"],
    ["ch-3", "ch3", "ch-4", "ch4", "china-three-factor", "china-four-factor", "q-factor", "qfactor", "壳价值", "异象复现", "anomaly-replication", "china-anomalies", "size-and-value-china"],
    ["news-trading", "formula-news", "bwenews", "新闻交易", "快讯交易", "假新闻反手", "做市商反制"],
    ["imn", "impact-margin-notional", "adl-ranking", "liquidation-waterfall", "冲击保证金", "资金费率算法", "清算瀑布", "adl排名"],
    ["token-loan", "call-option-mm", "operator-footprint", "借币期权", "做市协议", "控盘足迹", "扒庄", "盘前点火"],
    ["rwa-perp", "stock-perp", "weekend-oracle", "orderbook-ewma", "股票永续", "周末预言机", "美股永续", "adr溢价"],
    ["points-farming", "wear-rate", "rfq-mm", "olp", "sybil", "积分挖矿", "磨损率", "亏损返还", "国库做市", "反女巫"],
    ["vol-por", "oi-por", "clawback", "dat", "mnav", "btc-yield", "profit-withdrawal", "leverage-ladder", "copy-trading", "unimmr", "币股", "盈利提现", "场外隔离", "浮盈滚仓", "跟单逆向选择", "刷量审计"],
    ["fosr", "sofr", "fofr", "fda", "functional-data-analysis", "functional-regression", "pffr", "pfr", "refund", "scikit-fda", "skfda", "backtest-path", "函数型数据", "函数型回归", "路径评估", "回测路径"],
    ["quantile-regression", "caviar", "pinball-loss", "check-loss", "conformal", "cqr", "elicitability", "fz0", "vulnerable-growth", "quantile-factor", "分位数回归", "分位交叉", "单调重排", "共形预测", "联合可引出"],
    ["var", "svar", "bvar", "favar", "granger", "toda-yamamoto", "minnesota-prior", "irf", "fevd", "information-share", "hasbrouck", "向量自回归", "格兰杰因果", "脉冲响应", "方差分解", "信息份额", "明尼苏达先验"],
    ["tradingview", "pine-script", "pinescript", "broker-emulator", "bar-magnifier", "pinets", "request.security", "lookahead_on", "fill_orders_on_standard_ohlc", "calc_on_order_fills", "重绘矩阵", "策略测试器"],
    ["etf-arbitrage", "authorized-participant", "creation-redemption", "iopv", "inav", "custom-basket", "rule-6c-11", "nav-discount", "liquidity-mismatch", "etf套利", "申购赎回", "授权参与人", "折溢价", "现金替代", "qdii溢价"],
    ["fundamental-law", "grinold", "transfer-coefficient", "effective-breadth", "strategy-risk", "主动管理基本定律", "传递系数", "有效宽度", "下注宽度", "大数定律", "亏损日概率"],
    ["flip-test", "signal-inversion", "random-entry", "pre-registration", "反向信号测试", "随机入场", "研究预注册"],
    ["overnight-financing", "overnight-swap", "隔夜融资", "过夜费", "过夜利息"],
    ["glosten-milgrom", "sequential-trade", "格罗斯滕-米尔格罗姆", "序贯交易模型"],
    ["trader-taxonomy", "utilitarian-trader", "futile-trader", "profit-motivated", "zero-sum", "counterparty-economics", "交易者三分法", "功利型交易者", "徒劳型交易者", "逐利型交易者", "零和对手方", "谁会亏钱"],
    ["order-anticipator", "quote-matching", "penny-jumping", "stop-hunting", "订单预测者", "贴单抢档", "扫止损", "清算狩猎", "逼空控盘"],
    ["bluffer", "spoofing", "虚张声势", "幌骗"],
    ["qtmath", "quant-trading-math", "51bodila", "qtmath-check", "qtmath-mcp"],
    ["gann", "gann-swing", "swing-chart", "hilo-activator", "江恩", "江恩摆动图", "三日图", "摆动图"],
    ["vwap-bands", "vwap-circularity", "balance-day", "initiative-day", "vwap标准差", "均衡日", "失衡趋势日"],
    ["latency-arbitrage", "latency-race", "latency-cliff", "sniping", "stale-quote", "colocation", "延迟套利", "抢跑", "速度竞赛", "陈旧报价", "托管机房", "延迟悬崖"],
    ["frequent-batch-auction", "batch-auction", "fba", "uniform-price", "discrete-batch", "批次拍卖", "批次撮合", "统一清算价", "离散批次"],
    ["speed-bump", "d-limit", "crumbling-quote", "iex", "速度缓冲", "报价崩解信号", "盘绕光纤", "反延迟套利设计"],
    ["spsc", "ring-buffer", "false-sharing", "hot-path", "无锁环形队列", "伪共享", "热路径"],
    ["sbe", "simple-binary-encoding", "null-value", "flyweight", "哨兵值", "零拷贝编解码"],
    ["hft-firm", "market-maker-economics", "spread-capture", "latency-rank", "hft收入结构", "做市商经济学", "价差捕获", "延迟排名"],
]

_SYN_LOOKUP: dict[str, set[str]] = defaultdict(set)
for _grp in SYNONYM_GROUPS:
    _normed = [w.lower() for w in _grp]
    for _w in _normed:
        _SYN_LOOKUP[_w].update(_normed)

ASCII_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]*")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")


def _strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse minimal YAML frontmatter without external dependencies."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text
    lines = text.splitlines()
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    meta: dict[str, Any] = {}
    current_list_key: str | None = None

    for raw in fm_lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            meta[current_list_key].append(_strip_quotes(stripped[2:]))
            continue
        current_list_key = None
        if ":" not in raw:
            continue
        key, rest = raw.split(":", 1)
        key = key.strip()
        val = rest.strip()
        if val == "":
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                meta[key] = []
            else:
                meta[key] = [_strip_quotes(x) for x in inner.split(",") if x.strip()]
        else:
            meta[key] = _strip_quotes(val)
    return meta, body


def extract_headings(body: str) -> list[str]:
    headings: list[str] = []
    in_code = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("## ") or s.startswith("### "):
            headings.append(s.lstrip("#").strip())
    return headings


def tokenize(text: str, *, include_cjk_unigrams: bool = True) -> list[str]:
    """Bilingual tokenizer: English words + CJK bigrams (and optional unigrams)."""
    low = text.lower()
    tokens: list[str] = []
    for m in ASCII_TOKEN_RE.findall(low):
        tokens.append(m)
        if len(m) > 4 and m.endswith("s") and not m.endswith("ss"):
            tokens.append(m[:-1])
        if "-" in m:
            tokens.extend(p for p in m.split("-") if p)
    for run in CJK_RUN_RE.findall(low):
        n = len(run)
        if n == 1:
            tokens.append(run)
        else:
            for i in range(n - 1):
                tokens.append(run[i : i + 2])
            if include_cjk_unigrams:
                for ch in run:
                    tokens.append(ch)
    return tokens


def expand_query_tokens(query: str) -> tuple[list[str], set[str]]:
    """Return primary tokens and expanded synonym tokens."""
    primary = tokenize(query, include_cjk_unigrams=True)
    expanded: set[str] = set()
    low_q = query.lower()

    # Check direct hits in synonym table (including multi-char CJK terms in raw query)
    for key, grp in _SYN_LOOKUP.items():
        if key in low_q or key in primary:
            for term in grp:
                expanded.update(tokenize(term, include_cjk_unigrams=False))
                if len(term) == 1:
                    expanded.add(term)
    expanded -= set(primary)
    return primary, expanded


def collect_cards(root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    kb_dir = root / "kb"
    cards: list[dict[str, Any]] = []
    for path in sorted(kb_dir.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        headings = extract_headings(body)
        cards.append(
            {
                "id": str(meta.get("id", "")),
                "title": str(meta.get("title", "")),
                "domain": str(meta.get("domain", "")),
                "subdomain": str(meta.get("subdomain", "")),
                "kind": str(meta.get("kind", "")),
                "markets": list(meta.get("markets", [])) if isinstance(meta.get("markets"), list) else [],
                "tags": list(meta.get("tags", [])) if isinstance(meta.get("tags"), list) else [],
                "evidence": str(meta.get("evidence", "")),
                "sources": list(meta.get("sources", [])) if isinstance(meta.get("sources"), list) else [],
                "updated": str(meta.get("updated", "")),
                "summary": str(meta.get("summary", "")),
                "path": rel,
                "lines": len(text.splitlines()),
                "headings": headings,
                "body": body,
            }
        )
    return cards


def build_artifacts(root: Path = REPO_ROOT) -> tuple[dict[str, Any], str, str]:
    cards = collect_cards(root)
    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in cards:
        by_domain[c["domain"]].append(c)

    # 1. index.json (compact precompiled search payload)
    index_records = []
    for c in cards:
        index_records.append(
            {
                "id": c["id"],
                "title": c["title"],
                "domain": c["domain"],
                "subdomain": c["subdomain"],
                "kind": c["kind"],
                "markets": c["markets"],
                "tags": c["tags"],
                "evidence": c["evidence"],
                "updated": c["updated"],
                "summary": c["summary"],
                "path": c["path"],
                "lines": c["lines"],
                "headings": c["headings"],
                "body_excerpt": c["body"][:2500],
            }
        )
    index_payload = {
        "schema_version": 1,
        "card_count": len(cards),
        "domains": {
            d: {"zh": zh, "en": en, "count": len(by_domain.get(d, []))}
            for d, (zh, en) in DOMAIN_META.items()
        },
        "cards": index_records,
    }

    # 2. INDEX.md (human + agent categorized table)
    idx_lines = [
        "# Quant Field Notes — 知识总目录 (INDEX)",
        "",
        "> 本文件由 `scripts/kb.py build` 从 `kb/**/*.md` 的 YAML Frontmatter 自动生成，请勿手工编辑。",
        f"> 当前收录 **{len(cards)}** 张结构化原子知识卡，覆盖 **{len(DOMAIN_META)}** 大量化核心域。",
        "",
        "## 快速检索（推荐 Agent 与命令行使用）",
        "",
        "```bash",
        'python3 scripts/kb.py query "止损 跳空 滑点" --top 5',
        "python3 scripts/kb.py map",
        "```",
        "",
        "## 领域总览",
        "",
        "| 领域目录 | 中文名 | English | 卡片数 |",
        "| :--- | :--- | :--- | ---: |",
    ]
    for dom, (zh, en) in DOMAIN_META.items():
        cnt = len(by_domain.get(dom, []))
        idx_lines.append(f"| `{dom}` | [{zh}](#{dom}) | {en} | {cnt} |")

    for dom, (zh, en) in DOMAIN_META.items():
        dom_cards = sorted(by_domain.get(dom, []), key=lambda x: (x["subdomain"], x["id"]))
        idx_lines.extend(["", f"<a id=\"{dom}\"></a>", f"## {dom} · {zh} ({en})", ""])
        if not dom_cards:
            idx_lines.append("_暂无卡片。_")
            continue
        idx_lines.extend(
            [
                "| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |",
                "| :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for c in dom_cards:
            sub = c["subdomain"] or "—"
            summ = c["summary"].replace("|", "\\|")
            idx_lines.append(
                f"| [{c['title']}]({c['path']}) | `{sub}` | `{c['kind']}` | `{c['evidence']}` | {summ} |"
            )

    index_md = "\n".join(idx_lines) + "\n"

    # 3. llms.txt (compact progressive-disclosure router for AI agents)
    llms_lines = [
        "# quant-field-notes",
        "",
        "> Structured, on-demand quantitative trading knowledge base for humans and AI agents.",
        "> Use progressive disclosure: run `python3 scripts/kb.py query \"<keywords>\" --top 5` first, then read only the top 1-3 matched cards. Never bulk-load `kb/`.",
        "",
        "## Entry Points",
        "- [README.md](README.md): Repository overview, license attribution, and installation.",
        "- [SCHEMA.md](SCHEMA.md): Card frontmatter schema, evidence levels, and ingestion workflow.",
        "- [INDEX.md](INDEX.md): Full human-readable categorized catalog.",
        "- [skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md): Primary cross-agent skill (Ask Ethan) for on-demand retrieval, single-card ingestion, and suite routing.",
        "- [skills/ethan-scan/SKILL.md](skills/ethan-scan/SKILL.md): Portable 3-stage domain sweep, GitHub source-code audit, and batch curation skill.",
        "- [skills/ethan-audit/SKILL.md](skills/ethan-audit/SKILL.md): 6-layer pure-stdlib backtest overfitting audit (DSR/PBO/SPA, parameter plateau, friction & cross-domain transfer).",
        "- [skills/ethan-diagnose/SKILL.md](skills/ethan-diagnose/SKILL.md): Pure-stdlib backtest & live-trading loss forensics (IS reconciliation, MAE/MFE, wick-sweep, Purged K-Fold).",
        "- [sources/README.md](sources/README.md): External source registry and licenses.",
        "",
        "## Knowledge Domains",
    ]
    for dom, (zh, en) in DOMAIN_META.items():
        dom_cards = sorted(by_domain.get(dom, []), key=lambda x: (x["subdomain"], x["id"]))
        llms_lines.append(f"### {dom} — {zh} ({en}) [{len(dom_cards)}]")
        for c in dom_cards:
            llms_lines.append(f"- [{c['title']}]({c['path']}): {c['summary']}")
        llms_lines.append("")

    llms_txt = "\n".join(llms_lines).rstrip() + "\n"
    return index_payload, index_md, llms_txt


def cmd_build(root: Path = REPO_ROOT) -> int:
    payload, index_md, llms_txt = build_artifacts(root)
    (root / "index.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (root / "INDEX.md").write_text(index_md, encoding="utf-8")
    (root / "llms.txt").write_text(llms_txt, encoding="utf-8")
    print(f"Built index.json, INDEX.md, llms.txt ({payload['card_count']} cards).")
    return 0


def cmd_map(as_json: bool, root: Path = REPO_ROOT) -> int:
    idx_path = root / "index.json"
    if idx_path.exists():
        data = json.loads(idx_path.read_text(encoding="utf-8"))
    else:
        data, _, _ = build_artifacts(root)

    tag_counts: Counter[str] = Counter()
    for c in data["cards"]:
        tag_counts.update(c.get("tags", []))

    if as_json:
        out = {
            "card_count": data["card_count"],
            "domains": data["domains"],
            "top_tags": [t for t, _ in tag_counts.most_common(25)],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(f"# quant-field-notes ({data['card_count']} cards)\n")
    for dom, info in data["domains"].items():
        print(f"- `{dom}` ({info['count']}): {info['zh']} / {info['en']}")
    top_tags = ", ".join(t for t, _ in tag_counts.most_common(20))
    print(f"\nTop tags: {top_tags}")
    print('\nQuery tip: `quant-kb query "<keywords>" --top 5`')
    return 0


def score_cards(
    cards: list[dict[str, Any]],
    query: str,
    *,
    domain: str | None = None,
    kind: str | None = None,
    tag: str | None = None,
    market: str | None = None,
) -> list[tuple[float, dict[str, Any]]]:
    filtered = []
    for c in cards:
        if domain and c.get("domain") != domain and not c.get("domain", "").startswith(domain):
            continue
        if kind and c.get("kind") != kind:
            continue
        if tag and tag.lower() not in [t.lower() for t in c.get("tags", [])]:
            continue
        if market and market.lower() not in [m.lower() for m in c.get("markets", [])]:
            continue
        filtered.append(c)

    if not filtered:
        return []

    if not query.strip():
        return [(1.0, c) for c in filtered]

    primary_tokens, expanded_tokens = expand_query_tokens(query)
    if not primary_tokens and not expanded_tokens:
        return [(1.0, c) for c in filtered]

    # Build field-weighted term frequencies per doc
    doc_tfs: list[Counter[str]] = []
    doc_lens: list[float] = []
    df: Counter[str] = Counter()

    for c in filtered:
        tf: Counter[str] = Counter()
        fields = [
            (f"{c.get('id', '')} {c.get('title', '')}", 5.0),
            (
                " ".join(c.get("tags", []) + c.get("markets", []) + [c.get("subdomain", "")]),
                4.0,
            ),
            (c.get("summary", ""), 3.0),
            (" ".join(c.get("headings", [])), 2.0),
            (c.get("body_excerpt", c.get("body", "")[:2500]), 1.0),
        ]
        seen_in_doc: set[str] = set()
        for text, weight in fields:
            for tok in tokenize(text, include_cjk_unigrams=True):
                # Downweight single CJK chars relative to bigrams/words
                tok_w = weight * (0.25 if len(tok) == 1 and "\u4e00" <= tok <= "\u9fff" else 1.0)
                tf[tok] += tok_w
                seen_in_doc.add(tok)
        for tok in seen_in_doc:
            df[tok] += 1
        doc_tfs.append(tf)
        doc_lens.append(sum(tf.values()) or 1.0)

    n_docs = len(filtered)
    avgdl = sum(doc_lens) / n_docs
    k1 = 1.5
    b = 0.75

    def _bm25(tf_map: Counter[str], dl: float, tok: str) -> float:
        f = tf_map.get(tok, 0.0)
        if f <= 0.0:
            return 0.0
        n_q = df.get(tok, 0)
        idf = math.log(1.0 + (n_docs - n_q + 0.5) / (n_q + 0.5))
        return idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / avgdl))

    q_low = query.lower().strip()
    scored: list[tuple[float, dict[str, Any]]] = []
    for c, tf_map, dl in zip(filtered, doc_tfs, doc_lens):
        s = 0.0
        for tok in set(primary_tokens):
            w = 0.3 if len(tok) == 1 and "\u4e00" <= tok <= "\u9fff" else 1.0
            s += w * _bm25(tf_map, dl, tok)
        for tok in expanded_tokens:
            s += 0.45 * _bm25(tf_map, dl, tok)
        # Exact substring bonus in title/id/summary
        if q_low and (q_low in c.get("title", "").lower() or q_low in c.get("id", "").lower()):
            s += 5.0
        elif q_low and q_low in c.get("summary", "").lower():
            s += 2.0
        if s > 0.0:
            scored.append((round(s, 3), c))

    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return scored


def cmd_query(args: argparse.Namespace, root: Path = REPO_ROOT) -> int:
    idx_path = root / "index.json"
    if idx_path.exists():
        data = json.loads(idx_path.read_text(encoding="utf-8"))
        cards = data["cards"]
    else:
        data, _, _ = build_artifacts(root)
        cards = data["cards"]

    hits = score_cards(
        cards,
        args.query,
        domain=args.domain,
        kind=args.kind,
        tag=args.tag,
        market=args.market,
    )[: args.top]

    if args.json:
        payload = [
            {
                "score": score,
                "id": c["id"],
                "path": c["path"],
                "title": c["title"],
                "domain": c["domain"],
                "kind": c["kind"],
                "evidence": c["evidence"],
                "summary": c["summary"],
                "headings": c["headings"][:8],
            }
            for score, c in hits
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if not hits:
        print("No matching cards found. Try `quant-kb map` or broader keywords.")
        return 0

    print(f"Top {len(hits)} matches for `{args.query}`:\n")
    for rank, (score, c) in enumerate(hits, 1):
        heads = " · ".join(c["headings"][:5])
        print(f"{rank}. **{c['title']}** (`{c['id']}`, score={score}, `{c['evidence']}`)")
        print(f"   - Path: `{c['path']}` ({c['lines']} lines)")
        print(f"   - Summary: {c['summary']}")
        if heads:
            print(f"   - Sections: {heads}")
    return 0


def cmd_show(target: str, section: str | None, root: Path = REPO_ROOT) -> int:
    cards = collect_cards(root)
    matched = None
    for c in cards:
        if c["id"] == target or c["path"] == target or c["path"].endswith(target):
            matched = c
            break
    if matched is None:
        print(f"Card not found: {target}", file=sys.stderr)
        return 1

    full_text = (root / matched["path"]).read_text(encoding="utf-8")
    if not section:
        print(full_text)
        return 0

    lines = full_text.splitlines()
    out: list[str] = []
    capturing = False
    sec_low = section.lower()
    for line in lines:
        if line.startswith("## "):
            if capturing:
                break
            if sec_low in line.lower():
                capturing = True
                out.append(line)
        elif capturing:
            out.append(line)
    if not out:
        print(f"Section '{section}' not found in {matched['path']}", file=sys.stderr)
        return 1
    print("\n".join(out))
    return 0


def run_lint(root: Path = REPO_ROOT, *, strict: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    kb_dir = root / "kb"
    seen_ids: dict[str, str] = {}

    if not kb_dir.exists():
        errors.append("Missing kb/ directory.")
        return errors, warnings

    # 1. Validate every card under kb/
    for path in sorted(kb_dir.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        if not meta:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue

        for req in REQUIRED_FIELDS:
            val = meta.get(req)
            if val is None or val == "" or val == []:
                errors.append(f"{rel}: missing required frontmatter field '{req}'")

        cid = str(meta.get("id", ""))
        if cid:
            if cid in seen_ids:
                errors.append(f"{rel}: duplicate id '{cid}' (also in {seen_ids[cid]})")
            seen_ids[cid] = rel

        expected_domain = path.relative_to(kb_dir).parts[0]
        if meta.get("domain") and meta.get("domain") != expected_domain:
            errors.append(f"{rel}: domain '{meta.get('domain')}' != folder '{expected_domain}'")

        if meta.get("kind") and meta.get("kind") not in ALLOWED_KINDS:
            errors.append(f"{rel}: invalid kind '{meta.get('kind')}'")

        if meta.get("evidence") and meta.get("evidence") not in ALLOWED_EVIDENCE:
            errors.append(f"{rel}: invalid evidence '{meta.get('evidence')}'")

        for bad in CLAUDE_RESIDUE_PATTERNS:
            if bad in text:
                errors.append(f"{rel}: Claude-Code/promo residue detected: '{bad}'")
        for bad in SESSION_RESIDUE_PATTERNS:
            if bad in text:
                errors.append(f"{rel}: conversational session residue detected: '{bad}'")

        # Quality density & table integrity guards
        summary_txt = str(meta.get("summary", "")).strip()
        if summary_txt and len(summary_txt) < 20:
            errors.append(f"{rel}: summary too short ({len(summary_txt)} chars < 20)")
        body_chars = sum(len(l.strip()) for l in body.splitlines() if l.strip())
        if meta.get("kind") != "glossary" and body_chars < 750:
            errors.append(f"{rel}: thin card body ({body_chars} chars < 750)")
        body_lines_raw = body.splitlines()
        in_tbl_code = False
        for li in range(len(body_lines_raw) - 2):
            if body_lines_raw[li].strip().startswith("```"):
                in_tbl_code = not in_tbl_code
                continue
            if in_tbl_code:
                continue
            l0 = body_lines_raw[li].strip()
            l1 = body_lines_raw[li + 1].strip()
            if l0.startswith("|") and l0.endswith("|") and re.match(r"^\|[\s:\-|]+\|$", l1):
                hdr_cols = len(re.sub(r"\\\|", "", l0).split("|")) - 2
                lj = li + 2
                while lj < len(body_lines_raw):
                    row_s = body_lines_raw[lj].strip()
                    if not (row_s.startswith("|") and row_s.endswith("|")):
                        break
                    row_cols = len(re.sub(r"\\\|", "", row_s).split("|")) - 2
                    if row_cols != hdr_cols:
                        errors.append(
                            f"{rel}: broken markdown table column count ({row_cols} != {hdr_cols})"
                        )
                        break
                    lj += 1

        # CommonMark CJK emphasis flanking & unescaped currency-$ KaTeX collision guards
        in_md_code = False
        in_md_math = False
        for li, raw_line in enumerate(body_lines_raw, 1):
            st = raw_line.strip()
            if st.startswith("```"):
                in_md_code = not in_md_code
                continue
            if in_md_code:
                continue
            if st.startswith("$$"):
                if st == "$$" or st.count("$$") == 1:
                    in_md_math = not in_md_math
                continue
            if in_md_math:
                continue
            for m in re.finditer(r"\*\*((?:[^*\n]|\*(?!\*))+?)\*\*", raw_line):
                if raw_line[: m.start()].count("`") % 2 == 1:
                    continue
                inner = m.group(1)
                if not inner or inner[0].isspace() or inner[-1].isspace():
                    continue
                before = raw_line[m.start() - 1] if m.start() > 0 else " "
                after = raw_line[m.end()] if m.end() < len(raw_line) else " "
                b_cat = unicodedata.category(before)
                a_cat = unicodedata.category(after)
                s_cat = unicodedata.category(inner[0])
                e_cat = unicodedata.category(inner[-1])
                if e_cat.startswith(("P", "S")) and (not after.isspace() and not a_cat.startswith(("P", "S"))):
                    errors.append(
                        f"{rel}: CommonMark right-flanking bold bug on body line {li}: **{inner}**{after}"
                    )
                if s_cat.startswith(("P", "S")) and (not before.isspace() and not b_cat.startswith(("P", "S"))):
                    errors.append(
                        f"{rel}: CommonMark left-flanking bold bug on body line {li}: {before}**{inner}**"
                    )

        body_no_blocks = re.sub(r"```.*?```", "", body, flags=re.S)
        body_no_blocks = re.sub(r"\$\$.*?\$\$", "", body_no_blocks, flags=re.S)
        for para in re.split(r"\n\s*\n", body_no_blocks):
            clean_p = re.sub(r"`[^`]*`", "CODE", para)
            dollars = [m.start() for m in re.finditer(r"(?<!\\)\$", clean_p)]
            for idx in range(0, len(dollars) - 1, 2):
                inner_d = clean_p[dollars[idx] + 1 : dollars[idx + 1]]
                if r"\$" in inner_d:
                    errors.append(
                        f"{rel}: escaped '\\$' inside inline KaTeX math breaks remark-math (use code span or prose '\\$' instead): {inner_d[:50]!r}"
                    )
                if (re.search(r"[\u4e00-\u9fff]", inner_d) and "\\text{" not in inner_d) or "\n" in inner_d:
                    errors.append(
                        f"{rel}: unescaped currency '$' collides with KaTeX math: {inner_d[:50]!r}"
                    )
                    break

        line_count = len(text.splitlines())
        if line_count > 380 and meta.get("kind") != "glossary":
            warnings.append(f"{rel}: {line_count} lines (>380 line guideline)")

    # 2. Validate relative markdown links across all .md files
    for md_path in sorted(root.rglob("*.md")):
        if ".git" in md_path.parts or ".local-private" in md_path.parts:
            continue
        rel = md_path.relative_to(root).as_posix()
        text = md_path.read_text(encoding="utf-8")
        in_code = False
        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            line_no_code = re.sub(r"`[^`]*`", "", line)
            for raw_target in MD_LINK_RE.findall(line_no_code):
                target = raw_target.strip().split()[0]
                if (
                    not target
                    or target.startswith(("http://", "https://", "mailto:", "#"))
                ):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                resolved = (md_path.parent / clean_target).resolve()
                if not resolved.exists():
                    errors.append(f"{rel}: broken relative link -> '{raw_target}'")

    # 3. Privacy and secret leak guard across repo files
    compiled_priv = [re.compile(p) for p in PRIVACY_PATTERNS]
    skip_files = {"scripts/kb.py", "tests/test_kb.py", "index.json"}
    for fpath in sorted(root.rglob("*")):
        if (
            not fpath.is_file()
            or ".git" in fpath.parts
            or "__pycache__" in fpath.parts
            or ".local-private" in fpath.parts
        ):
            continue
        rel = fpath.relative_to(root).as_posix()
        if rel in skip_files:
            continue
        try:
            content = fpath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in compiled_priv:
            m = pat.search(content)
            if m:
                errors.append(f"{rel}: privacy/secret guard matched '{m.group(0)}'")

    # 4. Strict freshness check for generated files
    if strict:
        expected_payload, expected_index_md, expected_llms_txt = build_artifacts(root)
        expected_json = json.dumps(expected_payload, ensure_ascii=False, indent=2) + "\n"
        for fname, expected in (
            ("index.json", expected_json),
            ("INDEX.md", expected_index_md),
            ("llms.txt", expected_llms_txt),
        ):
            fp = root / fname
            if not fp.exists() or fp.read_text(encoding="utf-8") != expected:
                errors.append(f"{fname}: out of date (run `python3 scripts/kb.py build`)")

    return errors, warnings


def cmd_lint(strict: bool, root: Path = REPO_ROOT) -> int:
    errors, warnings = run_lint(root, strict=strict)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    if errors:
        print(f"\nLint FAILED: {len(errors)} error(s), {len(warnings)} warning(s).", file=sys.stderr)
        return 1
    print(f"Lint PASSED: 0 errors, {len(warnings)} warning(s).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quant-kb",
        description="On-demand CLI for quant-field-notes (build / map / query / show / lint).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("build", help="Rebuild index.json, INDEX.md, and llms.txt from kb/")

    p_map = sub.add_parser("map", help="Show compact domain overview and top tags")
    p_map.add_argument("--json", action="store_true", help="Output JSON")

    p_q = sub.add_parser("query", help="Search cards with bilingual BM25 + quant synonyms")
    p_q.add_argument("query", help="Search keywords (Chinese or English)")
    p_q.add_argument("--domain", help="Filter by domain (e.g. 03-backtesting-validation)")
    p_q.add_argument("--kind", help="Filter by card kind")
    p_q.add_argument("--tag", help="Filter by exact tag")
    p_q.add_argument("--market", help="Filter by market")
    p_q.add_argument("--top", type=int, default=5, help="Max results (default 5)")
    p_q.add_argument("--json", action="store_true", help="Output JSON")

    p_s = sub.add_parser("show", help="Print a card by id or relative path")
    p_s.add_argument("target", help="Card id or path")
    p_s.add_argument("--section", help="Optional H2 section substring to extract")

    p_l = sub.add_parser("lint", help="Validate schema, links, Claude residue, and privacy")
    p_l.add_argument("--strict", action="store_true", help="Also verify generated indexes are up to date")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "build":
        return cmd_build()
    if args.cmd == "map":
        return cmd_map(args.json)
    if args.cmd == "query":
        return cmd_query(args)
    if args.cmd == "show":
        return cmd_show(args.target, args.section)
    if args.cmd == "lint":
        return cmd_lint(args.strict)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
