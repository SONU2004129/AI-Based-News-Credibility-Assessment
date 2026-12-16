# Scientifically Defensible Claims for NTCC Research Paper

**Project**: AI-Based News Credibility Assessment (NTCC)  
**Date**: 2026-09-01  
**Purpose**: Pre-approved, rigorously verified empirical claims to be used directly in the final NTCC project report and research manuscript.

---

## 1. Confirmed Findings (Scientifically Supported)

1. **Multi-Source Evidence Significantly Outperforms Claim-Only Assessment**:
   - Incorporating multi-source evidence documents ($A_1$) significantly improves classification performance over analyzing claim text in isolation ($A_0$) on the matched test benchmark ($n = 356$ claims, McNemar $\chi^2 = 20.25, p = 6.80 \times 10^{-6} < 0.0083$, Macro-F1 increases from $0.6088$ to $0.6387$).
2. **Post-Hoc Temperature Scaling Effectively Calibrates Credibility Scores**:
   - Fitting a post-hoc scalar temperature $T > 0$ via L-BFGS on validation logits consistently reduces Expected Calibration Error (ECE) across all multi-source systems (e.g., $A_5$ ECE drops from $0.0867$ to $0.0580$, representing a $33.1\%$ relative reduction in calibration error).
3. **Cross-Source Contradiction Modeling Enhances Calibration and Soft Ranking**:
   - Injecting NLI-based pairwise cross-document contradiction scores ($\kappa_c$) improves soft ranking AUC-ROC (reaching $0.6978$ in $A_{4b}$ and $A_5$) and produces the lowest calibrated ECE ($0.0580$) and Brier score ($0.2183$) across all systems.
4. **Uniform Aggregation Is a Strong Empirical Baseline**:
   - Simple uniform pooling of retrieved evidence ($A_1$) achieves the highest nominal accuracy ($65.47\%$) and Macro-F1 ($0.6387$) in the frozen-encoder setting.

---

## 2. Non-Significant Findings (Honest Reporting Required)

1. **Independence-Weighted Aggregation Did Not Outperform Uniform Aggregation**:
   - The heuristic source independence proxy ($A_4$, Acc = $65.17\%$, Macro-F1 = $0.6351$) did not demonstrate a statistically significant improvement over naive uniform aggregation ($A_1$, Acc = $65.47\%$, Macro-F1 = $0.6387$) or relevance attention ($A_2$, Acc = $64.86\%$, Macro-F1 = $0.6324$) under pre-registered tests (T2, T4: $p = 1.00000$, Cohen's $h \le 0.0126$).
2. **Contradiction Signal Did Not Alter Discrete Binary Accuracy**:
   - While contradiction information ($\kappa_c$) improved calibration and AUC-ROC, it did not significantly shift thresholded binary classification accuracy ($A_2$ vs. $A_3$, $p = 1.00000$; $A_4$ vs. $A_{4b}$, $p = 1.00000$).
3. **Independence Consistency Regularization ($\mathcal{L}_\text{ind}$) Produced Identical Test Predictions**:
   - Training with $\mathcal{L} = \mathcal{L}_\text{BCE} + 0.05 \mathcal{L}_\text{ind}$ ($A_5$) yielded identical test set binary predictions to the unregularized system ($A_{4b}$) in the frozen-encoder MLP regime (Test T6: $p = 1.00000$).

---

## 3. Dataset & Methodological Limitations

1. **Absence of Ground-Truth Article Timestamps in Benchmark Datasets**:
   - MultiFC and Emergent datasets do not provide verified article-level publication timestamps. The temporal decay component ($\phi_\text{tmp}$) therefore defaulted to the neutral prior of maximum uncertainty ($0.5$), meaning the proxy operated primarily on semantic similarity and outlet domain matching (DEC-012).
2. **Frozen-Encoder Representation Bottleneck**:
   - To preserve clean attribution and prevent confounding between encoder fine-tuning and aggregation mechanisms (C-4), transformer encoders (RoBERTa-base, SBERT, DeBERTa-v3-large) remained completely frozen. Fine-tuning the full encoder end-to-end might adapt representations differently.
3. **Heuristic Nature of the Independence Proxy**:
   - The pairwise non-independence function $\phi(a_i, a_j)$ is an empirical proxy for evidential redundancy, not a causal provenance detector or document lineage graph.

---

## 4. Claims We MUST NOT Make

- ❌ **DO NOT CLAIM** that source independence weighting is a proven superior aggregation technique over uniform pooling. (It is an empirically evaluated hypothesis that showed no significant gain).
- ❌ **DO NOT CLAIM** that $A_5$ vs. $A_0$ is supported by pre-registered Test T1. (T1 strictly tests $A_0$ vs. $A_1$; $A_0$ vs. $A_5$ was an exploratory post-hoc test).
- ❌ **DO NOT CLAIM** that the system reconstructs true journalistic copying cascades or wire service syndication provenance.
- ❌ **DO NOT CLAIM** state-of-the-art credibility classification accuracy against fine-tuned LLM baselines (the study isolates aggregation mechanics with frozen encoders).
- ❌ **DO NOT CLAIM** that credibility scores $\hat{y}$ are calibrated prior to reporting empirical post-hoc temperature scaling evidence.
