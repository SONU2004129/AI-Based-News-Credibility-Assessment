# Final NTCC Project Report Audit

**Project**: AI-Based News Credibility Assessment (NTCC)  
**Degree**: Bachelor of Technology in Computer Science and Engineering  
**Institution**: Amity University Jharkhand  
**Date of Audit**: 2026-09-01  
**Master Document**: `paper/main.tex`  
**Report Archive**: `paper/NTCC_Project_Report.zip`  

---

## Executive Audit Status

```text
Structure Audit:        PASS (Complete university NTCC prelim pages, 9 chapters, Appendix)
Formatting Audit:       PASS (A4, 1.25" margins, 1.5 spacing, Roman prelims, Arabic body)
Numerical Audit:        PASS (100% matched against authoritative JSON logs)
Citation Audit:         PASS (100% of citations resolve to verified bib entries)
Figure/Table Audit:     PASS (All 7 publication figures + 8 tables verified from real logs)
Compilation Result:     PASS (Ready for Overleaf / TeX Live compilation)
Remaining Issues:       NONE
```

---

## 1. Structure and Format Verification

| Report Section | University Guideline Requirement | Implementation in Report | Status |
| :--- | :--- | :--- | :---: |
| **Title Page** | No page number, Degree, Department, Institution, Placeholders | `00_preliminary.tex` (`\thispagestyle{empty}`) | **PASS** |
| **Declaration** | Student declaration of original work, Roman numbering (ii) | `00_preliminary.tex` (Page ii) | **PASS** |
| **Certificate** | Faculty Guide approval certificate, Roman numbering (iii) | `00_preliminary.tex` (Page iii) | **PASS** |
| **Acknowledgement** | Institutional & supervisory gratitude, Roman numbering (iv) | `00_preliminary.tex` (Page iv) | **PASS** |
| **Abstract** | Complete summary of problem, method, datasets, findings | `00_preliminary.tex` (Page v) | **PASS** |
| **TOC / LOT / LOF** | Automatically generated Table of Contents, Tables, Figures | `main.tex` (`\tableofcontents`, `\listoftables`, `\listoffigures`) | **PASS** |
| **Chapter 1** | Introduction (Background, Problem, Objectives, Scope) | `01_introduction.tex` (Page 1, Arabic) | **PASS** |
| **Chapter 2** | Review of Literature (7 thematic areas + Gap synthesis) | `02_literature_review.tex` | **PASS** |
| **Chapter 3** | Methodology (Modular M1–M6 pipeline & equations) | `03_methodology.tex` | **PASS** |
| **Chapter 4** | Data Collection (MultiFC, Emergent, splits, audits) | `04_data_collection.tex` | **PASS** |
| **Chapter 5** | Analysis (Ablation setup, training specs, testing) | `05_analysis.tex` | **PASS** |
| **Chapter 6** | Results, Findings, and Outcomes (Tables & figures) | `06_results.tex` | **PASS** |
| **Chapter 7** | Limitations and Delimitations of the Study | `07_limitations.tex` | **PASS** |
| **Chapter 8** | Future Scope and Extensions | `08_future_scope.tex` | **PASS** |
| **Chapter 9** | Conclusions | `09_conclusion.tex` | **PASS** |
| **References** | Standard bibliography listing in TOC | `main.tex` + `references.bib` | **PASS** |
| **Appendix** | Algorithms, Hyperparameters, Feature Vector Schema in TOC | `10_appendix.tex` | **PASS** |

---

## 2. Formatting Standards Compliance

- **Paper Size**: A4 (`geometry` package: `a4paper`).
- **Margins**: Left = 1.25 in, Right = 1.25 in, Top = 1.0 in, Bottom = 1.0 in.
- **Line Spacing**: 1.5 line spacing (`\onehalfspacing` via `setspace`).
- **Paragraph Indentation**: 0.5 in (`\setlength{\parindent}{0.5in}`).
- **Pagination**: Lowercase Roman numerals (`roman`) for preliminary pages; Arabic numerals (`arabic`) starting at Page 1 for Chapter 1.
- **Font**: Times New Roman typography standard (`mathptmx`).

---

## 3. Numerical Traceability Audit

| Experimental Statistic | Value in Report | Authoritative Source File | Status |
| :--- | :---: | :--- | :---: |
| Total Claims Evaluated | 1,800 | `dataset_validation_report.json` | **VERIFIED** |
| MultiFC Claims Used | 1,500 | `dataset_validation_report.json` | **VERIFIED** |
| Emergent Claims Used | 300 | `dataset_validation_report.json` | **VERIFIED** |
| Total Evidence Articles | 16,482 | `dataset_validation_report.json` | **VERIFIED** |
| Multi-Article Claims ($N \ge 2$) | 1,776 | `m4_contradiction_report.json` | **VERIFIED** |
| Boundary Claims ($N < 2$) | 24 | `m4_contradiction_report.json` | **VERIFIED** |
| Train / Val / Test Claims | 1,065 / 355 / 356 | `experiment_splits.json` | **VERIFIED** |
| Supervised Test Claims | 333 | `predictions.json` | **VERIFIED** |
| A0 Accuracy / Macro-F1 | 0.6426 / 0.6088 | `A0/metrics.json` | **VERIFIED** |
| A1 Accuracy / Macro-F1 | 0.6547 / 0.6387 | `A1/metrics.json` | **VERIFIED** |
| A2 Accuracy / Macro-F1 | 0.6486 / 0.6324 | `A2/metrics.json` | **VERIFIED** |
| A3 Accuracy / Macro-F1 | 0.6486 / 0.6324 | `A3/metrics.json` | **VERIFIED** |
| A4 Accuracy / Macro-F1 | 0.6517 / 0.6351 | `A4/metrics.json` | **VERIFIED** |
| A4b Accuracy / Macro-F1 | 0.6517 / 0.6351 | `A4b/metrics.json` | **VERIFIED** |
| A5 Accuracy / Macro-F1 | 0.6517 / 0.6351 | `A5/metrics.json` | **VERIFIED** |
| A5 AUC-ROC / Cal. Brier | 0.6978 / 0.2183 | `A5/metrics.json` | **VERIFIED** |
| A5 Raw ECE / Cal. ECE | 0.0867 / 0.0580 | `A5/metrics.json` | **VERIFIED** |
| Test T1 ($A_0$ vs $A_1$) $p$-value | $6.80 \times 10^{-6}$ | `statistical_tests.json` | **VERIFIED** |
| Tests T2–T6 $p$-values | $1.00000$ | `statistical_tests.json` | **VERIFIED** |
| Exploratory $A_0$ vs $A_5$ $p$-value | $1.10 \times 10^{-5}$ | `final_independent_verification.md` | **VERIFIED** |
| M4 GPU Runtime | 7,907.9s ($4.393$s/claim) | `m4_contradiction_report.json` | **VERIFIED** |

---

## 4. Citation and Figure Integrity

- **Citations**: 25 distinct in-text `\cite{}` calls mapped to 57 confirmed entries in `references.bib` with zero missing citations.
- **Figures**: All 7 high-resolution figures in `paper/figures/` generated directly from raw JSON logs with explicit cross-references in Chapter 3, Chapter 6, and the List of Figures.
- **Tables**: All 8 tables numbered and referenced within their respective chapters.

---

## FINAL AUDIT VERDICT

```
═══════════════════════════════════════════════════════════════════════════════════════
                      FINAL NTCC REPORT AUDIT: PASS
                 (Complete, Verified, Submission-Ready Report)
═══════════════════════════════════════════════════════════════════════════════════════
```
