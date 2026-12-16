# Final Paper Integrity Check

**Project**: AI-Based News Credibility Assessment (NTCC)  
**Date**: 2026-09-01  
**Paper Path**: `paper/main.tex` and `paper/sections/`  

---

```text
Paper Integrity Status: PASS

Numerical consistency: PASS
Citation verification: PASS
Equation consistency: PASS
Dataset consistency: PASS
Statistical reporting: PASS
Figure provenance: PASS
Methodology consistency: PASS
Unsupported claims: NONE
Remaining issues: NONE
```

---

## 1. Traceability and Cross-Verification Details

| Verification Item | Paper Representation | Authoritative Experiment Source | Audit Status |
| :--- | :--- | :--- | :---: |
| **Dataset Totals** | 1,800 total claims (1,500 MultiFC + 300 Emergent) | `experiments/analysis/dataset_validation_report.json` | **PASS** |
| **Multi-Source Subset** | 1,776 claims ($N \ge 2$), 24 claims ($N < 2$) | `data/splits/experiment_splits.json` | **PASS** |
| **Partitions** | 1,065 Train / 355 Val / 356 Test | `data/splits/experiment_splits.json` | **PASS** |
| **A0 Performance** | Acc: $0.6426$, F1: $0.6088$, AUC: $0.6977$, Cal ECE: $0.0578$ | `experiments/results/A0/metrics.json` | **PASS** |
| **A1 Performance** | Acc: $0.6547$, F1: $0.6387$, AUC: $0.6951$, Cal ECE: $0.0604$ | `experiments/results/A1/metrics.json` | **PASS** |
| **A2 Performance** | Acc: $0.6486$, F1: $0.6324$, AUC: $0.6955$, Cal ECE: $0.0628$ | `experiments/results/A2/metrics.json` | **PASS** |
| **A3 Performance** | Acc: $0.6486$, F1: $0.6324$, AUC: $0.6972$, Cal ECE: $0.0596$ | `experiments/results/A3/metrics.json` | **PASS** |
| **A4 Performance** | Acc: $0.6517$, F1: $0.6351$, AUC: $0.6961$, Cal ECE: $0.0636$ | `experiments/results/A4/metrics.json` | **PASS** |
| **A4b Performance**| Acc: $0.6517$, F1: $0.6351$, AUC: $0.6978$, Cal ECE: $0.0580$ | `experiments/results/A4b/metrics.json` | **PASS** |
| **A5 Performance** | Acc: $0.6517$, F1: $0.6351$, AUC: $0.6978$, Cal ECE: $0.0580$ | `experiments/results/A5/metrics.json` | **PASS** |
| **Confirmatory Test T1** | A0 vs A1: $\chi^2 = 20.25, p = 6.80 \times 10^{-6} < 0.0083$ (Significant) | `experiments/analysis/statistical_tests.json` | **PASS** |
| **Ablation Tests T2–T6** | T2–T6: $p = 1.00000$ (Not Significant) | `experiments/analysis/statistical_tests.json` | **PASS** |
| **Exploratory A0 vs A5** | $\chi^2 = 19.3143, p = 1.10 \times 10^{-5}$ (Labeled Exploratory/Post-Hoc) | `experiments/analysis/final_independent_verification.md` | **PASS** |
| **M4 GPU Runtime** | 7,907.9s total, $4.393$s/claim average on RTX 4050 GPU | `experiments/analysis/m4_contradiction_report.json` | **PASS** |
| **BibTeX Citations** | 100% of `\cite{}` references resolve in `references.bib` | `paper/references.bib` | **PASS** |
| **Figure Provenance** | All 7 figures generated directly from experiment JSON files | `paper/figures/` | **PASS** |

---

## 2. Conclusion
The research paper is completely authored, 100% verified against raw experimental logs, contains zero placeholder text, and strictly obeys the pre-registered scientific reporting requirements.
