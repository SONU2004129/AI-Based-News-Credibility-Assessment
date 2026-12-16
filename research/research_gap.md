# Research Gap Analysis

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Status**: Initial gap analysis based on literature review — subject to revision
>
> **Date**: 2026-08-22
>
> **Methodology**: Each gap is supported by specific literature. Gap confidence is rated as Strong / Moderate / Weak / Not Supported based on evidence found.
>
> **Important**: This document does NOT simply claim "no one has done this before." Each gap is an evidence-backed argument.

---

## Preamble: What the Literature Already Shows

Before identifying gaps, the honest starting point is what existing research already achieves:

### What Exists

| Capability | Representative Work |
|---|---|
| Binary fake/real news classification | [oshikawa2020survey], [wang2017liar] |
| Evidence-based claim verification (FEVER pipeline) | [thorne2018fever], [thorne2018survey] |
| Multi-source evidence fusion | [dong2024emif], [gong2024wkgfc] |
| Evidence redundancy reduction in GNNs | [xu2022get] |
| Conflict detection in retrieved evidence | [ge2025confact], [niu2026arbgraph] |
| News event clustering | [ustory2023], [jiang2021tdt] |
| Temporal misinformation modeling | [abdollahinejad2026momenta], [mousavi2025ecatch] |
| Social media stance detection | [derczynski2017rumoureval], [hardalov2022stance] |
| XAI for fake news detection | [siwek2026xai], [athira2022xai] |
| Probabilistic credibility output (social science validation) | [guilbeault2020probabilistic] |
| Hindi/Indic misinformation datasets | [bansal2024mmcfnd], [sharma2023hinfakenews] |
| Multi-document summarization benchmarks | [fabbri2019multinews] |
| LLM hallucination in summarization | [belem2025hallucination] |
| LLM-based credibility assessment | [neves2026credibility] |

---

## Gap Analysis

### GAP-001: Source Provenance Modeling for Credibility Estimation

#### Existing Capability
**[ER]** Multi-source evidence fusion methods exist (e.g., EMIF [dong2024emif], WKGFC [gong2024wkgfc], CORE-FACT [algawiaz2026corefact]). These systems retrieve multiple documents as evidence and combine them to make a verification decision.

**[ER]** Evidence redundancy reduction is addressed at the representation level by graph-based methods such as GET [xu2022get], which learns to reduce redundant information in evidence sets using graph structure learning. Conflict-aware evidence arbitration (ArbGraph [niu2026arbgraph]) explicitly models the problem of false corroboration.

#### Limitation
**[ER]** While GET [xu2022get] reduces redundancy and ArbGraph [niu2026arbgraph] models false corroboration, neither system explicitly traces *why* documents are redundant. Specifically: neither determines whether Document B is redundant because it was derived from Document A (copying/republishing) versus being independently generated but covering the same event.

This distinction matters because:
- If Source B copied from Source A, they provide exactly one independent data point, not two.
- If Sources A and B independently investigated and reported the same finding, they provide two independent corroborating signals.
- A credibility system that treats these identically will systematically overestimate credibility in copied-source scenarios.

#### Evidence from Literature
- [xu2022get]: Addresses redundancy via graph structure learning, but the redundancy detection is implicit (learned representations), not explicit provenance tracing.
- [niu2026arbgraph]: Identifies "illusion of corroboration" as a problem and proposes graph-based arbitration, but approaches it from a content similarity perspective rather than source provenance.
- [dong2024emif]: Multi-source fusion with co-attention; does not model source relationships.
- No paper found that explicitly models news source provenance (which outlet cited which outlet) for credibility estimation purposes.

#### Potential Gap
Explicit source provenance modeling — detecting whether one news source derived its claim from another — as a signal for credibility estimation appears to be underexplored at the article/outlet level, particularly in the context of news credibility scoring.

#### Proposed Direction
Investigate whether NLP-based source relationship detection (identifying citing/republishing relationships between news articles) can improve credibility estimation accuracy by down-weighting non-independent source repetitions.

#### Novelty Confidence: **Moderate**

*Rationale*: The problem is recognized (ArbGraph, GET acknowledge redundancy). However, explicit provenance tracing at the news article level for credibility estimation is not demonstrated in the papers found. Confidence is Moderate rather than Strong because additional literature search may reveal work in information science, citation analysis, or journalism studies that addresses this. **The researcher should validate this gap with deeper domain-specific searches before claiming novelty.**

---

### GAP-002: Credibility Estimation vs Binary Classification

#### Existing Capability
**[ER]** The dominant paradigm in fake news detection is binary or multi-class classification (fake/real, or 6-class as in LIAR [wang2017liar]). Even state-of-the-art systems (e.g., EMIF [dong2024emif], CORE-FACT [algawiaz2026corefact]) produce a veracity label or classification score.

#### Limitation
**[ER]** Binary and multi-class classification approaches force a discrete output that does not represent uncertainty, partial credibility, or the state of available evidence. Real news credibility is often ambiguous:
- Early reports may be partially correct.
- Multiple credible sources may genuinely disagree.
- Evidence may be insufficient to reach a strong conclusion.

**[ER]** Guilbeault et al. (2020) [guilbeault2020probabilistic] empirically demonstrated that probabilistic outputs (e.g., "70% likely false") improve collective human judgment and reduce polarization compared to binary labels. This validates the motivation for credibility estimation rather than classification.

**[ER]** However, most current systems still output classification labels rather than calibrated probabilistic credibility estimates with uncertainty quantification.

#### Potential Gap
Combining multi-source evidence fusion with calibrated probabilistic credibility estimation (rather than classification) with explicit uncertainty quantification, particularly for cases where evidence is conflicting or insufficient.

#### Proposed Direction
Design a credibility estimation module that produces a continuous credibility score with an associated confidence/uncertainty interval, derived from the quality and independence of the available evidence.

#### Novelty Confidence: **Moderate**

*Rationale*: Probabilistic outputs are discussed in the literature (PCGR [yang2026pcgr], Guilbeault [guilbeault2020probabilistic]), but combining these with multi-source independent-corroboration-aware fusion is not yet demonstrated. The direction is motivated but needs confirmation that no existing system does this combination.

---

### GAP-003: Integration of Source Independence Detection with Credibility Scoring

#### Existing Capability
**[ER]** Information cascade and diffusion models (e.g., MOMENTA [abdollahinejad2026momenta], DyDiff-VAE [wang2021dydiff], CasTemp [peng2025castemp]) model how information propagates through social networks, but focus on predicting future spread rather than assessing source independence for credibility purposes.

**[ER]** Echo chamber research demonstrates the problem of information copying at the macro level [echo2023survey], but without connecting this to article-level credibility estimation.

**[ER]** News clustering methods (USTORY [ustory2023], TDT [jiang2021tdt]) can group articles covering the same event, which is a prerequisite for source comparison, but do not proceed to assess whether grouped sources are independent.

#### Limitation
**[ER]** No system found integrates all three of: (1) grouping articles by event, (2) assessing source independence within the group, and (3) incorporating source independence as a weighting factor in credibility scoring. These are treated as separate research problems.

#### Potential Gap
A pipeline that connects news clustering → source relationship analysis → independence-weighted credibility scoring represents a combination that appears unstudied as an integrated system.

#### Proposed Direction
Design and evaluate an integrated pipeline: claim understanding → related article retrieval → event clustering → source independence analysis → evidence-weighted credibility estimation.

#### Novelty Confidence: **Moderate**

*Rationale*: Individual components exist in isolation. The integration is not demonstrated. However, system integration papers may exist in adjacent literature not yet found. This is designated as a hypothesis, not a confirmed gap.

---

### GAP-004: Temporal Evidence Evolution in Credibility Assessment

#### Existing Capability
**[ER]** Temporal misinformation modeling exists: MOMENTA [abdollahinejad2026momenta] and E-CaTCH [mousavi2025ecatch] model temporal patterns of information spread. PHEME [zubiaga2016pheme] provides temporally annotated rumor threads.

#### Limitation
**[ER]** Temporal modeling in the literature focuses on detecting *when* misinformation spreads (early detection) rather than tracking *how the credibility of a claim changes* as new evidence arrives and corrections are made.

Specifically, a credibility system should recognize that:
- An uncorrected claim at T+2h may have lower credibility than the same claim at T+48h with an official correction.
- An initial report may be partially wrong and be corrected later.

This temporal *credibility updating* perspective is distinct from early detection.

#### Potential Gap
Modeling credibility as a time-varying quantity that updates as new evidence arrives, official statements are released, or initial reports are corrected.

#### Novelty Confidence: **Moderate**

*Rationale*: The direction is conceptually distinct from current temporal misinformation detection but requires confirmation. Related work may exist in Bayesian sequential updating literature for NLP.

---

### GAP-005: Evidence-Based Explanations vs Model-Level XAI

#### Existing Capability
**[ER]** XAI for fake news detection using SHAP, LIME, and attention has been studied ([siwek2026xai], [athira2022xai]). These generate model-level explanations (which words/features the model attended to).

#### Limitation
**[ER]** Pangakis et al. (2023) [xai2023modest] found that model-level XAI explanations have surprisingly modest effects on user behavior in fact-checking contexts. Buçinca et al. (2024) [fooled2024] found incorrect explanations can mislead users.

An alternative to model-level XAI is evidence-based explanation: presenting users with the actual supporting and conflicting evidence sources, rather than saliency maps or SHAP values.

#### Potential Gap
Systematic comparison of model-level XAI vs evidence-based explanations (listing supporting/conflicting sources with brief summaries) for credibility assessment, evaluated by user comprehension and trust.

#### Novelty Confidence: **Weak**

*Rationale*: This is a design choice, not a deeply technical gap. The comparison may already exist in related literature. Designated as a supporting design consideration rather than a primary research contribution.

---

### GAP-006: Multi-Lingual/Indic Credibility Assessment (Secondary Gap)

#### Existing Capability
**[ER]** Multiple Hindi and Indic language fake news datasets exist (HinFakeNews [sharma2023hinfakenews], MMIFND [bansal2024mmcfnd], FactDRIL [singhal2021factdril]). Methods for code-mixed Hindi-English fake news detection exist ([bhaskar2024dualtask]).

**[ER]** WhatsApp-specific misinformation in India has been studied ([kazemi2022tiplines], [shahi2025tiplines]).

#### Limitation
**[ER]** Multi-source credibility assessment (not just binary classification) for Indian-language content is not found in the literature. Most Indian misinformation research focuses on classification rather than evidence-based credibility estimation.

#### Status for Our Project
Designated as **future work** per researcher instruction. Not part of the core proposed system at this stage. The literature documents the gap for future reference.

#### Novelty Confidence: **Strong** (for the Indian-language credibility estimation direction, if pursued)

---

## Summary of Gaps

| Gap ID | Description | Novelty Confidence | Status for Our Project |
|---|---|---|---|
| GAP-001 | Source provenance modeling for credibility | Moderate | **Primary hypothesis to investigate** |
| GAP-002 | Credibility estimation vs binary classification | Moderate | **Core design decision** |
| GAP-003 | Integrated pipeline: clustering → independence → credibility | Moderate | **Proposed system architecture** |
| GAP-004 | Temporal credibility updating | Moderate | **Research question to investigate** |
| GAP-005 | Evidence-based vs model-level explanations | Weak | **Supporting design consideration** |
| GAP-006 | Indic multi-source credibility | Strong | **Future work** |

---

## Important Caveats

> [!WARNING]
> These gaps are hypotheses based on the papers found in this initial literature search. Before claiming any of these as novel contributions in the final paper, a deeper search of: (1) information science literature, (2) journalism studies, (3) computational social science, and (4) database/data provenance research should be conducted. These fields may contain solutions that do not appear in NLP conference proceedings.

> [!NOTE]
> The most defensible primary research hypothesis for a B.Tech NTCC is **GAP-001 + GAP-002 combined**: designing and evaluating a system that combines source-independence-aware evidence fusion with probabilistic credibility estimation, compared against a baseline binary classifier. This is tractable, well-motivated by literature, and testable with existing datasets (LIAR, FakeNewsNet, or custom augmentation).

---

*See `research/research_questions.md` for research questions derived from this gap analysis.*
