# AI-Based News Credibility Assessment — NTCC Project Report

This directory contains the complete, submission-ready Non-Teaching Credit Course (NTCC) Project Report for B.Tech Computer Science and Engineering, formatted strictly according to Amity University NTCC guidelines.

---

## Report Structure

```text
paper/
├── main.tex                    # Master LaTeX report document (A4, 1.25" margins, 1.5 spacing)
├── references.bib              # Complete BibTeX bibliography (57 verified entries)
├── NTCC_Project_Report.zip     # Pre-packaged ready-to-upload archive for Overleaf
├── figures/                    # 7 high-resolution publication figures from real experiments
│   ├── fig1_pipeline_architecture.png
│   ├── fig2_ablation_performance.png
│   ├── fig3_calibration_comparison.png
│   ├── fig4_reliability_diagrams.png
│   ├── fig5_contradiction_distribution.png
│   ├── fig6_independence_weights_distribution.png
│   └── fig8_statistical_tests_summary.png
└── chapters/                   # Complete report chapters & preliminary pages
    ├── 00_preliminary.tex      # Title Page, Declaration, Certificate, Acknowledgements, Abstract
    ├── 01_introduction.tex     # Chapter 1: Introduction (Background, Problem, Objectives, Scope)
    ├── 02_literature_review.tex# Chapter 2: Review of Literature (Fact-checking, fusion, NLI, XAI)
    ├── 03_methodology.tex      # Chapter 3: Methodology (Modular M1–M6 pipeline & formulations)
    ├── 04_data_collection.tex  # Chapter 4: Data Collection (MultiFC, Emergent, splits, audits)
    ├── 05_analysis.tex         # Chapter 5: Analysis (Ablation setup, training specs, testing)
    ├── 06_results.tex          # Chapter 6: Results, Findings, and Outcomes (Tables & figures)
    ├── 07_limitations.tex      # Chapter 7: Limitations and Delimitations of the Study
    ├── 08_future_scope.tex     # Chapter 8: Future Scope and Extensions
    ├── 09_conclusion.tex       # Chapter 9: Conclusions
    └── 10_appendix.tex         # Appendix: Algorithms, Hyperparameters, and Vector Schemas
```

---

## How to Compile the Report

### Option 1: Overleaf (Recommended)
1. Upload `NTCC_Project_Report.zip` to Overleaf via **New Project $\rightarrow$ Upload Project**.
2. Click **Recompile**. Overleaf will compile `main.pdf` automatically with table of contents, list of tables, list of figures, and all chapters.

### Option 2: Local LaTeX (TeX Live / MacTeX / MiKTeX)
Run standard compilation in terminal:
```bash
cd paper
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

---

## Authoritative Experimental Data Sources
Every numerical value, dataset count, and statistical test reported in this manuscript is directly traceable to the authoritative project artifacts:
- `experiments/analysis/final_experiment_report.json`
- `experiments/analysis/statistical_tests.json`
- `experiments/analysis/final_independent_verification.md`
- `data/splits/experiment_splits.json`
