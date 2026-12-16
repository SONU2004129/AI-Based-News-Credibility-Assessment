# AI-Based News Credibility Assessment

> **NTCC Research Project — B.Tech**
>
> **Status: Research Phase (Literature Review in Progress)**

---

## Project Overview

This project investigates an AI-based approach for **estimating the credibility of online news** by:

1. Understanding the news claim using NLP
2. Retrieving and clustering related articles from multiple sources
3. Analyzing whether sources are independent or derived from one another
4. Detecting supporting and conflicting evidence
5. Incorporating temporal context (how the story evolved)
6. Considering public/social-media reactions as a weak signal
7. Producing an **explainable credibility estimate** — not a binary true/false verdict

> ⚠️ **Important:** The system does NOT claim absolute truth. It produces an evidence-based credibility estimate with explanation.

---

## Research Philosophy

The system answers:

> "How credible is this claim based on the currently available evidence?"

It does NOT claim:

> "This is definitely true" or "This is fake news."

---

## Project Status

| Phase | Status |
|---|---|
| Directory scaffold | ✅ Complete |
| Literature review | 🔄 In progress |
| Research gap analysis | ⏳ Pending literature review |
| Research questions | ⏳ Pending |
| Algorithm design | ⏳ Pending |
| Dataset selection | ⏳ Pending |
| Baseline implementation | ⏳ Pending |
| Proposed system | ⏳ Pending |
| Experiments | ⏳ Pending |
| Paper writing | ⏳ Pending |

---

## Repository Structure

```
AI-Based News Credibility Assessment/
│
├── README.md                        ← This file
│
├── research/                        ← All literature and research documents
│   ├── literature_review.md         ← Narrative literature review by area
│   ├── literature_matrix.md         ← Structured per-paper analysis table
│   ├── research_gap.md              ← Evidence-backed gap analysis
│   ├── research_questions.md        ← Derived research questions
│   ├── source_registry.csv          ← Full provenance record per source
│   ├── claim_registry.md            ← Every factual claim + citation
│   ├── decision_log.md              ← Research decisions with rationale
│   ├── papers/                      ← Paper notes organized by area
│   │   ├── credibility/
│   │   ├── misinformation/
│   │   ├── claim_verification/
│   │   ├── information_fusion/
│   │   ├── social_media/
│   │   └── explainable_ai/
│   └── datasets/                    ← Dataset analysis notes
│
├── algorithm/                       ← Algorithm design documents
│   ├── design.md                    ← High-level design rationale
│   ├── architecture.md              ← System architecture description
│   ├── pseudocode.md                ← Algorithm pseudocode
│   ├── mathematical_model.md        ← Formal model (if applicable)
│   └── decisions.md                 ← Algorithm design decisions
│
├── experiments/                     ← Experimental setup and results
│   ├── baseline/                    ← Baseline system
│   ├── proposed/                    ← Proposed system
│   ├── configs/                     ← Experiment configurations
│   ├── results/                     ← Experiment results (TBD)
│   └── analysis/                    ← Result analysis
│
├── src/                             ← Source code (TBD)
│
├── data/                            ← Datasets (TBD)
│
├── paper/                           ← LaTeX paper
│   ├── main.tex
│   ├── references.bib
│   ├── sections/
│   ├── figures/
│   ├── tables/
│   └── appendix/
│
└── docs/
    └── meeting_notes/
```

---

## Content Classification

All content in this project is clearly labeled as one of:

| Label | Meaning |
|---|---|
| **Existing Research** | Published by other researchers |
| **Our Proposal** | Our proposed design/algorithm |
| **Hypothesis** | Untested idea we plan to investigate |
| **Experimental Result** | Result from our own experiments |

---

## Citation and Integrity Policy

- Every factual research claim must cite its source
- All citations traceable via `research/source_registry.csv`
- No invented papers, authors, datasets, or results
- Unverified claims marked **UNVERIFIED**
- Paywalled papers recorded but marked **FULL TEXT UNAVAILABLE**

---

## LaTeX Paper

The final NTCC paper is written in LaTeX with IEEE citation style.

Location: `paper/main.tex`

Citation style: IEEE numbered `[1]`, `[2]`, ... using `IEEEtran`

---

## Project Title

**AI-Based News Credibility Assessment**

*Do not modify the official title without explicit instruction.*

---

*Last updated: 2026-08-22*
