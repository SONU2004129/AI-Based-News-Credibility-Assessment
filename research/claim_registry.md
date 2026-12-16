# Claim Registry

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Purpose**: Every important factual claim in the project, classified by type and backed by a source.
>
> **Classification**:
> - **[ER]** Existing Research — verified from literature
> - **[OP]** Our Proposal — our design decision
> - **[HY]** Hypothesis — untested; to be investigated
> - **[EX]** Experimental Result — from our own experiments
>
> **Date**: 2026-08-22

---

## CR-001

**Claim**: Binary fake/real news classification is the dominant approach in misinformation detection research.

**Type**: [ER] Existing Research

**Source**: Oshikawa et al. (2020) [oshikawa2020survey]; Wang (2017) [wang2017liar]

**Location**: Survey abstract and LIAR paper abstract; confirmed via ACL Anthology

**Notes**: Multiple survey papers confirm this is the standard formulation in the field.

---

## CR-002

**Claim**: The LIAR dataset (Wang 2017) contains 12,836 human-labeled statements from PolitiFact with 6-class veracity labels.

**Type**: [ER] Existing Research

**Source**: Wang, William Yang (2017). "LIAR: A Benchmark Dataset for Fake News Detection." ACL. https://aclanthology.org/P17-2067/

**Location**: Paper abstract and ACL Anthology page

**Notes**: Verified via ACL Anthology page.

---

## CR-003

**Claim**: FEVER (Thorne et al. 2018) contains 185,445 claims derived from Wikipedia sentences, labeled as SUPPORTS / REFUTES / NOT ENOUGH INFO.

**Type**: [ER] Existing Research

**Source**: Thorne, James et al. (2018). "FEVER: A Large-Scale Dataset for Fact Extraction and VERification." NAACL. https://aclanthology.org/N18-1074/

**Location**: Paper abstract and ACL Anthology page

**Notes**: Verified via ACL Anthology page.

---

## CR-004

**Claim**: Evidence retrieval is a critical bottleneck in automated fact-checking, and the quality of retrieved evidence directly affects verification accuracy.

**Type**: [ER] Existing Research

**Source**: Thorne and Vlachos (2018) [thorne2018survey]; Akhtar et al. (2026) [akhtar2026ev2r]

**Notes**: The FEVER pipeline's success or failure depends heavily on the evidence retrieval step. Akhtar et al. (2026) introduced a new metric specifically to better evaluate this.

---

## CR-005

**Claim**: Information redundancy in retrieved evidence can mislead veracity prediction — when multiple documents report the same claim from a common source, naive aggregation overestimates corroboration.

**Type**: [ER] Existing Research

**Source**: Xu et al. (2022) [xu2022get]; Niu et al. (2026) [niu2026arbgraph]

**Location**: GET paper abstract (notes redundancy problem); ArbGraph paper abstract

**Notes**: Both papers identify this as a problem. GET addresses it implicitly via graph learning; ArbGraph addresses it explicitly via arbitration.

---

## CR-006

**Claim**: Probabilistic (continuous) credibility outputs improve collective human judgment and reduce polarization compared to binary labels.

**Type**: [ER] Existing Research

**Source**: Guilbeault et al. (2020) [guilbeault2020probabilistic]

**Notes**: Empirical study from social science perspective. Validates the design choice of probabilistic output.

---

## CR-007

**Claim**: LLMs can hallucinate up to 75% of content in multi-document summarization tasks.

**Type**: [ER] Existing Research

**Source**: Belém et al. (2025) [belem2025hallucination]. "From Single to Multi: How LLMs Hallucinate in Multi-Document Summarization." NAACL 2025 Findings.

**Notes**: This figure comes from the paper's abstract/title — full text not accessed. The specific "75%" figure should be verified against the actual paper before using in our paper. Marked as requiring full-text verification.

**VERIFICATION REQUIRED**: Yes — access full paper before citing this specific statistic.

---

## CR-008

**Claim**: XAI explanations in fact-checking have surprisingly modest effects on user agreement and intent to share, with high variability in user preferences.

**Type**: [ER] Existing Research

**Source**: (Authors via arXiv:2308.03372) "XAI in Automated Fact-Checking? The Benefits Are Modest." 2023.

**Notes**: Abstract-level inference. Full text not accessed. The claim is supported by the paper title/abstract description.

**VERIFICATION REQUIRED**: Yes — access full paper before citing specific findings.

---

## CR-009

**Claim**: Our system should output an evidence-based credibility estimate rather than a binary True/False verdict.

**Type**: [OP] Our Proposal

**Source**: Researcher instruction (Project philosophy); supported by [guilbeault2020probabilistic] which validates the utility of probabilistic outputs.

**Notes**: This is a design decision, not an experimental result.

---

## CR-010

**Claim**: Determining whether multiple news sources independently corroborate a claim, or whether they simply copy from a common source, is a key unresolved challenge for multi-source credibility assessment.

**Type**: [HY] Hypothesis

**Source**: Motivated by [xu2022get] (redundancy problem), [niu2026arbgraph] (false corroboration problem). No paper found that explicitly addresses news article-level provenance for credibility purposes.

**Notes**: This is a hypothesis about a research gap. Must be confirmed through deeper literature search before claiming as a gap in the paper.

---

## CR-011

**Claim**: WhatsApp is a primary vector for misinformation in India, creating unique research challenges due to end-to-end encryption.

**Type**: [ER] Existing Research

**Source**: Kazemi et al. (2022) [kazemi2022tiplines]; Shahi and Hale (2025) [shahi2025tiplines]

**Notes**: Both papers study WhatsApp misinformation in India. Verified via search results.

---

## CR-012

**Claim**: Stance detection (support/deny/query/comment) on social media comments has been formalized as a task by RumourEval.

**Type**: [ER] Existing Research

**Source**: Derczynski et al. (2017) [derczynski2017rumoureval]. SemEval-2017 Task 8. https://aclanthology.org/S17-2006/

**Notes**: Verified via ACL Anthology.

---

## CR-013

**Claim**: Hindi fake news detection datasets exist, including HinFakeNews (~33,300 articles) and MMIFND (28,085 instances covering 7 Indic languages).

**Type**: [ER] Existing Research

**Source**: HinFakeNews: Sharma and Arya (2023) [sharma2023hinfakenews]; MMIFND: Bansal et al. (2024) [bansal2024mmcfnd]

**Notes**: Both confirmed via search. HinFakeNews paper details (journal) need verification. MMIFND paper on arXiv (arXiv:2410.10407) confirmed.

---

## CR-014

**Claim**: The proposed system is NOT intended to label news as definitively true or false, but to estimate credibility based on available evidence.

**Type**: [OP] Our Proposal

**Source**: Researcher instruction (Core Research Philosophy)

**Notes**: This is the fundamental design philosophy of the project, not derived from literature.

---

## CR-015

**Claim**: The PHEME dataset provides temporally annotated Twitter conversation threads about rumors during real breaking news events.

**Type**: [ER] Existing Research

**Source**: Zubiaga et al. (2016) [zubiaga2016pheme]. PLOS ONE. https://doi.org/10.1371/journal.pone.0150989

**Notes**: Verified via DOI.

---

## CR-016

**Claim**: No paper found that explicitly models news article provenance (which outlet copied from which) as a feature for credibility scoring.

**Type**: [HY] Hypothesis (about the state of the field)

**Source**: Literature search conducted 2026-08-22. Search covered arXiv, ACL Anthology, Semantic Scholar.

**Notes**: This is a claim about what was NOT found. It requires deeper verification. "Not found in our search" does not equal "does not exist." Further searches in information science, computational journalism, and media studies literature required.

**VERIFICATION REQUIRED**: Yes — search additional venues before treating this as a confirmed gap.

---

## CR-017

**Claim**: The Multi-News dataset (Fabbri et al. 2019) is a large-scale multi-document news summarization benchmark from newser.com.

**Type**: [ER] Existing Research

**Source**: Fabbri et al. (2019) [fabbri2019multinews]. ACL 2019. https://arxiv.org/abs/1906.01749

**Notes**: Verified via arXiv page.

---

## CR-018

**Claim**: The FakeNewsNet repository combines news content with social engagement data from PolitiFact and GossipCop, providing spatiotemporal information.

**Type**: [ER] Existing Research

**Source**: Shu et al. (2020) [shu2020fakenewsnet]. Big Data. https://doi.org/10.1089/big.2020.0062

**Notes**: Verified via DOI.

---

## CR-019

**Claim**: No experimental results exist yet for the proposed AI-Based News Credibility Assessment system.

**Type**: [EX] (No experimental results) — Explicitly noted as: Not Yet Evaluated

**Source**: N/A — This is the current project status.

**Notes**: All experiment results are TBD. No numbers should be reported until experiments are run.

---

*This registry will be updated continuously as new claims are made or verified.*
