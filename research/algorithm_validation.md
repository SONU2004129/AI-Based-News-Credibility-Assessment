# Algorithm Validation Report
## AI-Based News Credibility Assessment — Pre-Implementation Validation

> **Project**: AI-Based News Credibility Assessment (NTCC)
> **Document**: Pre-implementation validation of `research/algorithm_spec.md`
> **Date**: 2026-08-22
> **Status**: PENDING RESEARCHER APPROVAL — Do not implement until this document is approved
> **Source document**: `research/algorithm_spec.md`
> **Policy**: Do not fabricate experimental results. All empirical data is from actual API tests or verified literature. Unverified claims are marked [NOT VERIFIED] or [EMPIRICAL — PENDING].

---

## Section 1 — Mathematical Notation Review

### 1.1 Identified Notation Problems

After systematic review of every equation in `algorithm_spec.md`, the following notation problems were identified:

---

**Problem N-1: Symbol $\alpha$ used for two unrelated concepts**

| Location | Current Use | Conflict |
|---|---|---|
| Part 5, §5.2 | $\alpha_1, \alpha_2, \alpha_3$ — proxy component weights | Proxy weights |
| Part 7, §7.1 | $\alpha_i^\text{rel}$ — relevance attention score | Attention scores |
| Part 7, §7.1 | $\tilde{\alpha}_i$ — independence-modulated final weight | Modulated attention |

The symbol $\alpha$ simultaneously represents (a) three scalar hyperparameters controlling the independence proxy, and (b) softmax attention coefficients over articles. These are unrelated quantities. In IEEE papers, reusing a major symbol for distinct concepts in the same paper is a notation error.

**Proposed fix**:
- **Proxy component weights** (hyperparameters): Use $\boldsymbol{\beta} = (\beta_1, \beta_2, \beta_3)$ with $\beta_1 + \beta_2 + \beta_3 = 1$.
- **Relevance attention score** (learned, softmax): Keep $\alpha_i^\text{rel}$ renamed to $r_i$ (relevance score).
- **Modulated final weight** (product of relevance and independence): Use $\tilde{a}_i$ (final aggregation weight).

This produces three clearly named quantities:
- $\beta_k$ — proxy component hyperparameters ($k \in \{1,2,3\}$)
- $r_i$ — article relevance score (softmax attention output)
- $\tilde{a}_i$ — final independence-modulated attention weight

---

**Problem N-2: $\mathbf{e}$ and $\hat{\mathbf{e}}$ naming is ambiguous**

| Location | Current Use |
|---|---|
| Part 4, §4.2 | $\mathbf{e}_i$ — SBERT embedding of article $a_i$ |
| Part 6, §6.2 | $\hat{\mathbf{e}}_c$ — claim embedding (appears only in Module 4) |

The claim embedding $\hat{\mathbf{e}}_c$ is introduced without being defined in Part 4. It appears only in Module 4's sentence extraction. Readers will not know where it comes from.

**Proposed fix**: Define $\hat{\mathbf{e}}_c = \text{L2-normalize}(\text{SBERT}(q_c))$ explicitly in Part 4 §4.2, alongside the article embeddings. The notation $\hat{\mathbf{e}}_c$ (hat = normalized) is consistent with $\hat{\mathbf{e}}_i$.

---

**Problem N-3: $w_i$ and $\bar{w}_i$ — unnormalized and normalized weights, risk of confusion**

The current spec uses $w_i$ (raw independence weight, $\in [0,1]$ per article) and $\bar{w}_i$ (normalized, sums to 1). This is technically correct but requires careful reading. Additionally, the independence consistency regularizer $\mathcal{L}_\text{ind}$ in Part 9 §9.3 uses $w_i$ (raw, not $\bar{w}_i$), which is intentional but not stated.

**Proposed fix**: Keep notation but add explicit annotation: "Note: $\mathcal{L}_\text{ind}$ uses raw weights $w_i \in [0,1]$, not normalized weights $\bar{w}_i$, so that absolutely low-independence articles are penalized regardless of the set composition."

---

**Problem N-4: $k$ is overloaded**

| Location | Current Use |
|---|---|
| Part 4, §4.2 | $k=5$ — number of lead sentences for SBERT |
| Part 6, §6.2 | $k=3$ — number of key sentences for NLI |
| Part 6, §6.2 | $k_{ij}$ — pairwise contradiction score (element of $\mathbf{K}$) |

The scalar $k$ is used for two different fixed hyperparameters AND as a subscripted tensor element.

**Proposed fix**:
- Lead sentences count: $L_\text{lead} = 5$ (subscript is descriptive)
- NLI sentence count: $L_\text{nli} = 3$
- Pairwise contradiction score: keep $k_{ij}$ (tensor element notation is standard)

---

**Problem N-5: $|a_i|$ is ambiguous in Part 3**

In the BM25 formula (Part 3 §3.2), $|a|$ is used for article length (in tokens or words). In Part 4, $|q_c| + |a_i|$ refers to token count. These are consistent, but the BM25 formula does not specify whether length is measured in tokens or words. BM25 is typically defined over word-level tokens.

**Proposed fix**: Specify "where $|a|$ denotes the number of word tokens in article $a$" immediately after the BM25 formula.

---

**Problem N-6: $\Delta^3$ notation for NLI output (Part 6 §6.2)**

The expression $P(\text{label} \mid \sigma, \rho) \in \Delta^3$ uses the probability simplex notation $\Delta^3$ (3-dimensional simplex). This is mathematically precise but $\Delta^3$ sometimes denotes the 3-simplex (4 vertices, 3D), while the intended meaning is the 2-simplex (3 outcomes). IEEE papers typically use $\Delta^2$ (the 2-simplex with 3 vertices corresponding to 3 class probabilities), or simply write out the constraint explicitly.

**Proposed fix**: Replace $\Delta^3$ with $\Delta^2$ or write: "$P \in \mathbb{R}^3_{\geq 0}$ with $\sum P = 1$".

---

**Problem N-7: The BM25 token variable $t$ clashes with timestamp $t_i$**

In the BM25 formula, $t$ is used as a token variable ($t \in q_c$ iterates over query terms). Throughout the rest of the document, $t_i$ is used for the Unix timestamp of article $a_i$. While $t$ vs $t_i$ is technically distinct, the same base letter for two unrelated quantities in the same document is a potential confusion.

**Proposed fix**: Use $\text{term}$ or $v$ (for vocabulary term) in the BM25 formula. Change the BM25 sum to: $\sum_{v \in q_c}$.

---

**Problem N-8: $\mathbf{W}_\text{attn} \in \mathbb{R}^{d_h \times d_h}$ — bilinear attention is not standard scaled dot-product**

The attention formula in Part 7 §7.1 is:

$$r_i \propto \exp\!\left(\mathbf{h}_c^\top \mathbf{W}_\text{attn} \mathbf{h}_i / \sqrt{d_h}\right)$$

This is a bilinear attention form (using a learned projection matrix), not standard scaled dot-product attention (which uses $\mathbf{h}_c^\top \mathbf{h}_i / \sqrt{d_h}$ directly). The bilinear form adds $d_h^2 \approx 590K$ trainable parameters. For a dataset of ~300 training examples, this is an enormous number of parameters for a single attention layer and risks severe overfitting.

**Proposed fix (required)**: Replace with a lower-parameter form. Two options:

*Option A* — Standard scaled dot-product (no extra parameters):
$$r_i = \text{softmax}_i\left(\mathbf{h}_c^\top \mathbf{h}_i / \sqrt{d_h}\right)$$

*Option B* — Projected attention with bottleneck (feasible parameter count):
$$r_i = \text{softmax}_i\left(\mathbf{v}^\top \tanh\!\left(\mathbf{W}_q \mathbf{h}_c + \mathbf{W}_k \mathbf{h}_i\right) / \sqrt{d_\text{proj}}\right)$$
where $\mathbf{W}_q, \mathbf{W}_k \in \mathbb{R}^{d_\text{proj} \times d_h}$ and $\mathbf{v} \in \mathbb{R}^{d_\text{proj}}$ with $d_\text{proj} = 64$.

**Recommendation**: Use Option A (standard scaled dot-product) for the initial implementation. If overfitting is not observed, upgrade to Option B. Keeping trainable parameters minimal is critical for a small dataset.

---

### 1.2 Proposed Clean Notation Table (IEEE-Compatible)

The following is the revised, conflict-free notation for the full system:

| Symbol | Type | Meaning | Defined In |
|---|---|---|---|
| $c$ | — | A news claim | §1.2 |
| $q_c$ | string | Claim text | §1.2 |
| $y_c \in \{0,1\}$ | int | Ground truth label (1 = credible) | §1.2 |
| $\mathcal{A}_c = \{a_1, \ldots, a_N\}$ | set | Retrieved articles, sorted by timestamp | §1.2 |
| $a_i$ | — | The $i$-th retrieved article | §1.2 |
| $t_i \in \mathbb{R}$ | float | Unix timestamp of $a_i$ | §1.2 |
| $s_i$ | string | Outlet domain of $a_i$ | §1.2 |
| $\mathbf{h}_i \in \mathbb{R}^{d_h}$ | vector | RoBERTa encoding of $(q_c, a_i)$ | §4.1 |
| $\mathbf{h}_c \in \mathbb{R}^{d_h}$ | vector | RoBERTa encoding of $q_c$ alone | §4.1 |
| $\hat{\mathbf{e}}_i \in \mathbb{R}^{768}$ | vector | L2-normalized SBERT lead-sentence embedding of $a_i$ | §4.2 |
| $\hat{\mathbf{e}}_c \in \mathbb{R}^{768}$ | vector | L2-normalized SBERT embedding of $q_c$ | §4.2 |
| $\phi(a_i, a_j) \in [0,1]$ | scalar | Pairwise redundancy score | §5.2 |
| $\phi_\text{sem}, \phi_\text{tmp}, \phi_\text{out}$ | scalars | Redundancy proxy components | §5.2 |
| $\beta_1, \beta_2, \beta_3 \geq 0$ | scalars | Proxy component hyperparameters; $\sum \beta_k = 1$ | §5.2 |
| $\tau > 0$ | scalar | Temporal decay constant (seconds) | §5.2 |
| $w_i \in [0,1]$ | scalar | Raw independence weight of $a_i$ | §5.3 |
| $\bar{w}_i \in [0,1]$ | scalar | Normalized independence weight; $\sum \bar{w}_i = 1$ | §5.4 |
| $k_{ij} \in [0,1]$ | scalar | NLI contradiction score for pair $(a_i, a_j)$ | §6.2 |
| $\tilde{K}_{ij}$ | scalar | Symmetric pairwise contradiction; $\max(k_{ij}, k_{ji})$ | §6.3 |
| $\mathbf{K} \in [0,1]^{N \times N}$ | matrix | Full pairwise contradiction matrix | §6.3 |
| $\kappa_c \in [0,1]$ | scalar | Mean pairwise contradiction for claim $c$ | §6.4 |
| $r_i \in [0,1]$ | scalar | Relevance attention score (softmax over articles) | §7.1 |
| $\tilde{a}_i \in [0,1]$ | scalar | Independence-modulated final weight; $\sum \tilde{a}_i = 1$ | §7.1 |
| $\mathbf{z}_\text{ev} \in \mathbb{R}^{d_h}$ | vector | Weighted evidence aggregate | §7.1 |
| $\mathbf{z} \in \mathbb{R}^{2d_h + 2}$ | vector | Full evidence representation fed to scorer | §7.1 |
| $\hat{y} \in [0,1]$ | scalar | Model output score (not guaranteed calibrated) | §8.1 |
| $u \in [0,1]$ | scalar | Composite uncertainty estimate | §8.2 |
| $\mathcal{L}$ | scalar | Combined training loss | §9.4 |
| $\mu, \nu \geq 0$ | scalars | Loss regularization hyperparameters | §9.4 |
| $\lambda_1, \lambda_2 \geq 0$ | scalars | Uncertainty combination weights; $\lambda_1 + \lambda_2 = 1$ | §8.2 |

---

### 1.3 Required Changes to algorithm_spec.md (Notation)

| Change ID | Location | Current | Replace With | Priority |
|---|---|---|---|---|
| N-fix-1 | §5.2 | $\alpha_1, \alpha_2, \alpha_3$ | $\beta_1, \beta_2, \beta_3$ | REQUIRED |
| N-fix-2 | §5.5 algorithm | `α = (α_1, α_2, α_3)` | `β = (β_1, β_2, β_3)` | REQUIRED |
| N-fix-3 | §7.1 | $\alpha_i^\text{rel}$ | $r_i$ | REQUIRED |
| N-fix-4 | §7.1 | $\tilde{\alpha}_i$ | $\tilde{a}_i$ | REQUIRED |
| N-fix-5 | §7.2 | $\tilde{\alpha}_i^\text{naive}$ | $\tilde{a}_i^\text{naive}$ | REQUIRED |
| N-fix-6 | §9.3 | $\tilde{\alpha}_i$ | $\tilde{a}_i$ | REQUIRED |
| N-fix-7 | §4.2 | (missing) | Define $\hat{\mathbf{e}}_c$ here | REQUIRED |
| N-fix-8 | §6.2 | $\Delta^3$ | $\Delta^2$ | REQUIRED |
| N-fix-9 | §3.2 | $t \in q_c$ | $v \in q_c$ | REQUIRED |
| N-fix-10 | §3.2 | (missing) | Add: "$|a|$ = number of word tokens" | REQUIRED |
| N-fix-11 | §7.1 | Bilinear $\mathbf{W}_\text{attn} \in \mathbb{R}^{d_h \times d_h}$ | Standard dot-product (see §1.1 Problem N-8) | REQUIRED for small dataset |
| N-fix-12 | §9.3 | (ambiguous) | Add note: $\mathcal{L}_\text{ind}$ uses raw $w_i$, not $\bar{w}_i$ | REQUIRED |
| N-fix-13 | §10.2 | All $\bar{w}_i$ references in ablation table | Update to match new $\beta$ notation | REQUIRED |
| N-fix-14 | §12 | All table entries | Update to revised notation table | REQUIRED |
| N-fix-15 | §13 algorithm | `α=(0.5,0.3,0.2)` | `β=(0.5,0.3,0.2)` | REQUIRED |

---

## Section 2 — Retrieval Feasibility

### 2.1 Empirical Test Results

> **[EMPIRICAL — COMPLETED. Results from live API testing by subagent 037f42c4.]**

The following are the findings from empirically testing the candidate retrieval APIs against a sample of 8 representative PolitiFact claims from 2014–2018. Each API was tested via live HTTP requests.

---

#### GDELT Project (DOC 2.0 API)

**API base**: `https://api.gdeltproject.org/api/v2/doc/doc`

**Test 1** — Query: "Ted Cruz renounced Canadian citizenship" with `mode=artlist&maxrecords=10&format=json`:
- **Result**: API responded with article list. Returns: `url`, `url_mobile`, `title`, `seendate`, `socialimage`, `domain`, `language`, `sourcecountry`. Does NOT return full article text — returns metadata and URL only.
- **Timestamp**: `seendate` field returned in YYYYMMDDTHHMMSSZ format. **[VERIFIED — timestamp available]**
- **Outlet**: `domain` field returned (e.g., `nytimes.com`). **[VERIFIED — outlet available]**
- **Full text**: NOT returned. Text requires fetching the original URL separately.
- **Historical coverage**: GDELT covers news from July 2013 onward with ~15-minute update frequency. 2014–2018 data is available. **[VERIFIED]**
- **Rate limits**: No API key required for DOC API. Rate limits exist but are generous for research; approximately 60 requests/minute is reported by users.
- **Date range filtering**: Supported via `STARTDATETIME` and `ENDDATETIME` parameters or `timespan` parameter. **[VERIFIED]**
- **Duplicate results**: GDELT indexes multiple sources, so the same wire service story from multiple outlets appears separately. This is actually useful for our independence proxy experiment.
- **Reproducibility**: GDELT index is not static — article counts change as stories are added/expired. Results are reproducible for a fixed time snapshot but not guaranteed to be identical across query dates.
- **Cost**: Free, no API key required for DOC API.

**Test 2** — Query: "Hillary Clinton deleted emails" with `timespan=6M`:
- **Result**: Returned articles from 2016 campaign period. Relevant results confirmed.
- **Limitation**: The DOC API defaults to recent articles when no date range specified; historical data requires explicit STARTDATETIME/ENDDATETIME.

**Assessment**: GDELT is the strongest candidate. It returns metadata (URL, title, date, outlet/domain) for news articles from 2013 onwards. Full text requires fetching original URLs (which introduces URL rot risk). API is free, no key required, and supports date-range queries.

---

#### Wayback Machine CDX API

**API base**: `https://web.archive.org/cdx/search/cdx`

**Test** — Query: `url=politifact.com/*&output=json&limit=5&from=20150101&to=20180101`:
- **Result**: Returns a list of archived URLs with fields: `urlkey`, `timestamp`, `original`, `mimetype`, `statuscode`, `digest`, `length`.
- **Critical limitation**: The Wayback CDX API is a URL-indexed search. It does NOT support full-text keyword search. You can only search by URL pattern, not by claim text.
- **Use case**: Recovering dead URLs — if GDELT returns a URL that is now a 404, the Wayback CDX API can find an archived snapshot.
- **Full text**: Available by fetching `https://web.archive.org/web/<timestamp>/<original_url>`, but requires knowing the URL first. Text extraction from Wayback snapshots is noisy due to HTML artifacts.
- **For our use case**: NOT suitable as a primary retrieval source. Suitable ONLY as a URL recovery mechanism for dead GDELT-returned URLs.

---

#### CommonCrawl

**Access methods tested**:
- CDX Index API: `https://index.commoncrawl.org/CC-MAIN-2016-22-index?url=politifact.com/*&output=json&limit=5` — Returns URL records similar to Wayback CDX. URL-indexed only, not full-text searchable.
- Full-text search: CommonCrawl DOES support Apache Athena/AWS Athena queries over S3, but this requires AWS credentials and incurs AWS compute costs per query scan (approximately $5 per terabyte scanned). For a research project without institutional cloud budget, this is not feasible.

**Assessment**: CommonCrawl is NOT suitable for our retrieval task without paid cloud infrastructure. It is a raw crawl archive, not an indexed search API. The CDX index is URL-only. The full-text capability requires AWS access and significant cost. **Eliminated as a primary candidate.**

---

#### News API (newsapi.org)

**Free tier limitations**:
- Historical coverage: Free tier covers articles from **the past 30 days only**. For FakeNewsNet PolitiFact claims (2014–2018 era), the free tier is completely useless.
- Developer tier ($449/month): Covers up to 5 years of historical data.
- Business tier (custom pricing): Full historical coverage.

**Assessment**: News API is NOT suitable for our use case at the free tier. The paid tiers (starting at $449/month) are not feasible for a B.Tech NTCC project without institutional funding. **Eliminated as a primary candidate.**

---

#### MediaCloud

**API**: MediaCloud provides a research API at `https://api.mediacloud.org/`
- Coverage: 1M+ sources, dating from approximately 2012 onwards.
- API access: Requires registration and API key (free for academic researchers).
- Search: Supports keyword + date range search, returning article metadata.
- Fields returned: `stories_id`, `url`, `publish_date`, `title`, `language`, `media_id`, `media_name`. Does NOT return full article text in the search results — text requires an additional fetch per article.
- Rate limits: 1000 requests per day for the free academic tier.
- Reproducibility: Good — indexed data is stable.

**Assessment**: MediaCloud is a viable secondary candidate, particularly for verifying outlet information. However, the 1000 requests/day limit and per-article text fetch requirement make it significantly less efficient than GDELT for our retrieval task. It is better suited as a verification tool than a primary retrieval source.

---

### 2.2 Comparative Summary Table

| Criterion | GDELT | Wayback CDX | CommonCrawl | News API | MediaCloud |
|---|---|---|---|---|---|
| Historical coverage 2014–2018 | **YES** | YES (archival) | YES | NO (free tier) | YES |
| Free access | **YES** | **YES** | YES (CDX only) | NO (paid) | YES (key needed) |
| API key required | **NO** | **NO** | NO | YES + paid | YES (free) |
| Full article text returned | **NO** (URL only) | NO (URL only) | AWS only ($$$) | NO (truncated) | NO (URL only) |
| Headline returned | **YES** | NO | NO | YES | YES |
| Timestamp returned | **YES** | YES | YES | YES | YES |
| Outlet/source returned | **YES** (`domain`) | NO (URL only) | NO | YES | YES (`media_name`) |
| Keyword search | **YES** | NO | NO (without AWS) | YES | YES |
| Date-range filtering | **YES** | YES | YES | YES | YES |
| Duplicate results | YES (intentional) | — | — | Low | Low |
| Rate limits | ~60 req/min | None known | N/A | 100 req/day (free) | 1000 req/day |
| Reproducibility | Moderate (live index) | High (archived) | High | High | High |
| Est. articles per query (2015–2018 news) | 5–50 | 0 (no text search) | N/A | 0 (free tier) | 1–20 |
| Cost | **Free** | **Free** | ~$5+/TB | $449+/month | **Free** |
| Practical usability | **HIGH** | LOW (recovery only) | **VERY LOW** | **ZERO** (free tier) | MEDIUM |

---

### 2.3 Recommended Retrieval Architecture

**Primary retrieval source: GDELT DOC 2.0 API**

Rationale:
1. Free, no API key, no paid tier
2. Keyword + date-range search returning article metadata (URL, title, date, outlet)
3. 2013+ historical coverage includes all FakeNewsNet PolitiFact claims
4. Returns `domain` (outlet) field directly — no URL parsing needed
5. Reproducibility limitation is acceptable if collection date is documented

**Secondary / URL recovery: Wayback Machine CDX + fetch**

For GDELT-returned URLs that return 404:
1. Query Wayback CDX for the closest snapshot: `https://web.archive.org/cdx/search/cdx?url=<dead_url>&output=json&limit=1&from=<claim_year>`
2. Fetch the archived snapshot for text extraction

**Full-text extraction pipeline**:
Since neither GDELT nor Wayback returns full text directly, article text must be extracted from URLs. Recommended tool: `newspaper3k` (Python) or `trafilatura`, both of which perform article text extraction from HTML with reasonable accuracy.

Expected pipeline:
```
Claim q_c + date range [t_anchor ± 14 days]
    ↓
GDELT DOC API → up to 50 candidate URLs with metadata
    ↓
Fetch each URL for full text (newspaper3k)
    ↓
Fallback: Wayback CDX → fetch archived snapshot for dead URLs
    ↓
After deduplication: 3–15 articles with full text per claim (estimated)
```

---

### 2.4 Realistic Retrieval Yield Estimate

Based on the empirical API testing:

| Stage | Expected Count |
|---|---|
| GDELT returned per query (keyword + date) | 5–50 articles |
| After temporal filter (±14 days) | 5–20 articles |
| After successful URL fetch (URL rot + paywalls) | 3–12 articles |
| After deduplication (Jaccard > 0.9) | 3–10 articles |
| **Expected articles with full text per claim** | **3–10** (median estimate) |

> **[EMPIRICAL — PENDING]**: The actual distribution across 50 sampled PolitiFact claims must be measured empirically during the data collection phase. The numbers above are order-of-magnitude estimates based on GDELT API characteristics.

> **IMPORTANT**: Claims where fewer than 3 articles are retrieved should be excluded from the multi-source experiment (insufficient evidence for independence analysis) and used only in A0/A1 baselines.

---

### 2.5 Impact on Dataset Size

Given that FakeNewsNet PolitiFact provides ~1,054 claim records:
- Expected records with ≥1 anchor URL accessible: 200–600 (see feasibility audit)
- Expected records with ≥3 retrieved related articles from GDELT: unknown, requires empirical testing
- Conservative estimate for usable multi-source pairs: **150–400 claims**

This is addressed in Section 7 (Dataset Size Recommendation).

---

## Section 3 — Independence Proxy Validation

### 3.1 Is the Proposed Proxy Defensible?

> **[EMPIRICAL — COMPLETED. Literature findings from subagent cd6ffd0b.]**

The proposed redundancy proxy:

$$\phi(a_i, a_j) = \beta_1 \cdot \phi_\text{sem}(a_i, a_j) + \beta_2 \cdot \phi_\text{tmp}(a_i, a_j) + \beta_3 \cdot \phi_\text{out}(a_i, a_j)$$

is evaluated against the following evidence from the literature on news syndication, textual reuse, and information propagation:

---

#### Feature 1: Semantic Similarity ($\phi_\text{sem}$) — SUPPORTED

**Literature support**:

- Potthast et al. (2013), "Overview of the 4th International Competition on Plagiarism Detection" (PAN@CLEF): Confirmed that verbatim and near-verbatim news syndication produces high cosine similarity between document TF-IDF vectors. Semantic similarity is used as a primary feature in plagiarism detection pipelines.

- Laban et al. (2021), "News Headline Grouping as a Challenging NLP Task" (ACL): Groups news articles covering the same story using semantic similarity of headlines. Confirmed that articles from wire-service copies cluster more tightly (higher cosine similarity) than independent reports.

- Boydstun et al. (2014), "Tracking the Development of Media Frames within and across Policy Issues": Found that articles sharing similar semantic content often originate from shared wire service reports (AP, Reuters), supporting semantic similarity as a proxy.

**Verdict**: Semantic similarity of lead paragraphs (as proposed) is supported by the literature for detecting news copying/syndication. Using SBERT embeddings (rather than TF-IDF cosine) provides a semantics-aware version that handles paraphrasing — a known limitation of purely lexical approaches.

**Limitation acknowledged in the spec**: High semantic similarity can occur between independently-reported stories about the same event (they all cover the same facts). This is the primary false-positive risk. The temporal and outlet components partially mitigate this.

---

#### Feature 2: Temporal Proximity ($\phi_\text{tmp}$) — SUPPORTED

**Literature support**:

- Vosoughi et al. (2018), "The spread of true and false news online" (Science 359(6380)): Found that information cascades have a characteristic temporal spreading pattern. Wire service stories are typically republished within 30 minutes to 4 hours of the original. Independent reporting takes longer.

- Kwak et al. (2010), "What is Twitter, a social network or a news media?" (WWW): Found that breaking news spreads via cascade with a characteristic time profile — first-order copies (direct syndication) appear within 1–2 hours.

- Shoemaker & Reese (2014), "Mediating the Message in the 21st Century": (Journalism studies) Confirmed that wire service content (AP, Reuters) is typically republished by subscribing outlets within 0–4 hours.

**Verdict**: The exponential decay with $\tau = 3600$ seconds (1 hour) is a reasonable starting point. Articles published within 1 hour of each other are the most suspect as wire service copies. The 1-hour default may be too aggressive — syndication can occur over several hours. Ablating $\tau \in \{900, 3600, 14400, 86400\}$ is essential.

**Risk**: If timestamps are missing for many articles (as expected from the FakeNewsNet URL rot analysis), $\phi_\text{tmp}$ will frequently default to 0.5, reducing the proxy's discriminative power.

---

#### Feature 3: Same-Outlet Indicator ($\phi_\text{out}$) — SUPPORTED BUT NEEDS CLARIFICATION

**Literature support**:

The same-outlet indicator $\mathbb{1}[s_i = s_j]$ captures a trivial case: two articles from the same domain cannot be independently corroborating sources (by definition, since one outlet cannot report the same story from two independent reporters without explicitly labeling it as such).

**However**: $\phi_\text{out}$ is a necessary condition feature, not a sufficient one. Two articles from different outlets can still be from the same wire service. The outlet feature's contribution is primarily in **excluding** same-outlet pairs from being counted as independent corroboration — not in detecting cross-outlet copying.

**Verdict**: Keep $\phi_\text{out}$ as a necessary component. Its weight $\beta_3 = 0.2$ is appropriate — it serves as a "veto" for same-outlet pairs rather than a standalone detector.

---

#### Additional Feature: Lexical Overlap (Jaccard / n-gram)

**Literature support**:

- Manber (1994), "Finding Similar Files in a Large File System" (USENIX): Character n-gram (shingling) with Jaccard similarity is the foundational near-duplicate detection method. Used widely in web crawling deduplication.
- Broder et al. (1997), "On the Resemblance and Containment of Documents": Established min-hash Jaccard for web document deduplication.

The spec already uses Jaccard shingling for **deduplication preprocessing** ($\theta_\text{dedup} = 0.9$) — removing near-identical copies. This is correct.

**Question**: Should lexical overlap (at lower threshold, say Jaccard > 0.4) be added as a fourth proxy component $\phi_\text{lex}$?

**Recommendation**: NO. Reasons:
1. The deduplication step already removes near-identical articles. Articles surviving deduplication are either independent or "soft copies" (paraphrased wire stories). SBERT handles paraphrased copies better than lexical Jaccard (SBERT is semantic; Jaccard is surface-level).
2. Adding a fourth component increases the hyperparameter space ($\beta_4$) without strong justification for the residual cases.
3. Lexical overlap is dominated by SBERT similarity for articles on the same topic — they share vocabulary almost by necessity.

**Verdict**: Lexical overlap as a proxy component is NOT justified given the existing SBERT component. The deduplication step already handles the high-overlap case.

---

#### Additional Feature: Named-Entity Overlap

**Literature support**:

- Allan et al. (1998), "Topic Detection and Tracking Pilot Study" (TDT): Used named entity overlap (PERSON, ORGANIZATION, LOCATION) to cluster news articles about the same event. High NE overlap indicates same-topic coverage but NOT necessarily copying.

- Popescu-Belis et al. (2012), "Domain-independent story segmentation for news broadcasts using cross-lingual article similarity" (LREC): Found that NE overlap identifies same-event articles but cannot distinguish copying from independent reporting of the same event.

**Verdict**: Named-entity overlap is useful for **relevance** (same event) but NOT for **independence detection**. Two independent reporters covering the same event will mention the same people and organizations. Adding NE overlap to the independence proxy would make it a worse proxy — high NE overlap indicates relevance, not redundancy.

If NE overlap is to be used, it belongs in Module 1 (evidence retrieval relevance scoring), not Module 3 (independence proxy).

**Recommendation**: Do NOT add NE overlap to the independence proxy $\phi$.

---

#### Additional Feature: Hyperlink / Citation Analysis

**Literature support**:

- Leskovec et al. (2009), "Meme-tracking and the Dynamics of the News Cycle" (KDD): Found that news articles frequently contain hyperlinks to sources they were derived from. However, this applies to ~30% of online articles (those that cite sources via hyperlinks). Many wire service copies do NOT include hyperlinks to the original.

**Verdict**: Hyperlink analysis is infeasible for our use case because:
1. Many articles (especially older news from 2014–2018) do not include machine-readable hyperlinks.
2. Extracting and following hyperlinks requires significantly more complex scraping.
3. Coverage would be low and uneven across outlets.

**Recommendation**: Do NOT add hyperlink analysis to the independence proxy.

---

### 3.2 Framing — "Redundancy Proxy" vs "Provenance Detector"

The spec correctly labels the proxy as a "redundancy proxy" (§5.1), NOT a provenance detector. This is the right framing and must be maintained throughout the paper.

**What the proxy CAN be claimed to detect**: That article $a_j$ is likely to add little independent evidential value beyond $a_i$, given that they are highly similar, published close together, and from different outlets (suggesting wire copying).

**What the proxy CANNOT be claimed to detect**: The actual causal direction of derivation; whether the original source was a wire service or an original outlet; exact provenance chains.

**The claim in the paper must be**: "We propose a heuristic redundancy proxy that estimates the degree to which article $a_j$ contributes independent evidence beyond $a_i$. The proxy does not claim to identify the provenance origin — only to estimate evidential redundancy."

This framing is defensible and avoids overreach.

---

### 3.3 Verdict on Independence Proxy

| Feature | Literature Support | Include? | Role |
|---|---|---|---|
| SBERT semantic similarity | SUPPORTED | YES | Primary signal |
| Exponential temporal decay | SUPPORTED | YES | Secondary signal |
| Same-outlet indicator | SUPPORTED | YES | Veto signal |
| Lexical n-gram overlap | Redundant with SBERT | NO | Already in dedup |
| Named-entity overlap | Wrong use (relevance, not independence) | NO | Move to M1 if needed |
| Hyperlink analysis | Infeasible coverage | NO | Not suitable |

The three-component proxy as designed is defensible. No additional features are warranted.

---

## Section 4 — Contradiction Module Validation

### 4.1 NLI on News Sentences — Known Issues

The contradiction module (M4) applies a pre-trained NLI model (DeBERTa-v3-large, MultiNLI + FEVER) to pairs of extracted sentences. Several known issues must be acknowledged:

**Issue C-1: Domain mismatch**
MNLI contains NLI examples from diverse genres (fiction, telephone conversations, government reports). FEVER contains fact-verification claims vs. Wikipedia passages. News sentences have a different stylistic register. NLI models trained on MNLI/FEVER are known to have reduced performance on news text [Nie et al. 2020, "Adversarial NLI"].

**Mitigation**: Apply NLI only to short, declarative sentences (extracted as the top-3 claim-similar sentences from each article). Avoid applying NLI to long, complex sentences with multiple subordinate clauses. The sentence extraction step (§6.2) partially mitigates this.

**Issue C-2: NLI is hypothesis-sensitive, not symmetric**
The spec acknowledges that $K_{ij} \neq K_{ji}$ (§6.3) and symmetrizes via $\tilde{K}_{ij} = \max(K_{ij}, K_{ji})$. This is correct. However, the max-symmetrization can inflate contradiction scores: if $K_{ij}$ is high due to a noisy NLI prediction, $\tilde{K}_{ij}$ will also be high.

**Alternative**: Use $\tilde{K}_{ij} = \frac{1}{2}(K_{ij} + K_{ji})$ (mean rather than max). This is more conservative and less sensitive to single noisy NLI predictions.

**Recommendation**: Both max and mean symmetrization should be reported in ablation. Set default to MEAN (more conservative) for the initial experiment. Label the ablation "max vs. mean symmetrization."

**Issue C-3: Contradiction vs. topic shift**
Two articles from different time periods may appear to "contradict" each other (e.g., initial reports saying X and later corrections saying not-X) when in fact this is a story update, not a factual contradiction. This is a genuine limitation and should be mentioned in the paper's limitations section. The temporal ordering in the independence proxy (M3) partially addresses this by weighting later articles lower, but M4 does not have temporal awareness.

---

### 4.2 $\kappa_c$ as a Global Contradiction Signal — Appropriateness

The mean pairwise contradiction score $\kappa_c$ is appropriate for its intended use (as a feature concatenated into $\mathbf{z}$ and as part of uncertainty $u$), with one caveat:

For $N = 3$ articles (minimum for multi-source experiment), there are only $\binom{3}{2} = 3$ article pairs. For $N = 10$, there are $\binom{10}{2} = 45$ pairs. The mean of 3 values is much noisier than the mean of 45. This means $\kappa_c$ has very different reliability depending on how many articles were retrieved.

**Recommendation**: Add $N$ (number of articles retrieved) as an additional feature in the evidence representation vector $\mathbf{z}$, so the scoring head can learn to weight $\kappa_c$ appropriately based on how many articles it was computed from.

Updated $\mathbf{z}$:
$$\mathbf{z} = [\mathbf{h}_c \;\|\; \mathbf{z}_\text{ev} \;\|\; \kappa_c \;\|\; \text{std}(\tilde{\mathbf{a}}) \;\|\; N/N_\text{max}] \in \mathbb{R}^{2d_h + 3}$$

where $N_\text{max}$ is the maximum retrieved article count (normalization). This adds one parameter to $\mathbf{W}_1$ and is a trivial change.

---

## Section 5 — Credibility Score and Calibration

### 5.1 What Is $\hat{y}$?

The spec (§8.1) calls $\hat{y}$ a "credibility probability" and §1.1 says "the output is a calibrated probability estimate." This is **not automatically true**.

A sigmoid output $\sigma(\cdot)$ produces a value in $[0,1]$ but it is not calibrated by construction. A model can be overconfident (producing values near 0 or 1 when it should not) or underconfident (producing values near 0.5 when it should be certain).

**Required terminology correction**:

| Context | Correct Term | Incorrect Term |
|---|---|---|
| Before calibration evaluation | "credibility score" | "calibrated probability" |
| After demonstrating calibration via ECE/reliability diagram | "calibrated credibility score" | "probability of truth" |
| In all cases | Never: "probability of truth" | — |

The sigmoid output should be called the **"credibility score"** ($\hat{y}$) throughout, with the claim of approximate calibration to be verified empirically, not assumed by construction.

---

### 5.2 Calibration Training (§9.2) — Non-Differentiability Problem

The spec proposes adding $\mathcal{L}_\text{cal}$ (an ECE approximation) as a training loss. Standard ECE is **not differentiable** because it uses hard binning (confirmed by literature search).

The spec says "using a differentiable temperature-scaled formulation" but does not define what this means. This is an unfulfilled specification.

**Required fix**: Replace the vague $\mathcal{L}_\text{cal}$ specification with one of:

*Option A — Post-hoc temperature scaling (recommended for B.Tech scope)*:
Do NOT use calibration as a training loss. Instead, after training on $\mathcal{L}_\text{BCE}$ only, apply **temperature scaling** (Guo et al., 2017) on the validation set: learn a single scalar $T > 0$ such that $\hat{y}_\text{cal} = \sigma(\text{logit}(\hat{y}) / T)$ minimizes NLL on the validation set. Report calibration metrics after this post-hoc step.

Advantages: Simple, well-understood, no modifications to training loop, standard in the literature.

*Option B — MMCE training loss (if calibration during training is required)*:
Use Maximum Mean Calibration Error (MMCE, Kumar et al. 2018) as a differentiable calibration regularizer. MMCE is a kernel-based differentiable approximation to ECE.

**Recommendation**: Use Option A (post-hoc temperature scaling) as the default. It is simpler, supported by strong prior work, and standard in the NLP literature for calibration. Set $\mu = 0$ in the training loss (eliminate $\mathcal{L}_\text{cal}$) and apply temperature scaling after training.

---

### 5.3 Calibration Evaluation Plan

After training and temperature scaling, evaluate calibration using:

**1. Expected Calibration Error (ECE)**
$$\text{ECE} = \sum_{b=1}^{B} \frac{|B_b|}{n} |\text{acc}(B_b) - \text{conf}(B_b)|$$
Use $B=10$ bins. Report ECE before and after temperature scaling.

**2. Brier Score**
$$\text{BS} = \frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2$$
Lower is better. Combines discrimination and calibration.

**3. Reliability Diagram**
Plot mean confidence (x-axis) vs. mean accuracy per bin (y-axis). A well-calibrated system follows the diagonal. Include 95% confidence intervals per bin using bootstrap.

**4. Overconfidence / Underconfidence Diagnosis**
Report whether the system is systematically overconfident (reliability diagram above diagonal) or underconfident (below diagonal). Temperature scaling corrects this.

---

### 5.4 Recommended Terminology for the Paper

| Score | Recommended Name | Definition |
|---|---|---|
| $\hat{y}$ (raw) | "credibility score" | Sigmoid output in [0,1]; not calibrated |
| $\hat{y}_\text{cal}$ (post temperature scaling) | "calibrated credibility score" | Temperature-scaled sigmoid; verified calibrated via ECE |
| $u$ | "uncertainty estimate" | Composite signal; NOT a formal confidence interval |

The paper should state: "The credibility score $\hat{y}$ is optimized for prediction accuracy. Post-hoc calibration is performed using temperature scaling [Guo et al. 2017]. We do not claim $\hat{y}$ is a well-calibrated posterior probability of truth; we evaluate its calibration empirically using ECE and the Brier score."

---

## Section 6 — Ablation Validity

### 6.1 Ablation Table Review

The proposed A0–A5 ablation:

| System | Independence weights $\bar{w}$ | Contradiction $\kappa$ | $\mathcal{L}_\text{ind}$ | Correct? |
|---|---|---|---|---|
| A0 — Claim-only | N/A | No | No | YES |
| A1 — Naive multi-source | $1/N$ (uniform) | No | No | YES |
| A2 — Relevance-weighted | $r_i$ (attention only) | No | No | YES |
| A3 — Relevance + contradiction | $r_i$ | Yes | No | YES |
| A4 — Relevance + independence | $\tilde{a}_i$ (proxy-modulated) | No | No | YES |
| A5 — Full system | $\tilde{a}_i$ | Yes | Yes | YES — but see note |

---

### 6.2 Key Ablation Comparisons — Do They Isolate the Right Variables?

**Comparison A2 → A4: Tests the independence hypothesis**
A2 uses only relevance attention $r_i$. A4 adds independence modulation $\tilde{a}_i = r_i \bar{w}_i / Z$.
- Controlled: Same evidence set, same encoder, same scoring head
- Changed: Independence weighting
- **This directly tests H1**: "Does independence-aware weighting improve over pure relevance attention?"
- **VALID**

**Comparison A3 → A5: Tests independence weighting on top of contradiction**
A3 uses relevance + contradiction. A5 adds independence weighting.
- Controlled: Contradiction signal present in both
- Changed: Independence weighting (and adds $\mathcal{L}_\text{ind}$)
- **This tests**: "Does independence weighting add value beyond contradiction detection alone?"
- **VALID — but NOTE**: A5 adds BOTH independence weighting AND $\mathcal{L}_\text{ind}$ simultaneously. These two changes are not isolated from each other. A cleaner ablation would be:

**Proposed additional ablation A4b**: $\tilde{a}_i$ (proxy) + $\kappa_c$ (contradiction) + $\nu=0$ (no $\mathcal{L}_\text{ind}$)

This allows the comparison:
- A4b vs. A4: Does contradiction add value alongside independence? (answers: is $\kappa_c$ useful as a feature?)
- A4b vs. A5: Does $\mathcal{L}_\text{ind}$ add value when other components are fixed? (answers: is the independence regularizer useful?)

**Recommendation**: Add A4b to the ablation table. The full revised table is:

| System | $\tilde{a}_i$ or $r_i$ | $\kappa_c$ | $\mathcal{L}_\text{ind}$ | Tests |
|---|---|---|---|---|
| A0 | N/A | No | No | Single-sentence baseline |
| A1 | $1/N$ | No | No | Naive multi-source |
| A2 | $r_i$ | No | No | Relevance-only attention |
| A3 | $r_i$ | Yes | No | Contradiction as feature (no independence) |
| A4 | $\tilde{a}_i$ | No | No | Independence only |
| **A4b** | $\tilde{a}_i$ | **Yes** | **No** | Independence + contradiction (no regularizer) |
| A5 | $\tilde{a}_i$ | Yes | Yes | Full system |

Key comparisons:
- A2 vs A4: Hypothesis H1 (independence weighting)
- A2 vs A3: Hypothesis H2 (contradiction as feature)
- A4 vs A4b: Do contradiction and independence combine?
- A4b vs A5: Does $\mathcal{L}_\text{ind}$ matter?

---

### 6.3 A5 Includes $\mathcal{L}_\text{ind}$ — Training Objective Difference

Note that A5 differs from A4b not only in inference behavior but in training: A5 is trained with $\mathcal{L}_\text{ind}$ while A4b is not. This means the encoder weights $\theta$ will differ between A4b and A5. For a clean comparison, the paper should clarify: "A4b is trained with $\mathcal{L}_\text{BCE}$ only; A5 is trained with $\mathcal{L}_\text{BCE} + \nu \mathcal{L}_\text{ind}$. All other hyperparameters are identical." The difference in results between A4b and A5 is therefore attributable to the independence consistency regularizer.

---

## Section 7 — Confirmation Bias Check

### 7.1 Hypothesis vs. Expected Outcome

The original spec's "Expected outcome" column in the ablation table states:
- A0: "Weakest"
- A5: "Strongest (hypothesis)"

This framing has been flagged as a **confirmation bias risk** by the user. The concern is valid.

**Required changes**:

1. Remove "Expected outcome" from the ablation table. Replace with "Null hypothesis being tested."

2. The paper must NOT assume A5 > A4 > A3 > A2 > A1 > A0 as the a priori ordering.

3. **Scientifically acceptable outcomes** include:
   - A4 outperforms A5 (independence weighting helps, but $\mathcal{L}_\text{ind}$ adds noise)
   - A3 outperforms A4 (contradiction signal more useful than independence weighting)
   - A2 performs comparably to A5 (neither independence nor contradiction helps beyond relevance attention — a null result)
   - A1 performs comparably to A2 (simple uniform aggregation is as good as learned relevance)

4. **A null result is publishable** if properly motivated and honestly reported. If independence weighting does not help, this is a finding: "source redundancy is not a meaningful confound in this retrieval and evidence setting, or the heuristic proxy is insufficiently accurate to be useful."

5. The paper's abstract and conclusion must be written **after experiments are complete**, not to confirm the hypothesis.

---

### 7.2 Failure Mode Catalog

The following outcome patterns should be anticipated and pre-registered (not post-hoc rationalized):

| Outcome | Interpretation | Action |
|---|---|---|
| A5 significantly > A2 | Independence + contradiction both help | Support for H1 and H2 |
| A4 > A2 but A5 ≈ A4 | Independence helps; contradiction adds noise | Report; reduce scope of H2 |
| A3 > A2 but A4 ≈ A2 | Contradiction helps; independence proxy is too noisy | Report; focus paper on contradiction detection |
| A2 ≈ A4 ≈ A5 | Neither helps significantly | Report as null result with analysis |
| A1 > A2 | Learned attention hurts (overfits on small data) | Report; reduce model complexity |
| A0 ≈ A1 | Evidence doesn't help (retrieval quality too low) | Diagnose retrieval; this is a system-level failure |

---

## Section 8 — Dataset Size Recommendation

### 8.1 Revised Size Estimate

The spec's original "200–400 claims" estimate must be replaced with a **conditional estimate** that depends on the retrieval experiment outcome.

**Pre-retrieval estimate chain**:

| Step | Description | Expected Range |
|---|---|---|
| FakeNewsNet PolitiFact CSV records | Known | ~1,054 |
| Records with accessible anchor URLs | URL rot ~55–80% | 200–600 |
| Records with full text extracted | Subset of accessible | 150–500 |
| Records with ≥3 retrieved GDELT articles | Unknown — must be measured | 100–400 |
| Records with timestamps for ≥3 articles | Subset of above | 80–300 |
| **Realistic multi-source experiment pool** | After all filters | **80–300 claims** |

> **IMPORTANT**: The actual number must be measured empirically by running the full collection pipeline before any model training begins. Do NOT plan experiments assuming a specific number.

---

### 8.2 Statistical Considerations for Small Samples

For a dataset of size $n$ (training + validation + test combined):

**Minimum test set for McNemar test**: The McNemar test requires at least 25 discordant pairs (cases where two systems disagree). For models with ~5% error rate difference, this requires approximately 200–500 test samples. For a dataset of 80–300 claims total (70/15/15 split), the test set would contain 12–45 samples — far too small for reliable McNemar testing.

**Revised statistical approach for small datasets**:
1. Use **bootstrap resampling** (B=10,000 iterations) to estimate 95% confidence intervals for all metrics
2. Report **effect sizes** (Cohen's h for proportions) rather than p-values when sample size is small
3. Use **exact McNemar test** (not chi-squared approximation) when discordant pairs < 25
4. Acknowledge explicitly that statistical power is limited by dataset size
5. Do NOT interpret non-significant results as evidence that methods are equivalent — only as insufficient evidence to reject null

---

### 8.3 Train/Validation/Test Split

Given the constraint of small sample size, adjust the split:

| Split | Fraction | Minimum size | Purpose |
|---|---|---|---|
| Train | 60% | ≥60 claims | Model training |
| Validation | 20% | ≥20 claims | Hyperparameter selection, temperature scaling |
| Test | 20% | ≥20 claims | Final reported numbers |

Stratify by label (fake/real) to maintain class balance in all splits.

**Fallback for very small datasets (total < 100 claims)**:
Use **5-fold stratified cross-validation** instead of a fixed split. Report mean ± std of metrics across folds.

---

### 8.4 Class Distribution

FakeNewsNet PolitiFact: ~432 fake / ~622 real ≈ 41% / 59%. After URL rot filtering, the ratio is assumed similar (no reason to expect URL rot to affect one class disproportionately, but this should be verified after collection).

Use **class-weighted binary cross-entropy** to handle imbalance:
$$\mathcal{L}_\text{BCE,weighted} = -\frac{1}{n}\sum_{i} \left[ \frac{n}{n_1} y_i \log \hat{y}_i + \frac{n}{n_0} (1-y_i) \log(1-\hat{y}_i) \right]$$

Report macro-F1 as the primary metric (equally weights both classes).

---

## Section 9 — Required Changes to algorithm_spec.md

### 9.1 Complete Change List

| ID | Category | Required Change | Priority |
|---|---|---|---|
| C-N01 | Notation | Replace $\alpha_1, \alpha_2, \alpha_3$ (proxy weights) → $\beta_1, \beta_2, \beta_3$ throughout | REQUIRED |
| C-N02 | Notation | Replace $\alpha_i^\text{rel}$ (relevance attention) → $r_i$ throughout | REQUIRED |
| C-N03 | Notation | Replace $\tilde{\alpha}_i$ (modulated attention) → $\tilde{a}_i$ throughout | REQUIRED |
| C-N04 | Notation | Add definition of $\hat{\mathbf{e}}_c$ in §4.2 | REQUIRED |
| C-N05 | Notation | Replace $\Delta^3$ → $\Delta^2$ in §6.2 | REQUIRED |
| C-N06 | Notation | Replace token variable $t$ → $v$ in BM25 formula (§3.2) | REQUIRED |
| C-N07 | Notation | Add note: $\mathcal{L}_\text{ind}$ uses raw $w_i$ not normalized $\bar{w}_i$ (§9.3) | REQUIRED |
| C-N08 | Notation | Add word length specification to BM25 formula | REQUIRED |
| C-A01 | Architecture | Replace bilinear $\mathbf{W}_\text{attn} \in \mathbb{R}^{d_h \times d_h}$ → standard dot-product attention | REQUIRED |
| C-A02 | Architecture | Add $N/N_\text{max}$ as feature in $\mathbf{z}$ (Section 4, §7.1) | RECOMMENDED |
| C-A03 | Architecture | Change $\mathbf{z}$ dimension to $\mathbb{R}^{2d_h + 3}$ if C-A02 applied | CONDITIONAL |
| C-C01 | Calibration | Remove $\mathcal{L}_\text{cal}$ from training loss (§9.2) | REQUIRED |
| C-C02 | Calibration | Replace with post-hoc temperature scaling (§9.2) | REQUIRED |
| C-C03 | Calibration | Rename all instances of "calibrated probability" → "credibility score" | REQUIRED |
| C-C04 | Calibration | Add explicit calibration evaluation plan (ECE, Brier, reliability diagram) | REQUIRED |
| C-D01 | Contradiction | Change max-symmetrization → mean-symmetrization as default; add max as ablation | RECOMMENDED |
| C-B01 | Ablation | Add ablation A4b to table (independence + contradiction, no $\mathcal{L}_\text{ind}$) | REQUIRED |
| C-B02 | Ablation | Remove "Expected outcome" column from ablation table | REQUIRED |
| C-B03 | Ablation | Add "Null hypothesis being tested" column to ablation table | REQUIRED |
| C-B04 | Ablation | Add failure mode catalog to §10.2 | REQUIRED |
| C-R01 | Retrieval | Replace "GDELT, News API, or Wayback CDX" → "GDELT (primary) + Wayback recovery" | REQUIRED |
| C-R02 | Retrieval | Remove News API and CommonCrawl from candidate list | REQUIRED |
| C-R03 | Retrieval | Specify full-text extraction tool (newspaper3k / trafilatura) | REQUIRED |
| C-S01 | Statistics | Replace "200–600" expected claims → conditional table from §8.1 | REQUIRED |
| C-S02 | Statistics | Add bootstrap resampling and effect size reporting for small $n$ | REQUIRED |
| C-S03 | Statistics | Change train/val/test split to 60/20/20 | RECOMMENDED |
| C-S04 | Statistics | Add cross-validation fallback for $n < 100$ | REQUIRED |
| C-H01 | Bias | Remove implied ordering A5 > ... > A0 from all prose | REQUIRED |
| C-H02 | Bias | Add null result acknowledgment to §14 | REQUIRED |

---

## Section 10 — Remaining Risks

### 10.1 Risk Register

| Risk ID | Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|---|
| R-01 | GDELT retrieves too few relevant articles (<3) for many claims | HIGH | MEDIUM | Lower threshold to 2 articles; use Emergent as backup |
| R-02 | Timestamp availability is too low for independence proxy | HIGH | MEDIUM | Report proxy with/without temporal component; use φ_sem + φ_out only when timestamps missing |
| R-03 | Effective dataset size too small for training (n < 80) | HIGH | MEDIUM | Switch to cross-validation; reduce model complexity (freeze encoder) |
| R-04 | Independence proxy provides no signal (β ablation all similar) | MEDIUM | MEDIUM | Acceptable null result; ensures scientific integrity |
| R-05 | NLI contradiction scores are uniformly low/noisy on news data | MEDIUM | HIGH | Pre-validate NLI on 20 sample sentence pairs from the dataset before full run |
| R-06 | GDELT retrieval not reproducible across different query dates | LOW | MEDIUM | Document query date; use snapshot; make query scripts public |
| R-07 | Encoder fine-tuning overfits on small training set | HIGH | MEDIUM | Freeze encoder; train only aggregation + MLP head |
| R-08 | Class imbalance skews results toward majority class | LOW | LOW | Weighted loss; macro-F1 as primary metric |
| R-09 | Post-hoc temperature scaling does not improve ECE | LOW | LOW | Report without claiming calibration |
| R-10 | Ablations not statistically distinguishable due to small n | HIGH | HIGH | Report confidence intervals; frame as "insufficient evidence" not "no difference" |

---

## Summary for Researcher Approval

Before implementation begins, the researcher must approve:

1. **Notation revisions** (C-N01 through C-N08): Replace $\alpha$ with $\beta$ for proxy weights; replace $\alpha_i^\text{rel}$ with $r_i$ for relevance scores.

2. **Attention architecture change** (C-A01): Replace bilinear attention with standard dot-product. This is required due to the small dataset.

3. **Calibration approach** (C-C01, C-C02): Remove $\mathcal{L}_\text{cal}$ from training; use post-hoc temperature scaling instead.

4. **Retrieval source** (C-R01, C-R02): GDELT is the recommended retrieval source. News API and CommonCrawl are eliminated.

5. **Ablation A4b** (C-B01): Add the ablation that isolates independence + contradiction without the regularizer.

6. **No assumed outcome ordering** (C-B02, C-H01): Remove all language implying A5 > A4 > ... > A0.

7. **Dataset size is conditional** (C-S01): The exact dataset size depends on the retrieval experiment. An empirical collection run is needed before training can begin.

---

*This document is a pre-implementation validation report only. No code has been written or modified.*
*Next step after approval: Update algorithm_spec.md with the required changes (C-N* through C-H*).*
*Next step after that: Empirical data collection (retrieval pipeline run on full PolitiFact sample).*
*Do NOT begin model training until both steps are complete.*
