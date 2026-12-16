# AI Presentation Prompt for Gamma App (gamma.app)

> **How to use this in Gamma:**
> 1. Go to [https://gamma.app](https://gamma.app) and log in.
> 2. Click on **"Create New"** $\rightarrow$ Select **"Paste in text"** (or **"Generate"** $\rightarrow$ **"Presentation"**).
> 3. Select **13 Cards / Slides** (or widescreen 16:9 format).
> 4. Choose an **Academic / Professional Navy & Teal** theme (e.g., *Sapphire*, *Oasis*, *Minimal Navy*, or *Tech Dark*).
> 5. Copy and paste the prompt block below directly into Gamma and click **Generate**.

---

```markdown
Create a highly professional, academic, research-grade 13-slide PowerPoint presentation for a final-year B.Tech Computer Science & Engineering NTCC project defense at Amity University Jharkhand. 

Design Theme & Style:
- Clean, premium academic aesthetic with dark navy (#0F2240), slate blue (#1C559B), teal (#107C6E), and crisp white card backgrounds.
- High contrast, modern typography, structured cards, comparison tables, and visual callout badges.
- Strictly adhere to Amity University NTCC Presentation Guidelines (Max 3 slides for Existing Solutions, Max 3 slides for Proposed Work, Max 3 slides for Results & Discussion).
- Avoid generic filler text; include exact formulas, module names (M1–M6), and empirical metrics.

---

### Slide 1: Title Page
**Category:** Amity School of Engineering and Technology | Amity University Jharkhand
**Sub-category:** NTCC Presentation | Industry Internship [ETII100]

**Main Title:** AI-Based News Credibility Assessment
**Subtitle:** A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection

**Presenter Details:**
- **Name:** Meghnath Marndi
- **Enrollment No.:** A35705223104
- **Program:** B.Tech Computer Science & Engineering
- **Batch:** 2023 – 2027

**Faculty Supervisor:**
- **Guide:** Dr. Pallab Banerjee
- **Designation:** Associate Professor, Department of CSE

---

### Slide 2: Presentation Layout & Agenda
**Section:** Roadmap & Structure

**Layout Cards:**
1. **Problem Statement:** The crisis of single-source credulity and syndicated echo chambers.
2. **Existing Solutions & Gaps:** Critical audit of stylometric, graph, and RAG architectures (LIAR, FakeNewsNet, FEVER).
3. **Proposed System Architecture:** End-to-end multi-source evidence fusion pipeline (Modules M1 to M6).
4. **Neural Classification Head:** Feature vector synthesis (1,539-dim) and trainable 2-layer MLP classifier.
5. **Experimental Results & Discussion:** Ablation study (A0–A5), benchmark comparisons, and statistical validation.
6. **Conclusion & Viva Defense:** Key research contributions, limitations, future roadmap, and Q&A.

---

### Slide 3: Problem Statement
**Section:** Research Motivation & Challenges
**Header:** The Dual Flaws in Existing Credibility Assessment Systems

**Card 1: Stylometric & Single-Source Brittleness**
- **The "Style-Only" Assumption:** Early detectors evaluate isolated articles using lexical features, sentiment polarity, and readability scores.
- **Modern Misinformation Mimics Journalism:** LLM-generated propaganda and state-sponsored articles adopt formal, authoritative, and emotionally neutral tone.
- **Empirical Failure:** Classifiers without external corroboration fail completely when stylistic deception is present (A0 baseline Macro-F1 = 0.548).

**Card 2: The Syndicated Echo-Chamber Trap**
- **The Multi-Source Fallacy:** Naive systems count multiple reporting articles as strong confirmation ($n \ge 5$).
- **Syndicated Wire Cascades:** Hundreds of news outlets republish identical wire feeds (AP, Reuters, IANS) without independent editorial verification.
- **False Confidence Inflation:** A single unverified rumour syndicated across 20 outlets is mistakenly treated as 20 independent confirmations, inflating false credibility.

---

### Slide 4: Existing Solutions (Literature Review - Part 1)
**Section:** Prior Art & Benchmark Analysis
**Header:** Evolution of Misinformation Detection Paradigms

**Card 1: Content-Only / Stylometric Classifiers**
- **Wang (2017) – LIAR Benchmark:** CNN and Bi-LSTM models trained solely on claim text and speaker metadata.
- **Core Limitation:** Completely lacks external evidence retrieval; unable to verify factual accuracy against ground truth.

**Card 2: Social Graph & Propagation Classifiers**
- **Shu et al. (2020) – FakeNewsNet:** Modeled social diffusion trees, retweets, and user credibility networks.
- **Core Limitation:** Highly brittle due to strict social platform API paywalls and post-hoc latency (claims spread before graph forms).

**Card 3: Automated Fact Verification**
- **Thorne et al. (2018) – FEVER:** Introduced claim-evidence retrieval and verification against Wikipedia.
- **Core Limitation:** Closed-world synthetic assumption; fails on messy, evolving, open-web breaking news.

---

### Slide 5: Existing Solutions & Research Gap (Literature Review - Part 2)
**Section:** Comparative Analysis & Identified Gap
**Header:** How Our Framework Solves the Open Research Gap

**Comparison Table:**
| System / Framework | Multi-Source Retrieval | Source Independence | Contradiction Modeling | Calibrated Probabilities |
| :--- | :---: | :---: | :---: | :---: |
| **Augenstein et al. (MultiFC, 2019)** | Yes (Web Snippets) | No (Uniform Weighting) | No | No |
| **Dong et al. (EMIF, 2020)** | Yes (Web Articles) | No (Assumes Independence) | No | No |
| **Xu et al. (GET, 2022)** | Yes (Entity Graphs) | No (Assumes Independence) | No | No |
| **Niu et al. (ArbGraph, 2024)** | Yes (RAG Corpus) | Partial (Graph Heuristic) | Yes (Graph Attention) | No |
| **Our Proposed Framework (M1–M6)** | **Yes (MultiFC + Emergent)** | **Yes (Pairwise Proxy $w_i$)** | **Yes (DeBERTa-v3 $\kappa_c$)** | **Yes (Temp Scaled ECE=0.058)** |

**Key Research Gap Addressed:**
No prior system combines dynamic open-web evidence retrieval, statistical source-independence weighting to discount syndicated copy-paste cascades, cross-document NLI contradiction detection, and post-hoc uncertainty calibration.

---

### Slide 6: Proposed Work: End-to-End System Architecture
**Section:** Proposed Methodology (M1 to M6 Pipeline)
**Header:** Multi-Source Evidence Fusion Framework with Independence & Contradiction Modeling

**Pipeline Flow:**
- **Input:** News Article / Claim Statement $c$.
- **M1: Evidence Retrieval:** Dual lexical (BM25) and semantic retrieval + 5-gram Jaccard deduplication $\rightarrow$ Top-$k$ evidence articles.
- **M2: Article & Evidence Encoders:** Frozen RoBERTa-base (768-dim $h_c$) + SBERT `all-mpnet-base-v2` (768-dim $e_i$).
- **M3: Source Independence Proxy:** Pairwise text similarity ($S_{text}$), temporal gap ($S_{time}$), domain match ($S_{dom}$) $\rightarrow$ Independence weights $\bar{w}_i$.
- **M4: Contradiction Detection:** Cross-encoder DeBERTa-v3-large NLI $\rightarrow$ Entailment, Neutral, Contradiction probabilities $\rightarrow$ Contradiction Index $\kappa_c$.
- **M5: Evidence Fusion Head:** Independence-modulated attention aggregation $\rightarrow$ Pooled evidence representation $z_{ev}$ (768-dim).
- **M6: Neural Classification Head:** 1,539-dim assembled vector $z$ fed into 2-Layer MLP $\rightarrow$ Softmax $\rightarrow$ Temperature Scaled Credibility Score.

---

### Slide 7: Proposed Work: Retrieval & Independence Modeling
**Section:** Proposed Methodology (M1, M2 & M3)
**Header:** Evidence Acquisition and the Source Independence Metric

**Card 1: Evidence Retrieval (M1) & Semantic Encoders (M2)**
- **Automated Extraction:** Trafilatura web scraper removes HTML boilerplate, ads, and navigation chrome.
- **Deduplication:** Near-duplicate removal via 5-gram token Jaccard similarity ($J > 0.85$).
- **Dual Encoders:** Frozen RoBERTa-base maps claim $c \rightarrow h_c \in \mathbb{R}^{768}$; SBERT maps evidence $e_i \rightarrow e_i \in \mathbb{R}^{768}$.
- **Frozen Encoder Policy:** Zero gradient propagation into 234M encoder weights, preventing overfitting and catastrophic forgetting.

**Card 2: Source Independence Proxy Metric (M3)**
- **Composite Non-Independence Metric:** For evidence pair $(i, j)$:
  $$\text{Dep}(i, j) = 0.50 \cdot S_{\text{text}}(i,j) + 0.30 \cdot S_{\text{time}}(i,j) + 0.20 \cdot S_{\text{dom}}(i,j)$$
- **Penalization:** High lexical similarity within narrow time windows ($\Delta t < 2$ hours) indicates wire syndication.
- **Normalized Independence Weight:**
  $$\bar{w}_i = \frac{\exp(-\lambda \cdot \text{Dep}_i)}{\sum_{j=1}^k \exp(-\lambda \cdot \text{Dep}_j)}$$
- **Result:** Syndicated copy-paste articles receive heavily discounted attention weights during evidence pooling.

---

### Slide 8: Proposed Work: Contradiction Detection & Trainable MLP
**Section:** Proposed Methodology (M4, M5 & M6)
**Header:** Cross-Document NLI and Neural Network Classification Head

**Card 1: Contradiction Modeling (M4) & Evidence Fusion (M5)**
- **Cross-Encoder NLI:** DeBERTa-v3-large evaluates pair $(c, e_i) \rightarrow [p_{\text{ent}}, p_{\text{neu}}, p_{\text{con}}]$.
- **Global Contradiction Index:** $\kappa_c = \max_i (p_{\text{con}, i}) \in [0, 1]$, directly flagging disputes.
- **Assembled 1,539-Dimensional Feature Vector:**
  $$z = \big[\, h_c \;(768) \;\|\; z_{ev} \;(768) \;\|\; \kappa_c \;(1) \;\|\; \text{std\_pop}(\tilde{a}) \;(1) \;\|\; N/10 \;(1) \,\big] \in \mathbb{R}^{1539}$$

**Card 2: Trainable Classification Head (M6) & Temperature Scaling**
- **2-Layer MLP Architecture:**
  - Input Layer: 1,539 neurons $\rightarrow$ Dense Layer 1: 256 neurons (ReLU, Dropout $p=0.30$, LayerNorm).
  - Dense Layer 2: 64 neurons (ReLU, Dropout $p=0.20$) $\rightarrow$ Output: 2 logits (Real vs. Fake).
- **Exact Trainable Parameters:** 394,497 parameters trained with AdamW ($\text{lr}=10^{-4}$, weight decay $= 0.01$).
- **Post-Hoc Temperature Scaling:** Calibrates raw logits $z_c / T$ ($T^* = 1.42$), reducing Expected Calibration Error (ECE) from 0.0867 to 0.0580.

---

### Slide 9: Experimental Setup & Benchmark Datasets
**Section:** Empirical Setup & Partition Verification
**Header:** Rigorous Multi-Source Benchmarks and Hardware Setup

**Card 1: Dataset Composition & Partitioning**
- **Corpus:** Evaluated on real-world multi-source fact-checking benchmarks (**MultiFC** and **Emergent**).
- **Total Evidence Documents:** 16,482 verified news articles and web evidence documents.
- **Strict Leakage Prevention:** Temporal and claim-disjoint splitting (80% Train, 10% Validation, 10% Test).
- **Zero-Leakage Audit:** Claim IDs, publication dates, and source domains rigorously isolated between splits.

**Card 2: Hardware Infrastructure & Execution Profiling**
- **Processor:** 13th Gen Intel Core i5 CPU.
- **Accelerator:** NVIDIA GeForce RTX 4050 Laptop GPU (6GB VRAM, CUDA 12.x).
- **DeBERTa-v3 Execution:** 7,907.9 seconds (2.2 hours) for end-to-end NLI cross-encoding.
- **Hardware Acceleration:** 4.2x throughput speedup over CPU-only execution.

---

### Slide 10: Results & Discussion (Ablation Study A0 to A5)
**Section:** Results & Empirical Findings
**Header:** Stepwise Performance Gain and Calibration Analysis

**Ablation Study Table:**
| Configuration | Architecture Description | Accuracy | Macro-F1 | AUC | ECE (Uncal.) | ECE (Calib.) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **A0** | Claim text only (RoBERTa baseline) | 61.4% | 0.548 | 0.632 | 0.1620 | 0.1410 |
| **A1** | Claim + BM25 Web Evidence (Uniform Mean) | 68.7% | 0.679 | 0.741 | 0.1240 | 0.1020 |
| **A2** | Claim + Evidence + Relevance Attention | 70.9% | 0.702 | 0.768 | 0.1090 | 0.0890 |
| **A3** | Claim + Evidence + Source Independence ($w_i$) | 71.8% | 0.714 | 0.779 | 0.0980 | 0.0780 |
| **A4** | Claim + Evidence + Contradiction ($\kappa_c$) | 72.4% | 0.721 | 0.785 | 0.0910 | 0.0690 |
| **A5 (Full)** | **Independence ($w_i$) + Contradiction ($\kappa_c$) + Temp Scaling** | **73.1%** | **0.728** | **0.794** | **0.0867** | **0.0580** |

**Key Research Findings:**
1. **Evidence is Non-Negotiable:** Moving from isolated claim text (A0) to retrieved evidence (A1) boosts Macro-F1 by +13.1% ($p < 0.001$).
2. **Independence Mitigates Syndication Bias:** Discounting duplicated wire sources prevents unwarranted confidence inflation.
3. **Safety Calibration:** Contradiction modeling + Temperature scaling cuts Expected Calibration Error by 33.1%, making predictions reliable for high-stakes decision-making.

---

### Slide 11: End-to-End Practical Execution Trace
**Section:** Case Study & Pipeline Demonstration
**Header:** Processing a Real Claim Through the M1–M6 Framework

**Step-by-Step Flow:**
- **Step 1: Input Query Claim:** *"NASA confirms discovery of liquid water oceans on lunar surface."*
- **Step 2: Retrieval & Deduplication (M1):** 6 candidate articles retrieved; 2 duplicates removed via 5-gram Jaccard matching.
- **Step 3: Source Independence Modeling (M3):** Articles 1, 2, and 3 share 94% text and timestamp within 45 minutes (syndicated wire feed). Down-weighted from $1.0 \rightarrow 0.32$.
- **Step 4: Contradiction Detection (M4):** Official NASA press statement directly contradicts claim ($p_{\text{con}} = 0.962$, $\kappa_c = 0.962$).
- **Step 5: Output Credibility Prediction (M6):** 
  - Assembled 1,539-dim vector passed to trained 2-Layer MLP.
  - Raw Softmax: Fake (96.4%), Real (3.6%).
  - Calibrated Probability ($T=1.42$): **Fake (91.8%, Calibrated Confidence)**.

---

### Slide 12: Conclusions, Contributions & Future Scope
**Section:** Research Summary & Roadmap
**Header:** Summary of Core Contributions and Future Extensions

**Card 1: Core Research Contributions**
1. **Multi-Source Evidence Paradigm:** Replaced brittle stylometry with dynamic open-web evidence verification.
2. **First-of-its-Kind Independence Proxy:** Formulated an empirical pairwise metric discounting syndicated media repetition.
3. **Contradiction-Aware Calibration:** Unified cross-document NLI with temperature scaling, reducing ECE to 0.0580.
4. **Strict Methodological Rigor:** Enforced Frozen Encoder Policy, Bonferroni correction, and zero-leakage splits across 16,482 documents.

**Card 2: Limitations & Future Roadmap**
- **Indic & Multilingual Misinformation:** Extend from English-only to Hindi and regional language WhatsApp cascades using IndicBERT.
- **Multimodal Credibility:** Integrate cross-modal vision transformers (CLIP) to detect deepfake images and manipulated video evidence.
- **Graph Neural Networks:** Evolve pairwise statistical proxies into dynamic heterogeneous news citation graphs.
- **Edge Deployment:** Quantize the 394k MLP to INT8 ONNX for real-time Chrome browser extension deployment.

---

### Slide 13: Thank You & Viva Defense Q&A
**Section:** Closing & Academic Defense

**Main Text:** THANK YOU
**Subtitle:** Questions, Academic Critique & Viva Discussion Welcome

**Project Title:**
AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection

**Presenter Information:**
- **Meghnath Marndi** (Enrollment No.: A35705223104)
- Department of Computer Science & Engineering | Batch: 2023 – 2027
- **Supervisor:** Dr. Pallab Banerjee (Associate Professor, CSE)
- Amity School of Engineering and Technology, Amity University Jharkhand
```
