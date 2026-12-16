# Experimental Outcome Classification and Findings Summary
**Date**: 2026-09-01
**Total Multi-Source Benchmark Claims**: 1776 (Test Set: 356 claims)

## 1. Ablation Results Table (Matched Test Set $n=356$)

| System | Input Dim | Accuracy [95% CI] | Macro-F1 [95% CI] | AUC-ROC [95% CI] | Cal. ECE [95% CI] | Cal. Brier | Temp $T$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **A0** | 768 | 0.6426 [0.5916, 0.6937] | 0.6088 [0.5546, 0.6622] | 0.6977 [0.6396, 0.7533] | 0.0578 [0.0340, 0.1107] | 0.2208 | 0.7751 |
| **A1** | 1539 | 0.6547 [0.6036, 0.7057] | 0.6387 [0.5863, 0.6891] | 0.6951 [0.6373, 0.7528] | 0.0604 [0.0411, 0.1184] | 0.2190 | 0.5692 |
| **A2** | 1539 | 0.6486 [0.5976, 0.6968] | 0.6324 [0.5795, 0.6827] | 0.6955 [0.6378, 0.7531] | 0.0628 [0.0424, 0.1195] | 0.2190 | 0.5683 |
| **A3** | 1539 | 0.6486 [0.5976, 0.6997] | 0.6324 [0.5799, 0.6835] | 0.6972 [0.6397, 0.7546] | 0.0596 [0.0423, 0.1190] | 0.2184 | 0.5596 |
| **A4** | 1539 | 0.6517 [0.6006, 0.7027] | 0.6351 [0.5824, 0.6854] | 0.6961 [0.6388, 0.7539] | 0.0636 [0.0440, 0.1213] | 0.2189 | 0.5673 |
| **A4b** | 1539 | 0.6517 [0.6006, 0.7027] | 0.6351 [0.5826, 0.6858] | 0.6978 [0.6405, 0.7550] | 0.0580 [0.0413, 0.1181] | 0.2183 | 0.5589 |
| **A5** | 1539 | 0.6517 [0.6006, 0.7027] | 0.6351 [0.5826, 0.6858] | 0.6978 [0.6405, 0.7550] | 0.0580 [0.0413, 0.1181] | 0.2183 | 0.5589 |

## 2. Pre-Registered Hypothesis Testing (Bonferroni $\alpha = 0.0083$)

| Test | Comparison | Research Question / Hypothesis | Acc A | Acc B | McNemar $p$-value | Cohen's $h$ | Significant? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **T1** | A0 vs A1 | T1: Does multi-source evidence help over claim-only? | 0.6426 | 0.6547 | 0.00001 | 0.0252 | **YES** (p < 0.0083) |
| **T2** | A1 vs A2 | T2: Does relevance attention help over uniform aggregation? | 0.6547 | 0.6486 | 1.00000 | 0.0126 | No (ns) |
| **T3** | A2 vs A3 | T3: Does contradiction signal help over relevance-only? (H2) | 0.6486 | 0.6486 | 1.00000 | 0.0000 | No (ns) |
| **T4** | A2 vs A4 | T4: Does independence weighting help over relevance-only? (H1, primary) | 0.6486 | 0.6517 | 1.00000 | 0.0063 | No (ns) |
| **T5** | A4 vs A4b | T5: Does adding contradiction to independence-weighted system help? | 0.6517 | 0.6517 | 1.00000 | 0.0000 | No (ns) |
| **T6** | A4b vs A5 | T6: Does L_ind regularizer improve A4b? | 0.6517 | 0.6517 | 1.00000 | 0.0000 | No (ns) |