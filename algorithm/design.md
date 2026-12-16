# Algorithm Design Notes

> **STATUS: NOT YET STARTED**
>
> Algorithm design will begin only after the literature review and research gap
> analysis have been completed and reviewed.
>
> See: `research/research_gap.md` and `research/research_questions.md`

---

## What This Directory Will Contain

Once the literature review phase is complete and the research gap is confirmed,
this directory will document the proposed algorithm design.

### Planned Files

| File | Contents |
|---|---|
| `design.md` | High-level design rationale and architectural decisions |
| `architecture.md` | System architecture with component descriptions |
| `pseudocode.md` | Step-by-step algorithm pseudocode |
| `mathematical_model.md` | Formal mathematical model (if applicable) |
| `decisions.md` | Algorithm-specific design decisions |

---

## Design Constraints (from Research Instructions)

The following constraints apply to the eventual algorithm design:

1. **No arbitrary source weights** — do not assign fixed weights like "Government = 20%" without research support
2. **Output is a credibility estimate**, not a binary True/False verdict
3. **No invented results** — all algorithm outputs must come from actual experiments
4. **Source independence** — the algorithm must address whether multiple sources are independent or derived from one another
5. **Uncertainty modeling** — the algorithm should represent uncertainty, not just a point estimate
6. **Explainability** — the output must include an explanation, not just a score

---

## Potential Algorithm Components (Hypotheses Only)

> ⚠️ These are hypotheses to be investigated through literature review. None are finalized.

- Claim understanding via sentence embeddings / transformer models
- Related article retrieval via semantic search
- Source relationship analysis (dependency detection)
- Evidence agreement/contradiction analysis (NLI)
- Temporal consistency analysis
- Evidence aggregation (method TBD)
- Credibility scoring (method TBD)
- Explanation generation

---

*This file will be expanded after the literature review phase is complete.*
