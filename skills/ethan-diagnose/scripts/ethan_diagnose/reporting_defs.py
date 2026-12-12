"""Metric definitions and primary-literature provenance metadata for ethan-diagnose."""

from __future__ import annotations

from typing import Any


def build_definitions(config: dict[str, Any]) -> dict[str, str]:
    a = config["analysis"]
    return {
        "accounting.hygiene": (
            "实盘数据卫生过滤：按声明的确定性规则剔除非策略单（人工干预/Bug/探针单等），"
            "保留原始笔数、各原因排除笔数与排除损益全量会计痕迹，避免脏单污染策略诊断。"
        ),
        "accounting.economics": (
            "交易经济学拆解：将交易划分为实质盈利（> %.2f%%）、保本微盈、持平与亏损四类，"
            "逐笔校验毛利/手续费/资金费/净利守恒，仅在 100%% 金额覆盖、同币种且同收益基准下展示完整金额汇总与等权 vs 名义加权拖累。"
            % (a["breakeven_win_cap_pct"] * 100.0)
        ),
        "accounting.reconciliation": (
            "Perold (1988) 执行落差（Implementation Shortfall）参考对账：按 (domain, side) 时间二分索引生成候选，"
            "默认在完整候选图上执行精确最大基数最小费用流匹配（exact_mcmf），超大规模稠密分量裁边时显式声明近似模式，"
            "严格守恒拆分 matched_live、live_only_unmatched 与 matched_execution_gap，并将漏单机会成本独立列示。"
        ),
        "module1.mae_mfe_taxonomy": (
            "John Sweeney (1985/1996) 持仓极值拆解：严格区分整根边界（full_contained）与部分边界（partial_boundary）及内部缺口，"
            "按病因分为开单即错（MFE < %.2f%%）、微盈反杀、盘中插针误杀、过首盈摩擦小亏（受摩擦上限约束）与过首盈反转大亏，"
            "并统计离场后 %.0fh 完整覆盖顺向反弹率。"
            % (a["instant_adverse_mfe_pct"] * 100.0, a["post_exit_horizon_hours"])
        ),
        "module2.edge_ratio": (
            "Curtis Faith (2007) 原生入场优势比（E-Ratio）：屏蔽所有止盈止损规则，在完整无缺口时间窗内计算"
            "平均最大顺向涨幅 / 平均最大逆向跌幅（含严格因果 ATR_%d 归一化口径），仅当删失后有效笔数达门槛时参与逆风规则判定。"
            % int(a["atr_period"])
        ),
        "module3.wick_sweep_audit": (
            "盘中插针扫损与离场后多视野走势审计：针对显式止损原因或触及止损价的亏单，核查当根大周期 K 线收盘收回率、"
            "完整覆盖按时序判定的收回达首盈率、真破位统一价格收益口径多亏幅度与固定缓冲救回率（绝不从净收益倒推离场/止损价）。"
        ),
        "module4.loss_clustering": (
            "Wald & Wolfowitz (1940) 游程检验（正态近似）与严格因果入场/离场事件流条件期望：按域独立检验连亏聚集性，"
            "入场时仅消费已平仓交易（exit_ts <= entry_ts）更新连亏与过去 %.0fh 窗口状态，输出描述性条件期望而不做冷静期布尔否决。"
            % a["rolling_loss_window_hours"]
        ),
        "module5.whipsaw_attribution": (
            "交易后反手双杀归因矩阵：仅在提供有效 exit_reason 时运行，将反手平仓亏单与紧随其后的反向新单（间隔 <= %.0fs）配对，"
            "显式区分候选反手数、可配对数、末端删失数与重叠持仓歧义数，无有效分母时双杀率返回 null。"
            % a["whipsaw_max_gap_seconds"]
        ),
        "module6.meta_labeling": (
            "Lopez de Prado (2018) 防泄露元标签线索发生器：严格区分为无有效特征、OOF 不足、复现切片不足、诊断线索与近噪声；"
            "仅在通过精确整数时间因果门禁且满足样本量门槛时，在 Purged & Embargoed K-Fold 上拟合 L2 逻辑回归，"
            "严格复现特征须满足全有效切片方向一致、95%% CI 均排除 0.5 且主域 MDA 非负（仅作研究线索而非策略裁定）。"
        ),
        "regime_and_periods": (
            "最差周期与市场状态切片（含 Kaufman 1995 路径效率 ER）：按月/周/季聚合损益并叠加盘面涨跌、振幅与趋势效率，"
            "可选启用严格因果、缺口感知的 standard_v1 特征（atr_pct、dist_ma20_atr、boll_width_pct、kaufman_er、ret_24h、trend_alignment）。"
        ),
    }


def build_definition_metadata(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    specs: dict[str, tuple[str, str, str, str, str, str]] = {
        "accounting.hygiene": (
            "M0a",
            "实盘数据卫生过滤与全量损益留痕",
            "practitioner",
            "https://www.cfainstitute.org/en/research/foundation/2018/gips-standards",
            "tool_default",
            "排除规则须在分析前基于客观元数据声明；切勿把事后大亏的正常策略单标记为异常单以美化指标。",
        ),
        "accounting.economics": (
            "M0b",
            "毛净收益守恒、摩擦反杀、保本微盈与名义加权拆解",
            "practitioner",
            "https://doi.org/10.3905/jpm.1988.409150",
            "tool_default",
            "缺失显式手续费/资金费/名义本金列时对应子项返回 unavailable；部分金额覆盖绝不伪装为全账本实际净损益；混币或非名义收益基准下禁用等权 vs 名义加权拖累。",
        ),
        "accounting.reconciliation": (
            "M0c",
            "实盘 vs 参考回测执行落差对账（Perold Implementation Shortfall）",
            "research",
            "https://doi.org/10.3905/jpm.1988.409150",
            "tool_default",
            "实盘拆单需先聚合为完整交易周期再对账；默认在完整候选图执行精确 MCMF，仅超限稠密分量降级近似并显式标注；漏单机会成本绝不混入已实现损益。",
        ),
        "module1.mae_mfe_taxonomy": (
            "M1",
            "MAE / MFE 亏损病因分型（John Sweeney）",
            "research",
            "https://www.wiley.com/en-us/Campaign+Trading%3A+Tactics+and+Strategies+to+Exploit+the+Markets-p-9780471141532",
            "tool_default",
            "依赖细粒度整根 K 线还原持仓极值；非整根边界或内部缺口不纳入严格持仓极值；高占比“开单即错”通常包含不可避免的市场试错成本。",
        ),
        "module2.edge_ratio": (
            "M2",
            "原生入场优势比（Curtis Faith E-Ratio）",
            "research",
            "https://www.mhprofessional.com/way-of-the-turtle-the-secret-methods-that-turned-ordinary-people-into-legendary-traders-9780071486644-usa",
            "theory",
            "E-Ratio < 1.0 说明入场本身逆风，但部分低 E-Ratio 反转信号仍可能承担平掉旧趋势仓位的功能，不可直接盲删；仅在有效无缺口样本达门槛时参与判定。",
        ),
        "module3.wick_sweep_audit": (
            "M3",
            "盘中插针扫损与离场后多视野走势审计",
            "practitioner",
            "https://www.bis.org/publ/qtrpdf/r_qt2309e.htm",
            "tool_default",
            "高收盘收回率不等于“等收盘止损一定更赚钱”：必须与真破位单扩大亏损、硬止损触发增加及槽位占用在状态机回测中实证权衡。",
        ),
        "module4.loss_clustering": (
            "M4",
            "连亏聚簇游程检验与因果事件流条件期望（Wald-Wolfowitz）",
            "research",
            "https://doi.org/10.1214/aoms/1177731909",
            "theory",
            "二元游程检验忽略亏损幅度差异，多域默认分域独立检验不拼接伪序列；条件连亏后收益仅为描述性观测，绝不自动否决或批准冷静期规则。",
        ),
        "module5.whipsaw_attribution": (
            "M5",
            "反手双杀打脸交易后归因矩阵",
            "practitioner",
            "https://doi.org/10.2469/faj.v41.n4.19",
            "tool_default",
            "反手平仓虽产生显性双杀，但也可能避免原单继续暴跌；任何拦截反手的改动须连同槽位漂移与跨品种迁移一起复测。",
        ),
        "module6.meta_labeling": (
            "M6",
            "防泄露元标签线索发生器（Lopez de Prado & Hanley-McNeil CI）",
            "research",
            "https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086",
            "tool_default",
            "仅作为研究线索发生器：小样本 AUC 方差大且多特征存在多重比较，必须结合 95% 置信区间、状态机回测与 ethan-audit 复核；near_noise 不证明不存在非线性结构。",
        ),
        "regime_and_periods": (
            "M7",
            "最差周期聚合与市场状态切片（含 Kaufman Efficiency Ratio）",
            "practitioner",
            "https://www.wiley.com/en-us/Trading+Systems+and+Methods%2C+6th+Edition-p-9781119605355",
            "tool_default",
            "单月最差表现受样本量、杠杆规模与少数尾部交易影响；事后分位数波动率桶仅作描述，发现的失血线索须跨多年与跨资产验证后再动参数。",
        ),
    }
    return {
        key: {
            "module": mod,
            "title": title,
            "evidence_type": ev_type,
            "source_url": url,
            "threshold_status": thr_status,
            "limitations": lim,
        }
        for key, (mod, title, ev_type, url, thr_status, lim) in specs.items()
    }
