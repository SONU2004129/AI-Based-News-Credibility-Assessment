# FakeNewsNet — Dataset Feasibility Audit

> **Project**: AI-Based News Credibility Assessment (NTCC)
>
> **Audit Date**: 2026-08-22
>
> **Auditor**: Systematic investigation — GitHub README, arXiv paper (1809.01286), targeted web searches, subagent literature review
>
> **Purpose**: Determine whether FakeNewsNet (PolitiFact subset) is practically usable as a primary dataset for the experiment: *"Does redundancy-aware multi-source evidence weighting improve news credibility assessment?"*
>
> **Policy**: Numbers marked **[VERIFIED]** are confirmed from named sources. Numbers marked **[NOT VERIFIED]** could not be confirmed from a primary source during this audit. No statistics are fabricated.

---

## 1. Dataset Identification

| Field | Value |
|---|---|
| **Dataset Name** | FakeNewsNet |
| **Relevant Subset** | PolitiFact (primary), GossipCop (secondary) |
| **Original Paper** | Shu et al., "FakeNewsNet: A Data Repository with News Content, Social Context and Spatiotemporal Information for Studying Fake News on Social Media", 2018 |
| **arXiv ID** | arXiv:1809.01286 |
| **GitHub Repository** | https://github.com/KaiDMML/FakeNewsNet |
| **Repository Stars** | 1.3k (as of audit date) |
| **Repository Forks** | 474 |
| **License** | Code/scripts: MIT License; Dataset content: Subject to Twitter Terms of Service and original publisher copyrights — NOT freely redistributable |

---

## 2. Data Access Method

FakeNewsNet **cannot be downloaded directly** as a complete corpus. Access requires a multi-step process:

### Step 1 — Download metadata CSVs (available directly from GitHub)
The repository's `dataset/` folder contains four CSV files:
- `politifact_fake.csv` — PolitiFact fake news metadata
- `politifact_real.csv` — PolitiFact real news metadata
- `gossipcop_fake.csv` — GossipCop fake news metadata
- `gossipcop_real.csv` — GossipCop real news metadata

Each CSV has **exactly 4 columns**:
```
id, url, title, tweet_ids
```
**[VERIFIED — GitHub README]**

### Step 2 — Run the data collection script
A Python 3.6+ script is provided in the `code/` folder. It must be configured via `config.json` and requires:
- Twitter API keys (for social data collection)
- Internet access (for article scraping)
- A Flask key-management server running in parallel

The script collects data in configurable components:
- `news_articles` — scrapes article body text, images, and publish date from the provided URLs
- `tweets` — downloads tweet objects via Twitter API
- `retweets` — downloads retweet objects
- `user_profile` — downloads user profile information
- `user_timeline_tweets` — downloads up to 200 recent tweets per user
- `user_followers` / `user_following` — downloads social graph data

**[VERIFIED — GitHub README]**

---

## 3. Dataset Structure After Collection

```
politifact/
  fake/
    politifact-1/
      news content.json       <- Article text, images, publish_date
      tweets/                 <- Tweet objects (.json per tweet_id)
      retweets/
  real/
    politifact-2/
      news content.json
      tweets/
      retweets/

user_profiles/                <- Shared across PolitiFact + GossipCop
user_timeline_tweets/
user_followers/
user_following/
```
**[VERIFIED — GitHub README]**

---

## 4. Available Data Fields

### 4.1 Per-Record CSV Fields (Directly Available, No Scraping Required)

| Field | Content | Notes |
|---|---|---|
| `id` | Unique identifier (e.g., `politifact-1`) | String identifier |
| `url` | URL of the news article | Original web URL; may be dead |
| `title` | Title of the news article | Text string |
| `tweet_ids` | Tab-separated list of tweet IDs | IDs only; content requires API hydration |

### 4.2 `news content.json` Fields (Scraped — Not Guaranteed to Be Collectable)

| Field | Content | Notes |
|---|---|---|
| `text` | Full body text of the article | Only collectible if URL is still live |
| `images` | List of image URLs | Not relevant to our research |
| `publish_date` | Publication date of the article | Only collectible if page exposes this metadata |

**[VERIFIED — GitHub README]**

### 4.3 Label
The veracity label (fake/real) is implicit in the source filename, not a column within the CSV.
**[VERIFIED — GitHub README]**

---

## 5. Dataset Size — PolitiFact Subset

| Category | Count | Source |
|---|---|---|
| Fake news records | **432** | [VERIFIED — multiple papers citing original dataset] |
| Real news records | **622–624** | [VERIFIED — range due to minor preprocessing differences across papers] |
| **Total PolitiFact records** | **~1,054–1,056** | [VERIFIED] |
| GossipCop total (both labels) | ~20,000+ | [NOT VERIFIED — order of magnitude estimate only] |

> **WARNING**: These counts represent metadata records in the CSV files, not successfully scraped articles. The number of articles with recoverable text is lower and cannot be specified without empirically running the scraper.

---

## 6. Feasibility Against Each Research Requirement

### Q1. Can the FakeNewsNet PolitiFact dataset currently be obtained?
**PARTIAL YES.** The metadata CSVs are available directly from GitHub with no access barriers. Article text requires scraping live URLs. Twitter/social data requires paid API access.

### Q2. What files/data fields are available?
- **Directly available**: `id`, `url`, `title`, `tweet_ids` (label inferred from filename)
- **Collectible via scraping (if URL is live)**: `text`, `images`, `publish_date`
- **Collectible via Twitter API (if access available)**: Full tweet objects, user profiles, timelines, social graph

### Q3. How many PolitiFact instances exist?
**[VERIFIED]** Approximately **432 fake + 622 real = ~1,054 total records** in the CSV files.

### Q4. How many contain original article URLs?
**[VERIFIED]** All ~1,054 records contain an article URL. The URL field is present in all CSV rows by design. However, the URL may point to a dead page.

### Q5. How many article URLs are still accessible?
**[NOT VERIFIED — exact percentage unknown. Cannot be stated without running the scraper.]**

Evidence of significant URL rot:
- Multiple papers and GitHub issues report declining scraping success rates since 2018
- One referenced analysis reduced the usable subset to approximately 97 fake / 97 real = ~194 articles after accessibility filtering — suggesting **55–80% URL rot** depending on collection date
- The Wayback Machine can partially recover dead URLs but is not guaranteed

> **CAUTION**: This is the primary practical risk for the project. The actual number of retrievable articles cannot be stated without empirically running the collection script.

### Q6. How many articles have extractable full text?
**[NOT VERIFIED — must be determined empirically.]**

Estimated range based on reported availability patterns: **200–600 articles** may yield extractable text (~19–57% of total records). This is a plausible estimate based on reported patterns, not a confirmed statistic.

### Q7. How many have publication timestamps?
**[NOT VERIFIED for the collected corpus.]**

The `publish_date` field exists in the `news content.json` schema but is only populated if:
1. The URL is still live (scraping succeeds), AND
2. The article page contains machine-readable date metadata

Many news sites do not expose structured publish dates. Extraction success rate is unknown.

### Q8. How many identify the news outlet/source?
**No explicit outlet field exists.**

The news outlet is inferrable from the article URL domain (e.g., `nytimes.com`, `breitbart.com`). URL domain parsing is straightforward for non-dead URLs.

**[VERIFIED — no explicit outlet field; URL parsing required]**

### Q9. How many have multiple related news articles?

**CRITICAL FINDING — ZERO.**

> **IMPORTANT**: FakeNewsNet provides **one article URL per fact-check record**. The mapping is 1:1: one PolitiFact fact-check → one news article URL.
>
> The dataset does NOT natively provide multiple news articles covering the same claim from different outlets. This is the most significant structural limitation for our research direction, which requires multiple articles per claim to compute source independence scores.

**[VERIFIED — GitHub README structure; confirmed by multiple search results explicitly stating FakeNewsNet focuses on dissemination of a single news source/claim, not a corpus of diverse reports on the same claim]**

Note: `tweet_ids` represents social sharing of the same article by different users — these are NOT independent news articles from different outlets.

### Q10. How many have social-media information?
**PARTIALLY AVAILABLE BUT SEVERELY DEGRADED.**

The CSV provides `tweet_ids` for each record. Full tweet objects require Twitter API "hydration."

**As of 2023, the Twitter/X free API tier was eliminated. The basic paid tier (currently ~$100/month) provides extremely limited access. Hydrating thousands of tweet IDs for research is now prohibitively expensive for most academic researchers.**

Multiple GitHub issues on the FakeNewsNet repository confirm social data collection is effectively blocked for researchers without substantial paid API access.

**[VERIFIED — GitHub issues; multiple research community reports]**

### Q11. Can articles belonging to the same claim/event be reliably grouped?
**PARTIALLY — via a workaround, not natively.**

Native grouping: Not supported. Each record is treated as independent.

Workaround: Retrieve related articles via an external search API (News API, GDELT, CommonCrawl, Wayback CDX API) using the article's headline, named entities, or PolitiFact claim statement as a query. This creates a secondary corpus of related articles not in the original dataset.

This workaround is methodologically valid and is used in evidence-based papers (EMIF, SANCTUARY, GET), but adds significant engineering complexity and introduces retrieval quality as a confounding variable.

### Q12. Can we retrieve enough article text to perform SBERT similarity?
**POSSIBLY — with workarounds and reduced sample size.**

If 300–600 articles yield extractable text (plausible range given URL rot), and if related articles are retrieved via a search API, SBERT similarity computation is technically feasible but:
- Dataset size would be small (~300–600 anchor articles)
- Number of retrieved related articles per claim depends on retrieval system quality
- Retrieval quality would be a confound in the experiment

### Q13. Can we perform temporal ordering?
**UNCERTAIN.**

Temporal ordering requires reliable `publish_date` values for both anchor articles AND retrieved related articles. Publish date coverage will be incomplete for anchor articles (only populated when scraping succeeds and page exposes structured dates). Retrieved related articles from a search API may provide more reliable timestamps.

### Q14. Can we construct the proposed redundancy-aware proxy?
**PARTIALLY — with significant design changes.**

| Component | Status |
|---|---|
| Article text (anchor) | ⚠️ Collectible for surviving URLs only |
| Article text (related) | ⚠️ Requires external retrieval; not in dataset |
| Timestamps | ⚠️ Partial and unreliable for anchor articles |
| Outlet name | ✅ Extractable from URL domain |
| Multiple articles per claim | ❌ Not natively available — external retrieval required |

**The native FakeNewsNet PolitiFact dataset does not support the independence proxy experiment out of the box.** External evidence retrieval is required to generate multi-source article groups.

### Q15. What percentage of the dataset would realistically be usable?
**[NOT VERIFIED — cannot be stated without running the collection script.]**

Plausible range (based on URL rot evidence): **20–60% of records may yield usable article text.** For the multi-source independence experiment using native dataset structure: **0% without external retrieval.**

---

## 7. Known Limitations

| Limitation | Severity | Mitigation |
|---|---|---|
| URL rot — many article URLs are dead | CRITICAL | Wayback Machine; accept reduced sample |
| No multiple articles per claim (1:1 mapping) | CRITICAL FOR OUR RESEARCH | External search API retrieval |
| Twitter/social data inaccessible without paid API | HIGH | Drop social experiments; focus on article text |
| No explicit outlet field | LOW | URL domain extraction (trivial parsing) |
| Publish date extraction unreliable | MEDIUM | Accept missing timestamps; report coverage |
| Small PolitiFact size (~1,054 records) | MEDIUM | Combine with GossipCop or use external retrieval |
| Reproducibility: cannot replicate old papers' corpus | HIGH | Document exact collection date and sample size |
| Class imbalance (432 fake vs. 622 real) | LOW | Weighted loss or balanced sampling |

---

## 8. Reproducibility Concerns

> **WARNING**: Severe reproducibility issues exist with FakeNewsNet.
>
> Papers published in 2018–2021 collected data when the majority of URLs were live. A researcher collecting the dataset today will obtain a different (smaller) corpus. Direct comparison with older papers' reported numbers is unreliable.
>
> Any paper using FakeNewsNet in 2025–2026 MUST:
> - Report the collection date
> - Report the exact number of successfully scraped articles (not the CSV count)
> - Report the percentage of original records with successful text extraction
> - Not compare directly with papers that had access to a larger, time-valid corpus without appropriate caveats

---

## 9. Third-Party Cached Versions

A partial cached version is available on Hugging Face:
- **`Ahren09/FakeNewsNet`** on Hugging Face Datasets — pre-processed subset

> **NOTE**: Using a third-party cached version requires verifying what URLs were live at collection time, what preprocessing was applied, and whether the cache is complete. Any cached version used must be documented in detail in the paper's dataset section.

---

## 10. Verdict

| Criterion | Assessment |
|---|---|
| Obtainable? | YES (metadata CSVs directly; text requires scraping) |
| Article text available? | PARTIAL — URL rot reduces available sample |
| Multiple articles per claim? | NO — single article per fact-check record |
| Timestamps? | PARTIAL — extracted during scraping when exposed |
| Outlet identification? | YES — via URL domain extraction |
| Social data? | EFFECTIVELY NO — Twitter API barriers |
| Suitable as PRIMARY dataset for multi-source experiment? | NOT NATIVELY — external retrieval required |
| Suitable as baseline dataset (single-source experiments)? | YES — adequate for single-article classification baselines |
| **Overall verdict** | USE WITH MAJOR CAUTION + EXTERNAL AUGMENTATION |

> **IMPORTANT**: FakeNewsNet PolitiFact is not a drop-in primary dataset for the multi-source evidence weighting research. It can serve as the **label source** (providing ground-truth veracity labels per PolitiFact claim), but multi-source article groups must be separately constructed via external evidence retrieval.
>
> The experimental design must be framed as: "Use PolitiFact claim statements as anchors, retrieve related news articles via a search API, and evaluate the independence-weighted credibility system against PolitiFact ground truth labels." This is a valid and publishable design (used in EMIF, SANCTUARY, GET papers) but must be explicitly acknowledged as constructed evidence retrieval.
