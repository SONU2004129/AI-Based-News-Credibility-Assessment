# Research Decision Log

## About This File

This file records every important research decision made during the NTCC project.
Every entry must follow the format below. Decisions are numbered sequentially.

Each entry is classified as one of:
- **Existing Research**: Based on published literature
- **Our Proposal**: Our proposed design choice
- **Hypothesis**: Untested assumption to be investigated
- **Process Decision**: Organizational/process decision

---

## Decision Registry

---

### DEC-001: Citation Style

**Date**: 2026-08-22

**Decision**: Use IEEE numbered citation style `[1]`, `[2]` throughout the paper.

**Reason**: Standard engineering and CS conference format. Compatible with IEEEtran LaTeX class. Allows modular bibliography changes if the university mandates a different format later.

**Evidence**: Researcher instruction.

**Alternative Considered**: Author-year (natbib / APA). Rejected to maintain engineering-standard formatting.

**Classification**: Process Decision

---

### DEC-002: Literature Time Horizon

**Date**: 2026-08-22

**Decision**: Primary focus on 2015–2026, with priority on 2020–2026. Foundational pre-2015 work included where essential.

**Reason**: AI/NLP methods in this area evolved rapidly post-2015 with transformer models. Pre-2020 methods are often superseded but foundational papers (e.g., LIAR 2017, FEVER 2018) must be included.

**Evidence**: Researcher instruction.

**Alternative Considered**: 2019–2025 only. Rejected because it would exclude important foundational work (e.g., credibility modeling pre-2019).

**Classification**: Process Decision

---

### DEC-003: Language Scope of Literature Review

**Date**: 2026-08-22

**Decision**: Primary review covers English-language research. Secondary targeted search for Hindi/Indian/multilingual misinformation research. Multilingual detection is NOT part of the core proposed system at this stage.

**Reason**: English literature is dominant in this area. Indian-language misinformation is relevant context (future work) but should not complicate the core research design unless literature review reveals it to be essential.

**Evidence**: Researcher instruction.

**Alternative Considered**: Full multilingual scope from the start. Rejected to keep the research scope manageable for B.Tech NTCC.

**Classification**: Process Decision

---

### DEC-004: Institutional Access Constraint

**Date**: 2026-08-22

**Decision**: No guaranteed access to IEEE Xplore, ACM DL, Springer, or Elsevier. Prioritize: open-access papers, arXiv, ACL Anthology, PubMed, open-access IEEE/ACM papers, university/author repositories.

**Reason**: Researcher instruction. Paywalled papers will be recorded for bibliographic metadata but full-text content will not be claimed unless actually accessible.

**Evidence**: Researcher instruction.

**Classification**: Process Decision

---

### DEC-005: Primary Contribution Framing

**Date**: 2026-08-22

**Decision**: Treat "source-dependency-aware multi-source evidence fusion for news credibility assessment" as a **research hypothesis**, NOT as an established gap. Literature review must first determine what already exists before any novelty claim is made.

**Reason**: Research integrity. Claiming novelty before reviewing literature is a methodological error.

**Evidence**: Researcher instruction (Research Quality Requirement, Section 5).

**Alternative Considered**: Assuming novelty from the start and building toward it. Rejected on scientific grounds.

**Classification**: Process Decision

---

### DEC-006: Output Format — Credibility Estimate vs Binary Classification

**Date**: 2026-08-22

**Decision**: The system should output an evidence-based credibility estimate (e.g., percentage with supporting reasoning), NOT a binary True/False classification.

**Reason**: Binary classification ignores uncertainty, partial correctness, evolving stories, and source disagreement. The research instruction explicitly requires this.

**Evidence**: Researcher instruction (Section 4, Core Research Philosophy).

**Hypothesis Status**: Not yet validated by experiments. This output format is a design hypothesis to be evaluated.

**Alternative Considered**: Standard binary fake/real classification. Rejected as it does not match the research objective.

**Classification**: Our Proposal / Hypothesis

---

### DEC-007: Source Independence Distinction

**Date**: 2026-08-22

**Decision**: A central research question is whether multiple news sources reporting the same claim are independently corroborating it, or simply copying from a common source. This distinction must be investigated through literature review before any algorithm is designed.

**Reason**: Naive aggregation of corroborating sources inflates credibility if those sources are not independent. This is a fundamental flaw in simple multi-source approaches.

**Evidence**: Researcher instruction (Section 5, Section 6). No formal algorithmic decision yet — literature review required.

**Hypothesis Status**: This is a hypothesis: that source-independence detection would improve credibility estimation accuracy. To be tested experimentally.

**Classification**: Hypothesis

---

### DEC-008: No Arbitrary Weights

**Date**: 2026-08-22

**Decision**: Do NOT assign arbitrary weights to source types (e.g., Government = 20%, Reuters = 15%, social media = 5%). Weights, if any, must emerge from either the literature or learned through appropriate methodology.

**Reason**: Arbitrary weights introduce unverified bias and lack scientific justification.

**Evidence**: Researcher instruction (Section 8).

**Classification**: Process Decision

---

### DEC-009: LaTeX Paper Structure

**Date**: 2026-08-22

**Decision**: Use modular LaTeX structure with IEEEtran class, \input{} for each section, and IEEEtran bibliography style. Sections are pre-created as stubs. No content fabricated.

**Reason**: Modular structure allows parallel editing. IEEEtran is the standard class for IEEE-style papers.

**Evidence**: Researcher instruction (Section 25, LaTeX Requirement).

**Classification**: Process Decision

---

### DEC-010: No Algorithm Until Literature Review Complete

**Date**: 2026-08-22

**Decision**: Algorithm design will NOT proceed until the literature review and research gap analysis are reviewed and approved by the researcher.

**Reason**: The algorithm should emerge from the literature, not precede it. Premature algorithm design risks solving the wrong problem.

**Evidence**: Researcher instruction (Section 11, Research Process).

**Classification**: Process Decision

---

### DEC-011: Retrieval Pipeline Robustness (Date Extraction, Rate Limiting, and Query Filtering)

**Date**: 2026-08-30

**Decision**: 
1. **Date Strategy**: Extract anchor dates from Wayback machine timestamps in URLs (`/web/YYYYMMDD/`), PolitiFact statement URL date paths (`/statements/YYYY/mon/DD/`), and Twitter snowflake timestamps from `tweet_ids`. If no reliable date is found, query GDELT with NO date restriction rather than falling back to current date.
2. **Rate Limiting**: Enforce a minimum delay of 3.0 seconds between GDELT API requests with exponential backoff on HTTP 429 and timeouts (max 3 retries with 5s, 10s, 20s backoff).
3. **Query Filtering**: Filter claims with fewer than 5 meaningful non-stopword tokens; mark them directly as `A0_only` without issuing empty or malformed queries to GDELT.

**Reason**: Pilot retrieval audit showed that missing dates fell back to the current date (August 2026), preventing retrieval of historical 2012-2018 news articles. Aggressive rate limits caused HTTP 429 errors at 1s intervals. Truncated titles like "Account Suspended" produced noise.

**Evidence**: Empirical Gate G1 failure audit on FakeNewsNet-PolitiFact pilot.

**Alternative Considered**: Querying all claims without dates, or using 1-second fixed delay. Rejected due to rate limiting and relevance degradation.

**Classification**: Our Proposal / Process Decision

---

### DEC-012: Temporal Metadata Limitation and Maximum-Uncertainty Default

**Date**: 2026-08-31

**Decision**: The MultiFC and Emergent benchmark datasets do not provide reliable article-level publication timestamps for evidence documents. Therefore, the temporal proximity component ($\phi_\text{tmp}$) cannot distinguish evidence pairs and defaults to the maximum-uncertainty value ($0.5$) as defined in the locked specification (§5.3). Consequently, experiments evaluate semantic redundancy and outlet redundancy fully, while temporal redundancy remains a neutral prior rather than an informative feature. Future work can evaluate the temporal component using datasets with article publication timestamps or live retrieval corpora.

**Reason**: MultiFC evidence consists of search engine snippets lacking article-level publication timestamps, and Emergent metadata does not include per-article timestamps. Under the locked specification rules, unverified timestamps must never be fabricated; instead, the system applies maximum uncertainty $\phi_\text{tmp} = 0.5$ and $w_i = 0.5$ for missing timestamps.

**Evidence**: Full dataset M3 diagnostic audit across 1,800 claims and 16,482 evidence items.

**Alternative Considered**: Inventing estimated dates from claim dates or URLs. Rejected as unscientific and violation of the locked algorithm specification.

**Classification**: Process Decision / Empirical Limitation

---

*This log will be updated whenever a significant research or design decision is made.*


