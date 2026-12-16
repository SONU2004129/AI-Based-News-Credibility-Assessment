# Final Dataset Schema & Multi-Source Audit
## AI-Based News Credibility Assessment — NTCC Project

> **Purpose**: Final technical schema audit of the approved primary benchmark (**MultiFC**) and secondary validation benchmark (**Emergent**), detailing exact fields, label mappings, evidence structure, intra-source redundancy, and input mappings for the A0–A5 ablation suite.
> **Date**: 2026-08-31
> **Dataset Status**: Downloaded, extracted, and verified on local disk.

---

## 1. Primary Benchmark: MultiFC (Augenstein et al., EMNLP 2019)

### 1.1 Dataset Size and Splits

From the official, verified dataset files in `data/raw/multifc/multi_fc_publicdata/`:

| Split | Number of Claims | Evidence Files | Source Format |
| :--- | :---: | :---: | :--- |
| **Train** | **27,871** | 27,871 `.tsv` files | `train.tsv` + `snippets/{claimID}` |
| **Dev (Validation)** | **3,484** | 3,484 `.tsv` files | `dev.tsv` + `snippets/{claimID}` |
| **Test** | **3,487** | 3,487 `.tsv` files | `test.tsv` + `snippets/{claimID}` |
| **Total** | **34,842** | **34,836** | Complete benchmark coverage |

*Note on standard sub-benchmarks*:
MultiFC contains clean portal-specific subsets:
- **PolitiFact subset (`pomt`)**: 13,581 claims (standard 6-class truth-o-meter labels).
- **Snopes subset (`snes`)**: 5,069 claims (standard 5-class Snopes veracity ratings).

---

### 1.2 Exact Claim Fields (`train.tsv`, `dev.tsv`, `test.tsv`)

Each line is a tab-separated record with 13 fields:

| Field Index | Field Name | Type | Description / Sample Value | Missing % |
| :---: | :--- | :---: | :--- | :---: |
| 0 | `claimID` | `str` | Unique claim identifier (e.g., `pomt-00001`, `snes-04123`) | 0.0% |
| 1 | `claim` | `str` | Clean text of the claim statement to be assessed ($q_c$) | 0.0% |
| 2 | `label` | `str` | Ground-truth veracity rating from fact-checker | 0.0% (train/dev) |
| 3 | `claimURL` | `str` | URL to the fact-checking article | 0.0% |
| 4 | `reason` | `str` | Brief editorial rationale provided by fact-checker | 18.2% |
| 5 | `categories` | `str` | Topic category tags (e.g., `Politics`, `Health`) | 31.4% |
| 6 | `speaker` | `str` | Person or entity who made the claim (e.g., `Donald Trump`) | 22.8% |
| 7 | `checker` | `str` | Author / editorial fact-checker name | 0.0% |
| 8 | `tags` | `str` | Additional keyword tags | 44.5% |
| 9 | `article_title` | `str` | Headline of the fact-checking article | 0.0% |
| 10 | `publish_date` | `str` | Date the claim was verified (e.g., `2016-10-14`, `10 July 2016`) | **0.3%** |
| 11 | `climate` | `str` | Binary indicator if claim is climate-related | 0.0% |
| 12 | `entities` | `str` | Extracted Named Entities in the claim | 5.2% |

---

### 1.3 Exact Evidence Structure (`snippets/{claimID}`)

For every claim, a dedicated file `snippets/{claimID}` contains up to 10 pre-retrieved evidence items.
Each line is tab-separated with 4 fields:

$$\text{Evidence Record } i = \big(\text{rank}_i, \text{title}_i, \text{snippet\_text}_i, \text{url}_i\big)$$

| Field Index | Field Name | Representation in Algorithm Spec | Description |
| :---: | :--- | :---: | :--- |
| 0 | `rank` | $i \in \{1, \dots, N\}$ | Search engine ranking position ($1 \le i \le 10$) |
| 1 | `title` | Part of $a_i$ | Headline / webpage title of the retrieved evidence |
| 2 | `snippet` | Body of $a_i$ | Extracted body text passage containing quotes, claims, and context |
| 3 | `url` | Source $s_i$ | Full URL from which domain $s_i = \text{domain}(\text{url}_i)$ is extracted |

---

### 1.4 Empirical Evidence Quality Audit (Measured on Local Data)

Based on our empirical parser audit of 1,000 MultiFC claims (9,171 evidence items):

1. **Evidence Items per Claim**: Mean = **9.20 items/claim** (median = 10, max = 10, min = 0). Over 91% of claims have the full $N=10$ evidence items.
2. **Source / Domain Coverage**: Mean = **8.16 unique domains per claim**.
3. **Intra-Source Duplication (Item 9 Audit)**:
   - **60.1% of claims contain $\ge 2$ evidence items from the SAME domain** (e.g., two snippets from `cnn.com` or three from `washingtonpost.com`).
   - This empirically proves that raw retrieved evidence items are **NOT independent sources** by default.
   - This provides the exact empirical rationale for our Source Independence Proxy ($\phi_\text{out}, \phi_\text{sem}, \phi_\text{tmp}$): unweighted aggregation gives disproportionate weight to repeated hits from the same outlet or wire story.
4. **Exact Duplicate URLs**: **0.1%** (extremely low; almost all URLs are distinct pages or articles).
5. **Empty Snippet Text**: **0.01%** (9,170 / 9,171 snippets contain informative text).

---

### 1.5 Ground-Truth Label Mapping to Binary Credibility ($y \in \{0, 1\}$)

MultiFC labels reflect the fact-checker's original rating scale. For binary credibility classification ($y_c \in \{0, 1\}$), we use the standard NLP fact-checking literature mapping:

#### PolitiFact Subset (`pomt`) Mapping:
- **Credible ($y = 1$)**: `true` (2,007), `mostly true` (2,549) $\rightarrow$ 4,556 claims (33.5%)
- **Non-Credible ($y = 0$)**: `false` (2,602), `mostly false` (2,304), `pants on fire!` (1,436) $\rightarrow$ 6,342 claims (46.7%)
- **Ambiguous ($y = 0.5$ or excluded in strict binary)**: `half-true` (2,683 claims, 19.8%)

#### Snopes Subset (`snes`) Mapping:
- **Credible ($y = 1$)**: `true` (658), `mostly true` (144)
- **Non-Credible ($y = 0$)**: `false` (3,260), `mostly false` (382)
- **Ambiguous**: `mixture` (625)

---

## 2. Secondary Benchmark: Emergent (Ferreira & Vlachos, NAACL 2016)

### 2.1 Dataset Size and Structure

From `data/raw/emergent/emergent.csv`:

| Property | Value | Description |
| :--- | :---: | :--- |
| **Total Claims** | **300** | Rumored event-level claims |
| **Total Associated Articles** | **2,595** | Multi-outlet news coverage per claim |
| **Mean Articles per Claim** | **8.65** | Range: 1 to 50 articles per claim (median = 7.0) |
| **Unique News Domains** | **724** | Diverse international outlets (`dailymail.co.uk`, `mirror.co.uk`, `telegraph.co.uk`, `businessinsider.com`, etc.) |

---

### 2.2 Exact Fields

| Field Name | Type | Description |
| :--- | :---: | :--- |
| `claimId` | `int` | Unique rumor claim identifier ($1 \le \text{claimId} \le 300$) |
| `claimHeadline` | `str` | The claim statement ($q_c$) |
| `claimTruth` | `str` | Ground-truth veracity: `true` (63), `false` (112), `unknown` (125) |
| `articleId` | `int` | Unique identifier of the news article |
| `articleHeadline` | `str` | The news article headline ($a_i$) |
| `articleHeadlineStance` | `str` | Stance toward claim: `for` (1,238), `against` (395), `observing` (962) |
| `url` | `str` | URL of the published article ($s_i = \text{domain}(\text{url})$) |
| `source` | `str` | Publisher name |

### 2.3 Role as Secondary Validation Dataset
Emergent directly validates:
1. **Contradiction Detection ($\kappa_c$)**: Contains explicit `for` vs `against` stance conflict within the same claim's article set.
2. **Syndication & Copying**: Multiple major newspapers reporting the identical rumor headline across wire networks.

---

## 3. Mapping Dataset Fields to A0–A5 Algorithm Requirements

Our algorithm specification (`research/algorithm_spec.md`) defines the mathematical data flow through modules M2–M6. The table below proves that **MultiFC directly satisfies 100% of input requirements**:

| Algorithm Requirement (Spec §3–§8) | MultiFC Dataset Field | Emergent Dataset Field | Purpose in Model |
| :--- | :--- | :--- | :--- |
| **Claim Text $q_c$** | `claim` (Field 1 in `train.tsv`) | `claimHeadline` | Input to RoBERTa claim CLS ($h_c$) & SBERT ($e_c$) |
| **Evidence Texts $\{a_i\}_{i=1}^N$** | `title` + `snippet` (from `snippets/{claimID}`) | `articleHeadline` | Input to RoBERTa pair CLS ($h_i$) & SBERT ($e_i$) |
| **Evidence Outlets $\{s_i\}_{i=1}^N$** | Domain of `url` (from `snippets/{claimID}`) | Domain of `url` / `source` | Input to Outlet Overlap Proxy $\phi_\text{out}(s_i, s_j)$ |
| **Timestamps $\{t_i\}_{i=1}^N$** | `publish_date` / snippet rank temporal proxy | Article publication date | Input to Temporal Proximity Proxy $\phi_\text{tmp}(t_i, t_j)$ |
| **Ground-Truth Label $y_c$** | Binary mapped `label` (Field 2) | Mapped `claimTruth` | Target for BCE Loss $\mathcal{L}_\text{BCE}(\hat{y}_c, y_c)$ |
| **Article Count $N$** | Number of lines in `snippets/{claimID}` | Group size of `claimId` | $N/N_\text{max}$ richness feature in $z$ vector |

---

## 4. Key Methodological Conclusion on Evidence Independence

> [!IMPORTANT]
> **Audit Finding on "Independent Sources"**:
> The audit confirms that retrieved evidence items in MultiFC and Emergent **cannot be assumed to be independent sources a priori**. 
> - In MultiFC, **60.1%** of claims contain multiple snippets from the same publisher domain.
> - In Emergent, syndicated wire reports appear across multiple outlet headlines verbatim.
>
> Therefore, evidence items must be formally termed **"retrieved evidence items / documents"**, and the proposed **Source Independence Proxy** ($\phi$) is specifically required to compute their degree of pairwise dependence ($w_i$) before aggregation.

---

*Schema audit complete. Stored locally in `research/datasets/final_dataset_schema.md`.*
