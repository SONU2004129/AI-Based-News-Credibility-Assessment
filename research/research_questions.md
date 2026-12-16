# Research Questions

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Status**: Initial formulation — derived from literature review and gap analysis
>
> **Date**: 2026-08-22
>
> **Important**: These questions are NOT finalized. They should be revised after:
> (1) deeper literature review, (2) dataset selection, and (3) researcher review.
>
> Research questions must be SPECIFIC, MEASURABLE, and ANSWERABLE through experiments.

---

## Classification

Each RQ is classified as:
- **Primary**: Core research contribution
- **Secondary**: Supporting investigation
- **Exploratory**: To be investigated but may not reach the paper

And labeled with the gap it addresses from `research/research_gap.md`.

---

## Primary Research Questions

---

### RQ1 — Multi-Source vs Single-Source Evidence

**Question**:
> Does incorporating evidence from multiple retrieved news sources improve credibility estimation accuracy compared to a single-article NLP classifier?

**Motivation**:
Existing work shows that single-article classification (e.g., on LIAR dataset) achieves limited accuracy because a single article does not contain all relevant evidence. Multi-source fusion methods (EMIF, CORE-FACT) show improvement, but direct ablation studies comparing single vs multi-source evidence on the same task are needed. **[Existing Research: thorne2018fever, dong2024emif, xu2022get]**

**Gap Addressed**: GAP-002, GAP-003

**Hypothesis**: Multi-source evidence retrieval and fusion will outperform single-article classification on credibility estimation tasks.

**Measurable Outcome**: Comparison of accuracy / F1 / calibration metrics between:
- Baseline: Single-article transformer classifier
- Proposed: Multi-source evidence fusion system

**Dataset**: LIAR, FakeNewsNet, or a constructed multi-source subset

**Classification**: Primary

---

### RQ2 — Source Independence Detection

**Question**:
> Can NLP methods detect whether multiple news articles covering the same claim are independently reported, or whether some are derived from a common original source?

**Motivation**:
ArbGraph [niu2026arbgraph] and GET [xu2022get] acknowledge that redundant sources inflate apparent corroboration. However, neither explicitly classifies whether redundancy arises from source copying vs independent reporting. **[Existing Research: xu2022get, niu2026arbgraph]**

**Gap Addressed**: GAP-001

**Hypothesis**: NLP-based methods (e.g., citation detection, content similarity with temporal ordering, or link analysis) can classify article pairs as: (a) independent reports of the same event, or (b) one derived from the other.

**Measurable Outcome**: Precision/recall of source dependency classification on a labeled test set. (Requires construction of a labeled dataset of article pairs with known derivation relationships.)

**Dataset**: Custom-constructed from news archives (e.g., tracking which outlets syndicate/copy which sources). **Note: Dataset construction is a research contribution in itself.**

**Classification**: Primary — **Most novel and highest-risk component**

---

### RQ3 — Source Independence as a Credibility Signal

**Question**:
> Does incorporating source independence detection as a weighting factor improve credibility estimation accuracy compared to naive multi-source aggregation?

**Motivation**:
If RQ2 is addressable, then the logical next question is whether incorporating this information improves credibility estimation. This is the connection between the source independence component and the credibility output.

**Gap Addressed**: GAP-001, GAP-003

**Hypothesis**: A credibility estimation system that weights evidence by source independence will outperform one that treats all corroborating sources as equally independent.

**Measurable Outcome**: Ablation: multi-source system with independence weighting vs without.

**Dataset**: Same as RQ1 (requires RQ2 to be addressed first)

**Classification**: Primary — dependent on RQ2

---

### RQ4 — Contradiction Detection as a Credibility Signal

**Question**:
> Does detecting contradictions between news sources about the same event improve credibility estimation, and does it identify cases where a single binary classifier would assign high confidence incorrectly?

**Motivation**:
Contradiction detection has been studied (CONFACT [ge2025confact], ArbGraph [niu2026arbgraph]) but primarily in the context of RAG systems and fact verification, not news credibility estimation as a continuous output.

**Gap Addressed**: GAP-002, Temporal aspect of GAP-004

**Hypothesis**: News items where multiple sources contradict each other should receive lower credibility scores and higher uncertainty, even when a majority of sources agree.

**Measurable Outcome**: Whether contradiction-aware systems assign lower credibility and higher uncertainty to contested claims compared to uncontested claims.

**Dataset**: LIAR (6-class labels allow identification of contested vs clear-cut claims), FakeNewsNet

**Classification**: Primary

---

## Secondary Research Questions

---

### RQ5 — Temporal Credibility Updating

**Question**:
> Does tracking the temporal evolution of news coverage (early reports, corrections, official statements) improve credibility estimation compared to time-agnostic analysis?

**Motivation**:
PHEME [zubiaga2016pheme] and MOMENTA [abdollahinejad2026momenta] demonstrate temporal patterns in misinformation. However, temporal *credibility updating* — revising a credibility score as new evidence arrives — is less studied.

**Gap Addressed**: GAP-004

**Hypothesis**: Incorporating temporal ordering of sources (early vs late reports, presence/absence of corrections) will improve credibility estimation for evolving news stories.

**Dataset**: PHEME (temporal rumor threads), potentially time-stamped FakeNewsNet data

**Classification**: Secondary — investigate if time permits

---

### RQ6 — Evidence Summarization for Explainability

**Question**:
> Can multi-document summarization of retrieved evidence provide useful, non-hallucinating explanations for credibility assessments?

**Motivation**:
Belém et al. (2025) [belem2025hallucination] found up to 75% hallucination rates in LLM-based MDS. XAI studies [xai2023modest] find modest effects from model-level explanations. Evidence-based summaries may offer a better alternative, but must be evaluated for faithfulness.

**Gap Addressed**: GAP-005

**Hypothesis**: Evidence summaries that explicitly cite their source documents (with faithfulness constraints) will be rated as more useful and trustworthy than model-level XAI explanations (attention/SHAP) for credibility assessment.

**Measurable Outcome**: Human evaluation of summary faithfulness + utility for credibility understanding.

**Classification**: Secondary

---

### RQ7 — Social Media Comments as Weak Evidence

**Question**:
> Do social media comments provide useful supplementary evidence for credibility estimation, beyond what article-level analysis provides?

**Motivation**:
Stance detection from comments (RumourEval [derczynski2017rumoureval], CREDBANK [mitra2015credbank]) has been studied. The key question for our system is whether this adds independent value once multi-source article-level analysis is available.

**Gap Addressed**: Supporting question for overall architecture

**Hypothesis**: Social media stances (support/deny/query) provide marginal but statistically significant improvement when used as a supplementary signal alongside multi-source article evidence.

**Classification**: Secondary — subject to dataset availability (FakeNewsNet has social data)

---

## Relationship Between Research Questions

```
RQ1 (Multi-source vs single-source)
    ↓ [if confirmed useful]
RQ2 (Source independence detection)
    ↓ [if feasible]
RQ3 (Independence as credibility signal)
    ↓
RQ4 (Contradiction detection)     ←→ RQ5 (Temporal)
    ↓
Overall Credibility Estimation System
    ↓
RQ6 (Explanation quality)         RQ7 (Social signals)
```

---

## Research Questions That Must Be Resolved Before Algorithm Design

Before finalizing the algorithm, the following must be determined from experiments or literature:

1. **What dataset is available and suitable?** (See `research/datasets/` for analysis)
2. **Is RQ2 (source independence detection) feasible with available data?** This is the highest-risk component.
3. **What is the most appropriate baseline?** (Single-article BERT classifier? FEVER pipeline? EMIF?)
4. **What evaluation metric is most appropriate for credibility estimation?** (Accuracy? F1? MAE? Calibration? RMSE?)

---

*These questions will be refined as the literature review is extended and experimental feasibility is assessed.*
