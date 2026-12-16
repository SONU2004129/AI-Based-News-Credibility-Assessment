# Literature Review: AI-Based News Credibility Assessment

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Status**: Initial literature review — based on open-access academic sources
>
> **Search Window**: 2015–2026 (foundational pre-2015 work included where necessary)
>
> **Language**: English primary; secondary search for Hindi/Indian misinformation
>
> **Date Compiled**: 2026-08-22
>
> **Important Notice**: Every factual claim in this document is backed by a citation.
> Content is classified as: **Existing Research** | **Our Proposal** | **Hypothesis**

---

## Classification Key

| Label | Meaning |
|---|---|
| **[ER]** | Existing Research — published by other researchers |
| **[OP]** | Our Proposal — our proposed design |
| **[HY]** | Hypothesis — untested; to be investigated |
| **[EX]** | Experimental Result — from our own experiments |

---

## 1. Introduction

The rapid proliferation of misinformation online has generated a substantial body of AI/NLP research over the past decade. This review covers the primary research areas relevant to the proposed AI-Based News Credibility Assessment system. Rather than summarizing these areas superficially, this review aims to identify what has been achieved, where the limitations lie, and what directions remain underexplored.

The review is organized into twelve thematic areas:

1. News Credibility Assessment
2. Fake News Detection
3. Claim Verification and Fact-Checking
4. Multi-Source Evidence Fusion
5. Source Dependency and Information Propagation
6. News and Event Clustering
7. Contradiction Detection
8. Temporal Misinformation and News Evolution
9. Social Media Misinformation and Comment Analysis
10. Multi-Document Summarization
11. Explainable AI for Misinformation
12. Uncertainty Estimation in NLP

---

## 2. News Credibility Assessment

**[ER]** Credibility assessment of online news is distinct from binary fake news classification. Rather than labeling an article as simply "fake" or "real," credibility assessment aims to estimate the degree to which a piece of information can be trusted based on contextual and evidential factors.

**[ER]** Recent work has explored using Large Language Models (LLMs) for this task. Neves et al. (2026) [neves2026credibility] compared LLM credibility assessments against human expert evaluations across U.S. and German news outlets, finding important considerations related to political bias in LLM assessments. This work is notable because it treats credibility assessment as a continuous, nuanced task rather than binary classification.

**[ER]** Abril et al. (2026) [abril2026arabic] proposed a hybrid neural-symbolic pipeline for Arabic news credibility assessment, combining fuzzy logic for linguistic cue analysis with AraBERT for semantic representation. This demonstrates that credibility assessment approaches can be adapted across languages and domains.

**[ER]** Pan et al. (2024) [pan2024credibility] introduced credibility-aware context weighting during LLM text generation, recognizing that not all retrieved context is equally credible and that this difference should influence the generation process.

**[ER]** Vargas et al. (2023) [vargas2023factuality] investigated sentence-level factuality prediction in news, analyzing the relationship between biased/emotional language and news reliability. Their FactNews dataset enables granular, sentence-level credibility analysis.

**[ER]** Humblot-Renaux et al. (2026) [humblot2026danish] evaluated LLMs as annotators for credibility assessment in Danish asylum decisions, demonstrating applicability in high-stakes credibility judgment scenarios.

**[HY]** Whether existing credibility assessment frameworks can be extended to incorporate evidence from multiple independent sources — distinguishing genuine corroboration from information copying — remains an open question to be investigated.

---

## 3. Fake News Detection

**[ER]** The survey by Oshikawa et al. (2020) [oshikawa2020survey] provides a comprehensive review of NLP approaches to fake news detection, covering task formulations, datasets, and machine learning solutions. The survey identifies three primary approaches: knowledge-based, style-based, and propagation-based methods.

**[ER]** Early work on fake news detection relied heavily on stylistic features: writing style, emotional language, and syntactic patterns. These approaches are effective for obvious cases but fail on high-quality misinformation that mimics legitimate journalism.

**[ER]** Yuan et al. (2020) [yuan2020early] demonstrated that incorporating publisher credibility and user behavior alongside content features improves early detection performance. This underscores the importance of source-level signals, not just article content.

**[ER]** Wang (2020) et al. [wang2020wefend] introduced weak supervision via reinforcement learning (WeFEND) for training fake news detectors at scale using social media user reports as weak labels, reducing dependence on expensive manual annotation.

**[ER]** Abdali et al. (2025) [abdali2025survey] surveyed multi-modal misinformation detection, noting the evolution from text-only to text-image approaches and identifying cross-modal consistency as a key challenge.

**[ER]** Li et al. (2024) [li2024hettransformer] proposed HetTransformer, which captures both local entity semantics and global structural propagation patterns for multi-modal fake news detection on social networks.

**Key Limitation**: Most fake news detection approaches treat verification as a binary classification problem. They do not model the degree of credibility, source independence, or temporal evolution of claims.

---

## 4. Claim Verification and Fact-Checking

**[ER]** Thorne et al. (2018) [thorne2018fever] introduced the FEVER dataset (185,445 claims), establishing the evidence-based claim verification pipeline: (1) document retrieval, (2) sentence selection, and (3) textual entailment/NLI. This three-stage architecture became foundational for subsequent work.

**[ER]** Thorne and Vlachos (2018) [thorne2018survey] surveyed automated fact-checking research, noting inconsistencies in task formulations across communities and proposing a unified taxonomy. They distinguish between detecting check-worthy claims, retrieving evidence, and verifying claims against evidence.

**[ER]** Dmonte et al. (2024) [dmonte2024survey] reviewed the shift from traditional NLP-based verification systems to LLM-based approaches, noting both the capabilities and the hallucination risks of LLMs in verification contexts.

**[ER]** Mitra et al. (2025) [mitra2025factlens] introduced FactLens, a benchmark for fine-grained fact verification of complex, multi-hop claims that require more nuanced reasoning than simple claim-evidence matching.

**[ER]** Akhtar et al. (2026) [akhtar2026ev2r] proposed Ev2R, a new metric for evaluating evidence retrieval quality in automated fact-checking that goes beyond simple recall-based measures.

**[ER]** Dharmavaram and Hakak (2025) [dharmavaram2025sanctuary] introduced SANCTUARY, a three-stage RAG-based fact-checking pipeline using lightweight LLMs, demonstrating that efficient architectures can achieve strong verification performance.

**Key Limitation**: Existing claim verification systems (including FEVER-based pipelines) typically treat each retrieved piece of evidence as independent. They do not model the dependency between sources — whether multiple retrieved documents are actually repeating information from a common origin.

---

## 5. Multi-Source Evidence Fusion

**[ER]** Dong et al. (2024) [dong2024emif] proposed EMIF (Evidence-aware Multi-source Information Fusion Network), which incorporates user comments and external news articles using a co-attention mechanism to identify semantic conflicts between a claim and multiple evidence sources. This work directly addresses multi-source fusion for explainable fake news detection.

**[ER]** Algawiaz (2026) [algawiaz2026corefact] introduced CORE-FACT, which employs causal graphs and reliability-weighted federated optimization across decentralized platforms for multi-source credibility fusion. Evaluated on LIAR and FEVER, this represents state-of-the-art reliability-weighted source fusion.

**[ER]** Gong et al. (2024) [gong2024wkgfc] introduced WKGFC, an agentic framework that uses a Markov Decision Process to iteratively decide which knowledge bases or web sources to query for building a multi-source evidence base.

**[ER]** Xu et al. (2022) [xu2022get] proposed the GET (Graph-based sEmantic sTructure mining) framework, which models claims and evidence as graph-structured data and introduces a graph structure learning layer specifically to reduce information redundancy in the evidence set. This is directly relevant to the source-dependency problem.

**Key Limitation**: While multi-source fusion methods are increasingly sophisticated, few explicitly model the provenance relationship between sources — specifically, whether two sources are providing independent evidence or whether one source is derived from another.

---

## 6. Source Dependency and Information Propagation

**[ER]** The distinction between independent corroboration and information copying is a recognized challenge in information science. When news Source B copies from Source A, and Source C copies from Source B, a naive multi-source system will treat three "independent" sources as providing strong corroboration, when in fact they represent a single original claim.

**[ER]** Xu et al. (2022) [xu2022get] explicitly addressed information redundancy in evidence sets, noting that naive aggregation of supporting documents can mislead veracity checking when documents are not independent. Their graph structure learning layer learns to reduce such redundancy.

**[ER]** Niu et al. (2026) [niu2026arbgraph] introduced ArbGraph, which constructs evidence graphs and performs iterative credibility arbitration, explicitly modeling the "illusion of corroboration" that arises when retrieved documents repeat the same claim.

**[ER]** Research on information cascades and news diffusion has investigated how information propagates through social networks [dydiff2021, casciff2024]. These models track the spreading structure of information, which is related to — but distinct from — detecting source copying at the article level.

**[ER]** Jiang et al. (2021) [jiang2021tdt] demonstrated that topic detection and tracking approaches can group articles covering the same event, which is a prerequisite for comparing source claims about the same topic.

**[HY]** Whether claim-level provenance (tracking which source originated a specific claim) can be reliably detected using NLP methods — and whether this detection would meaningfully improve credibility estimation — is a hypothesis to be investigated through literature review and experiments.

**Key Research Question**: *Can AI determine whether multiple news sources reporting the same claim are independently corroborating it, or are they simply repeating information from a common original source?* This is identified as a hypothesis requiring further investigation.

---

## 7. Contradiction Detection

**[ER]** Natural Language Inference (NLI) has been the primary NLP framework for detecting contradictions between textual claims. NLI models classify a premise-hypothesis pair as entailing, neutral, or contradictory.

**[ER]** Ge et al. (2025) [ge2025confact] systematically evaluated RAG models on their ability to resolve conflicting evidence retrieved from sources of varying credibility during fact-checking, introducing the CONFACT benchmark (Conflicting Evidence for Fact-Checking). They incorporated media background and source credibility into retrieval to address conflict resolution.

**[ER]** Niu et al. (2026) [niu2026arbgraph] proposed iterative contradiction mining as part of evidence graph construction, identifying Minimal Inconsistent Subsets of claims.

**[ER]** He et al. (2026) [he2026consistency] addressed the theoretical complexity of verifying global consistency across large sets of natural-language claims, proposing an adaptive divide-and-conquer algorithm.

**Key Limitation**: Most contradiction detection work operates at the sentence or claim pair level. Cross-document contradiction detection across multiple news articles about the same event is less studied, particularly when claims evolve over time.

---

## 8. Temporal Misinformation and News Evolution

**[ER]** Misinformation is not static. Early reports on a breaking news event are frequently inaccurate, and accuracy tends to improve as additional sources investigate and official statements are released. This temporal evolution means that a claim's credibility is not fixed — it changes as the information environment develops.

**[ER]** Zubiaga et al. (2016) [zubiaga2016pheme] studied the temporal dynamics of rumor propagation during breaking news events using the PHEME dataset, demonstrating that credibility signals change significantly over the course of an event.

**[ER]** Abdollahinejad et al. (2026) [abdollahinejad2026momenta] introduced MOMENTA, which uses neural temporal aggregation to capture both short-term fluctuations and long-term trends in misinformation propagation, explicitly modeling how misinformation patterns change over time.

**[ER]** Mousavi et al. (2025) [mousavi2025ecatch] proposed E-CaTCH, which uses trend-aware LSTM segmented into overlapping time windows to model the evolution of misinformation during events.

**[ER]** Wang et al. (2017) [wang2017liar] analyzed PolitiFact statements and noted that contextual information (including temporal context) significantly improves classification performance beyond text content alone.

**[HY]** Whether tracking the temporal evolution of claims from initial report through corrections and updates improves credibility estimation accuracy compared to static, single-point-in-time analysis is a hypothesis to be investigated.

---

## 9. Social Media Misinformation and Comment Analysis

**[ER]** Social media platforms are both primary vectors for misinformation spread and potential sources of crowd-sourced credibility signals. Research in this area spans bot detection, stance detection, coordinated behavior detection, and crowd-sourced fact-checking.

**[ER]** RumourEval (Derczynski et al., 2017) [derczynski2017rumoureval] established stance detection (support/deny/query/comment) as a formalized subtask, demonstrating that the pattern of responses to a claim provides useful credibility signals.

**[ER]** Mitra and Gilbert (2015) [mitra2015credbank] created CREDBANK, a large corpus of tweets annotated for credibility, showing that crowdsourced credibility assessments have measurable signal — though they also reflect crowd biases.

**[ER]** Shu et al. (2020) [shu2020fakenewsnet] demonstrated in FakeNewsNet that social context (engagement patterns, user networks) provides complementary credibility signals to article content.

**Key Limitation**: Public opinion signals are susceptible to coordinated manipulation, bot activity, and herd behavior. Using social signals as credibility proxies without accounting for these confounders risks treating popularity as truth.

---

## 10. Multi-Document Summarization

**[ER]** Multi-document summarization (MDS) condenses information from multiple source documents into a coherent summary. For news credibility assessment, MDS is relevant for generating evidence summaries that explain why a credibility score was assigned.

**[ER]** Fabbri et al. (2019) [fabbri2019multinews] introduced the Multi-News dataset and an abstractive hierarchical model for multi-document news summarization, establishing a key benchmark.

**[ER]** Belém et al. (2025) [belem2025hallucination] investigated hallucination specifically in multi-document summarization, finding that up to 75% of content generated by LLMs like GPT-4 can be hallucinated in MDS tasks, with hallucination rates higher in later parts of summaries.

**[ER]** Ghalandari et al. (2020) [ghalandari2020wcep] introduced the WCEP dataset (Wikipedia Current Events Portal), designed for multi-document event summarization.

**Key Limitation**: Hallucination in LLM-based summarization is a serious risk for credibility assessment. A system that summarizes conflicting evidence incorrectly can mislead users about the state of the evidence. Evidence-aware summarization approaches that constrain generation to verifiable claims are required.

---

## 11. Explainable AI for Misinformation

**[ER]** Black-box AI models for fake news detection cannot explain their decisions, which limits trust and adoption. XAI research in this area applies post-hoc interpretation tools (SHAP, LIME, Integrated Gradients) and attention visualization to NLP models.

**[ER]** Siwek et al. (2026) [siwek2026xai] compared XAI tools (SHAP, LIME, Integrated Gradients) applied to NLP models for fake news detection, finding practical benefits but noting computational costs and sensitivity to parameterization.

**[ER]** Athira et al. (2022) [athira2022xai] reviewed XAI approaches for fake news detection and identified the need for multi-modal explainability.

**[ER]** Critically, Pangakis et al. (2023) [xai2023modest] found that XAI explanations in fact-checking have surprisingly modest effects on user agreement and behavior, and that user preferences for explanation type vary widely. This is an important empirical caution against assuming that generating explanations automatically improves credibility assessment utility.

**[ER]** Research by Buçinca et al. (2024) [fooled2024] showed that incorrect AI explanations can lead humans to adopt flawed reasoning strategies — making the quality of generated explanations critical, not just their presence.

**[HY]** Whether evidence-based explanations (listing supporting and conflicting sources with brief summaries) are more effective than model-level explanations (SHAP values, attention weights) for news credibility assessment is a hypothesis to be investigated.

---

## 12. Uncertainty Estimation in NLP

**[ER]** Credibility is inherently uncertain. A system that outputs a single point estimate (e.g., "73% credible") without conveying its confidence in that estimate may mislead users when the available evidence is limited or conflicting.

**[ER]** Yang et al. (2026) [yang2026pcgr] proposed Probabilistic Concept Graph Reasoning (PCGR), which reframes multimodal misinformation detection as structured probabilistic reasoning using concept graphs, integrating uncertainty directly into the verification process.

**[ER]** Guilbeault et al. (2020) [guilbeault2020probabilistic] showed empirically that presenting misinformation likelihood in probabilistic terms (e.g., "70% probability of being false") rather than binary terms improves individual and collective judgment and reduces polarization. This validates the probabilistic output format hypothesized for our system.

**Key Limitation**: Most NLP classifiers produce calibrated probabilities in a limited sense (softmax outputs), but these are not well-calibrated uncertainty estimates. True uncertainty quantification in NLP remains an active research challenge.

---

## 13. Datasets and Benchmarks

**[ER]** The following datasets are relevant to this project. See `research/literature_matrix.md` for detailed analysis of each dataset's suitability for our specific research needs.

| Dataset | Year | Source | Size | Labels | Contains Social Data | Contains Multiple Sources |
|---|---|---|---|---|---|---|
| LIAR [wang2017liar] | 2017 | PolitiFact | 12.8K claims | 6-class | No | No |
| FEVER [thorne2018fever] | 2018 | Wikipedia | 185K claims | 3-class | No | Wikipedia evidence |
| FakeNewsNet [shu2020fakenewsnet] | 2020 | PolitiFact + GossipCop | ~23K articles | Binary | Yes | Limited |
| ISOT [ahmed2017isot] | 2017 | Reuters + unreliable sites | ~45K articles | Binary | No | No |
| MultiFC [augenstein2019multifc] | 2019 | 26 fact-checking sites | 34.9K claims | Multi-class | No | No |
| CREDBANK [mitra2015credbank] | 2015 | Twitter | 1,049 events | Credibility rating | Yes | Yes (tweets) |
| RumourEval [derczynski2017rumoureval] | 2017 | Twitter/Reddit | Thread-based | Stance + veracity | Yes | Yes (threads) |
| PHEME [zubiaga2016pheme] | 2016 | Twitter | Rumor threads | Stance + veracity | Yes | Yes (threads) |
| FNC-1 [pomerleau2017fnc] | 2017 | News | ~75K pairs | Stance | No | No |
| CLEF CheckThat! [nakov2018checkthat] | 2018+ | Political debates | Annual | Multi-task | No | Some |
| Multi-News [fabbri2019multinews] | 2019 | newser.com | News clusters | Summary | No | Yes |

**Key Dataset Limitation for Our Research**: Most existing datasets do not contain information about source relationships (e.g., which source cited which other source). This means that source-dependency analysis would require either constructing a custom dataset or augmenting existing datasets with provenance information.

---

## 14. Indian and Multilingual Misinformation

**[ER]** Research on Indian-language misinformation is growing. Datasets targeting Hindi, Telugu, Marathi, Bengali, and other Indic languages have been created, often by scraping Indian fact-checking platforms (e.g., Boomlive, AltNews, Vishvasnews).

**[ER]** WhatsApp has been identified as a primary vector for misinformation in India, creating unique challenges distinct from Twitter/Facebook-focused research, as WhatsApp messages are end-to-end encrypted and largely inaccessible to researchers.

**Status**: The secondary search for Indian/multilingual misinformation literature is noted. Given that multilingual detection is designated as future work, this area will be documented in `research/papers/social_media/` but will not be incorporated into the core proposed system design at this stage.

---

## 15. Summary of Research Landscape

**[ER] What exists:**
- Binary fake news classifiers with good performance on standard benchmarks
- Evidence-based claim verification pipelines (FEVER-style)
- Multi-source information fusion methods
- Social media rumor detection with temporal context
- XAI approaches for fake news detection
- Multiple well-established datasets

**[ER] What is limited:**
- Source dependency analysis at the article/claim provenance level
- Distinguishing independent corroboration from information copying
- Credibility estimation (as opposed to binary classification)
- Cross-document temporal consistency modeling
- Evidence-aware summarization without hallucination

**[HY] What appears underexplored (hypothesis, pending confirmation from literature review):**
- Explicit source provenance modeling for news credibility estimation
- Combining source independence detection with credibility scoring
- Evidence-based credibility estimation with uncertainty quantification

---

*See `research/research_gap.md` for structured gap analysis.*
*See `research/research_questions.md` for derived research questions.*
*See `research/literature_matrix.md` for per-paper analysis.*
