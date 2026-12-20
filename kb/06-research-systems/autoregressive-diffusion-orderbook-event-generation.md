---
id: sys-autoregressive-diffusion-market-data
title: "自回归扩散生成订单簿事件：事件分类头、流匹配与原子平滑"
domain: 06-research-systems
subdomain: modeling
kind: concept
markets: [equities]
tags: [generative-model, diffusion, flow-matching, order-book-events, market-data-simulation, atom-smoothing, discrete-continuous, autoregressive, synthetic-data]
evidence: practitioner
sources:
  - "Jane Street Tech Blog, Can you use autoregressive diffusion to generate market data?, https://blog.janestreet.com/can-you-use-autoregressive-diffusion-to-generate-market-data/"
  - "Li, T., Tian, Y., Li, H., Deng, M. & He, K. (2024), Autoregressive Image Generation without Vector Quantization, NeurIPS 2024, https://arxiv.org/abs/2406.11838"
updated: 2026-12-20
summary: "订单簿事件兼具离散动作与连续价格/时延：自回归扩散在 4 年美股逐事件上验证，DDPM/DDIM 轨迹爆炸（88–95% 越 8σ），流匹配加原子平滑改善边际与判别，但多步 rollout 仍漂移，尚不能当真实市场模拟器。"
---

# 自回归扩散生成订单簿事件：事件分类头、流匹配与原子平滑

> **核心判断**：市场数据生成的核心难点是离散动作空间与连续/尖峰特征的混合，而不是单纯复制扩散模型；纯连续扩散会在点质量与跳变处失败，离散化分类头又难扩展到高基数特征。

---

## 1. 为什么订单簿事件难以生成

- 事件流由离散事件（下单、撤单、成交、BBO 更新）与高基数/准连续量（价格、数量）及连续时间（何时到交易所）混合组成。
- 分布呈尖峰与不连续：价格 pennying（改价 1 tick 远多于 2 tick）、整秒/同时到达以及“最早可能反应时间”（the-earliest-possible-reaction-time）形成点质量、下单成簇、价格聚集在当前 bid/ask/mid。
- 实验数据为 4 年美股逐事件数据，每行含 timestamp、price、kind（trade、order、cancel 等）及其他信息。
- 类别严重不平衡：仅 **8%** 事件是 trade，其余 92% 为 BBO 变化；二分类 head 会过度预测 trade。

---

## 2. 编码器–扩散器架构

沿用 Li 等（2024）的 encoder–diffuser 结构：

- 因果掩码 transformer encoder 为每个位置生成 latent embedding。
- 训练时每个位置的 latent 送入小型 event-kind head（2 类：trade vs BBO 更新）；连续目标（价格、经过时间等）由 diffusion head 在对应 latent 与**真实 event-kind** 条件下生成（标准 AdaLN conditioning）。
- 推理时仅把最后一个事件的 latent 送入 event-kind head 采样事件类型，再以最后事件 latent + 采样出的 event-kind 为条件生成下一事件的连续特征；随后自回归追加到事件流。

---

## 3. DDPM 失稳 vs 流匹配

- 初始 diffusion head 采用 1,000 步余弦噪声日程（按 Improved DDPM 建议），推理用 DDIM；结果不稳定、去噪轨迹爆炸：对 **7 个连续目标逐一统计，每个目标均有 88–95%** 的生成值离分布均值超过 **8 个标准差**，轨迹迅速发散到边界。
- 解释与切换：高噪声下小误差在 DDPM 去噪公式中被放大；增加采样步数可减小每步增量、抑制溢出，加入采样随机性可把去噪过程正则化回标准高斯。原文称调噪声日程或推理期干预亦能抑制去噪爆炸，但 rectified flow 开箱即用即表现良好，故直接切换为 flow matching。
- **rectified flow / flow matching**：在噪声与数据间线性插值，训练网络预测速度（data − noise）；轨迹近乎直线、少步即可积分。

---

## 4. 处理尖峰与不连续：分类分解 vs 原子平滑

**方案 A：手工离散化分类 head**

- 把 BBO 变化拆成常见类（“只变 size”“ask up”“bid down”等），共 **20 类** event-kind；把 elapsed time = 0 作为独立类，连续头只预测“非零时间间隔多大”“价格变化幅度多大”，方向已由类别给出。
- 边际分布明显改善，但依赖大量手工设计；高基数特征（如“哪家交易所”）会令类别爆炸，不可扩展。

**方案 B：atom smoothing**

- 先平滑真实尖峰分布，再在不制造不连续的前提下把尖峰质量雕回（“smooth out, re-sculpt in spike”）。
- 必须选对变量表示：某表示下的尖峰在另一表示下可能不尖；需要暴露并平滑所有尖峰，才能让扩散模型学到点质量又不产生跳变。

---

## 5. 评估协议与结果

- **单步边际评估**：条件于 **10,240** 个真实事件上下文，采样下一事件，与该位置真实事件比较；用 total variation（TV）距离衡量每个目标的边际分布偏差。
- **判别器评估**：另训分类器，输入一段真实上下文 + 一个候选下一事件，判断来自模型还是真实数据；面向 atom smoothing 优化特征表示的生成器得分更真实。
- **自回归 rollout**：生成质量随预测步数增加而退化；合成 rollout 中 CME US 的 spread 随展开而变宽（原文未界定是买卖价差还是离散度）。
- **结论**：模型仍**不足以成为现实的市场数据模拟器**；作者把它定位为厘清两个关键旋钮的研究原型——状态表示中保留多少离散性，以及如何表示/平滑特征分布。

---

## 6. 失效边界与工程启示

- 数据为 4 年单一样本域（美股），事件类别仅覆盖 trade/BBO 等；跨市场、跨资产泛化未知。
- DDPM/DDIM 失稳可能通过调日程或推理干预缓解，本文未系统比较所有方案；flow matching 稳定不等于生成真实。
- TV 仅检验单目标边际，不检验特征联合关系与时间一致性；判别器也可能过拟合特征表示；rollout 误差累积明显。
- 不能把该模型当作训练策略的“合成历史”或真实撮合仿真替代品。若要生成市场数据，必须把连续空间（“ask size +10%”）与离散动作空间（“penny the bid”）视为同一数据的两种视角并同时建模。

---

## 关联卡片

- [合成金融数据、噪声照妖镜与极端压力情景](../03-backtesting-validation/synthetic-data-and-stress-scenarios.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）：架构演进与实盘落地边界](deep-lob-and-transformer-microstructure.md)
