# Dataset Comparison for AI-Based News Credibility Assessment

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Audit Date**: 2026-08-22
>
> **Research Goal**: Evaluate whether redundancy-aware multi-source evidence weighting improves news credibility assessment compared to treating all retrieved sources as independent.
>
> **Policy**: All statistics are either verified from primary sources or marked [NOT VERIFIED]. No statistics are fabricated.

---

## Research Requirements Checklist

For our experiment to work, a dataset must provide:

| Requirement | Priority | Why Needed |
|---|---|---|
| News article text (or accessible URLs) | REQUIRED | SBERT similarity computation |
| Multiple news articles per claim/event | REQUIRED | Source independence proxy |
| Credibility/veracity labels per claim | REQUIRED | Ground truth evaluation |
| Publication timestamps | REQUIRED | Temporal ordering for proxy |
| Source/outlet name per article | STRONGLY DESIRED | Outlet-level independence analysis |
| Social media engagement data | OPTIONAL | Secondary RQ7 experiment |

---

## Comparison Table

| Dataset | Article Text | Multiple Articles/Claim | Timestamp | Source/Outlet | Credibility Label | Social Data | Open Access | Suitable for Independence Proxy |
|---|---|---|---|---|---|---|---|---|
| FakeNewsNet (PolitiFact) | Partial (URL scraping required; significant URL rot) | NO (1:1 mapping) | Partial (scraped when available) | Inferrable from URL | YES (binary: fake/real) | Degraded (Twitter API barriers) | YES (metadata) | NOT NATIVELY — external retrieval required |
| FakeNewsNet (GossipCop) | Partial (URL scraping required) | NO (1:1 mapping) | Partial | Inferrable from URL | YES (binary via score threshold) | Degraded | YES (metadata) | NOT NATIVELY |
| LIAR | NO (claim statements only) | NO | NO | Partial (speaker info, not outlet) | YES (6-class) | NO | YES | NO |
| LIAR-PLUS | NO (adds justification summary, not article text) | NO | NO | NO | YES (6-class) | NO | YES | NO |
| MultiFC | Partial (up to 10 search snippets + URLs per claim; full text requires re-scraping) | YES (up to 10 per claim) | Partial (claim date available; snippet dates uncertain) | YES (extractable from snippet URLs) | YES (multi-class; varies by source) | NO | YES | CONDITIONALLY YES — if URLs accessible |
| Emergent | Partial (headlines + URLs; full text requires scraping) | YES (~8.65 articles/claim on average) | NOT VERIFIED | YES (via URL domain) | YES (True/False/Unverified) | NO | YES | YES — if full text successfully scraped |
| PHEME | NO (Twitter threads only) | NO | YES (Twitter timestamps) | NO | YES (True/False/Unverified per rumor) | YES | YES | NO |
| CREDBANK | NO (Twitter streams only) | NO | YES | NO | YES (credibility ratings) | YES | YES | NO |
| RumourEval 2017/2019 | NO (Twitter/Reddit threads) | NO | YES | NO | YES (veracity per source post) | YES | YES | NO |
| AllSides/Qbias | YES (full article text) | YES (Left/Center/Right per story) | YES | YES | NO (bias/stance labels only, not veracity) | NO | YES | PARTIALLY — wrong label type |
| CLEF CheckThat! 2022–2024 | Partial (task-dependent) | NO | YES | Partial | YES (task-dependent) | Partial | YES | NO |

---

## Detailed Dataset Assessments

---

### 1. FakeNewsNet — PolitiFact

**Source**: Shu et al., arXiv:1809.01286 | **URL**: https://github.com/KaiDMML/FakeNewsNet

| Property | Detail |
|---|---|
| Total PolitiFact records | ~1,054 (432 fake + 622 real) [VERIFIED] |
| Article text | Must be scraped; significant URL rot since 2018 |
| Articles per claim | 1 per record — NO multi-article structure [VERIFIED] |
| Timestamps | Available only when page exposes structured metadata |
| Outlet | Inferrable from URL domain |
| Label type | Binary (fake / real) |
| Label quality | High — derived from professional PolitiFact fact-checkers |
| Social data | Theoretically available via tweet_ids; practically inaccessible due to Twitter API cost |
| Independence proxy | Not natively supported; requires external article retrieval |

**Best use case**: As a label source (PolitiFact ground truth) paired with externally retrieved multi-source evidence.

**Verdict for our research**: USE AS LABEL SOURCE + EXTERNAL RETRIEVAL FRAMEWORK — not as a self-contained multi-source dataset.

---

### 2. FakeNewsNet — GossipCop

**Source**: Shu et al., arXiv:1809.01286 | Same repository as PolitiFact

| Property | Detail |
|---|---|
| Total records | [NOT VERIFIED — significantly larger than PolitiFact, ~20,000+ estimates seen] |
| Article text | Must be scraped; URL rot applies |
| Articles per claim | 1 per record — same structural limitation as PolitiFact |
| Label type | Binary (via score threshold from 0–10 credibility score) |
| Label quality | Lower than PolitiFact — threshold-based binarization is noisy |
| Domain | Entertainment/celebrity news — very different domain from PolitiFact |

**Verdict**: Larger but lower quality labels; entertainment domain limits generalizability for political/informational credibility research. Use as a secondary validation set only if needed.

---

### 3. LIAR

**Source**: Wang, "Liar, Liar Pants on Fire", ACL 2017 | **ACL ID**: P17-2067

| Property | Detail |
|---|---|
| Total claims | 12,836 [VERIFIED] |
| Data format | TSV; 14 columns |
| Fields | ID, label, statement, subjects, speaker, job title, state, party, credit history (5-dim vector), context |
| Article text | NONE — only the claim statement (short sentences) |
| Articles per claim | NONE |
| Timestamps | NOT in dataset (publication date of the statement — not verified if included) |
| Outlet | NONE — speaker metadata only |
| Label type | 6-class: pants-fire, false, barely-true, half-true, mostly-true, true |
| Label quality | High — professional PolitiFact fact-checker verdicts |

**Verdict for our research**: **NOT SUITABLE as a primary or secondary dataset** for the multi-source experiment. No article text, no multi-source structure. Useful ONLY as a baseline for claim-level classification without evidence, to establish the "single-sentence classifier" lower bound in ablation experiments.

---

### 4. LIAR-PLUS

**Source**: Alhindi et al., EMNLP 2018 | Extends LIAR

| Property | Detail |
|---|---|
| Added content | Justification paragraph extracted from the PolitiFact verdict page |
| Article text | No full articles — justification is the fact-checker's written explanation |
| Multiple articles | NO |

**Verdict**: Useful for adding justification-based evidence, but does not provide multi-source news articles. Same claim count as LIAR (12,836). Drop-in replacement for LIAR experiments where the justification text serves as a single evidence document.

---

### 5. MultiFC

**Source**: Augenstein et al., EMNLP 2019 | **ACL ID**: D19-1475 | **HuggingFace**: pszemraj/multi_fc

| Property | Detail |
|---|---|
| Total claims | 34,918 [VERIFIED] |
| Fact-checking sources | 26 different fact-checking sites |
| Label diversity | Each fact-checking site has its own label vocabulary (multi-class) |
| Evidence per claim | Up to 10 search result snippets (title + short text + URL) [VERIFIED] |
| Full article text | Partial — URLs provided for re-scraping; SSL/timeout failures at collection time |
| Timestamps | Claim publish date available; evidence snippet dates NOT VERIFIED |
| Outlet per snippet | YES — extractable from snippet URL |
| Independence proxy | CONDITIONALLY YES — if snippet URLs are still accessible for full-text retrieval |
| Open access | YES — available on Hugging Face |

**Critical limitation**: Evidence snippets are search engine results, not news articles covering the same event from different outlets. A search result for a claim about "COVID vaccines" might return general medical articles, Wikipedia pages, and news articles mixed together — not a curated set of news reports on the same story.

**Another limitation**: Label spaces are heterogeneous across the 26 sources. Cross-source comparison of credibility labels requires normalization.

**Verdict for our research**: **CONDITIONALLY SUITABLE as a secondary dataset** if multi-article URL scraping is added. The structure (10 evidence URLs per claim) is closer to our needs than FakeNewsNet, but evidence quality (mixed search results vs. news articles) is lower than ideal.

---

### 6. Emergent

**Source**: Ferreira & Vlachos, ACL 2016 | **ACL URL**: https://aclanthology.org/P16-2015/

| Property | Detail |
|---|---|
| Total claims | 300 [VERIFIED] |
| Total articles | 2,595 [VERIFIED] |
| Articles per claim | Average 8.65 (range: 1–50) [VERIFIED] |
| Article text | Headlines available directly; full text requires scraping from provided URLs |
| Timestamps | NOT VERIFIED |
| Outlet per article | YES — extractable from URL domain |
| Veracity labels | YES — True, False, Unverified (journalist-labeled) |
| Stance labels | YES — each article labeled For / Against / Observing the claim |
| Independence proxy | YES — structure is ideal (multiple articles per claim from different outlets) |
| Open access | YES |

**Critical strength**: This is the ONLY dataset in this comparison that natively provides multiple news articles grouped per claim AND veracity labels for those claims. The average of 8.65 articles per claim is exactly what our independence proxy experiment requires.

**Critical weakness**: 300 claims is very small. Training an ML system with this size is risky — the effective sample may be too small for reliable experiments. More suitable for a proof-of-concept study or evaluation of a system trained on other data.

**Verdict for our research**: **STRONG STRUCTURAL FIT but too small for primary use.** Best used as: (1) a validation set to evaluate a system trained on MultiFC-based evidence, OR (2) primary dataset for a proof-of-concept experiment with honest acknowledgment of small sample size.

---

### 7. PHEME

**Source**: Zubiaga et al., 2016 | **Figshare repository**

| Property | Detail |
|---|---|
| Data type | Twitter conversational threads |
| Events | 9 real-world events (e.g., Charlie Hebdo, Ferguson) |
| Total threads | ~330 rumor threads |
| Timestamps | YES — Twitter timestamps |
| Article text | NO — Twitter posts only |
| Multiple articles per event | NO — multiple tweets, not articles |
| Veracity labels | YES — True, False, Unverified |

**Verdict**: NOT SUITABLE for our multi-source article experiment. Entirely Twitter-based. Useful only for the optional temporal credibility updating experiment (RQ5) due to its timestamped thread structure.

---

### 8. CREDBANK

**Source**: Mitra & Gilbert, 2015

| Property | Detail |
|---|---|
| Data type | Twitter streams |
| Events | 1,049 events |
| Article text | NO |
| Credibility labels | YES — human annotator ratings |

**Verdict**: NOT SUITABLE. Twitter-only. No news article text.

---

### 9. RumourEval 2017 / 2019

**Source**: SemEval shared tasks | **ACL Anthology**

| Property | Detail |
|---|---|
| Data type | Twitter and Reddit conversational threads |
| Article text | NO |
| Multiple sources per claim | NO |
| Task focus | Rumor stance detection, veracity classification |

**Verdict**: NOT SUITABLE for multi-source article experiment. Relevant only as a stance detection baseline reference.

---

### 10. AllSides / Qbias

**Source**: Various computational journalism papers using AllSides data

| Property | Detail |
|---|---|
| Article text | YES — full text |
| Multiple articles per story | YES — Left, Center, Right perspective articles |
| Timestamps | YES |
| Outlet | YES |
| Veracity labels | NO — provides political bias/stance labels, not credibility verdicts |
| Open access | YES (Qbias, ~21,000 articles) |

**Verdict**: WRONG LABEL TYPE for our research. Ideal structure (multiple articles per topic from different outlets) but completely lacks veracity/credibility ground truth. Could be used as a source of multi-article evidence sets paired with external veracity labels, but this would require complex dataset construction.

---

### 11. CLEF CheckThat! 2022–2024

**Source**: Annual shared task | **GitHub**: clef-checkthat-lab

| Property | Detail |
|---|---|
| Task types | Check-worthiness detection, claim verification, fake news detection |
| Data format | Task-dependent: tweets, news articles, or claims |
| Multiple articles per claim | NO (individual classification tasks) |
| Timestamps | YES (usually) |
| Open access | YES |

**Verdict**: NOT SUITABLE for multi-source experiment. Fragmented across subtasks; no multi-article grouping.

---

## Summary Matrix

| Dataset | Multi-Article Support | Label Quality | Scale | Practical Access | Timestamp | Overall Score |
|---|---|---|---|---|---|---|
| FakeNewsNet PolitiFact | ❌ (native) / ⚠️ (with retrieval) | ⭐⭐⭐ (expert fact-checkers) | Small (~1,054) | ⚠️ (URL rot) | ⚠️ (partial) | **Label source only** |
| MultiFC | ⚠️ (snippets, not articles) | ⭐⭐ (heterogeneous) | Large (34,918) | ✅ (HuggingFace) | ⚠️ | **Secondary — with URL scraping** |
| Emergent | ✅ (8.65 articles/claim) | ⭐⭐⭐ (journalist labels) | Very small (300 claims) | ✅ | ❓ | **Proof-of-concept / validation** |
| LIAR | ❌ | ⭐⭐⭐ (PolitiFact experts) | Medium (12,836) | ✅ | ❌ | **Ablation baseline only** |
| PHEME | ❌ (tweets not articles) | ⭐⭐ | Small (330 threads) | ✅ | ✅ | **Temporal experiments (RQ5) only** |
| AllSides/Qbias | ✅ (bias, not veracity) | ❌ (no credibility label) | Large (~21,000) | ✅ | ✅ | **NOT suitable** |

---

## Final Recommendations

---

### Recommendation 1 — Primary Dataset

**Architecture: FakeNewsNet PolitiFact (as label source) + External Evidence Retrieval (for multi-source articles)**

**Rationale**:
- PolitiFact provides high-quality, expert-labeled credibility ground truth (~1,054 binary-labeled claims)
- Since the dataset lacks native multi-source structure, articles must be retrieved externally using the PolitiFact claim statement as a query
- Retrieval approach: Use the claim statement + named entities to query a news search API (e.g., News API, GDELT Project, MediaCloud, or Wayback CDX) to retrieve N related news articles published around the same time as the original fact-checked article
- This is the established approach in EMIF, SANCTUARY, and GET papers — it is methodologically sound and publishable
- **Recommended sample target**: Collect the PolitiFact subset, scrape all accessible anchor articles, then for each accessible claim, retrieve 5–10 related news articles via search API. Expected yield: 200–400 anchor articles with 3–8 retrieved related articles each

**Risk**: Retrieval quality directly affects downstream results. A retrieval system that returns high-quality, genuinely related articles is essential. The paper must explicitly characterize retrieval precision.

---

### Recommendation 2 — Backup Dataset

**Emergent (Ferreira & Vlachos, 2016)**

**Rationale**:
- Emergent has the ideal structure: 300 claims × ~8.65 articles per claim from different outlets
- Full article text can be obtained by scraping provided URLs
- Veracity labels (True/False/Unverified) are present
- Outlet information is available via URL domain
- Already grouped by claim — no retrieval step needed

**Limitation**: 300 claims is a very small sample. Results may be statistically fragile. Position this as a proof-of-concept validation rather than the primary evaluation.

**Usage strategy**: Use Emergent as a structural test bed to validate the independence proxy methodology. If the proxy works on Emergent's natively multi-source structure, the FakeNewsNet-based retrieval experiment is better positioned.

---

### Recommendation 3 — Baseline Dataset (for single-source ablation)

**LIAR (Wang, 2017)**

**Rationale**: Provides 12,836 claim-level examples with expert labels and no article text — ideal for establishing the "single-sentence classifier" lower bound (no evidence, just the claim).

**Usage**: Train/evaluate a claim-only baseline (BERT on claim statement alone) to establish the lower bound before adding multi-source evidence. This is the standard ablation in the literature.

---

### Recommendation 4 — Optional Temporal Dataset

**PHEME (Zubiaga et al., 2016)**

**Usage**: Only if temporal credibility experiments (RQ5) are pursued. PHEME provides temporally ordered tweet threads per rumor event. Its veracity labels and event structure are suitable for studying how early vs. late signals affect credibility assessment. Use only after primary experiments (RQ1, RQ3, RQ4) are complete.

---

### Recommendation 5 — Custom Dataset Decision

**A fully custom dataset is NOT recommended for a B.Tech NTCC.**

A custom dataset would require:
- Designing an annotation scheme
- Recruiting annotators
- Running annotation campaigns
- Inter-annotator agreement analysis
- Dataset release and documentation

This is a 3–6 month task independent of the main research. The combination of FakeNewsNet (as label source) + external evidence retrieval achieves the multi-source structure needed without full custom annotation, and is more defensible scientifically because it uses expert-labeled ground truth.

**The only case where a small custom collection is justified**: A targeted collection of 100–200 PolitiFact claim pairs with manually verified article provenance labels (independent vs. syndicated), to serve as a ground truth test set for the independence proxy. This is small enough to be feasible (~8–16 hours of annotation at 5 minutes per pair) and would directly evaluate whether the heuristic proxy produces accurate independence scores.

---

## Practical Implementation Path

Based on this audit, the recommended experimental path is:

```
Step 1: Download FakeNewsNet PolitiFact CSVs from GitHub
         → Get ~1,054 records with (id, url, title, tweet_ids, label)

Step 2: Scrape accessible anchor article URLs
         → Expected yield: 200–600 articles with full text
         → Record: text, publish_date (where available), outlet (from URL)

Step 3: For each accessible claim, retrieve related news articles
         → Query: News API / GDELT / Wayback CDX using claim title + entities
         → Target: 5–10 related articles per claim
         → Record: text, publish_date, outlet/source URL

Step 4: Run independence proxy on each (anchor, related_article) pair
         → SBERT cosine similarity + publication time delta + outlet check
         → Classify: Independent vs. Likely-Derived

Step 5: Run credibility estimation experiments
         → Baseline: Single-article RoBERTa classifier
         → Ablation 1: Naive multi-source fusion (all articles equal weight)
         → Ablation 2: Contradiction-aware fusion (NLI cross-article)
         → Main system: Independence-weighted fusion (proxy from Step 4)

Step 6: Validate independence proxy on Emergent dataset
         → Native multi-source structure provides a cleaner test environment

Step 7: Report on LIAR as single-sentence lower bound
```

This path is implementable within a B.Tech NTCC timeline if Steps 1–3 (data collection) are completed first as a prerequisite before any model training begins.
