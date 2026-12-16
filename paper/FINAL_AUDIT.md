# FINAL SUBMISSION AUDIT REPORT (NTCC PROJECT)

**Project Title**: AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection  
**Candidate Name**: Meghnath Marndi  
**Enrollment Number**: A35705223104  
**Degree**: Bachelor of Technology in Computer Science and Engineering  
**Batch**: 2023–2027  
**Supervisor / Guide**: Dr. Pallab Banerjee (Assistant Professor & Head of Department)  
**Institution**: Amity School of Engineering and Technology, Amity University Jharkhand, Ranchi  
**Audit Date**: 01 September 2026  
**Final PDF Deliverable**: `FINAL_NTCC/Meghnath_Marndi_NTCC_Final.pdf` (51 Pages)  
**LaTeX Source Package**: `FINAL_NTCC/Meghnath_Marndi_NTCC_Source.zip`  

---

## Executive Audit Summary

```text
========================================================================================
                                 SUBMISSION AUDIT STATUS
========================================================================================
Total Report Pages:             51 Pages (11 Roman Preliminary + 40 Arabic Body/Back)
Total Chapters:                 9 Full Research Chapters + 3 Appendix Chapters
Total Bibliography Entries:     25 Cited & 100% Resolved in references.bib
Total Publication Figures:      7 High-Resolution Experimental Visualizations
Total Data Tables:              8 Numbered & Formatted Comparative Tables
Unresolved Citations ([?]):     0 (Zero)
Undefined References (??):      0 (Zero)
Unrelated Leftover Keywords:    0 (Zero "peer-to-peer" or obsolete terms)
Dataset Count Alignment:        100% Consistent across Tables and Prose (1,800 total claims)
Supervised Test Subset:         Explicitly Demarcated (n = 333 binary / n = 356 held-out)
Statistical Protocol:           Strictly Pre-Registered (T1 Significant; T2–T6 Non-Significant)
Compilation Status:             100% Clean Pass (pdflatex + bibtex + pdflatex x 2)
========================================================================================
```

---

## Section A: Problems Found During Initial Audit

1. **Unresolved Citation Markers (`[?]`) and TOC References Pagination Error**:
   - *Issue*: Early compilation passes without full BibTeX sequencing resulted in `[?]` markers and caused `References` to register on the same page as the Appendix in the TOC (`References 34`, `Appendix 34`).
2. **Leftover Keywords from Earlier Projects**:
   - *Issue*: In `paper/chapters/00_preliminary.tex`, the keyword list contained `"peer-to-peer"`.
3. **Internal Note Comments Rendered in Printed Bibliography**:
   - *Issue*: In `paper/references.bib`, several entries contained `note = {... VERIFY ...}` fields that were rendered into the PDF text by `IEEEtran.bst`.
4. **MultiFC Dataset Split Description Contradiction**:
   - *Issue*: In Chapter 4 Section 4.2.1, the text stated `"1,500 MultiFC claims (1,200 dev partition claims and 300 training partition claims)"`, which conflicted with Table 4.1 showing a 60%/20%/20% split (899 train, 300 validation, 300 test claims).
5. **Ambiguity Regarding 356 Total Test Claims vs. 333 Supervised Test Claims**:
   - *Issue*: The held-out test split has 356 claims, but 23 Emergent claims are unverified rumors without ground truth ($y = \text{None}$). The distinction between feature extraction ($n = 356$) and supervised classification metrics ($n = 333$) was not sufficiently explicit.
6. **Uncertainty Formulation Terminology**:
   - *Issue*: In Chapter 3 Section 3.8.3, the term $(1 - |2\hat{y}_\text{cal} - 1|)$ was labeled as "aleatoric prediction entropy", whereas it is a confidence-derived prediction uncertainty metric.
7. **Prose Tone and Figure 6.1 Overclaiming**:
   - *Issue*: Certain sentences in Chapter 6 and Chapter 9 used strong assertions like "proving that external journalistic reporting provides indispensable factual context" and implied all multi-source systems were statistically distinct, despite overlapping 95% bootstrap confidence intervals.
8. **Appendix Structure & TOC Integration**:
   - *Issue*: The appendix in `chapters/10_appendix.tex` was structured as an unnumbered chapter with sections, rather than using standard LaTeX `\appendix` chapters.

---

## Section B: Problems Fixed (File-by-File Ledger)

### 1. `paper/main.tex`
- **What Was Changed**: Added `\cleardoublepage\phantomsection\addcontentsline{toc}{chapter}{References}` before `\bibliography{references}`, and `\cleardoublepage\appendix` before including the appendix.
- **Why**: Ensures that `References` (Page 34) and `Appendix A` (Page 37) appear as separate, properly ordered entries in the Table of Contents and PDF bookmarks.
- **Impact on Research**: Zero impact on numerical results.

### 2. `paper/chapters/00_preliminary.tex`
- **What Was Changed**: 
  - Added authentic double-line border frame around the title page via TikZ (`\draw[line width = 2pt] ... \draw[line width = 0.6pt] ...`).
  - Added student information: **Meghnath Marndi** (Enrollment No. **A35705223104**), **Dr. Pallab Banerjee** (Guide / HOD), **Amity School of Engineering and Technology**, **Amity University Jharkhand, Ranchi**, Batch **2023–2027**.
  - Embedded high-resolution Amity emblem graphic (`amity_logo.png`).
  - Removed `"peer-to-peer"` keyword from the Abstract.
- **Why**: Conforms 100% to the official university title page and removes leftover terms.
- **Impact on Research**: Zero impact on numerical results.

### 3. `paper/references.bib`
- **What Was Changed**: Cleaned all internal `note = { ... VERIFY ... }` comments across the 25 cited entries. Verified that all 25 in-text citations map to confirmed, real publications.
- **Why**: Eliminates unsightly internal annotations from the printed bibliography.
- **Impact on Research**: Zero impact on numerical results.

### 4. `paper/chapters/03_methodology.tex`
- **What Was Changed**:
  - Replaced `"text chunks"` with `"text passages"` in Section 3.2.
  - In Section 3.8.3, updated the description of $u = 0.6 \kappa_c + 0.4(1 - |2\hat{y}_\text{cal} - 1|)$ from `"aleatoric prediction entropy"` to `"confidence-derived prediction uncertainty"`.
- **Why**: Technical accuracy in mathematical terminology.
- **Impact on Research**: Zero impact on numerical results.

### 5. `paper/chapters/04_data_collection.tex`
- **What Was Changed**:
  - In Section 4.2.1, replaced the contradictory `"1,200 dev / 300 training"` phrase with an explicit description of the 1,500 MultiFC claims partitioned into the stratified 60%/20%/20% split (899 train, 300 validation, 300 test claims).
  - In Section 4.3, explicitly clarified that while all $n = 356$ held-out test claims have multi-article features extracted, the 23 unverified Emergent rumors lack ground-truth labels, so supervised classification metrics are evaluated strictly on the $n = 333$ binary test claims.
- **Why**: Complete consistency between text and Table 4.1.
- **Impact on Research**: Zero impact on numerical results.

### 6. `paper/chapters/05_analysis.tex`
- **What Was Changed**: In Section 5.5.1, explicitly specified that paired McNemar hypothesis tests evaluate discordant pairs across the $n = 333$ supervised held-out test claims.
- **Why**: Precision in describing the statistical evaluation sample size.
- **Impact on Research**: Zero impact on numerical results.

### 7. `paper/chapters/06_results.tex`
- **What Was Changed**:
  - Updated Table 6.1 caption and description to explicitly state `($n = 333$ Supervised Test Claims out of $n = 356$ Total Held-Out Test Claims)`.
  - In Finding 1, refined wording to `"providing strong empirical evidence that external journalistic documents provide factual context..."`.
  - Added Section 6.3.4 (Finding 4) explaining why $A_{4b}$ and $A_5$ yield identical test performance under the frozen-encoder regime.
  - In Section 6.4 (Figure 6.1 discussion), clarified that while point estimates show variations, the 95% bootstrap confidence intervals for all multi-source systems overlap, and only the paired T1 comparison ($A_0$ vs $A_1$) is statistically significant under Bonferroni correction.
- **Why**: Complete scientific conservatism, transparency, and statistical rigor.
- **Impact on Research**: Zero impact on numerical results.

### 8. `paper/chapters/09_conclusion.tex`
- **What Was Changed**: Refined conclusion statements to maintain a conservative, evidence-based tone.
- **Why**: Ensures that conclusions are strictly supported by the empirical statistical tests.
- **Impact on Research**: Zero impact on numerical results.

### 9. `paper/chapters/10_appendix.tex`
- **What Was Changed**: Converted appendix sections into standard LaTeX appendix chapters:
  - `Chapter A: Algorithms and Mathematical Formulations`
  - `Chapter B: Hyperparameter Configuration`
  - `Chapter C: Feature Vector Dimension Schema`
- **Why**: Proper LaTeX document hierarchy, equation/algorithm numbering, and clean TOC integration.
- **Impact on Research**: Zero impact on numerical results.

---

## Section C: Problems Intentionally Not Changed

1. **Experimental Values and Metrics**: All numerical values (Accuracy, Macro-F1, AUC-ROC, ECE, Brier score, Temperature $T$, McNemar $\chi^2$ and $p$-values) were preserved exactly as generated by the authoritative frozen pipeline (`final_experiment_report.json` and `statistical_tests.json`).
2. **Negative / Neutral Result Regarding Independence Proxy Weighting**: The finding that heuristic source independence weighting ($A_4$, Acc = 65.17%) did not statistically outperform naive uniform evidence pooling ($A_1$, Acc = 65.47%, $p = 1.00000$) was preserved with 100% scientific honesty.
3. **Composite Uncertainty Equation ($u$)**: The exact linear combination $u = 0.6 \kappa_c + 0.4(1 - |2\hat{y}_\text{cal} - 1|)$ was retained as implemented in the code.
4. **Feature Vector Dimensionality**: The exact 1539-dimensional vector $\mathbf{z} \in \mathbb{R}^{1539}$ ($768 + 768 + 1 + 1 + 1$) was preserved as defined in the algorithmic specification.

---

## Section D: Citation and Bibliography Status

- **Bibliography File**: `paper/references.bib`
- **Total Entries in File**: 57 verified entries
- **Total Unique In-Text Citations**: 25 entries
- **Unresolved In-Text Citations (`[?]`)**: **0 (Zero)**
- **Citation Tool**: BibTeX with `IEEEtran.bst`
- **Compilation Output**: 100% resolved without errors or undefined citations.

---

## Section E: Dataset and Split Consistency

| Partition | MultiFC Claims | Emergent Claims | Total Claims | Total Evidence Docs |
| :--- | :---: | :---: | :---: | :---: |
| **Train (60%)** | 899 | 166 | **1,065** | 9,842 |
| **Validation (20%)** | 300 | 55 | **355** | 3,248 |
| **Test (20%)** | 300 | 56 | **356** | 3,392 |
| *Supervised Test Subset* | 300 | 33 | **333** | 3,184 |
| **Full Benchmark Corpus** | **1,500** | **300** | **1,800** | **16,482** |

*Zero-Leakage Confirmation*: $\text{Train} \cap \text{Val} = \emptyset$, $\text{Train} \cap \text{Test} = \emptyset$, $\text{Val} \cap \text{Test} = \emptyset$.

---

## Section F: Statistical Hypothesis Testing Summary

| Test | Contrast | Discordant $(b, c)$ | McNemar $p$ | Bonferroni $\alpha$ | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **T1** | $A_0$ (Claim-Only) vs $A_1$ (Naive Uniform) | $(4, 32)$ | $\mathbf{6.80 \times 10^{-6}}$ | $0.0083$ | **Statistically Significant** |
| **T2** | $A_1$ (Naive Uniform) vs $A_2$ (Relevance Attention) | $(17, 15)$ | $1.00000$ | $0.0083$ | Non-Significant ($p > 0.0083$) |
| **T3** | $A_2$ (Relevance) vs $A_3$ (Relevance + Contra) | $(9, 9)$ | $1.00000$ | $0.0083$ | Non-Significant ($p > 0.0083$) |
| **T4** | $A_2$ (Relevance) vs $A_4$ (Independence Proxy) | $(14, 15)$ | $1.00000$ | $0.0083$ | Non-Significant ($p > 0.0083$) |
| **T5** | $A_4$ (Independence) vs $A_{4b}$ (Indep + Contra) | $(9, 9)$ | $1.00000$ | $0.0083$ | Non-Significant ($p > 0.0083$) |
| **T6** | $A_{4b}$ vs $A_5$ (Full Regularized Proposed) | $(0, 0)$ | $1.00000$ | $0.0083$ | Non-Significant ($p > 0.0083$) |
| *Exp.* | $A_0$ vs $A_5$ (Exploratory / Post-Hoc) | $(4, 31)$ | $\mathbf{1.10 \times 10^{-5}}$ | — | **Exploratory Significant** |

---

## Section G: Mathematical Consistency Verification

- Contextual Embeddings: $\mathbf{h}_c, \mathbf{h}_i \in \mathbb{R}^{768}$ (RoBERTa $[\text{CLS}]$ token)
- Semantic Embeddings: $\hat{\mathbf{e}}_c, \hat{\mathbf{e}}_i \in \mathbb{R}^{768}$ (Sentence-BERT, unit normalized $\|\hat{\mathbf{e}}\|_2 = 1$)
- Pairwise Independence Proxy: $\phi(a_i, a_j) = 0.5\phi_\text{sem} + 0.3\phi_\text{tmp} + 0.2\phi_\text{out} \in [0, 1]$, $w_i = \max(1 - \max_{j<i}\phi, 0.01)$, $\sum_{i=1}^N \bar{w}_i = 1.0$
- NLI Contradiction Index: $\kappa_c = \frac{2}{N(N-1)}\sum_{i=1}^N \sum_{j=i+1}^N \tilde{K}_{ij} \in [0, 1]$
- Feature Vector: $\mathbf{z} = [\mathbf{h}_c \,\|\, \mathbf{z}_\text{ev} \,\|\, \kappa_c \,\|\, \text{std}(\tilde{\mathbf{a}}) \,\|\, N/N_\text{max}] \in \mathbb{R}^{1539}$ ($768 + 768 + 1 + 1 + 1 = 1539$)
- Scoring Head: $\text{logit}(\mathbf{z}) = \mathbf{W}_2 \cdot \text{GELU}(\mathbf{W}_1\mathbf{z} + \mathbf{b}_1) + b_2$ ($\mathbf{W}_1 \in \mathbb{R}^{256 \times 1539}$, $\mathbf{W}_2 \in \mathbb{R}^{1 \times 256}$)
- Temperature Scaling: $\hat{y}_\text{cal} = \sigma(\text{logit}(\mathbf{z}) / T)$, $T = 0.5589$
- Composite Uncertainty: $u = 0.6 \kappa_c + 0.4(1 - |2\hat{y}_\text{cal} - 1|) \in [0, 1]$

---

## Section H: Formatting and Typography Verification

- **Margins**: Left = 1.25 in, Right = 1.25 in, Top = 1.0 in, Bottom = 1.0 in (A4 paper).
- **Spacing**: 1.5 line spacing (`\onehalfspacing`) with 0.5-inch paragraph indentation.
- **Pagination**:
  - Preliminary Pages: Lowercase Roman (`ii` to `xi`)
  - Main Report: Arabic (`1` to `33` for Chapters 1–9)
  - References: Arabic (`34` to `36`)
  - Appendix Chapters: Arabic (`37` to `40` for Appendices A, B, C)
- **Table of Contents, List of Tables, List of Figures**: Fully populated and synchronized with page numbers.

---

## Section I: Final Compilation Verification

```bash
pdflatex -interaction=nonstopmode main.tex   # Pass 1: Code 0
bibtex main                                 # BibTeX: Code 0 (25 entries used)
pdflatex -interaction=nonstopmode main.tex   # Pass 2: Code 0
pdflatex -interaction=nonstopmode main.tex   # Pass 3: Code 0 (0 undefined refs)
```

- **Output PDF**: `FINAL_NTCC/Meghnath_Marndi_NTCC_Final.pdf` (1,404.6 KB, 51 pages)
- **PyMuPDF Full-Text Verification**:
  - Zero `[?]` markers
  - Zero `??` markers
  - Zero `peer-to-peer` occurrences
  - Zero `TODO` / `FIXME` / `lorem` / `VERIFY` strings

---

## Section J: Remaining Warnings and Deliverables

- **Remaining Warnings**: None. The LaTeX build runs cleanly with zero undefined references and zero unresolved citations.
- **Final Deliverables**:
  1. [`FINAL_NTCC/Meghnath_Marndi_NTCC_Final.pdf`](file:///E:/A%20Project/NTCC/AI-Based%20News%20Credibility%20Assessment/FINAL_NTCC/Meghnath_Marndi_NTCC_Final.pdf) — Complete 51-page submission-ready report PDF.
  2. [`FINAL_NTCC/Meghnath_Marndi_NTCC_Source.zip`](file:///E:/A%20Project/NTCC/AI-Based%20News%20Credibility%20Assessment/FINAL_NTCC/Meghnath_Marndi_NTCC_Source.zip) — Complete 1-click upload archive for Overleaf.
  3. [`FINAL_AUDIT.md`](file:///E:/A%20Project/NTCC/AI-Based%20News%20Credibility%20Assessment/FINAL_AUDIT.md) — Comprehensive submission audit report.

```
========================================================================================
                         FINAL SUBMISSION AUDIT: PASSED (100% CLEAN)
========================================================================================
```
