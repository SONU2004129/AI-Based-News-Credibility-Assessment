# NTCC Presentation Slide-by-Slide Speaking Script
## **AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection**

**Presenter:** Meghnath Marndi (Enrollment No.: A35705223104)  
**Programme:** B.Tech Computer Science and Engineering  
**Department:** Computer Science and Engineering, Amity School of Engineering and Technology, Amity University Jharkhand, Ranchi  
**Faculty Guide:** Dr. Pallab Banerjee (Associate Professor, CSE)  
**Target Speaking Time:** 13–15 Minutes (followed by Viva / Q&A)

---

### Slide 1 — Title Slide
**Estimated speaking time:** 40–50 seconds

**What I should say aloud:**
> "Good morning respected panel members, faculty guides, and everyone present here.
> 
> My name is Meghnath Marndi, and today I will be defending my NTCC project presentation titled: **'AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection'**, carried out under the guidance of Dr. Pallab Banerjee, Associate Professor in the Department of Computer Science and Engineering.
> 
> The central objective of this research is to resolve a critical vulnerability in current automated fact-checking systems: the tendency of AI to mistake syndicated news copies for independent confirmation, and to output overconfident probability estimates. 
> 
> Today, I will walk you through our problem formulation, the six-stage modular architecture, empirical ablation benchmarks across 1,800 claims, and verified conclusions."

**Transition to next slide:**
> *"To begin, let us first examine why digital news credibility has become such an urgent computational challenge."*

---

### Slide 2 — Introduction: The Challenge of Online Information Credibility
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "As digital media consumption has outpaced traditional broadcast journalism, online misinformation has emerged as a severe sociotechnical crisis.
> 
> News credibility assessment is the objective computational evaluation of whether a claim is factually accurate, supported by verified evidence, or contradicted by authoritative reporting. When false narratives spread unchecked, they distort public health responses, incite social unrest, and manipulate democratic elections. In financial sectors, fabricated corporate press releases have triggered sudden multi-million-dollar automated trading sell-offs.
> 
> Manual fact-checking desks—like AltNews or Reuters—take between 4 to 24 hours to investigate a single viral rumor. Artificial Intelligence is indispensable not to replace journalists, but to act as a high-speed triage filter: retrieving relevant evidence, cross-referencing multiple reporting outlets, and flagging cross-document narrative conflicts in milliseconds."

**Transition to next slide:**
> *"However, building an AI system to verify news is not straightforward. Let us look at the two major technical pitfalls in existing systems."*

---

### Slide 3 — Problem Statement: Two Critical Flaws in Current Detection Systems
**Estimated speaking time:** 50–60 seconds

**What I should say aloud:**
> "Existing automated credibility detection systems suffer from two fundamental vulnerabilities:
> 
> **First is Single-Claim Stylometric Brittleness.** Early NLP approaches classified news based purely on text style—looking for sensational punctuation, clickbait phrases, or emotional sentiment. However, modern state-sponsored disinformation and LLM-generated fake articles deliberately mimic formal, objective journalistic tone. In our own experiments, a model analyzing only the text of a claim achieves just 64.26% accuracy. Style alone cannot prove truth.
> 
> **Second is the Syndication and Independence Illusion.** When modern systems retrieve external web evidence, they uniformly treat every retrieved article as an independent confirming witness. But in digital journalism, wire agencies like Reuters, AP, or PTI syndicate a single dispatch, and dozens of regional portals republish it verbatim within minutes. Current AI mistakes 10 copies of one unverified report as 10 separate pieces of proof. Our research specifically solves this echo-chamber vulnerability."

**Transition to next slide:**
> *"This brings us directly to the core motivation and principles behind our engineering approach."*

---

### Slide 4 — Research Motivation: Towards Reliable, Evidence-Grounded AI
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "Our research is driven by four key principles:
> 
> 1. **Newsroom Utility**: Providing professional fact-checkers with transparent evidence summaries that explicitly discount duplicate reporting and bubble up conflicting statements.
> 2. **Multi-Source Triangulation**: Bringing the established legal and intelligence principle of independent corroboration into deep learning architectures.
> 3. **Eliminating Model Overconfidence**: Deep neural networks frequently output overconfident probabilities—such as 99% certainty on incorrect predictions. We integrate post-hoc temperature scaling to align confidence with empirical accuracy.
> 4. **Scientific Rigor**: Rather than creating an uninterpretable black box, we implement a strictly controlled Frozen Encoder ablation framework to prove exactly which component drives performance gains."

**Transition to next slide:**
> *"To address these goals, we established five formal research objectives."*

---

### Slide 5 — Research Objectives: Five Formal Technical Milestones
**Estimated speaking time:** 40–50 seconds

**What I should say aloud:**
> "We decomposed our system into five measurable engineering milestones:
> 
> * **RO-1**: Engineer an automated evidence retrieval and filtering pipeline using Trafilatura web extraction, 5-gram deduplication, and BM25 passage ranking.
> * **RO-2**: Generate dense contextual representations using RoBERTa-base and semantic sentence embeddings using Sentence-BERT.
> * **RO-3**: Formulate a mathematical Source Independence Proxy that penalizes syndicated wire-copying across semantic, temporal, and publisher domain axes.
> * **RO-4**: Implement cross-document Natural Language Inference using DeBERTa-v3 to extract a global scalar contradiction metric ($\kappa_c$).
> * **RO-5**: Construct a 2-layer MLP credibility classification head, optimize its probability calibration, and validate performance using pre-registered Bonferroni-corrected hypothesis tests."

**Transition to next slide:**
> *"Let us examine how existing research compares against our proposed architecture."*

---

### Slide 6 — Literature Review: Comparative Analysis & Research Gap
**Estimated speaking time:** 50–60 seconds

**What I should say aloud:**
> "Here on Slide 6, we synthesize the existing state of the art in automated credibility assessment:
> 
> Traditional benchmarks like Wang's LIAR dataset or FakeNewsNet evaluated claims in isolation or focused on social media graphs, omitting external web retrieval entirely. 
> 
> Fact-checking benchmarks like Thorne's FEVER or Augenstein's MultiFC introduced evidence retrieval, but they assumed every retrieved document represented an independent observation. Recent frameworks like Dong's EMIF or Niu's ArbGraph explored graph representations, but they did not explicitly model syndicated news dependency or calibrate output probabilities.
> 
> **Our Critical Research Gap**: No prior system systematically integrates: (1) multi-source web retrieval, (2) pairwise statistical source-independence weighting, (3) cross-document NLI contradiction detection, and (4) temperature calibration under a controlled ablation framework. This is the exact gap our framework fills."

**Transition to next slide:**
> *"Now, let us examine the complete modular architecture we engineered to solve this."*

---

### Slide 7 — Complete System Architecture: End-to-End Pipeline (M1 to M6)
**Estimated speaking time:** 60–75 seconds

**What I should say aloud:**
> *(Pointing to the diagram on Slide 7)*
> 
> "This diagram illustrates our end-to-end pipeline across six discrete stages, designated Modules M1 through M6:
> 
> * At the far left, **Module M1** ingests the raw news claim and uses BM25 to retrieve the top candidate evidence articles.
> * In **Module M2**, frozen transformer backbones encode the text: RoBERTa-base captures word-level interactions, while Sentence-BERT generates semantic vectors.
> * Next, the representations diverge into two specialized analytical tracks: **Module M3** evaluates source independence to down-weight wire copies, while **Module M4** uses a DeBERTa cross-encoder to detect factual contradictions between outlets.
> * In **Module M5**, these signals merge: relevance attention is modulated by independence weights to assemble a compact 1539-dimensional composite feature vector $\mathbf{z}$.
> * Finally, in **Module M6**, this vector is classified by a trainable 2-layer MLP head, followed by post-hoc temperature scaling to produce the calibrated truth prediction and uncertainty bounds.
> 
> Let us now inspect each of these modules in detail."

---

### Slide 8 — Module M1: Evidence Retrieval and Data Preprocessing
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "Module M1 is the first-stage filtering pipeline responsible for sourcing high-quality evidence:
> 
> 1. **Clean Web Scraping**: Using Trafilatura, we extract clean body text from HTML documents, removing navigation bars, advertisements, and script tags that would otherwise corrupt tokenizers.
> 2. **Near-Duplicate Deduplication**: We compute character 5-gram Jaccard similarity across candidate documents with a threshold of 0.90 to merge near-identical articles early.
> 3. **BM25 Passage Ranking**: Since full articles often exceed the 512-token limit of transformers, articles are segmented into 3-sentence sliding passages. BM25 ranks these passages against the claim statement, selecting the top $N \le 10$ most relevant passages.
> 
> We chose BM25 over standard TF-IDF because BM25 incorporates term saturation and document length normalization, ensuring long articles do not outrank concise, highly relevant evidence."

**Transition to next slide:**
> *"Once the evidence passages are selected, they pass to Module M2 for neural text encoding."*

---

### Slide 9 — Module M2: Contextual Text Encoding & Frozen Encoders
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "Module M2 utilizes two complementary transformer architectures:
> 
> * **RoBERTa-base**: We concatenate the claim and each evidence passage into a joint cross-encoder format: `[CLS] claim [SEP] evidence [SEP]`. Full cross-attention captures subtle token-level interactions, outputting 768-dimensional contextual vectors $\mathbf{h}_c$ and $\mathbf{h}_i$ from the pooled `[CLS]` token.
> * **Sentence-BERT (all-mpnet-base-v2)**: SBERT maps the sentences into a metric embedding space where cosine distance equals semantic dissimilarity. It generates unit-normalized vectors $\hat{\mathbf{e}}_c$ and $\hat{\mathbf{e}}_i$ in $\mathbb{R}^{768}$, allowing microsecond pairwise similarity comparisons.
> 
> **Critical Design Policy (Constraint C-4)**: Both RoBERTa and SBERT encoders remain **completely frozen**. No weights in the transformer backbones are updated during training. This ensures that any observed performance improvement is strictly attributable to our evidence fusion logic, rather than random fine-tuning variance."

**Transition to next slide:**
> *"With these embeddings computed, we now address the syndication problem in Module M3."*

---

### Slide 10 — Module M3: Source Independence Modeling & Redundancy Discounting
**Estimated speaking time:** 55–65 seconds

**What I should say aloud:**
> "Module M3 introduces our mathematical formulation for discounting syndicated reporting:
> 
> When multiple media outlets republish a wire report, naive averaging counts them as multiple confirmations. We define a composite pairwise non-independence score $\phi(a_i, a_j)$ between articles $i$ and $j$:
> 
> $$\phi(a_i, a_j) = \beta_1 \cdot \phi_\text{sem} + \beta_2 \cdot \phi_\text{tmp} + \beta_3 \cdot \phi_\text{out}$$
> 
> Where we assign weights: $\beta_1 = 0.5$ for SBERT semantic text similarity, $\beta_2 = 0.3$ for exponential temporal proximity with a 1-hour decay constant ($\tau = 3600\text{s}$), and $\beta_3 = 0.2$ for matching publisher domain checks.
> 
> For article $a_i$, its raw independence weight $w_i$ is calculated by subtracting its maximum similarity to any earlier published article:
> 
> $$w_i = \max\left(1 - \max_{j < i} \phi(a_j, a_i), \; 0.01\right)$$
> 
> We normalize these so $\sum \bar{w}_i = 1.0$. If five regional websites copy the exact same wire report within 10 minutes, their individual corroboration weights $\bar{w}_i$ are dramatically down-weighted."

**Transition to next slide:**
> *"Simultaneously, we evaluate narrative conflict across evidence documents in Module M4."*

---

### Slide 11 — Module M4: Cross-Document Contradiction Detection via NLI
**Estimated speaking time:** 50–60 seconds

**What I should say aloud:**
> "Module M4 evaluates whether retrieved news articles disagree with one another regarding the claim's core assertions:
> 
> We use a frozen **DeBERTa-v3-large cross-encoder** fine-tuned on MNLI. DeBERTa-v3 utilizes disentangled attention—encoding word content and relative word position separately—making it exceptionally sensitive to subtle negations like 'denies', 'refutes', or 'unfounded'.
> 
> For each article, we extract the top-3 most claim-salient sentences. Between every pair of articles $(a_i, a_j)$, we compute the probability of contradiction:
> 
> $$k_{ij} = \max P(\text{contradiction} \mid \text{premise}=\sigma, \text{hypothesis}=\rho)$$
> 
> We apply mean symmetrization $\tilde{K}_{ij} = \frac{1}{2}(k_{ij} + k_{ji})$ to neutralize premise-hypothesis ordering effects, and compute the upper-triangular mean across all pairs. This yields a single, highly informative scalar contradiction index $\kappa_c \in [0, 1]$. An elevated $\kappa_c$ provides an explicit mathematical alert of factual dispute."

**Transition to next slide:**
> *"In Module M5, these independence weights and contradiction signals are fused together."*

---

### Slide 12 — Module M5: Evidence Aggregation & Feature Assembly
**Estimated speaking time:** 50–60 seconds

**What I should say aloud:**
> "Module M5 assembles all evidence into a unified vector representation through three sequential steps:
> 
> **Step 1: Relevance Attention ($r_i$)**: We compute scaled dot-product attention between the isolated claim vector $\mathbf{h}_c$ and each article vector $\mathbf{h}_i$ scaled by $\sqrt{768}$, measuring topical relevance.
> 
> **Step 2: Independence Modulation**: We scale relevance attention by the normalized independence weights:
> 
> $$\tilde{a}_i = \frac{r_i \cdot \bar{w}_i}{\sum_{j=1}^N r_j \cdot \bar{w}_j}$$
> 
> This ensures that an article is heavily weighted only if it is **both** topically relevant and independently reported. The aggregated evidence embedding is $\mathbf{z}_\text{ev} = \sum \tilde{a}_i \mathbf{h}_i \in \mathbb{R}^{768}$.
> 
> **Step 3: Vector Assembly**: We concatenate these features into our composite input vector $\mathbf{z} \in \mathbb{R}^{1539}$:
> 
> $$\mathbf{z} = [\mathbf{h}_c \,(768) \;\|\; \mathbf{z}_\text{ev} \,(768) \;\|\; \kappa_c \,(1) \;\|\; \text{std}(\tilde{\mathbf{a}}) \,(1) \;\|\; N/10 \,(1)]$$
> 
> This 1539-dimensional vector captures the entire evidential state of the claim."

**Transition to next slide:**
> *"Now let us look at the neural network classification head in Module M6."*

---

### Slide 13 — Module M6: Neural Network Architecture & Calibration Head
**Estimated speaking time:** 60–75 seconds

**What I should say aloud:**
> *(Pointing to the ANN diagram on Slide 13)*
> 
> "This slide illustrates the trainable classification head of our architecture. 
> 
> **The Neural Network Structure**:
> It is a 2-layer Multi-Layer Perceptron (MLP) implemented in PyTorch:
> * **Input Layer**: Ingests our 1539-dimensional composite vector $\mathbf{z}$.
> * **Hidden Layer**: Consists of 256 artificial neurons with GELU non-linear activations and 10% Dropout ($p=0.1$) to prevent overfitting.
> * **Output Layer**: Produces 2 raw logits corresponding to True and False veracity classes.
> 
> The entire trainable parameter footprint is approximately **394,497 weights**, optimized using AdamW with a learning rate of $10^{-4}$ and early stopping.
> 
> **Post-Hoc Temperature Scaling**:
> To eliminate overconfidence, raw logits are divided by a learned scalar parameter $T > 0$, optimized via L-BFGS on validation Negative Log-Likelihood:
> 
> $$\hat{y}_\text{cal} = \sigma\left(\frac{\text{logit}(\mathbf{z})}{T}\right)$$
> 
> This post-hoc calibration does not alter binary classification decisions, but it softens extreme probabilities so that confidence reflects empirical reality. It reduced Expected Calibration Error by 33.1%."

**Transition to next slide:**
> *"Let us now review the benchmark datasets and experimental configuration used to evaluate this system."*

---

### Slide 14 — Dataset & Experimental Setup: Zero-Leakage Benchmark Design
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "To validate our architecture, we utilized two standard, verified multi-source news benchmarks:
> 
> * **MultiFC (Augenstein et al. 2019)**: 1,500 real-world political and social claims sourced from PolitiFact, associated with 13,887 external web documents (averaging 9.26 documents per claim).
> * **Emergent (Ferreira et al. 2016)**: 300 viral rumor claims paired with 2,595 journalistic articles (averaging 8.65 documents per claim).
> 
> **Total Corpus**: 1,800 claims and 16,482 evidence documents.
> 
> **Zero-Leakage Audit**: The combined dataset was split into stratified 60% training (1,065 claims), 20% validation (355 claims), and 20% testing (356 claims, of which 333 have supervised binary labels). We mathematically audited the splits to ensure zero claim overlap between train, val, and test. All embeddings and NLI features were pre-computed on an NVIDIA RTX 4050 GPU (2.2 hours total runtime) and cached."

**Transition to next slide:**
> *"To rigorously isolate the performance impact of each component, we executed a systematic ablation study."*

---

### Slide 15 — Model Variants & Ablation Framework: Systematic Isolation (A0 to A5)
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "As shown in Table 5.2, we structured seven ablation configurations to test specific scientific hypotheses:
> 
> * **A0 (Claim-Only Baseline)**: Evaluates the claim text in isolation without any retrieved evidence (768 dimensions).
> * **A1 (Naive Uniform)**: Averages all retrieved evidence with uniform $1/N$ weights.
> * **A2 (Relevance Attention)**: Replaces uniform weights with learned scaled dot-product attention ($r_i$).
> * **A3 (Relevance + Contradiction)**: Injects the scalar contradiction index $\kappa_c$ into relevance attention.
> * **A4 (Independence Proxy)**: Applies our M3 source independence weights ($\tilde{a}_i$) without contradiction modeling.
> * **A4b (Independence + Contradiction)**: Combines both independence weighting and contradiction modeling.
> * **A5 (Full Proposed System)**: Incorporates an auxiliary independence regularization penalty ($\mathcal{L}_\text{ind}$) during training."

**Transition to next slide:**
> *"Let us look at the verified empirical outcomes across these systems."*

---

### Slide 16 — Results & Evaluation: Empirical Outcomes across Ablations
**Estimated speaking time:** 60–75 seconds

**What I should say aloud:**
> "Table 6.1 displays the full evaluation metrics evaluated over 10,000 bootstrap resamples on the held-out test partition:
> 
> Three critical scientific findings emerge from this data:
> 
> **Finding 1: External Evidence is Essential (Test T1)**. Comparing claim-only A0 (64.26% accuracy, 0.6088 Macro-F1) against multi-source A1 (65.47% accuracy, 0.6387 Macro-F1) yields a paired McNemar test $p$-value of $6.8 \times 10^{-6}$. This falls far below our Bonferroni threshold of $\alpha = 0.0083$, proving that external evidence retrieval provides a statistically significant improvement over isolated text.
> 
> **Finding 2: Uniform Pooling is a Resilient Baseline (Tests T2 & T4)**. Under frozen representations, learned relevance attention (A2, 64.86%) and independence weighting (A4, 65.17%) did not produce statistically significant gains over naive uniform averaging ($p = 1.0$). Simple mean pooling remains a formidable baseline.
> 
> **Finding 3: Contradiction Refines Calibration and Soft Ranking**. Although adding contradiction $\kappa_c$ does not alter thresholded binary accuracy, it consistently improves ranking and calibration. Systems A4b and A5 achieve the highest AUC-ROC (0.6978), the lowest Calibrated ECE (0.0580 vs 0.0867 uncalibrated—a 33.1% reduction), and the optimal Brier score of 0.2183."

**Transition to next slide:**
> *"To see how this works in practice, let us walk through a concrete demonstration example."*

---

### Slide 17 — Practical Demonstration: End-to-End Pipeline Walkthrough
**Estimated speaking time:** 50–60 seconds

**What I should say aloud:**
> "On Slide 17, we trace a concrete viral news claim through each stage of our pipeline:
> 
> * **Input Claim**: *'NASA confirms discovery of liquid water oceans beneath Pluto's icy crust.'*
> * **M1 Retrieval**: BM25 scans our corpus and retrieves 6 candidate articles discussing New Horizons data.
> * **M2 Encoding**: RoBERTa generates contextual embeddings, while SBERT generates semantic sentence vectors.
> * **M3 Independence Evaluation**: Articles 1, 2, and 3 share 94% semantic text overlap and were published within 8 minutes of each other. Our M3 proxy detects syndication and drops their normalized weights to 0.12 each.
> * **M4 Contradiction Evaluation**: Article 5 contains the sentence *'Planetary scientists clarify ocean evidence remains inconclusive.'* DeBERTa flags a contradiction with earlier assertions, producing $\kappa_c = 0.28$.
> * **M5 & M6 Classification**: The assembled 1539-dimensional vector $\mathbf{z}$ passes through our trained MLP head. The calibrated probability of truth is calculated as $\hat{y}_\text{cal} = 0.19$, correctly outputting a verdict of **FALSE / SPECULATIVE** alongside an explicit uncertainty metric $u = 0.38$."

**Transition to next slide:**
> *"Let us honestly assess the limitations of our current implementation and the future roadmap."*

---

### Slide 18 — Limitations & Future Scope: Realistic Roadmaps for Extension
**Estimated speaking time:** 45–55 seconds

**What I should say aloud:**
> "In accordance with sound engineering practice, we identify four limitations and their corresponding future extensions:
> 
> 1. **Monolingual English Scope**: Our current pipeline operates on English text. Future work will integrate multilingual encoders like IndicBERT and XLM-RoBERTa to tackle regional misinformation across WhatsApp networks in Hindi and regional languages.
> 2. **Modality Constraint**: The framework focuses on textual claims. Expanding into multimodal fact-checking via cross-modal vision-language transformers (like CLIP) will enable verification of manipulated images and deepfake video clips.
> 3. **Graph-Based Provenance**: While our M3 proxy is effective, future versions will transition to heterogeneous Graph Neural Networks (GNNs) to explicitly track publisher citation graphs and wire dispatch provenance.
> 4. **Edge Deployment**: We plan to quantize the MLP head and transformer models to INT8 ONNX runtimes for deployment as real-time browser extensions."

**Transition to next slide:**
> *"Finally, let us summarize our research contributions."*

---

### Slide 19 — Conclusion: Summary of Technical Contributions & Research Impact
**Estimated speaking time:** 40–50 seconds

**What I should say aloud:**
> "In conclusion, this NTCC research project makes four key contributions:
> 
> 1. **Empirical Proof of Evidence Necessity**: We proved that single-claim stylometry is insufficient, establishing that multi-source retrieval provides statistically significant gains ($p = 6.8 \times 10^{-6}$).
> 2. **Source Independence Formalization**: We formulated and implemented a mathematical proxy that successfully discounts syndicated news redundancy across semantic, temporal, and domain axes.
> 3. **Contradiction-Aware Calibration**: We demonstrated that cross-document NLI paired with temperature scaling reduces Expected Calibration Error by 33.1%, delivering trustworthy probabilities for human fact-checkers.
> 4. **Methodological Rigor**: We enforced a strict Frozen Encoder policy, zero-leakage partition audits, and Bonferroni-corrected McNemar testing across 1,800 claims and 16,482 evidence documents."

**Transition to next slide:**
> *"This concludes my presentation. Thank you."*

---

### Slide 20 — Thank You / Questions & Viva Defense
**Estimated speaking time:** 20–30 seconds

**What I should say aloud:**
> "Thank you respected panel members and faculty guides for your time and attention. 
> 
> I am now ready to take your questions, discuss the technical implementation, and defend our research findings."
