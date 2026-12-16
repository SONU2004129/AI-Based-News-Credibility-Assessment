"""
scripts/validate_and_report_datasets.py

Validate MultiFC and Emergent loaders, compute comprehensive dataset
statistics, and run unit tests on real examples.

Outputs:
  experiments/analysis/dataset_validation_report.json
"""
import sys
import json
from pathlib import Path
from collections import Counter
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.multifc_loader import load_multifc_split, map_label
from src.data.emergent_loader import load_emergent
from src.utils.logging_utils import get_logger, save_json

logger = get_logger("dataset_validator")
REPORT_PATH = Path("experiments/analysis/dataset_validation_report.json")


def analyze_claim_records(records: list[dict], name: str) -> dict:
    """Compute detailed audit statistics for a list of claim records."""
    total = len(records)
    if total == 0:
        return {"total": 0}

    # Label statistics
    labels = [r["label"] for r in records]
    orig_labels = [r["original_label"] for r in records]
    label_counts = Counter(labels)
    orig_label_counts = Counter(orig_labels)

    # Evidence count statistics
    n_evs = [len(r["articles"]) for r in records]
    claims_n_lt_2 = sum(1 for n in n_evs if n < 2)
    claims_n_ge_2 = sum(1 for n in n_evs if n >= 2)

    # Intra-domain repetitions and missing URL/domains
    intra_domain_claims = 0
    exact_dup_url_claims = 0
    total_articles = 0
    articles_with_domain = 0
    articles_with_text = 0
    domains_all = []

    for r in records:
        arts = r["articles"]
        total_articles += len(arts)
        urls = [a["url"] for a in arts if a.get("url")]
        domains = [a["domain"] for a in arts if a.get("domain")]
        domains_all.extend(domains)
        articles_with_domain += len(domains)
        articles_with_text += sum(1 for a in arts if len(a.get("text", "").strip()) > 0)

        if len(domains) != len(set(domains)) and len(domains) > 0:
            intra_domain_claims += 1
        if len(urls) != len(set(urls)) and len(urls) > 0:
            exact_dup_url_claims += 1

    # Timestamp statistics
    timestamps_available = sum(1 for r in records if r.get("anchor_date_iso") is not None)

    stats = {
        "dataset_name":              name,
        "total_claims":              total,
        "total_evidence_items":      total_articles,
        "mean_evidence_per_claim":   round(float(np.mean(n_evs)), 2),
        "median_evidence_per_claim": float(np.median(n_evs)),
        "min_evidence":              int(min(n_evs)),
        "max_evidence":              int(max(n_evs)),
        "claims_multi_source_n_ge_2": claims_n_ge_2,
        "claims_single_or_zero_n_lt_2": claims_n_lt_2,
        "binary_label_distribution": {
            "credible_y1": label_counts.get(1, 0),
            "non_credible_y0": label_counts.get(0, 0),
            "ambiguous_none": label_counts.get(None, 0),
        },
        "top_original_labels":       dict(orig_label_counts.most_common(8)),
        "same_domain_evidence_claims": intra_domain_claims,
        "same_domain_percentage":    round(intra_domain_claims / total * 100, 1) if total else 0,
        "exact_duplicate_url_claims": exact_dup_url_claims,
        "unique_domains_total":      len(set(domains_all)),
        "timestamp_available_claims": timestamps_available,
        "timestamp_percentage":      round(timestamps_available / total * 100, 1) if total else 0,
        "evidence_with_text_percentage": round(articles_with_text / total_articles * 100, 2) if total_articles else 0,
    }
    return stats


def run_unit_tests() -> None:
    """Run rigorous unit tests on real records from MultiFC and Emergent."""
    print("\n" + "=" * 60)
    print("RUNNING UNIT TESTS ON REAL SAMPLES")
    print("=" * 60)

    # 1. MultiFC Unit Tests
    multifc_sample = load_multifc_split("dev", portal="pomt", filter_ambiguous=False)[:5]
    assert len(multifc_sample) > 0, "Failed to load MultiFC dev sample"
    for i, c in enumerate(multifc_sample):
        assert "claim_id" in c and len(c["claim_id"]) > 0, f"Claim {i} missing claim_id"
        assert "claim_text" in c and len(c["claim_text"]) > 0, f"Claim {i} missing claim_text"
        assert "label" in c, f"Claim {i} missing label key"
        assert "original_label" in c, f"Claim {i} missing original_label"
        assert "articles" in c and isinstance(c["articles"], list), f"Claim {i} articles must be a list"
        # Check articles fields
        for j, a in enumerate(c["articles"]):
            assert "rank" in a and a["rank"] >= 1, f"Article {j} invalid rank"
            assert "text" in a and len(a["text"]) > 0, f"Article {j} empty text"
            assert "domain" in a, f"Article {j} missing domain"
            assert "url" in a, f"Article {j} missing url"
    print("[PASS] MultiFC Unit Tests (POMT 5 real claims)")

    # 2. Emergent Unit Tests
    emergent_sample = load_emergent(filter_unknown=False)[:5]
    assert len(emergent_sample) > 0, "Failed to load Emergent sample"
    for i, c in enumerate(emergent_sample):
        assert c["claim_id"].startswith("emergent-"), f"Claim {i} invalid emergent ID"
        assert len(c["claim_text"]) > 0, f"Claim {i} empty text"
        assert c["original_label"] in ("true", "false", "unknown"), f"Invalid veracity label: {c['original_label']}"
        assert len(c["articles"]) >= 1, f"Claim {i} has 0 articles"
        for a in c["articles"]:
            assert a["stance"] in ("for", "against", "observing"), f"Invalid stance: {a['stance']}"
            assert len(a["text"]) > 0, "Article headline empty"
    print("[PASS] Emergent Unit Tests (5 real claims)")

    # 3. Label mapping validation
    assert map_label("true", "pomt") == 1
    assert map_label("mostly true", "pomt") == 1
    assert map_label("half-true", "pomt") is None
    assert map_label("false", "pomt") == 0
    assert map_label("pants on fire!", "pomt") == 0
    print("[PASS] Label Mapping Unit Tests")


def main():
    logger.info("Starting dataset validation and statistics report...")

    # Load splits
    logger.info("Loading MultiFC splits...")
    multifc_train = load_multifc_split("train", portal="all", filter_ambiguous=False)
    multifc_dev   = load_multifc_split("dev",   portal="all", filter_ambiguous=False)
    multifc_test  = load_multifc_split("test",  portal="all", filter_ambiguous=False)

    multifc_pomt_train = load_multifc_split("train", portal="pomt", filter_ambiguous=True)
    multifc_pomt_dev   = load_multifc_split("dev",   portal="pomt", filter_ambiguous=True)

    logger.info("Loading Emergent dataset...")
    emergent_all = load_emergent(filter_unknown=False)
    emergent_binary = load_emergent(filter_unknown=True)

    # Compute statistics
    stats_all = {
        "multifc_full_train": analyze_claim_records(multifc_train, "MultiFC (Full, Train)"),
        "multifc_full_dev":   analyze_claim_records(multifc_dev,   "MultiFC (Full, Dev)"),
        "multifc_full_test":  analyze_claim_records(multifc_test,  "MultiFC (Full, Test)"),
        "multifc_pomt_train_binary": analyze_claim_records(multifc_pomt_train, "MultiFC PolitiFact (Train, Binary)"),
        "multifc_pomt_dev_binary":   analyze_claim_records(multifc_pomt_dev,   "MultiFC PolitiFact (Dev, Binary)"),
        "emergent_full":      analyze_claim_records(emergent_all, "Emergent (All Claims)"),
        "emergent_binary":    analyze_claim_records(emergent_binary, "Emergent (Binary True/False Claims)"),
    }

    save_json(stats_all, REPORT_PATH)
    logger.info(f"Saved dataset validation report to: {REPORT_PATH}")

    # Print summary table
    print("\n" + "=" * 80)
    print(f"{'DATASET / SPLIT':<35} | {'CLAIMS':<8} | {'MEAN N':<8} | {'N>=2 (%)':<10} | {'SAME-DOM (%)':<12}")
    print("=" * 80)
    for key, s in stats_all.items():
        pct_n2 = round(s['claims_multi_source_n_ge_2'] / s['total_claims'] * 100, 1) if s['total_claims'] else 0
        print(f"{s['dataset_name']:<35} | {s['total_claims']:<8} | {s['mean_evidence_per_claim']:<8} | {pct_n2:<10}% | {s['same_domain_percentage']:<12}%")
    print("=" * 80)

    # Run unit tests
    run_unit_tests()


if __name__ == "__main__":
    main()
