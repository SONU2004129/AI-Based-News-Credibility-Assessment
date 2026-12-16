# Dataset Analysis for AI-Based News Credibility Assessment

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Date**: 2026-08-22
>
> **Purpose**: Evaluate which existing datasets are suitable for our specific research needs.
>
> **Our Research Requirement**: A dataset that supports multi-source evidence fusion and credibility *estimation* (not just binary classification). Ideally it should contain: claims, multiple related articles, source metadata, publication dates.

---

## Evaluation Criteria

For each dataset, we assess:

| Criterion | Weight | Notes |
|---|---|---|
| Has claim-level labels | Required | Must have veracity/credibility labels |
| Has multi-source articles | High | Are there related articles per claim? |
| Has source metadata | High | Publication date, outlet name |
| Has social media data | Medium | Useful for social signal experiments |
| Supports nuanced labels | Medium | Not just binary true/false |
| Open access | Required | Must be accessible without paywall |
| Scale | Medium | Large enough for ML training |
| Covers real events | Medium | Ecologically valid claims |

---

## Dataset Assessments

---

### DS-001 — LIAR

**Citation**: [wang2017liar]
**Availability**: Open access — https://aclanthology.org/P17-2067/
**License**: Available via PolitiFact (scraped data)

| Criterion | Assessment | Notes |
|---|---|---|
| Claim-level labels | ✅ Yes | 6-class veracity |
| Multi-source articles | ❌ No | Single claim statements only |
| Source metadata | ✅ Partial | Speaker, party, state, venue, history |
| Social media data | ❌ No | |
| Nuanced labels | ✅ Yes | 6 levels (pants-fire to true) |
| Open access | ✅ Yes | |
| Scale | ✅ 12.8K claims | Adequate for baseline |
| Covers real events | ✅ Yes | PolitiFact-verified |

**Suitability for Our Research**:
- ✅ Excellent for **baseline experiments** (single-article classification, RQ1 baseline)
- ❌ Does NOT support multi-source evidence fusion experiments (no related articles)
- ❌ Cannot directly test RQ2 (source independence) or RQ3 (independence weighting)
- **Verdict**: Suitable for baseline only. Primary experiments require augmentation or a different dataset.

---

### DS-002 — FEVER

**Citation**: [thorne2018fever]
**Availability**: Open access — https://aclanthology.org/N18-1074/ + https://fever.ai/
**License**: CC-BY-SA (Wikipedia-derived)

| Criterion | Assessment | Notes |
|---|---|---|
| Claim-level labels | ✅ Yes | SUPPORTS / REFUTES / NEI |
| Multi-source articles | ✅ Partial | Wikipedia evidence sentences |
| Source metadata | ❌ Limited | All evidence from Wikipedia only |
| Social media data | ❌ No | |
| Nuanced labels | ❌ Limited | 3-class + confidence |
| Open access | ✅ Yes | |
| Scale | ✅ 185K claims | Very large |
| Covers real events | ❌ Partial | Wikipedia-based, not real news events |

**Suitability for Our Research**:
- ✅ Excellent for **evidence retrieval and NLI experiments** (standard fact-checking pipeline)
- ❌ Evidence is from a single source (Wikipedia) — cannot test source independence
- ❌ Not news articles — ecological validity issue for news credibility research
- **Verdict**: Useful for claim verification component testing only. Not appropriate as primary dataset.

---

### DS-003 — FakeNewsNet (PolitiFact + GossipCop)

**Citation**: [shu2020fakenewsnet]
**Availability**: GitHub — https://github.com/KaiDMML/FakeNewsNet
**License**: Research use (data scraped from PolitiFact, GossipCop, Twitter)

| Criterion | Assessment | Notes |
|---|---|---|
| Claim-level labels | ✅ Yes | Binary (fake/real) |
| Multi-source articles | ✅ Partial | Multiple news articles per claim possible |
| Source metadata | ✅ Yes | Publication dates, news outlet info |
| Social media data | ✅ Yes (partial) | Twitter engagement (some data unavailable post-API) |
| Nuanced labels | ❌ Binary only | |
| Open access | ✅ Yes (research) | |
| Scale | ✅ ~23K articles | |
| Covers real events | ✅ Yes | |

**Suitability for Our Research**:
- ✅ **Best available option** for multi-source credibility experiments
- ✅ Has multiple news articles per claim (can study source diversity)
- ✅ Has publication dates (can study temporal ordering)
- ✅ Social data available for some claims (social signal experiments)
- ⚠️ Twitter data may be incomplete due to API restrictions
- ⚠️ Binary labels limit credibility estimation experiments
- **Verdict**: **Primary dataset candidate** for RQ1, RQ3, RQ4, RQ7. Requires augmentation for source provenance information.

---

### DS-004 — MultiFC

**Citation**: [augenstein2019multifc]
**Availability**: Available from authors — https://copenlu.github.io/publication/19_emnlp_augenstein/
**License**: Research use

| Criterion | Assessment | Notes |
|---|---|---|
| Claim-level labels | ✅ Yes | Multi-class from 26 sites |
| Multi-source articles | ❌ No | Single claim per fact-check site |
| Source metadata | ✅ Partial | Fact-checking site name |
| Social media data | ❌ No | |
| Nuanced labels | ✅ Yes | Multi-class |
| Open access | ✅ Yes | |
| Scale | ✅ 34.9K claims | |
| Covers real events | ✅ Yes | |

**Suitability for Our Research**:
- ✅ Multi-class labels useful for nuanced credibility modeling
- ❌ No related articles per claim — cannot test multi-source hypothesis
- **Verdict**: Useful for credibility estimation experiments (due to multi-class labels). Not suitable for source independence experiments.

---

### DS-005 — PHEME

**Citation**: [zubiaga2016pheme]
**Availability**: Available — https://figshare.com/articles/PHEME_rumour_scheme_dataset/2081895
**License**: CC-BY 4.0

| Criterion | Assessment | Notes |
|---|---|---|
| Claim-level labels | ✅ Yes | Veracity + stance |
| Multi-source articles | ✅ Yes | Conversational threads (multiple users) |
| Source metadata | ✅ Yes | Timestamps |
| Social media data | ✅ Yes | Twitter |
| Nuanced labels | ✅ Partial | True/False/Unverified |
| Open access | ✅ Yes | CC-BY |
| Scale | ❌ Small | Limited number of events |
| Covers real events | ✅ Yes | Breaking news events |

**Suitability for Our Research**:
- ✅ Temporal data available — best dataset for RQ5 (temporal credibility updating)
- ✅ Multiple perspectives per claim (conversational threads)
- ❌ Small scale; Twitter-only (social media context, not news article context)
- **Verdict**: Best for **RQ5 temporal analysis**. Secondary dataset.

---

### DS-006 — RumourEval 2017

**Citation**: [derczynski2017rumoureval]
**Availability**: https://alt.qcri.org/semeval2017/task8/
**License**: Research use

**Suitability**: Similar to PHEME. Best for stance detection experiments (RQ7). Small scale. Secondary use.

---

### DS-007 — CREDBANK

**Citation**: [mitra2015credbank]
**Availability**: GitHub — https://github.com/compsocial/CREDBANK-data
**License**: Research use

**Suitability**: Social media credibility ratings. Relevant for RQ7 (social signal experiments). Not directly suitable for news article-level credibility estimation.

---

## Dataset Recommendation

Based on this analysis, the recommended dataset strategy is:

### Primary Dataset
**FakeNewsNet (PolitiFact subset)**

Rationale:
- Multi-source: Multiple news articles are available per claim
- Contains publication dates for temporal ordering
- Social media engagement data available
- Research-accessible

Limitation to address:
- Binary labels only → may need to use confidence/evidence count as proxy for nuanced credibility
- Source provenance (which outlet cited which) is NOT included → this would need to be constructed

### Baseline Experiments
**LIAR**

Rationale: Standard benchmark for single-article classification baseline. Allows comparison with published baselines.

### Temporal Experiments
**PHEME**

Rationale: Contains temporally annotated rumor threads with veracity labels.

---

## Custom Dataset Consideration

> [!IMPORTANT]
> To properly test **RQ2 (source independence detection)**, a labeled dataset of article pairs with known provenance relationships (i.e., "Article B republished/paraphrased Article A") does not appear to exist in the standard NLP literature.
>
> Options:
> 1. **Construct a small labeled dataset**: Manually identify pairs of articles where one is a clear reprint/paraphrase of another (e.g., via news wire services like AP/Reuters)
> 2. **Use heuristic labels**: Pairs of articles published within a short time window with high semantic similarity and a known syndication relationship
> 3. **Reduce scope**: Focus on the downstream credibility estimation question and use evidence redundancy detection (as in GET [xu2022get]) as a proxy for independence detection
>
> **This is a key feasibility question that must be decided before algorithm design proceeds.**

---

## Dataset Recommendation Summary

| Research Question | Recommended Dataset | Status |
|---|---|---|
| RQ1 (Multi-source vs single) | FakeNewsNet | Available |
| RQ2 (Source independence) | Custom construction required | At risk |
| RQ3 (Independence weighting) | FakeNewsNet + custom | Dependent on RQ2 |
| RQ4 (Contradiction detection) | FakeNewsNet / LIAR | Available |
| RQ5 (Temporal) | PHEME | Available (small scale) |
| RQ6 (Evidence summarization) | FakeNewsNet (article clusters) | Available |
| RQ7 (Social signals) | FakeNewsNet (social data) | Available (partial) |
| Baseline | LIAR | Available |

---

*This analysis should be updated after accessing and inspecting the actual datasets.*
