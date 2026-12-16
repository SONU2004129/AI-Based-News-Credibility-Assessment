# Mathematical and Algorithmic Specification
## AI-Based News Credibility Assessment

> **Project**: AI-Based News Credibility Assessment (NTCC)
> **Status**: Pre-implementation specification — not yet implemented
> **Date**: 2026-08-22
> **Revised**: 2026-08-27 — corrections from `research/algorithm_validation.md` applied
> **Research Direction**: Redundancy-aware multi-source evidence weighting for news credibility estimation, with cross-source contradiction detection as a secondary signal.
> **Notation Convention**: Vectors are bold lowercase. Matrices are bold uppercase. Sets are calligraphic uppercase. Scalars are italic lowercase.

---

## Part 1 — Problem Formulation

---

### 1.1 Core Task

Given a news claim $c$ and a set of retrieved news articles $\mathcal{A} = \{a_1, a_2, \ldots, a_N\}$ covering that claim, estimate a credibility score:

$$\hat{y} = f(c, \mathcal{A}) \in [0, 1]$$

where $\hat{y} \rightarrow 1$ indicates high credibility (likely true) and $\hat{y} \rightarrow 0$ indicates low credibility (likely false/misleading).

This is distinct from binary fake news classification. The output is a credibility score that will be evaluated for calibration using ECE and Brier score. The binary label $y \in \{0, 1\}$ (from the fact-check ground truth) is used during training and evaluation. The sigmoid output $\hat{y}$ is referred to as a **credibility score** throughout; its calibration is evaluated empirically rather than assumed by construction.

---

### 1.2 Input Space

Each claim $c$ has the following associated data:

| Symbol | Type | Description |
|---|---|---|
| $q_c$ | string | Claim text (from PolitiFact fact-check statement) |
| $y_c \in \{0,1\}$ | int | Ground truth label (1 = credible/real, 0 = not credible/fake) |
| $\mathcal{A}_c = \{a_1, \ldots, a_N\}$ | set | Retrieved news articles for claim $c$ |

Each article $a_i$ has:

| Symbol | Type | Description |
|---|---|---|
| $\text{text}(a_i)$ | string | Full body text |
| $t_i \in \mathbb{R}$ | float | Unix timestamp of publication |
| $s_i$ | string | Source outlet (e.g., `nytimes.com`) |

---

### 1.3 Key Research Question (Formal)

Does a credibility estimator $f_\text{weighted}(c, \mathcal{A})$ that explicitly accounts for source independence between articles outperform a naive aggregation estimator $f_\text{naive}(c, \mathcal{A})$ that treats all articles as equally independent evidence?

That is: does there exist a measurable improvement in accuracy, macro-F1, or expected calibration error (ECE) when the estimator incorporates source independence signals?

The outcome of this question is treated as a hypothesis, not a foregone conclusion. The experimental design in Part 10 is structured to detect null results as well as positive results.

---

## Part 2 — System Architecture

---

### 2.1 Pipeline Overview

```
Claim c
    │
    ▼
[Module 1: Evidence Retrieval]
    │   retrieves A = {a1, ..., aN}
    ▼
[Module 2: Article Encoding]
    │   produces H = {h1, ..., hN}   (contextual embeddings)
    │   produces E = {ê1, ..., êN}   (normalized sentence embeddings)
    ▼
[Module 3: Source Independence Proxy]  ── produces W = {w1, ..., wN}
    │                                      (independence weights)
    ▼
[Module 4: Contradiction Detection]    ── produces K = {k_{ij}} ∈ ℝ^{N×N}
    │                                      (pairwise contradiction scores)
    ▼
[Module 5: Independence-Weighted Evidence Aggregation]
    │   produces evidence vector z ∈ ℝ^d
    ▼
[Module 6: Credibility Scoring Head]
    │
    ▼
ŷ ∈ [0,1]      +     uncertainty u ∈ [0,1]
```

---

### 2.2 Module Descriptions (Summary)

| Module | Input | Output | Trainable? |
|---|---|---|---|
| M1: Evidence Retrieval | Claim text $q_c$ | Article set $\mathcal{A}_c$ | No (GDELT + trafilatura) |
| M2: Article Encoding | Article texts | Embeddings $\mathbf{H}, \hat{\mathbf{E}}$ | Partially (encoder fine-tuning) |
| M3: Independence Proxy | Embeddings + timestamps + outlets | Weights $\mathbf{w}$ | No (heuristic) |
| M4: Contradiction Detection | Article embeddings | Contradiction matrix $\mathbf{K}$ | No (pre-trained NLI) |
| M5: Evidence Aggregation | $\mathbf{H}, \mathbf{w}, \mathbf{K}$ | Evidence vector $\mathbf{z}$ | Yes (attention layer) |
| M6: Credibility Head | $\mathbf{z}$ | $\hat{y}, u$ | Yes (MLP) |

---

## Part 3 — Module 1: Evidence Retrieval

---

### 3.1 Objective

Given claim $c$ with text $q_c$, retrieve a set of $N$ news articles from an external corpus that are topically related to $c$.

### 3.2 Retrieval Method

**Stage 1 — Remote Retrieval (GDELT DOC 2.0 API)**

Query the GDELT DOC 2.0 API with claim keywords. GDELT performs its own internal ranking and returns up to 250 article metadata records (URL, headline, timestamp, domain). Full article text is then extracted locally using **trafilatura**. Dead URLs are recovered via the Wayback Machine CDX API before text extraction.

The GDELT query uses a 28-day window ($\pm 14$ days around the anchor article's publication date) and is restricted to English-language sources.

**Stage 2 — Local BM25 Re-Ranking**

After text extraction, re-rank the GDELT-returned articles by BM25 score computed locally over the extracted article texts. BM25 is applied here as a **local re-ranking step** on the recovered text set — it is not a query over the GDELT corpus (which is not directly accessible for scoring). For a query $q_c$ and candidate article $a$, the BM25 score is:

$$\text{BM25}(q_c, a) = \sum_{v \in q_c} \text{IDF}(v) \cdot \frac{f(v, a) \cdot (k_1 + 1)}{f(v, a) + k_1 \cdot \left(1 - b + b \cdot \frac{|a|}{|a_\text{avg}|}\right)}$$

where $v$ ranges over the word tokens in query $q_c$, $f(v, a)$ is token $v$'s frequency in article $a$, $|a|$ denotes the number of word tokens in article $a$, $|a_\text{avg}|$ is the mean length across the retrieved article set, $k_1 = 1.5$, $b = 0.75$. IDF is computed over the retrieved article set (not a global corpus).

**Stage 3 — Temporal Filtering**

Retain only articles published within a time window $\Delta T$ relative to the claim's anchor article:

$$\mathcal{A}_c^\text{filtered} = \left\{ a \in \mathcal{A}_c^\text{BM25} \;\Big|\; |t_a - t_\text{anchor}| \leq \Delta T \right\}$$

Default: $\Delta T = 14$ days. Rationale: articles about the same event are typically published within a two-week window.

**Stage 4 — Top-N Selection**

Select the top $N$ articles by BM25 score from the filtered set:

$$\mathcal{A}_c = \text{top}_N(\mathcal{A}_c^\text{filtered}, \text{BM25})$$

Default: $N = 10$.

**Stage 5 — Deduplication**

Remove near-identical articles using a character-level Jaccard threshold:

$$\text{Jaccard}(a_i, a_j) = \frac{|\text{shingles}(a_i) \cap \text{shingles}(a_j)|}{|\text{shingles}(a_i) \cup \text{shingles}(a_j)|}$$

where $\text{shingles}(a)$ is the set of character 5-grams of article $a$. Remove $a_j$ if $\text{Jaccard}(a_i, a_j) > \theta_\text{dedup} = 0.9$ (i.e., near-exact duplicates). This is a pre-processing step before the independence proxy; it removes only trivially identical articles.

---

## Part 4 — Module 2: Article Encoding

---

### 4.1 Contextual Encoding (for Aggregation)

Each article $a_i$ is encoded using a pre-trained transformer (RoBERTa-base):

$$\mathbf{h}_i = \text{Encoder}([q_c ; a_i]) \in \mathbb{R}^{d_h}$$

where $[q_c ; a_i]$ denotes the concatenation of claim text and article text (with a separator token `[SEP]`), and $d_h$ is the hidden dimension of the encoder (768 for RoBERTa-base).

For long articles where $|q_c| + |a_i|$ exceeds the maximum token length $L_\text{max} = 512$:

$$a_i^\text{trunc} = a_i[0:\min(|a_i|, L_\text{max} - |q_c| - 3)]$$

The `[CLS]` token representation is used as the article encoding:

$$\mathbf{h}_i = \text{RoBERTa}([q_c ; a_i^\text{trunc}])_{[\text{CLS}]} \in \mathbb{R}^{768}$$

The claim alone is also encoded as:

$$\mathbf{h}_c = \text{RoBERTa}(q_c)_{[\text{CLS}]} \in \mathbb{R}^{768}$$

### 4.2 Sentence Embedding (for Similarity)

For the source independence proxy (Module 3) and the contradiction detection module (Module 4), a separate sentence embedding is computed using **SBERT** (all-mpnet-base-v2, independent of the main encoder, not fine-tuned):

$$\mathbf{e}_i = \text{SBERT}(a_i^\text{first-}L_\text{lead}) \in \mathbb{R}^{768}$$

where $a_i^\text{first-}L_\text{lead}$ is the first $L_\text{lead} = 5$ sentences of article $a_i$. Rationale: the lead paragraph of a news article carries the most distinctive reporting content; body paragraphs often contain shared background.

All SBERT embeddings are $\ell_2$-normalized:

$$\hat{\mathbf{e}}_i = \frac{\mathbf{e}_i}{\|\mathbf{e}_i\|_2}$$

The claim text $q_c$ is also embedded and normalized for use in Module 4:

$$\hat{\mathbf{e}}_c = \frac{\text{SBERT}(q_c)}{\|\text{SBERT}(q_c)\|_2} \in \mathbb{R}^{768}$$

This definition is required for sentence extraction in Module 4 (§6.2), where claim-relevant sentences are selected by cosine similarity to $\hat{\mathbf{e}}_c$.

---

## Part 5 — Module 3: Source Independence Proxy

---

### 5.1 Motivation and Framing

The core hypothesis is: when multiple news articles all report the same claim as true (or false), the evidential value of those articles should be weighted by their **independence** from each other. If article $a_j$ was merely copied from $a_i$ (e.g., wire service syndication), it provides no additional independent evidence.

We cannot directly observe provenance. We use a heuristic **redundancy proxy** with three components. This proxy estimates whether $a_j$ adds independent evidential value beyond $a_i$ — it does **not** claim to identify the causal provenance chain.

### 5.2 Pairwise Redundancy Score

For each ordered article pair $(a_i, a_j)$ where $i \neq j$, define the **pairwise non-independence score** (how likely $a_j$ is derived from $a_i$):

$$\phi(a_i, a_j) = \beta_1 \cdot \phi_\text{sem}(a_i, a_j) + \beta_2 \cdot \phi_\text{tmp}(a_i, a_j) + \beta_3 \cdot \phi_\text{out}(a_i, a_j)$$

where $\beta_1 + \beta_2 + \beta_3 = 1$, $\beta_k \geq 0$, and each component is defined below.

**Component 1 — Semantic Similarity** $\phi_\text{sem}$

$$\phi_\text{sem}(a_i, a_j) = \frac{\hat{\mathbf{e}}_i \cdot \hat{\mathbf{e}}_j + 1}{2} \in [0, 1]$$

Cosine similarity re-scaled from $[-1, 1]$ to $[0, 1]$. High semantic similarity between lead paragraphs suggests shared sourcing.

**Component 2 — Temporal Proximity** $\phi_\text{tmp}$

$$\phi_\text{tmp}(a_i, a_j) = \exp\left(- \frac{|t_j - t_i|}{\tau}\right) \in (0, 1]$$

where $\tau$ is a decay constant (default: $\tau = 3600$ seconds = 1 hour). Rationale: articles published within minutes/hours of each other are more likely to be wire service copies than articles published days apart.

**Component 3 — Outlet Overlap** $\phi_\text{out}$

$$\phi_\text{out}(a_i, a_j) = \mathbb{1}[s_i = s_j] \in \{0, 1\}$$

If two articles are from the same outlet/domain, they are trivially non-independent. This acts as a hard indicator.

**Default weights**: $\beta_1 = 0.5$, $\beta_2 = 0.3$, $\beta_3 = 0.2$

These weights are **hyperparameters**, not learned parameters. They will be ablated in experiments.

### 5.3 Article-Level Independence Weight

Define the **independence weight** of article $a_i$ relative to the set $\mathcal{A}_c$ as:

$$w_i = 1 - \max_{j \neq i, j < i} \phi(a_j, a_i) \in [0, 1]$$

Interpretation: $w_i$ is low if there exists any earlier-published article $a_j$ ($j < i$ by timestamp order) that is highly similar, temporally close, and from a different outlet. $w_i = 1$ means the article appears independently reported.

The use of $j < i$ (earlier-published articles only) encodes the directional assumption: a later article is more likely derived from an earlier one, not the reverse.

**Boundary cases**:
- The earliest article in the set always gets $w_1 = 1$ (no earlier article to be derived from)
- If timestamps are missing for $a_i$, default to $w_i = 0.5$ (maximum uncertainty)

### 5.4 Weight Normalization

The independence weights are normalized to sum to 1 for use in weighted aggregation.

**Weight floor** (prevents zero-weight collapse): Before normalization, apply a floor $\epsilon = 0.01$ to every raw weight:

$$w_i \gets \max(w_i, \epsilon)$$

This ensures no article receives exactly zero weight after deduplication survives. The floor value is fixed, not a tunable hyperparameter.

**Normalization**:

$$\bar{w}_i = \frac{w_i}{\sum_{j=1}^{N} w_j}$$

**Division-by-zero guard**: In the degenerate case where $\sum_j w_j = 0$ (impossible after the floor is applied, but included as a defensive implementation note), fall back to uniform weights $\bar{w}_i = 1/N$ for all $i$.

This preserves the relative independence ordering while ensuring $\sum_i \bar{w}_i = 1$.

### 5.5 Formal Independence Proxy — Algorithm

```
Algorithm: ComputeIndependenceWeights(A_c, τ, β, ε=0.01)
  Input:  A_c = {a_1, ..., a_N}  sorted by timestamp ascending
          τ   = temporal decay constant (default: 3600)
          β   = (β_1, β_2, β_3) component weights
          ε   = weight floor (default: 0.01)
  Output: w̄ = (w̄_1, ..., w̄_N)  normalized independence weights

  1.  Compute SBERT embeddings: ê_i = L2-normalize(SBERT(first_5_sentences(a_i)))
  2.  Sort articles by timestamp: a_1, ..., a_N in ascending order of t_i
  3.  Set w_1 = 1.0  {first article is always independent}
  4.  For i = 2 to N:
  4a.     φ_max = 0
  4b.     For j = 1 to i-1:
  4c.         φ_sem  = (dot(ê_j, ê_i) + 1) / 2
  4d.         φ_tmp  = exp(-|t_i - t_j| / τ)
  4e.         φ_out  = 1 if s_i == s_j else 0
  4f.         φ_ij   = β_1 * φ_sem + β_2 * φ_tmp + β_3 * φ_out
  4g.         φ_max  = max(φ_max, φ_ij)
  4h.     w_i = 1 - φ_max
  4i.     If timestamp(a_i) is missing: w_i = 0.5
  4j.     w_i = max(w_i, ε)        {apply weight floor}
  5.  W_sum = sum(w_1, ..., w_N)
  5a. If W_sum == 0: w̄_i = 1/N for all i  {defensive fallback; should not occur after floor}
  5b. Else: w̄_i = w_i / W_sum  for all i
  6.  Return w̄
```

**Time complexity**: $O(N^2)$ — quadratic in number of articles. For $N = 10$, this is 45 pairs; computationally trivial.

---

## Part 6 — Module 4: Contradiction Detection

---

### 6.1 Objective

Detect pairwise contradictions between articles, then aggregate these into a global contradiction signal. Contradictions signal **contested claims** — where sources disagree — which should increase uncertainty and decrease credibility confidence.

### 6.2 NLI-Based Pairwise Contradiction Scoring

For each ordered article pair $(a_i, a_j)$, extract key claim-relevant sentences and apply a pre-trained NLI model (DeBERTa-v3-large fine-tuned on MultiNLI + FEVER):

**Sentence extraction**: Extract the $L_\text{nli} = 3$ sentences from $a_i$ with highest cosine similarity to the claim $q_c$, using SBERT:

$$\mathcal{S}_i = \text{top}_3\left\{ \text{sent} \in a_i \;\Big|\; \text{sim}(\text{SBERT}(\text{sent}), \hat{\mathbf{e}}_c) \right\}$$

**NLI forward pass**: For each sentence pair $(\sigma \in \mathcal{S}_i, \rho \in \mathcal{S}_j)$:

$$P(\text{label} \mid \sigma, \rho) = \text{NLI}(\sigma, \rho) \in \Delta^2$$

where $\Delta^2$ is the 2-simplex: $P \in \mathbb{R}^3_{\geq 0}$ with $\sum P = 1$, representing a probability distribution over $\{\text{entailment}, \text{neutral}, \text{contradiction}\}$.

**Pairwise contradiction score**:

$$k_{ij} = \max_{\sigma \in \mathcal{S}_i, \rho \in \mathcal{S}_j} P(\text{contradiction} \mid \sigma, \rho) \in [0, 1]$$

This is the maximum contradiction probability across all sentence pairs. Taking the maximum rather than mean avoids dilution — a single strong contradiction between key sentences is sufficient.

### 6.3 Contradiction Matrix

The full pairwise contradiction matrix is:

$$\mathbf{K} \in \mathbb{R}^{N \times N}, \quad K_{ij} = k_{ij}$$

Note: $K_{ij} \neq K_{ji}$ in general (NLI is order-sensitive: premise/hypothesis ordering matters).

The **symmetric contradiction matrix** used in practice applies mean symmetrization (default), which is more robust to individual noisy NLI predictions than max symmetrization:

$$\tilde{K}_{ij} = \frac{1}{2}(K_{ij} + K_{ji})$$

*Ablation note*: Max symmetrization $\tilde{K}_{ij} = \max(K_{ij}, K_{ji})$ is an ablation variant. Both should be reported.

### 6.4 Global Contradiction Signal

The global contradiction level for claim $c$ given its article set $\mathcal{A}_c$:

$$\kappa_c = \frac{2}{N(N-1)} \sum_{i=1}^{N} \sum_{j=i+1}^{N} \tilde{K}_{ij} \in [0, 1]$$

This is the mean pairwise contradiction score across all article pairs.

**Boundary definition — small N**:
- When $N < 2$: define $\kappa_c = 0$ (no pairwise contradiction is observable from a single article). The denominator $N(N-1)$ is zero for $N \leq 1$; the formula is not applied.
- When $N = 0$: the claim has no usable evidence and is excluded from multi-source experiments (see minimum-$N$ policy below).

**Minimum-N inclusion policy**: For multi-source experiments (A1–A5), only claims with $N \geq 2$ usable articles after all filtering stages are included. Claims with $N < 2$ are retained for the A0 (claim-only) baseline only. The number of excluded claims must be reported alongside results.

**Interpretation**:
- $\kappa_c \approx 0$: All sources broadly agree
- $\kappa_c \approx 0.5$: Moderate disagreement between sources
- $\kappa_c \approx 1$: Strong systematic contradiction across sources

The contradiction signal enters the credibility system in two ways:
1. As a feature concatenated with the evidence vector $\mathbf{z}$ before the scoring head
2. As an uncertainty modifier (see Module 6)

---

## Part 7 — Module 5: Independence-Weighted Evidence Aggregation

---

### 7.1 Attention-Based Aggregation

Given article encodings $\{\mathbf{h}_1, \ldots, \mathbf{h}_N\}$ and independence weights $\{\bar{w}_1, \ldots, \bar{w}_N\}$, compute a weighted aggregated evidence vector.

**Step 1 — Relevance Attention (Standard Scaled Dot-Product)**

Compute relevance scores between the claim representation and each article using standard scaled dot-product attention (no learned projection matrix):

$$r_i = \frac{\exp(\mathbf{h}_c^\top \mathbf{h}_i / \sqrt{d_h})}{\sum_{j=1}^{N} \exp(\mathbf{h}_c^\top \mathbf{h}_j / \sqrt{d_h})}$$

This form adds zero additional parameters beyond the encoder, which is critical for a small training dataset. The relevance score $r_i \in (0,1)$ with $\sum_i r_i = 1$.

**Step 2 — Independence-Modulated Attention**

Modulate the relevance scores by the independence weights:

$$\tilde{a}_i = \frac{r_i \cdot \bar{w}_i}{\sum_{j=1}^{N} r_j \cdot \bar{w}_j}$$

This is the core of the contribution: relevance scores are re-weighted by independence, so articles that appear to be wire-service copies receive reduced attention weight. $\tilde{a}_i \in (0,1)$ with $\sum_i \tilde{a}_i = 1$.

**Step 3 — Weighted Evidence Vector**

$$\mathbf{z}_\text{ev} = \sum_{i=1}^{N} \tilde{a}_i \cdot \mathbf{h}_i \in \mathbb{R}^{d_h}$$

**Step 4 — Full Evidence Representation**

Concatenate the claim representation, aggregated evidence, contradiction signal, attention spread, and normalized article count:

$$\mathbf{z} = [\mathbf{h}_c \;\|\; \mathbf{z}_\text{ev} \;\|\; \kappa_c \;\|\; \text{std}(\tilde{\mathbf{a}}) \;\|\; N/N_\text{max}] \in \mathbb{R}^{2d_h + 3}$$

where:
- $\text{std}(\tilde{\mathbf{a}}) \in \mathbb{R}$ is the **population** standard deviation of the final attention weights (denominator $N$, not $N-1$; this is defined for $N = 1$ and returns 0): high std = one article dominates; low std = evidence is spread uniformly. Captures consensus structure.
- $N/N_\text{max}$ is the normalized article count; $N_\text{max} = 10$ (default maximum retrieved articles). Provides the scorer with information about evidence richness, which correlates with reliability of $\kappa_c$ and $\text{std}(\tilde{\mathbf{a}})$.

### 7.2 Naive Baseline Aggregation (for Ablation)

For the ablation baseline (all articles treated as equal), set $\bar{w}_i = 1/N$ for all $i$:

$$\tilde{a}_i^\text{naive} = \frac{r_i}{\sum_j r_j} = r_i$$

The naive system uses only $r_i$ without any independence modulation. This is the direct ablation comparator for testing whether independence weighting adds value.

---

## Part 8 — Module 6: Credibility Scoring Head

---

### 8.1 Credibility Score

A two-layer MLP maps the evidence vector to a credibility score:

$$\hat{y} = \sigma\!\left( \mathbf{W}_2 \cdot \text{GELU}\!\left( \mathbf{W}_1 \mathbf{z} + \mathbf{b}_1 \right) + b_2 \right)$$

where:
- $\mathbf{W}_1 \in \mathbb{R}^{d_\text{hidden} \times (2d_h + 3)}$, $\mathbf{b}_1 \in \mathbb{R}^{d_\text{hidden}}$, $d_\text{hidden} = 256$
- $\mathbf{W}_2 \in \mathbb{R}^{1 \times d_\text{hidden}}$, $b_2 \in \mathbb{R}$
- $\sigma(\cdot)$ is the sigmoid activation
- $\hat{y} \in [0, 1]$ is the **credibility score** (not assumed to be a calibrated probability; calibration is evaluated empirically via ECE and Brier score after post-hoc temperature scaling)

### 8.2 Uncertainty Quantification

The uncertainty estimate $u \in [0, 1]$ is derived from two signals:

$$u = \lambda_1 \cdot u_\text{contradiction} + \lambda_2 \cdot u_\text{entropy}$$

where:

**Contradiction-based uncertainty**:
$$u_\text{contradiction} = \kappa_c$$

**Prediction-entropy uncertainty**:
$$u_\text{entropy} = 1 - |2\hat{y} - 1|$$

When $\hat{y} = 0.5$, $u_\text{entropy} = 1$ (maximum uncertainty). When $\hat{y} \in \{0, 1\}$, $u_\text{entropy} = 0$.

Default: $\lambda_1 = 0.6$, $\lambda_2 = 0.4$.

The final output for each claim is the tuple $(\hat{y}, u)$ rather than just a point estimate, reflecting both the credibility score and the system's uncertainty about that estimate.

---

## Part 9 — Training Objective

---

### 9.1 Primary Loss

Binary cross-entropy between the predicted credibility score and the ground-truth label:

$$\mathcal{L}_\text{BCE} = -\frac{1}{|\mathcal{D}|} \sum_{(c, y) \in \mathcal{D}} \left[ y \log \hat{y}_c + (1 - y) \log(1 - \hat{y}_c) \right]$$

### 9.2 Post-Hoc Calibration (Temperature Scaling)

Standard ECE is not differentiable (it uses hard binning), so calibration is **not** incorporated as a training loss. Instead, post-hoc **temperature scaling** (Guo et al., 2017) is applied after training:

On the validation set, learn a single scalar $T > 0$ such that:

$$\hat{y}_\text{cal} = \sigma\!\left(\frac{\text{logit}(\hat{y})}{T}\right)$$

minimizes negative log-likelihood. The temperature $T$ is learned by L-BFGS on the held-out validation set. All calibration metrics (ECE, Brier score, reliability diagram) are reported on $\hat{y}_\text{cal}$.

The combined training loss therefore contains no calibration term:

$$\mathcal{L} = \mathcal{L}_\text{BCE} + \nu \cdot \mathcal{L}_\text{ind}$$

### 9.3 Independence Consistency Regularizer

To encourage the model to use the independence weights meaningfully (not ignore them), add a regularizer that penalizes high attention on articles flagged as non-independent:

$$\mathcal{L}_\text{ind} = \frac{1}{N} \sum_{i=1}^{N} \tilde{a}_i \cdot (1 - w_i)$$

**Note**: $\mathcal{L}_\text{ind}$ uses the raw (unnormalized) independence weights $w_i \in [0,1]$, not the normalized weights $\bar{w}_i$. This ensures that articles with absolutely low independence (e.g., $w_i = 0.1$) are penalized regardless of how the weights distribute across the set.

Minimizing $\mathcal{L}_\text{ind}$ discourages placing high attention weight $\tilde{a}_i$ on articles with low independence scores $w_i$. This is a soft constraint — the model is encouraged but not forced to down-weight derived sources.

Default: $\nu = 0.05$. Setting $\nu = 0$ is the "no independence consistency" ablation.

### 9.4 Combined Training Objective

$$\mathcal{L} = \mathcal{L}_\text{BCE} + \nu \cdot \mathcal{L}_\text{ind}$$

Default hyperparameter: $\nu = 0.05$. $\nu$ is treated as an ablation hyperparameter.

### 9.5 Trainable Parameters

| Component | Parameters | Frozen? |
|---|---|---|
| RoBERTa encoder | ~125M | **See ablation policy below** |
| MLP head $\mathbf{W}_1, \mathbf{b}_1, \mathbf{W}_2, b_2$ | ~197K | No — trained for each ablation |
| SBERT encoder (for independence proxy) | ~110M | YES — frozen |
| NLI model (for contradiction) | ~350M | YES — frozen |

**Note**: The bilinear attention projection matrix $\mathbf{W}_\text{attn}$ has been removed (C-A01 correction). Standard scaled dot-product attention adds zero trainable parameters.

**Ablation encoder-sharing policy (C-4)**: The RoBERTa encoder is **kept frozen** (pretrained weights, no fine-tuning) for **all** ablation systems A0–A5. Only the MLP scoring head is trained per ablation.

*Justification*: With $n \approx 80$–300 training examples, fine-tuning 125M encoder parameters simultaneously with different aggregation strategies (uniform in A1, attention-based in A2–A5) would cause the encoder weights to differ across ablations. Differences in downstream metrics would then reflect encoder adaptation, not aggregation strategy — confounding the primary comparison. Freezing the encoder ensures the **only** difference between ablation systems is the aggregation mechanism and loss function, as intended.

*Implication*: Total trainable parameters per ablation run = ~197K (MLP head only). The encoder's pretrained representations are used as fixed feature extractors.

*Risk*: The frozen-encoder system may underperform published fine-tuned baselines. This must be acknowledged explicitly when comparing against prior work.

---

## Part 10 — Evaluation Protocol

---

### 10.1 Metrics

**Classification metrics** (for comparison with prior work using binary labels):

| Metric | Formula | Notes |
|---|---|---|
| Accuracy | $\frac{1}{n}\sum \mathbb{1}[\hat{y}_i > 0.5 \Leftrightarrow y_i = 1]$ | Threshold at 0.5 |
| Macro-F1 | $\frac{1}{2}(F1_0 + F1_1)$ | Balances both classes; **primary metric** |
| AUC-ROC | Area under ROC curve | Threshold-independent |

**Calibration metrics** (for credibility score quality, computed on $\hat{y}_\text{cal}$):

$$\text{ECE} = \sum_{b=1}^{B} \frac{|B_b|}{n} \left| \text{acc}(B_b) - \text{conf}(B_b) \right|$$

Lower ECE = better-calibrated credibility scores.

**Additional calibration and uncertainty metrics**:
- Brier Score: $\frac{1}{n}\sum_{i=1}^n (\hat{y}^\text{cal}_i - y_i)^2$
- Reliability diagram (plot mean confidence vs mean accuracy per bin, with 95% bootstrap confidence intervals)

**Reporting convention**: All calibration metrics are reported before and after temperature scaling. The paper must not claim $\hat{y}$ is a calibrated probability prior to reporting ECE evidence.

### 10.2 Ablation Experiments

The following ablations isolate each contribution. The outcome of each comparison is a **hypothesis**, not an assumption. The paper will report whatever the experiments actually produce, including null results.

| System | Aggregation weights | Contradiction $\kappa_c$ | $\mathcal{L}_\text{ind}$ | Null hypothesis being tested |
|---|---|---|---|---|
| **A0** — Claim-only | N/A (no evidence) | No | No | H0: Multi-source evidence adds no value beyond claim text alone |
| **A1** — Naive multi-source | $1/N$ (uniform) | No | No | H0: Uniform evidence aggregation is as good as relevance-weighted |
| **A2** — Relevance-weighted | $r_i$ (dot-product attention) | No | No | H0: Independence weighting adds no value beyond relevance attention |
| **A3** — Relevance + contradiction | $r_i$ | Yes | No | H0: Contradiction signal adds no value to relevance-weighted system |
| **A4** — Independence-weighted | $\tilde{a}_i$ (proxy-modulated) | No | No | H0: Independence weighting alone does not improve over A2 |
| **A4b** — Independence + contradiction | $\tilde{a}_i$ | Yes | No | H0: Combined independence + contradiction adds no value over A2; isolates $\mathcal{L}_\text{ind}$ contribution |
| **A5** — Full system | $\tilde{a}_i$ | Yes | Yes | Full proposed system; compared against all above |

**Key comparison pairs**:
- **A2 vs A4**: Directly tests whether independence weighting helps (primary hypothesis H1)
- **A2 vs A3**: Tests whether contradiction signal helps (hypothesis H2)
- **A4 vs A4b**: Tests whether adding contradiction to independence is complementary
- **A4b vs A5**: Tests whether $\mathcal{L}_\text{ind}$ regularizer adds value (training-time difference; encoder weights differ between A4b and A5)

### 10.3 Failure Mode Catalog (Pre-Registered)

The following outcome patterns are pre-defined before experiments run. Post-hoc rationalization of unexpected results is not permitted.

| Outcome | Interpretation | Reporting action |
|---|---|---|
| A5 significantly > A2 (p < 0.05) | Independence + contradiction both help | Support for H1 and H2 |
| A4 > A2, A5 ≈ A4 | Independence helps; contradiction adds noise in this setting | Report; reduce scope of H2 claims |
| A3 > A2, A4 ≈ A2 | Contradiction helps; independence proxy too noisy | Report; pivot paper focus to contradiction |
| A2 ≈ A4 ≈ A5 (all within CI) | Neither helps significantly | Report as null result with retrieval quality analysis |
| A1 ≥ A2 | Learned attention overfits on small data | Report; simplify model |
| A0 ≈ A1 | Retrieved evidence does not help | Diagnose retrieval quality; this indicates system-level failure |

### 10.4 Statistical Testing

The following **6 hypothesis tests are pre-registered** before experiments begin. Bonferroni correction is applied for these 6 tests only. No additional post-hoc pair comparisons are permitted.

| Test # | Pair | Hypothesis tested |
|---|---|---|
| T1 | A0 vs A1 | Does any multi-source evidence help over claim-only? |
| T2 | A1 vs A2 | Does relevance attention help over uniform aggregation? |
| T3 | A2 vs A3 | Does contradiction signal help over relevance-only? (H2) |
| T4 | A2 vs A4 | Does independence weighting help over relevance-only? (H1, primary) |
| T5 | A4 vs A4b | Does adding contradiction to independence-weighted system help? |
| T6 | A4b vs A5 | Does $\mathcal{L}_\text{ind}$ regularizer improve A4b? |

For each pre-registered pair:
- **McNemar's test** on matched claim-level predictions
- Use exact McNemar (binomial) when discordant pairs $< 25$; chi-squared approximation otherwise
- Nominal threshold $p < 0.05$; **Bonferroni-corrected threshold** for 6 tests: $p_\text{corrected} < 0.0083$
- **Bootstrap resampling** ($B = 10{,}000$ iterations) for 95% confidence intervals on all metrics (accuracy, macro-F1, AUC-ROC, ECE, Brier)
- Report **effect sizes** (Cohen's $h$ for proportions) alongside p-values; do not interpret non-significant results as evidence of equivalence

### 10.5 Dataset Split

| Split | Fraction | Minimum (if $n = 100$) | Purpose |
|---|---|---|---|
| Train | 60% | 60 claims | Parameter optimization |
| Validation | 20% | 20 claims | Hyperparameter selection, temperature scaling |
| Test | 20% | 20 claims | Final reported numbers |

Stratified by label (fake/real) to preserve class balance.

**Fallback for very small datasets** ($n < 100$ usable claims): Use **5-fold stratified cross-validation** instead of a fixed split. Report mean ± std of metrics across folds. This decision must be made before training begins, not after observing results.

**Temperature scaling in cross-validation mode (I-7)**: When using 5-fold cross-validation, temperature scaling is applied **within each fold** as follows:
1. Train MLP head on fold's training partition.
2. Learn temperature $T_k$ by L-BFGS on that fold's **validation** partition.
3. Apply $\hat{y}^\text{cal} = \sigma(\text{logit}(\hat{y}) / T_k)$ to that fold's **test** partition only.
4. Aggregate calibrated predictions across all 5 folds before computing ECE and Brier score.

Each fold produces an independent $T_k$; do not apply a single global $T$ to all folds. The reported ECE/Brier scores reflect per-fold temperature scaling.

---

## Part 11 — Hyperparameter Summary

---

All hyperparameters, their defaults, and their ablation ranges:

| Hyperparameter | Symbol | Default | Ablation Range | Notes |
|---|---|---|---|---|
| Number of retrieved articles | $N$ | 10 | 3, 5, 10, 15 | Evidence set size |
| Retrieval time window | $\Delta T$ | 14 days | 3d, 7d, 14d, 30d | Temporal filtering |
| Deduplication threshold | $\theta_\text{dedup}$ | 0.9 | 0.8, 0.9 | Jaccard similarity |
| Temporal decay constant | $\tau$ | 3600s | 900s, 3600s, 14400s, 86400s | Independence proxy |
| Independence component weights | $(\beta_1, \beta_2, \beta_3)$ | (0.5, 0.3, 0.2) | Grid search | Proxy weighting |
| Lead sentences for SBERT | $L_\text{lead}$ | 5 | 3, 5 | Independence proxy input |
| NLI sentences per article | $L_\text{nli}$ | 3 | 1, 3, 5 | Contradiction detection |
| Symmetrization method | — | Mean | Mean, Max | Contradiction matrix |
| MLP hidden size | $d_\text{hidden}$ | 256 | 128, 256, 512 | Scoring head |
| Independence consistency weight | $\nu$ | 0.05 | 0.0, 0.01, 0.05, 0.1 | Training |
| Contradiction uncertainty weight | $\lambda_1$ | 0.6 | 0.4, 0.6, 0.8 | Uncertainty |
| Entropy uncertainty weight | $\lambda_2$ | 0.4 | 0.2, 0.4, 0.6 | Uncertainty |
| Learning rate (encoder) | — | 2e-5 | 1e-5, 2e-5, 5e-5 | Fine-tuning |
| Learning rate (head) | — | 1e-4 | 5e-5, 1e-4, 5e-4 | Scoring head |
| Batch size | — | 16 | 8, 16, 32 | Training |
| Max epochs | — | 10 | — | With early stopping |
| Early stopping patience | — | 3 | — | On validation macro-F1 |
| Temperature scaling $T$ | $T$ | Learned on val | — | Post-hoc calibration |

---

## Part 12 — Notation Reference

---

| Symbol | Type | Meaning |
|---|---|---|
| $c$ | — | A news claim |
| $q_c$ | string | Claim text |
| $y_c \in \{0,1\}$ | int | Ground truth label (1 = credible) |
| $\mathcal{A}_c = \{a_1, \ldots, a_N\}$ | set | Retrieved articles, sorted by timestamp |
| $a_i$ | — | The $i$-th retrieved article |
| $t_i \in \mathbb{R}$ | float | Unix timestamp of $a_i$ |
| $s_i$ | string | Outlet domain of $a_i$ |
| $\mathbf{h}_i \in \mathbb{R}^{d_h}$ | vector | RoBERTa encoding of $(q_c, a_i)$ |
| $\mathbf{h}_c \in \mathbb{R}^{d_h}$ | vector | RoBERTa encoding of $q_c$ alone |
| $\hat{\mathbf{e}}_i \in \mathbb{R}^{768}$ | vector | $\ell_2$-normalized SBERT lead-sentence embedding of $a_i$ |
| $\hat{\mathbf{e}}_c \in \mathbb{R}^{768}$ | vector | $\ell_2$-normalized SBERT embedding of claim $q_c$ |
| $\phi(a_i, a_j) \in [0,1]$ | scalar | Pairwise redundancy score |
| $\phi_\text{sem}, \phi_\text{tmp}, \phi_\text{out}$ | scalars | Redundancy proxy components |
| $\beta_1, \beta_2, \beta_3 \geq 0$ | scalars | Proxy component hyperparameters; $\sum \beta_k = 1$ |
| $\tau > 0$ | scalar | Temporal decay constant (seconds) |
| $w_i \in [0,1]$ | scalar | Raw independence weight of $a_i$ |
| $\bar{w}_i \in [0,1]$ | scalar | Normalized independence weight; $\sum \bar{w}_i = 1$ |
| $k_{ij} \in [0,1]$ | scalar | NLI contradiction score for pair $(a_i, a_j)$ |
| $\tilde{K}_{ij}$ | scalar | Symmetric pairwise contradiction (mean of $k_{ij}$ and $k_{ji}$) |
| $\mathbf{K} \in [0,1]^{N \times N}$ | matrix | Full pairwise contradiction matrix |
| $\kappa_c \in [0,1]$ | scalar | Mean pairwise contradiction for claim $c$ |
| $r_i \in (0,1)$ | scalar | Relevance score from scaled dot-product attention; $\sum r_i = 1$ |
| $\tilde{a}_i \in (0,1)$ | scalar | Independence-modulated final weight; $\sum \tilde{a}_i = 1$ |
| $\mathbf{z}_\text{ev} \in \mathbb{R}^{d_h}$ | vector | Weighted evidence aggregate |
| $\mathbf{z} \in \mathbb{R}^{2d_h + 3}$ | vector | Full evidence representation fed to scorer |
| $\hat{y} \in [0,1]$ | scalar | Credibility score (raw sigmoid output; not assumed calibrated) |
| $\hat{y}_\text{cal} \in [0,1]$ | scalar | Temperature-scaled credibility score (evaluated for calibration) |
| $u \in [0,1]$ | scalar | Composite uncertainty estimate |
| $\mathcal{L}$ | scalar | Combined training loss |
| $\nu \geq 0$ | scalar | Independence regularization weight |
| $\lambda_1, \lambda_2 \geq 0$ | scalars | Uncertainty combination weights; $\lambda_1 + \lambda_2 = 1$ |
| $T > 0$ | scalar | Temperature scaling parameter (learned post-hoc) |
| $L_\text{lead}$ | int | Number of lead sentences used for SBERT embedding |
| $L_\text{nli}$ | int | Number of claim-relevant sentences extracted per article for NLI |

---

## Part 13 — Formal Algorithm: Full System

---

```
Algorithm: CREDibility_Assessment(c, news_corpus, θ)
  Input:  c           = claim with text q_c and label y_c
          news_corpus = GDELT DOC 2.0 API + trafilatura text extraction
          θ           = learned model parameters
  Output: ŷ ∈ [0,1], u ∈ [0,1]

  ─── MODULE 1: EVIDENCE RETRIEVAL ───────────────────────────────────
  A_c = GDELT_Retrieve(q_c, date_range=[t_anchor±14days], maxrecords=250)
  A_c = ExtractText(A_c, tool=trafilatura)   {fetch and parse article body}
  A_c = RecoverDeadURLs(A_c, Wayback_CDX)    {fallback for 404 URLs}
  A_c = BM25_Rerank(A_c, q_c)               {local re-rank on extracted texts; IDF over retrieved set}
  A_c = TemporalFilter(A_c, t_anchor, ΔT=14days)
  A_c = TopN_Select(A_c, N=10)              {top-N by BM25 score after temporal filter}
  A_c = Deduplicate(A_c, θ_dedup=0.9)
  Sort A_c = {a_1, ..., a_N} by timestamp ascending

  ─── MODULE 2: ARTICLE ENCODING ─────────────────────────────────────
  ê_c = L2_normalize(SBERT(q_c))
  h_c = RoBERTa([q_c])_[CLS]
  For i = 1 to N:
      a_i_trunc = truncate(a_i, max_len=512 - |q_c| - 3)
      h_i       = RoBERTa([q_c ; a_i_trunc])_[CLS]
      ê_i       = L2_normalize(SBERT(first_5_sentences(a_i)))

  ─── MODULE 3: INDEPENDENCE PROXY ───────────────────────────────────
  w_bar = ComputeIndependenceWeights(A_c, τ=3600, β=(0.5,0.3,0.2))
  {Produces normalized weights w̄_1, ..., w̄_N}

  ─── MODULE 4: CONTRADICTION DETECTION ──────────────────────────────
  K = zeros(N, N)
  For i = 1 to N:
      S_i = top_3_sentences_by_similarity(a_i, ê_c, SBERT)
  For i = 1 to N:
      For j = 1 to N, j ≠ i:
          K[i,j] = max over (σ∈S_i, ρ∈S_j) of P(contradiction | σ, ρ)
  K_sym[i,j] = (K[i,j] + K[j,i]) / 2    {mean symmetrization; default}
  κ_c = mean of K_sym[i,j] for all i < j

  ─── MODULE 5: INDEPENDENCE-WEIGHTED AGGREGATION ────────────────────
  For i = 1 to N:
      r_i = softmax(h_c^T h_i / sqrt(d_h))_i  {standard dot-product; no W_attn}
  For i = 1 to N:
      a_tilde_i = (r_i * w̄_i) / sum_j(r_j * w̄_j)
  z_ev      = sum_i (a_tilde_i * h_i)
  std_a     = std(a_tilde_1, ..., a_tilde_N)
  z = concat([h_c, z_ev, κ_c, std_a, N/N_max])   {dim: 2*d_h + 3}

  ─── MODULE 6: CREDIBILITY SCORING ──────────────────────────────────
  ŷ = sigmoid(W_2 · GELU(W_1 · z + b_1) + b_2)

  ─── UNCERTAINTY QUANTIFICATION ─────────────────────────────────────
  u_contradiction = κ_c
  u_entropy       = 1 - |2*ŷ - 1|
  u               = 0.6 * u_contradiction + 0.4 * u_entropy

  ─── POST-HOC CALIBRATION (applied after training, on validation set) ─
  T   = LearnTemperature(ŷ_val, y_val)   {L-BFGS minimizing NLL}
  ŷ_cal = sigmoid(logit(ŷ) / T)

  Return (ŷ, ŷ_cal, u)
```

---

## Part 14 — Known Limitations and Scope Boundaries

---

### Limitations of This Specification

| Limitation | Description | Mitigation |
|---|---|---|
| Independence proxy is heuristic | $\phi$ is not a learned classifier; it is a redundancy approximation | Frame as "redundancy proxy" in the paper; ablate all $\beta$ combinations |
| NLI on news articles is noisy | NLI models trained on MNLI/FEVER perform inconsistently on long news text | Apply NLI only to extracted $L_\text{nli} = 3$ key sentences, not full articles |
| $\tau$ and $\beta$ are not learned | Independence proxy hyperparameters require empirical tuning | Ablate all combinations; report sensitivity |
| Retrieval quality confounds results | If GDELT retrieval is poor, system performance is not attributable to independence weighting | Document retrieval precision@N; report as a variable |
| Small and uncertain dataset size | Usable subset after retrieval and URL recovery is estimated at **80–300 claims** (conditional on empirical collection; see `research/algorithm_validation.md` §8). This estimate must be replaced by the measured value after running the 50-claim pilot. | Use 5-fold cross-validation if $n < 100$; bootstrap resampling throughout; report confidence intervals |
| No temporal modeling | Temporal ordering is used only in the independence proxy, not as a credibility signal per se | RQ5 (temporal credibility updating) is deferred to future work |

### What Is NOT Claimed

This specification does NOT:
- Claim to produce a complete provenance classifier
- Claim to outperform all prior work unconditionally
- Claim the independence proxy is theoretically optimal
- Assume the full system (A5) will outperform all ablations — this is a testable hypothesis
- Address multilingual or multimodal credibility assessment
- Address social media misinformation directly (only news articles)

### On Null Results

If experiments show that independence weighting does not improve over relevance-weighted attention (i.e., A4 ≈ A2), this is a valid and publishable finding. It would indicate that source redundancy is not a meaningful confound in this retrieval and evidence setting, or that the heuristic proxy is insufficiently discriminative. The paper must report whatever the experiments produce. The pre-registered failure mode catalog in §10.3 defines acceptable interpretation frameworks for all outcome patterns.

### What IS Claimed (If Experiments Produce Supporting Evidence)

1. An independence-weighted evidence aggregation scheme can improve credibility estimation accuracy over naive aggregation on the same evidence set
2. Cross-source contradiction detection provides a reliable uncertainty signal correlated with actual prediction uncertainty
3. The combined system produces better-calibrated credibility scores than a single-article baseline

These claims are conditional on experiment outcomes, not assumed a priori.

---

## Part 15 — Relationship to Prior Work

---

| Prior System | What They Do | Our Difference |
|---|---|---|
| GET (Xu et al., 2022) | Graph attention over evidence; learns to reduce redundancy via structure | No explicit independence proxy; no provenance; focus on FEVER/RAG setting |
| ArbGraph (Niu et al., 2026) | Arbitration graph that detects "illusion of corroboration" | Operates at claim-evidence level for RAG; not for news credibility estimation; no temporal proxy |
| EMIF (Dong et al., 2024) | Multi-source evidence fusion with co-attention | No independence weighting; no contradiction uncertainty; no temporal signal |
| SANCTUARY (Dharmavaram et al., 2025) | 3-stage retrieval → evidence → reasoning | No independence weighting; no contradiction uncertainty quantification |
| CORE-FACT | Multi-source credibility estimation | Architecture details require verification; our approach adds explicit proxy |
| **This work** | Independence-weighted aggregation + contradiction uncertainty + calibrated credibility score | Explicit redundancy proxy; uncertainty quantification; post-hoc calibration; pre-registered ablation |

---

*End of mathematical and algorithmic specification.*
*This document is a design specification only. No code has been implemented based on this document.*
*Corrections applied 2026-08-27: see `research/algorithm_validation.md` §9.1 for full change list.*
*Status: Awaiting researcher approval before implementation begins.*
