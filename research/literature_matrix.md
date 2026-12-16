# Literature Matrix

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Purpose**: Structured per-paper analysis for every key paper in the literature review
>
> **Date**: 2026-08-22
>
> **Note**: "Key Findings" are populated only when full text was accessible. Where only abstract was available, this is noted explicitly.

---

## How to Read This Matrix

Each paper entry includes:
- **Problem**: What problem does this paper address?
- **Input**: What does the model/system take as input?
- **Method**: What is the technical approach?
- **Output**: What does the system produce?
- **Dataset**: What dataset was used?
- **Evaluation Metrics**: How was performance measured?
- **Results**: Key quantitative findings (only if full text accessed)
- **Strengths**: What this paper does well
- **Limitations**: What this paper does not address (relevant to our work)
- **Relevance to Our Work**: How it connects to our system
- **Paper Type**: Foundational / Recent / State-of-the-art / Dataset/Benchmark / Survey/Review
- **Citation Key**: BibTeX key

---

## Section 1: Datasets and Benchmarks

---

### P001 — LIAR Dataset

| Field | Details |
|---|---|
| **Title** | "LIAR: A Benchmark Dataset for Fake News Detection" |
| **Authors** | William Yang Wang |
| **Year** | 2017 |
| **Venue** | ACL |
| **URL** | https://aclanthology.org/P17-2067/ |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Lack of a large, real-world labeled dataset for fake news detection |
| **Input** | Short statements from PolitiFact |
| **Method** | Metadata-based classification using textual content + speaker + subject + context |
| **Output** | 6-class veracity label (pants-fire / false / barely-true / half-true / mostly-true / true) |
| **Dataset** | LIAR (12,836 human-labeled statements from PolitiFact) |
| **Evaluation Metrics** | Accuracy |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | 6-class nuanced labeling (not binary); rich metadata; widely used benchmark |
| **Limitations** | Short statements only (not full articles); political domain; no multi-source evidence; no publication dates or source relationships |
| **Relevance** | Foundational dataset; suitable for baselines. However, lacks multi-source evidence required for our core research hypothesis. |
| **Citation Key** | wang2017liar |

---

### P002 — FEVER Dataset

| Field | Details |
|---|---|
| **Title** | "FEVER: A Large-Scale Dataset for Fact Extraction and VERification" |
| **Authors** | James Thorne, Andreas Vlachos, Christos Christodoulopoulos, Arpit Mittal |
| **Year** | 2018 |
| **Venue** | NAACL |
| **URL** | https://aclanthology.org/N18-1074/ |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Need for large-scale fact verification dataset with evidence |
| **Input** | Claims derived from Wikipedia sentences |
| **Method** | Three-stage pipeline: document retrieval → sentence selection → textual entailment |
| **Output** | Verdict: SUPPORTS / REFUTES / NOT ENOUGH INFO |
| **Dataset** | FEVER (185,445 claims; Wikipedia as knowledge source) |
| **Evaluation Metrics** | FEVER Score (label accuracy + evidence recall) |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Large scale; evidence-based (not content-only); structured evidence pipeline |
| **Limitations** | Evidence limited to Wikipedia; closed-world assumption; does not model source independence; no temporal dimension |
| **Relevance** | Foundational for evidence-based verification. The structured pipeline (retrieve → select → classify) is relevant to our architecture. Limitation: evidence independence is not modeled. |
| **Citation Key** | thorne2018fever |

---

### P003 — FakeNewsNet (PolitiFact + GossipCop)

| Field | Details |
|---|---|
| **Title** | "FakeNewsNet: A Data Repository with News Content, Social Context and Spatial-Temporal Information for Studying Fake News" |
| **Authors** | Kai Shu, Deepak Mahudeswaran, Suhang Wang, Dongwon Lee, Huan Liu |
| **Year** | 2020 |
| **Venue** | Big Data (Journal) |
| **URL** | https://doi.org/10.1089/big.2020.0062 |
| **Open Access** | Yes (preprint available) |
| **Paper Type** | Dataset/Benchmark — Recent |
| **Problem** | Lack of datasets combining news content with social engagement data |
| **Input** | News articles from PolitiFact + GossipCop, mapped to Twitter engagement |
| **Method** | Data collection: crawl news sites + corresponding social media engagement |
| **Output** | Repository with content + social signals |
| **Dataset** | FakeNewsNet (~23K articles; PolitiFact + GossipCop) |
| **Evaluation Metrics** | N/A (data paper) |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Combines news content + social context; spatiotemporal information; widely used |
| **Limitations** | Social data partially unavailable due to Twitter API changes; limited source relationship data; binary labels |
| **Relevance** | Valuable for social context experiments. Does not provide source provenance chains. |
| **Citation Key** | shu2020fakenewsnet |

---

### P004 — MultiFC

| Field | Details |
|---|---|
| **Title** | "MultiFC: A Real-World Multi-Domain Dataset for Evidence-Based Fact Checking of Claims" |
| **Authors** | Isabelle Augenstein et al. |
| **Year** | 2019 |
| **Venue** | EMNLP-IJCNLP |
| **URL** | https://aclanthology.org/D19-1475/ |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Single-domain fact-checking datasets fail to generalize |
| **Input** | Claims from 26 fact-checking websites |
| **Method** | Web scraping + aggregation from diverse claim sources |
| **Output** | Multi-class veracity labels + metadata |
| **Dataset** | MultiFC (34,918 claims from 26 sites) |
| **Evaluation Metrics** | Abstract only |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Multi-domain; large scale; diverse veracity labels; rich metadata |
| **Limitations** | No multi-source evidence articles; no source relationship modeling |
| **Relevance** | Multi-domain generalization testing. Lacks multi-source evidence structure needed for our core hypothesis. |
| **Citation Key** | augenstein2019multifc |

---

### P005 — CREDBANK

| Field | Details |
|---|---|
| **Title** | "CREDBANK: A Large-Scale Social Media Corpus With Associated Credibility Annotations" |
| **Authors** | Tanushree Mitra, Eric Gilbert |
| **Year** | 2015 |
| **Venue** | ICWSM |
| **URL** | https://aaai.org/ojs/index.php/ICWSM/article/view/14670 |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Lack of large-scale credibility annotations for social media events |
| **Input** | Twitter streams during real-world events |
| **Method** | Crowdsourced annotation (Amazon MTurk) of event credibility |
| **Output** | Credibility ratings per event |
| **Dataset** | CREDBANK (1,049 events; millions of tweets) |
| **Evaluation Metrics** | N/A (data paper) |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Event-level credibility ratings; large scale; social context |
| **Limitations** | Crowdsourced labels may reflect public opinion bias; Twitter-specific; no article-level source relationships |
| **Relevance** | Useful for studying social credibility signals. Important caveat: crowdsourced labels do not equal ground truth. |
| **Citation Key** | mitra2015credbank |

---

### P006 — PHEME Dataset

| Field | Details |
|---|---|
| **Title** | "Analysing How People Orient to and Spread Rumours in Social Media by Looking at Conversational Threads" |
| **Authors** | Arkaitz Zubiaga, Maria Liakata, Rob Procter et al. |
| **Year** | 2016 |
| **Venue** | PLOS ONE |
| **URL** | https://doi.org/10.1371/journal.pone.0150989 |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Understanding how rumors spread and evolve in social media |
| **Input** | Twitter conversations during breaking news events |
| **Method** | Manual annotation of stance + veracity for rumor threads |
| **Output** | Annotated rumor threads with temporal timestamps |
| **Dataset** | PHEME (annotated Twitter threads) |
| **Evaluation Metrics** | N/A (data paper) |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Temporal dimension; stance annotations; real breaking news events |
| **Limitations** | Small scale; Twitter-specific; no news article-level analysis |
| **Relevance** | Key for temporal analysis of rumor propagation during crisis events. |
| **Citation Key** | zubiaga2016pheme |

---

### P007 — RumourEval 2017

| Field | Details |
|---|---|
| **Title** | "SemEval-2017 Task 8: RumourEval: Determining rumour veracity and support for rumours" |
| **Authors** | Leon Derczynski et al. |
| **Year** | 2017 |
| **Venue** | SemEval |
| **URL** | https://aclanthology.org/S17-2006/ |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Formalize rumor stance detection and veracity prediction |
| **Input** | Conversational threads about rumored claims |
| **Method** | Two-task evaluation: stance detection + veracity prediction |
| **Output** | Stance per reply; Veracity: True/False/Unverified |
| **Dataset** | RumourEval (Twitter + Reddit conversational threads) |
| **Evaluation Metrics** | Accuracy, RMSE for confidence |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Established stance detection formalism; temporal thread structure |
| **Limitations** | Small dataset; stance alone insufficient for credibility without evidence |
| **Relevance** | Foundational for stance detection as a signal in credibility assessment. |
| **Citation Key** | derczynski2017rumoureval |

---

### P008 — FNC-1

| Field | Details |
|---|---|
| **Title** | "Fake News Challenge (FNC-1)" |
| **Authors** | Dean Pomerleau, Delip Rao |
| **Year** | 2017 |
| **Venue** | FNC-1 Challenge |
| **URL** | http://www.fakenewschallenge.org/ |
| **Open Access** | Yes |
| **Paper Type** | Benchmark — Foundational |
| **Problem** | Evaluate stance between news headlines and article body |
| **Input** | News headline + article body pairs |
| **Method** | Stance classification challenge |
| **Output** | Stance: agree / disagree / discuss / unrelated |
| **Dataset** | FNC-1 (~75,000 headline-body pairs) |
| **Evaluation Metrics** | Weighted accuracy |
| **Results** | Abstract only — full text not accessed |
| **Strengths** | Clear task formulation; widely adopted |
| **Limitations** | Only binary stance between headline and body; no multi-source analysis |
| **Relevance** | Essential baseline benchmark for the stance detection subtask. |
| **Citation Key** | pomerleau2017fnc |

---

## Section 2: Claim Verification Methods

---

### P009 — Automated Fact-Checking Survey (Thorne & Vlachos 2018)

| Field | Details |
|---|---|
| **Title** | "Automated Fact Checking: Task formulations, methods and future directions" |
| **Authors** | James Thorne, Andreas Vlachos |
| **Year** | 2018 |
| **Venue** | COLING |
| **URL** | https://aclanthology.org/C18-1283/ |
| **Open Access** | Yes |
| **Paper Type** | Survey/Review — Foundational |
| **Problem** | Inconsistent task formulations across fact-checking research communities |
| **Input** | Survey of existing literature |
| **Method** | Systematic review; taxonomy construction |
| **Output** | Unified taxonomy of fact-checking tasks |
| **Dataset** | N/A |
| **Strengths** | Clear taxonomy; identifies evidence retrieval as critical step |
| **Limitations** | Pre-LLM survey; dated in some respects |
| **Relevance** | Provides shared vocabulary for fact-checking tasks and identifies evidence retrieval as a central challenge. |
| **Citation Key** | thorne2018survey |

---

### P010 — Claim Verification in the Age of LLMs (Survey 2024)

| Field | Details |
|---|---|
| **Title** | "Claim Verification in the Age of Large Language Models: A Survey" |
| **Authors** | Alphaeus Dmonte, Roland Oruche, Marcos Zampieri, Prasad Calyam, Isabelle Augenstein |
| **Year** | 2024 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2408.14317 |
| **Open Access** | Yes |
| **Paper Type** | Survey/Review — State-of-the-art |
| **Problem** | How have LLMs changed claim verification? What are the new challenges? |
| **Input** | Survey of LLM-era fact-checking systems |
| **Method** | Comparative analysis of traditional vs LLM-based approaches |
| **Output** | Survey with gap analysis |
| **Dataset** | N/A |
| **Strengths** | Most recent comprehensive survey; covers hallucination risks |
| **Limitations** | Abstract only — full text not accessed |
| **Relevance** | Critical overview of current state. Important for understanding LLM verification risks before designing our system. |
| **Citation Key** | dmonte2024survey |

---

### P011 — EMIF: Evidence-aware Multi-source Fusion

| Field | Details |
|---|---|
| **Title** | "EMIF: Evidence-aware Multi-source Information Fusion Network for Explainable Fake News Detection" |
| **Authors** | Qingxing Dong, Mengyi Zhang, Shiyuan Wu, Xiaozhen Wu |
| **Year** | 2024 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2407.01213 |
| **Open Access** | Yes |
| **Paper Type** | State-of-the-art |
| **Problem** | Multi-source evidence fusion with contradiction detection and explainability |
| **Input** | News post + user comments + external news articles |
| **Method** | Co-attention mechanism for semantic conflict identification across sources |
| **Output** | Veracity prediction + explanation |
| **Dataset** | Not specified in abstract |
| **Strengths** | Explicitly multi-source; includes contradiction detection; explainable output |
| **Limitations** | Does not model source provenance/dependency; abstract only |
| **Relevance** | Closest existing work to our proposed approach. Does NOT address source independence — a potential gap. |
| **Citation Key** | dong2024emif |

---

### P012 — GET: Evidence-aware Fake News Detection with GNN

| Field | Details |
|---|---|
| **Title** | "Evidence-aware Fake News Detection with Graph Neural Networks" |
| **Authors** | Weizhi Xu, Junfei Wu, Qiang Liu, Shu Wu, Liang Wang |
| **Year** | 2022 |
| **Venue** | WWW 2022 |
| **URL** | https://arxiv.org/abs/2201.06885 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — Recent |
| **Problem** | Information redundancy in evidence misleads veracity checking |
| **Input** | Claims + retrieved evidence documents |
| **Method** | Graph-based structure mining; graph structure learning layer for redundancy reduction |
| **Output** | Veracity prediction |
| **Dataset** | Abstract only |
| **Strengths** | Explicitly addresses information redundancy; graph-based modeling of evidence |
| **Limitations** | Does not model source provenance; redundancy detected implicitly, not explicitly via source tracing |
| **Relevance** | Highly relevant: first work found that explicitly addresses evidence redundancy. Does not yet determine WHY documents are redundant (provenance). |
| **Citation Key** | xu2022get |

---

### P013 — ArbGraph: Conflict-Aware Evidence Arbitration

| Field | Details |
|---|---|
| **Title** | "ArbGraph: Conflict-Aware Evidence Arbitration for Reliable Long-Form Retrieval-Augmented Generation" |
| **Authors** | Qingying Niu, Yuhao Wang, Ruiyang Ren, Bohui Fang, Wayne Xin Zhao |
| **Year** | 2026 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2604.18362 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — State-of-the-art |
| **Problem** | Conflicting claims in evidence sets for RAG systems |
| **Input** | Retrieved evidence documents for a query |
| **Method** | Evidence graph construction → atomic claim decomposition → iterative contradiction mining → gated arbitration |
| **Output** | Reliable long-form generation output |
| **Dataset** | RAG generation benchmarks |
| **Strengths** | Explicit conflict modeling; addresses "illusion of corroboration" |
| **Limitations** | Does not trace source provenance; designed for RAG, not specifically for news credibility |
| **Relevance** | Very relevant: explicitly models the problem of false corroboration from redundant sources. Does not solve the source-tracing aspect. |
| **Citation Key** | niu2026arbgraph |

---

## Section 3: News Credibility Assessment

---

### P014 — LLMs and Humans for Credibility Assessment

| Field | Details |
|---|---|
| **Title** | "News Credibility Assessment by LLMs and Humans: Implications for Political Bias" |
| **Authors** | Pia Wenzel Neves, Charlott Jakob, Vera Schmitt |
| **Year** | 2026 |
| **Venue** | WASSA Workshop, ACL |
| **URL** | https://aclanthology.org/2026.wassa-1.15 |
| **Open Access** | Yes |
| **Paper Type** | Recent — State-of-the-art |
| **Problem** | Do LLMs assess news credibility fairly compared to humans? |
| **Input** | News articles (U.S. and Germany) |
| **Method** | Comparative evaluation: LLMs (Llama, Mixtral, GPT) vs human experts |
| **Output** | Credibility ratings + bias analysis |
| **Dataset** | U.S. and German news articles |
| **Strengths** | Direct credibility assessment (not binary classification); human comparison |
| **Limitations** | Abstract only; may not transfer to Indian/Asian news contexts |
| **Relevance** | Directly addresses LLM-based credibility assessment; highlights political bias risk. |
| **Citation Key** | neves2026credibility |

---

### P015 — Predicting Sentence-Level Factuality

| Field | Details |
|---|---|
| **Title** | "Predicting Sentence-Level Factuality of News and Bias of Media Outlets" |
| **Authors** | Francielle Vargas, Kokil Jaidka, Thiago A. S. Pardo, Fabrício Benevenuto |
| **Year** | 2023 |
| **Venue** | ACL |
| **Open Access** | Yes |
| **Paper Type** | Methodological — Recent |
| **Problem** | Article-level factuality prediction is too coarse |
| **Input** | News article text |
| **Method** | Sentence-level NLP: linguistic features + subjectivity + emotional tone |
| **Output** | Sentence-level factuality score + media bias rating |
| **Dataset** | FactNews (introduced in this paper) |
| **Strengths** | Granular (sentence-level) analysis; media bias component |
| **Limitations** | Abstract only; article-content-only approach; no multi-source evidence |
| **Relevance** | Sentence-level analysis useful for locating specific claims within articles. |
| **Citation Key** | vargas2023factuality |

---

## Section 4: Explainable AI

---

### P016 — Trust Oriented XAI for Fake News

| Field | Details |
|---|---|
| **Title** | "Trust Oriented Explainable AI for Fake News Detection" |
| **Authors** | Krzysztof Siwek, Daniel Stankowski, Maciej Stodolski |
| **Year** | 2026 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2603.11778 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — State-of-the-art |
| **Problem** | Black-box NLP models for fake news detection cannot explain decisions |
| **Input** | News article text |
| **Method** | SHAP, LIME, Integrated Gradients applied to NLP classifier |
| **Output** | Prediction + explanation highlighting important features |
| **Dataset** | Fake news classification benchmarks |
| **Strengths** | Directly addresses fake news XAI; comparative evaluation of multiple tools |
| **Limitations** | Post-hoc only; computational cost; sensitive to parameterization |
| **Relevance** | Important baseline for XAI comparison. Our approach may differ by using evidence-based (not model-level) explanations. |
| **Citation Key** | siwek2026xai |

---

### P017 — XAI Modest Benefits in Fact-Checking

| Field | Details |
|---|---|
| **Title** | "XAI in Automated Fact-Checking? The Benefits Are Modest and There's No One-Explanation-Fits-All" |
| **Year** | 2023 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2308.03372 |
| **Open Access** | Yes |
| **Paper Type** | Survey/Review — Recent |
| **Problem** | Does providing explanations actually improve user behavior in fact-checking? |
| **Method** | User attitude studies + A/B testing |
| **Output** | Empirical findings on user response to XAI in fact-checking |
| **Key Finding** | Abstract only — full text not accessed. Title/abstract indicates modest effects and high variability in user preferences. |
| **Relevance** | Critical caution: explanations alone may not improve credibility assessment utility. Design of explanations must be user-tested. |
| **Citation Key** | xai2023modest |

---

## Section 5: Temporal Misinformation

---

### P018 — MOMENTA: Neural Temporal Aggregation

| Field | Details |
|---|---|
| **Title** | "MOMENTA: Mixture-of-Experts Over Multimodal Embeddings with Neural Temporal Aggregation for Misinformation Detection" |
| **Authors** | Yeganeh Abdollahinejad, Ahmad Mousavi, Naeemul Hassan, Kai Shu et al. |
| **Year** | 2026 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2604.16172 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — State-of-the-art |
| **Problem** | Static misinformation models miss temporal patterns of information spread |
| **Input** | Multimodal content + temporal sequence |
| **Method** | MoE over multimodal embeddings + attention-based temporal aggregation |
| **Output** | Misinformation detection with temporal awareness |
| **Dataset** | Not specified in abstract |
| **Strengths** | Explicitly models short-term and long-term temporal patterns |
| **Limitations** | Abstract only; multimodal complexity may be unnecessary for news-only scenarios |
| **Relevance** | Important for modeling how news credibility evolves over time. |
| **Citation Key** | abdollahinejad2026momenta |

---

## Section 6: News Clustering and Event Detection

---

### P019 — USTORY: Unsupervised Story Discovery

| Field | Details |
|---|---|
| **Title** | "Unsupervised Story Discovery from Continuous News Streams via Scalable Thematic Embedding" |
| **Year** | 2023 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2304.04099 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — Recent |
| **Problem** | Grouping incoming news into evolving story arcs in real time |
| **Input** | Streaming news articles |
| **Method** | Theme + time-aware dynamic embeddings + novelty-aware adaptive clustering |
| **Output** | Story clusters with narrative structure |
| **Dataset** | Abstract only |
| **Strengths** | Unsupervised; handles streams; novelty-aware |
| **Limitations** | Abstract only |
| **Relevance** | Directly applicable to the news clustering component of our proposed system. |
| **Citation Key** | ustory2023 |

---

### P020 — Time-Aware TDT (Jiang et al. 2021)

| Field | Details |
|---|---|
| **Title** | "Topic Detection and Tracking with Time-Aware Document Embeddings" |
| **Authors** | Hang Jiang, Doug Beeferman, Weiquan Mao, Deb Roy |
| **Year** | 2021 |
| **Venue** | arXiv |
| **URL** | https://arxiv.org/abs/2112.06166 |
| **Open Access** | Yes |
| **Paper Type** | Methodological — Recent |
| **Problem** | Standard TDT models fail to capture temporal nature of events |
| **Input** | News articles with publication timestamps |
| **Method** | Triplet loss architecture for fine-tuning time-aware document embeddings |
| **Output** | Event clusters |
| **Dataset** | TDT benchmark datasets |
| **Strengths** | Temporal awareness in embeddings; handles streaming news |
| **Limitations** | Abstract only |
| **Relevance** | Essential methodology for same-event article grouping with temporal component. |
| **Citation Key** | jiang2021tdt |

---

## Section 7: Multi-Document Summarization

---

### P021 — Multi-News Dataset (Fabbri et al. 2019)

| Field | Details |
|---|---|
| **Title** | "Multi-News: A Large-Scale Multi-Document Summarization Dataset and Abstractive Hierarchical Model" |
| **Authors** | Alexander R. Fabbri, Irene Li, Tianwei She, Suyi Li, Dragomir R. Radev |
| **Year** | 2019 |
| **Venue** | ACL |
| **URL** | https://arxiv.org/abs/1906.01749 |
| **Open Access** | Yes |
| **Paper Type** | Dataset/Benchmark — Foundational |
| **Problem** | Need for large-scale multi-document news summarization benchmark |
| **Input** | Multiple news articles covering the same story |
| **Method** | Pointer-generator abstractive hierarchical model |
| **Output** | Summary of multiple articles |
| **Dataset** | Multi-News (from newser.com) |
| **Strengths** | Multi-document; news domain; human summaries |
| **Limitations** | No credibility labels; no source provenance |
| **Relevance** | Relevant for the evidence summarization component of our system. |
| **Citation Key** | fabbri2019multinews |

---

### P022 — LLM Hallucination in Multi-Document Summarization

| Field | Details |
|---|---|
| **Title** | "From Single to Multi: How LLMs Hallucinate in Multi-Document Summarization" |
| **Authors** | Catarina G. Belém et al. |
| **Year** | 2025 |
| **Venue** | NAACL 2025 Findings |
| **Open Access** | Yes |
| **Paper Type** | State-of-the-art |
| **Problem** | LLMs hallucinate significantly when summarizing multiple documents |
| **Input** | Multiple documents (news + conversation) |
| **Method** | Benchmarking 5 LLMs; manual verification of 700+ insights |
| **Output** | Analysis of hallucination rates and failure modes |
| **Key Finding** | Abstract only — full text not accessed. Title/abstract indicates up to 75% hallucination in MDS. |
| **Strengths** | Quantifies hallucination risk in MDS; benchmarks multiple LLMs |
| **Limitations** | Abstract only |
| **Relevance** | Critical warning: evidence summarization in our system must use hallucination-prevention mechanisms. |
| **Citation Key** | belem2025hallucination |

---

## Section 8: Uncertainty Estimation

---

### P023 — Probabilistic Social Learning for Misinformation

| Field | Details |
|---|---|
| **Title** | "The Probabilistic Social Learning Approach to Misinformation" |
| **Authors** | Guilbeault et al. |
| **Year** | 2020 |
| **Venue** | arXiv |
| **Open Access** | Yes |
| **Paper Type** | Survey/Review |
| **Problem** | Binary misinformation framing increases polarization |
| **Method** | Social network simulations + human judgment studies |
| **Output** | Empirical evidence that probabilistic outputs improve collective accuracy |
| **Strengths** | Validates probabilistic output format; interdisciplinary |
| **Limitations** | Social science focus; ML backend not specified |
| **Relevance** | Validates our hypothesis that credibility estimates should be probabilistic rather than binary. |
| **Citation Key** | guilbeault2020probabilistic |

---

*Additional papers to be added as Agent E (Social Media) results arrive.*

*Last updated: 2026-08-22*
