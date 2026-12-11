# Exact Formulas & Primary Literature Reference

All statistics in `overfit-guard` operate on **non-annualized per-period returns** $\{r_t\}_{t=1}^{T}$ unless an explicit annualization factor $q$ (`periods_per_year`) is named.

---

## 1. Moments, Sharpe Ratio & Lo (2002) Autocorrelation Adjustment

$$\hat{\mu} = \frac{1}{T}\sum_{t=1}^{T} r_t, \qquad \hat{\sigma} = \sqrt{\frac{1}{T - 1}\sum_{t=1}^{T}(r_t - \hat{\mu})^2}, \qquad \widehat{\text{SR}} = \frac{\hat{\mu}}{\hat{\sigma}}$$

Using population central moments $m_k = \frac{1}{T}\sum_{t=1}^T (r_t - \hat{\mu})^k$:

$$\hat{\gamma}_3 = \frac{m_3}{m_2^{3/2}} \quad (\text{skewness}), \qquad \hat{\gamma}_4 = \frac{m_4}{m_2^2} \quad (\text{raw Pearson kurtosis, Normal}=3), \qquad \hat{\kappa}_{\text{ex}} = \hat{\gamma}_4 - 3$$

**Lo (2002) Serial-Correlation-Adjusted Annualization** (for $q$ periods/year and sample autocorrelations $\hat{\rho}_k$, truncated at $L = \min(\lfloor q \rfloor - 1, \max(1, \lfloor T^{1/3} \rfloor))$):

$$\eta(q) = \frac{q}{\sqrt{q + 2\sum_{k=1}^{L}(q - k)\hat{\rho}_k}}, \qquad \widehat{\text{SR}}_{\text{ann}}^{\text{Lo}} = \eta(q)\,\widehat{\text{SR}}$$

Positive serial correlation shrinks $\eta(q) < \sqrt{q}$, correcting naive $\sqrt{q}$ overstatement.

---

## 2. Probabilistic & Deflated Sharpe Ratios (PSR / DSR)

**Bailey & López de Prado (2012, 2014)** asymptotic variance of non-annualized $\widehat{\text{SR}}$ (Mertens 2002; Opdyke 2007):

$$\widehat{\text{Var}}(\widehat{\text{SR}}) = \frac{1}{T - 1}\left(1 - \hat{\gamma}_3 \widehat{\text{SR}} + \frac{\hat{\gamma}_4 - 1}{4}\widehat{\text{SR}}^2\right) \equiv \frac{1}{T - 1}\left(1 + \frac{1}{2}\widehat{\text{SR}}^2 - \hat{\gamma}_3 \widehat{\text{SR}} + \frac{\hat{\kappa}_{\text{ex}}}{4}\widehat{\text{SR}}^2\right)$$

**Implementation Guards**:
1. **Gaussian check** ($\hat{\gamma}_3 = 0, \hat{\gamma}_4 = 3$): denominator reduces to $1 + \frac{1}{2}\widehat{\text{SR}}^2$. Passing excess kurtosis ($\hat{\kappa}_{\text{ex}} = 0$) into $(\hat{\gamma}_4 - 1)/4$ is a sign/offset bug.
2. **No double-counting**: $+\frac{1}{2}\widehat{\text{SR}}^2$ is already contained inside $\frac{\hat{\gamma}_4 - 1}{4} = \frac{1}{2} + \frac{\hat{\gamma}_4 - 3}{4}$.
3. **Same-frequency invariance**: $\widehat{\text{SR}}, \text{SR}^*, \widehat{\text{SR}}_0, T, \hat{\gamma}_3, \hat{\gamma}_4$ all share the exact non-annualized per-period scale.

**Probabilistic Sharpe Ratio (PSR)**:

$$\widehat{\text{PSR}}(\text{SR}^*) = \Phi\!\left(\frac{(\widehat{\text{SR}} - \text{SR}^*)\sqrt{T - 1}}{\sqrt{1 - \hat{\gamma}_3 \widehat{\text{SR}} + \frac{\hat{\gamma}_4 - 1}{4}\widehat{\text{SR}}^2}}\right)$$

**Expected Maximum Standard Normal** (False Strategy Theorem, Eq. 8; $\gamma \approx 0.5772156649015329$ Euler–Mascheroni):

$$\mathbb{E}[\max_{1 \le i \le N_{\text{eff}}} Z_i] \approx (1 - \gamma)\,\Phi^{-1}\!\left(1 - \frac{1}{N_{\text{eff}}}\right) + \gamma\,\Phi^{-1}\!\left(1 - \frac{1}{N_{\text{eff}}\,e}\right) \quad (N_{\text{eff}} > 1; \; 0 \text{ if } N_{\text{eff}} \le 1)$$

**Deflated Sharpe Ratio (DSR)**:

$$\widehat{\text{SR}}_0 = \sqrt{\hat{V}}\,\mathbb{E}[\max Z], \qquad \widehat{\text{DSR}} = \widehat{\text{PSR}}(\widehat{\text{SR}}_0)$$

`overfit-guard` computes DSR on both **absolute returns** (vs. $0$) and **excess returns** (information ratio vs. baseline), reporting both empirical cross-trial variance $\hat{V}_{\text{emp}} = \text{Var}_{\text{ddof}=1}(\{\widehat{\text{SR}}_k\})$ and conservative null-floored variance $\hat{V}_{\text{floor}} = \max(\hat{V}_{\text{emp}}, \frac{1}{T - 1})$ (preventing narrow parameter grids with artificially small $\hat{V}_{\text{emp}}$ from masking selection bias).

---

## 3. Effective Number of Independent Trials ($N_{\text{eff}}$)

Given sample correlation matrix $C \in \mathbb{R}^{N \times N}$ across active (non-zero variance) trials with symmetric eigenvalues $\lambda_1 \ge \dots \ge \lambda_N \ge 0$ ($\sum_i \lambda_i = N$):

1. **Spectral Participation Ratio**:
   $$N_{\text{eff}}^{\text{PR}} = \frac{\left(\sum_{i=1}^{N}\lambda_i\right)^2}{\sum_{i=1}^{N}\lambda_i^2} = \frac{N^2}{\text{tr}(C^2)} = \frac{N^2}{\sum_{i,j} C_{ij}^2} \in [1, N]$$
2. **Spectral Entropy Effective Rank**:
   $$p_i = \frac{\lambda_i}{\sum_j \lambda_j}, \qquad N_{\text{eff}}^{\text{ent}} = \exp\!\left(-\sum_{i:\,p_i > 0} p_i \ln p_i\right) \in [1, N]$$
3. **Average Off-Diagonal Correlation**:
   $$\bar{\rho} = \frac{2}{N(N-1)}\sum_{1 \le i < j \le N} C_{ij}, \qquad N_{\text{eff}}^{\bar{\rho}} = \frac{N}{1 + (N - 1)\max(\bar{\rho}, 0)}$$

For multi-round iterative research on the same dataset (Dwork et al. 2015), supply cumulative historical trial counts in `analysis.trial_count_scenarios` so DSR is evaluated against both single-study $N_{\text{eff}}$ and cumulative research history.

---

## 4. Combinatorially Symmetric Cross-Validation (CSCV / PBO)

**Bailey, Borwein, López de Prado & Zhu (2014 / 2017)**:
Partition aligned returns into $S$ even chronological blocks ($K = \binom{S}{S/2}$ splits). For stateful strategies, trim `purge_bars` observations from both ends of each block to create a $2 \times \text{purge\_bars}$ purge gap at every IS/OOS seam (López de Prado 2018).

For each split $c = 1, \dots, K$:
1. Pick IS winner $n^*_c = \arg\max_n R_{c,n}$ on the $S/2$ IS blocks.
2. Rank $\bar{R}_{c, n^*_c}$ among all $M$ strategies on the complementary $S/2$ OOS blocks ($r_c \in [1, M]$, average ranks for ties):
   $$\bar{\omega}_c = \frac{r_c}{M + 1} \in (0, 1), \qquad \lambda_c = \ln\!\left(\frac{\bar{\omega}_c}{1 - \bar{\omega}_c}\right)$$
3. Estimators:
   - $\widehat{\text{PBO}} = \frac{1}{K}\sum_{c=1}^{K} \mathbb{I}(\lambda_c \le 0)$
   - OOS loss probability: $\widehat{P}_{\text{loss}} = \frac{1}{K}\sum_{c=1}^{K} \mathbb{I}(\bar{R}_{c, n^*_c} < 0)$
   - Performance degradation slope $\hat{\beta}$ from OLS $\bar{R}_{c, n^*_c} = \hat{\alpha} + \hat{\beta} R_{c, n^*_c} + \varepsilon_c$.

---

## 5. Stationary Block Bootstrap, Hansen (2005) SPA & White (2000) RC

Given excess performance differentials $d_{k,t} = r_{k,t} - r_{0,t}$ ($k = 1, \dots, M$) and expected block length $L_b = 1/p$:

- **Politis & Romano (1994) Stationary Bootstrap**: draw shared circular geometric-length block sequences $\theta^{(b)}$ across all $M$ trials (preserving cross-trial correlation and serial dependence).
- **Hansen (2005) Exact Stationary-Bootstrap HAC Variance**:
  $$\hat{\gamma}_{k,h} = \frac{1}{T}\sum_{t=1}^{T-h}(d_{k,t} - \bar{d}_k)(d_{k,t+h} - \bar{d}_k), \qquad \kappa(T, h) = \frac{T-h}{T}(1-p)^h + \frac{h}{T}(1-p)^{T-h}$$
  $$\hat{\omega}_k^2 = \hat{\gamma}_{k,0} + 2\sum_{h=1}^{T-1}\kappa(T, h)\hat{\gamma}_{k,h}$$
- **Studentized Test Statistic**: $T_T^{\text{SPA}} = \max\!\left(\max_k \frac{\sqrt{T}\bar{d}_k}{\hat{\omega}_k},\; 0\right)$, with Harvey–Liu–Zhu (2016) empirical hurdle $t_{\text{HAC}} \ge 3.0$.
- **Three Recentering Variants** ($\bar{Z}_k^{*(b)} = \bar{d}_k^{*(b)} - \bar{d}_k + \hat{\mu}_k$, guaranteeing $p_l \le p_c \le p_u$):
  - Upper (LFC): $\hat{\mu}_k^u = 0$
  - Consistent (primary): $\hat{\mu}_k^c = \bar{d}_k \cdot \mathbb{I}\!\left(\frac{\sqrt{T}\bar{d}_k}{\hat{\omega}_k} < -\sqrt{2\ln\ln T}\right)$
  - Lower (liberal): $\hat{\mu}_k^l = \min(\bar{d}_k, 0)$
- **White (2000) Reality Check**: unstudentized LFC statistic $\bar{V}_T = \max(\max_k \sqrt{T}\bar{d}_k, 0)$.

---

## 6. Parameter Plateau, Friction & Cross-Domain Transfer

- **Plateau Retention Ratio**: $\text{PRR} = \text{median}_{\theta' \in \mathcal{N}(\theta^*)} M(\theta') / M(\theta^*)$
- **Neighbor Pass Rate**: $\text{NPR} = \frac{1}{|\mathcal{N}|}\sum_{\theta' \in \mathcal{N}} \mathbb{I}(M(\theta') \ge M_{\text{floor}})$
- **Worst Cliff Drop**: $(M(\theta^*) - \min_{\theta' \in \mathcal{N}} M(\theta')) / |M(\theta^*)|$
- **Cross-Domain Transfer Ratio**: $\text{TR}_d = M_{\text{untouched}, d} / M_{\text{source}}$ (zero re-tuning).

---

## Primary Literature

1. Bailey, D. H. & López de Prado, M. (2012). *The Sharpe Ratio Efficient Frontier*. Journal of Risk, 15(2), 3–44. https://ssrn.com/abstract=1821643
2. Bailey, D. H. & López de Prado, M. (2014). *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality*. Journal of Portfolio Management, 40(5), 94–107. https://ssrn.com/abstract=2460551
3. Bailey, D. H., Borwein, J. M., López de Prado, M. & Zhu, Q. J. (2014/2017). *The Probability of Backtest Overfitting*. Journal of Computational Finance, 20(4), 39–69. https://ssrn.com/abstract=2326253
4. López de Prado, M. & Lewis, M. J. (2019). *Detection of False Investment Strategies Using Unsupervised Learning Methods*. Quantitative Finance, 19(9), 1555–1565. https://doi.org/10.1080/14697688.2019.1622311
5. López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086
6. White, H. (2000). *A Reality Check for Data Snooping*. Econometrica, 68(5), 1097–1126. https://doi.org/10.1111/1468-0262.00152
7. Hansen, P. R. (2005). *A Test for Superior Predictive Ability*. Journal of Business & Economic Statistics, 23(4), 365–380. https://doi.org/10.1198/073500105000000063
8. Politis, D. N. & Romano, J. P. (1994). *The Stationary Bootstrap*. Journal of the American Statistical Association, 89(428), 1303–1313. https://doi.org/10.1080/01621459.1994.10476870
9. Harvey, C. R., Liu, Y. & Zhu, H. (2016). *...and the Cross-Section of Expected Returns*. Review of Financial Studies, 29(1), 5–68. https://doi.org/10.1093/rfs/hhv059
10. Lo, A. W. (2002). *The Statistics of Sharpe Ratios*. Financial Analysts Journal, 58(4), 36–52. https://doi.org/10.2469/faj.v58.n4.2453
11. Opdyke, J. D. (2007). *Comparing Sharpe Ratios: So Where are the p-Values?* Journal of Asset Management, 8(5), 308–336. https://doi.org/10.1057/palgrave.jam.2250084
12. Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O. & Roth, A. (2015). *The Reusable Holdout: Preserving Validity in Adaptive Data Analysis*. Science, 349(6248), 636–638. https://doi.org/10.1126/science.aaa9375
13. Wilcoxon, F. (1945). *Individual Comparisons by Ranking Methods*. Biometrics Bulletin, 1(6), 80–83. https://doi.org/10.2307/3001968
14. Carver, R. (2015/2023). *Systematic Trading* & *Advanced Futures Trading Strategies*. https://www.systematicmoney.org/
