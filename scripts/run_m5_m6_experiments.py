"""
scripts/run_m5_m6_experiments.py

Complete end-to-end execution of:
  1. M5 Feature Assembly (A0-A5)
  2. Dataset Splitting (Stratified 60/20/20)
  3. M6 MLP Head Training (Frozen Encoders, Pre-registered Hyperparameters)
  4. Post-Hoc Temperature Scaling (Validation L-BFGS)
  5. Test Set Evaluation (Classification and Calibration Metrics)
  6. Pre-registered Statistical Testing T1-T6 (McNemar, Cohen's h, Bootstrap 95% CIs)
  7. Final Report and Outcome Classification Generation

Spec reference: research/algorithm_spec.md §7-§10
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.models.aggregator import assemble_z_vector, D_H
from src.models.credibility_head import compute_uncertainty, D_H_FULL, D_H_A0
from src.training.trainer import Trainer
from src.training.temperature_scaling import fit_temperature, apply_temperature
from src.evaluation.metrics import compute_all_metrics, compute_ece, compute_brier
from src.evaluation.statistical_tests import run_all_tests, bootstrap_ci, BONFERRONI_THRESHOLD, N_BOOTSTRAP
from src.utils.data_io import load_npz, load_json, save_json, exists
from src.utils.logging_utils import get_logger

logger = get_logger("m5_m6_pipeline")

DATA_DIR = Path("data")
PROCESSED_DIR = DATA_DIR / "processed"
ENCODED_DIR = PROCESSED_DIR / "encoded"
INDEPENDENCE_DIR = PROCESSED_DIR / "independence_weights"
CONTRADICTION_DIR = PROCESSED_DIR / "contradiction"
FEATURES_DIR = PROCESSED_DIR / "features"
SPLITS_DIR = DATA_DIR / "splits"

EXPERIMENTS_DIR = Path("experiments")
RESULTS_DIR = EXPERIMENTS_DIR / "results"
ANALYSIS_DIR = EXPERIMENTS_DIR / "analysis"
LOGS_DIR = EXPERIMENTS_DIR / "logs"

ABLATIONS = ["A0", "A1", "A2", "A3", "A4", "A4b", "A5"]
SEED = 42


def set_seed(seed: int = SEED) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def create_and_save_splits(
    all_metadata: dict[str, dict],
    enc_cids: list[str],
) -> dict[str, Any]:
    """
    Create reproducible stratified splits (60% Train, 20% Val, 20% Test)
    both for the multi-source dataset (N >= 2) and the full dataset (for A0).
    """
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    split_file = SPLITS_DIR / "experiment_splits.json"

    # Multi-article (N >= 2) claims: 1,776 total
    multi_cids = [cid for cid in enc_cids if len(all_metadata[cid].get("articles", [])) >= 2]
    multi_strat = [all_metadata[cid].get("label") if all_metadata[cid].get("label") in (0, 1) else -1 for cid in multi_cids]

    all_strat = [all_metadata[cid].get("label") if all_metadata[cid].get("label") in (0, 1) else -1 for cid in enc_cids]

    # Stratified 60/20/20 for multi-source claims (1,065 / 355 / 356)
    train_multi, temp_multi, _, y_temp_m = train_test_split(
        multi_cids, multi_strat, test_size=0.40, random_state=SEED, stratify=multi_strat
    )
    val_multi, test_multi, _, _ = train_test_split(
        temp_multi, y_temp_m, test_size=0.50, random_state=SEED, stratify=y_temp_m
    )

    # Stratified 60/20/20 for full claim-only set A0 (1,080 / 360 / 360)
    train_all, temp_all, _, y_temp_a = train_test_split(
        enc_cids, all_strat, test_size=0.40, random_state=SEED, stratify=all_strat
    )
    val_all, test_all, _, _ = train_test_split(
        temp_all, y_temp_a, test_size=0.50, random_state=SEED, stratify=y_temp_a
    )

    splits_data = {
        "multi_source": {
            "total": len(multi_cids),
            "train": train_multi,
            "val": val_multi,
            "test": test_multi,
            "counts": {"train": len(train_multi), "val": len(val_multi), "test": len(test_multi)},
        },
        "claim_only_full": {
            "total": len(enc_cids),
            "train": train_all,
            "val": val_all,
            "test": test_all,
            "counts": {"train": len(train_all), "val": len(val_all), "test": len(test_all)},
        },
    }

    save_json(splits_data, split_file)
    logger.info(f"Saved splits to {split_file}: Multi train={len(train_multi)}, val={len(val_multi)}, test={len(test_multi)}")
    return splits_data


def extract_and_assemble_features(
    cids: list[str],
    all_metadata: dict[str, dict],
    ablation: str,
) -> dict[str, Any]:
    """
    Extract raw representations and assemble feature vectors for an ablation.
    """
    FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    z_list = []
    y_list = []
    w_raw_list = []
    a_tilde_list = []
    meta_list = []

    for cid in cids:
        meta = all_metadata[cid]
        raw_lbl = meta.get("label")
        label = raw_lbl if raw_lbl in (0, 1) else -1

        # Load encoded representations
        enc_path = ENCODED_DIR / f"{cid}.npz"
        enc = load_npz(enc_path)
        h_claim = enc["h_claim"]
        h_articles = enc["h_articles"]

        # Load independence weights
        ind_path = INDEPENDENCE_DIR / f"{cid}_weights.json"
        ind = load_json(ind_path)
        w_bar = np.array(ind.get("w_bar", []), dtype=np.float32)
        w_raw = np.array(ind.get("w_raw", []), dtype=np.float32)

        # Load contradiction score
        contra_path = CONTRADICTION_DIR / f"{cid}_contradiction.json"
        contra = load_json(contra_path)
        kappa_c = float(contra.get("kappa_c", 0.0))

        # Assemble feature vector
        res = assemble_z_vector(
            h_claim=h_claim,
            h_articles=h_articles,
            w_bar=w_bar,
            kappa_c=kappa_c,
            ablation=ablation,
        )

        z = res["z"]
        a_tilde = res["a_tilde"]

        # Cache feature vector to disk
        feat_path = FEATURES_DIR / f"{cid}_{ablation}.npz"
        np.savez_compressed(feat_path, z=z, a_tilde=a_tilde, w_raw=w_raw, label=label)

        z_list.append(z)
        y_list.append(label)
        w_raw_list.append(w_raw)
        a_tilde_list.append(a_tilde)
        meta_list.append({
            "claim_id": cid,
            "dataset": meta.get("dataset", "multifc" if "pomt" in cid else "emergent"),
            "claim_text": meta.get("claim_text", ""),
            "n_articles": len(h_articles),
            "kappa_c": kappa_c,
            "label": label,
        })

    return {
        "z": np.array(z_list, dtype=np.float32),
        "y": np.array(y_list, dtype=np.float32),
        "w_raw": w_raw_list,
        "a_tilde": a_tilde_list,
        "metadata": meta_list,
    }


def main():
    t_start = time.time()
    set_seed(SEED)

    # 1. Setup Directories
    for d in [FEATURES_DIR, SPLITS_DIR, RESULTS_DIR, ANALYSIS_DIR, LOGS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    print("=" * 75)
    print("AI-BASED NEWS CREDIBILITY ASSESSMENT: MODULES M5 + M6")
    print("Feature Assembly, MLP Head Training, Calibration, and Evaluation")
    print("=" * 75)

    # 2. Load Metadata
    print("\n[Step 1] Loading dataset metadata...")
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_metadata = {**pomt_dev, **pomt_train, **emergent}

    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    enc_cids = [f.stem for f in encoded_files]
    print(f"Loaded metadata for {len(all_metadata)} claims. Total encoded files: {len(enc_cids)}")

    # 3. Create Splits
    splits = create_and_save_splits(all_metadata, enc_cids)
    multi_train_cids = splits["multi_source"]["train"]
    multi_val_cids = splits["multi_source"]["val"]
    multi_test_cids = splits["multi_source"]["test"]

    print(f"\nMulti-Source Dataset Split (N >= 2):")
    print(f"  Train:      {len(multi_train_cids):4d} claims (60%)")
    print(f"  Validation: {len(multi_val_cids):4d} claims (20%)")
    print(f"  Test:       {len(multi_test_cids):4d} claims (20%)")
    print(f"  Total:      {len(multi_train_cids) + len(multi_val_cids) + len(multi_test_cids):4d} claims")

    # 4. Feature Assembly & Validation
    print("\n[Step 2] Assembling M5 Features for all ablations A0-A5...")
    features_by_ablation = {}
    for abl in ABLATIONS:
        t0 = time.time()
        cids_train = multi_train_cids
        cids_val = multi_val_cids
        cids_test = multi_test_cids

        train_data = extract_and_assemble_features(cids_train, all_metadata, abl)
        val_data = extract_and_assemble_features(cids_val, all_metadata, abl)
        test_data = extract_and_assemble_features(cids_test, all_metadata, abl)

        # Dimension validation
        expected_dim = 768 if abl == "A0" else 1539
        assert train_data["z"].shape[1] == expected_dim, f"{abl} train dim {train_data['z'].shape[1]} != {expected_dim}"
        assert val_data["z"].shape[1] == expected_dim, f"{abl} val dim {val_data['z'].shape[1]} != {expected_dim}"
        assert test_data["z"].shape[1] == expected_dim, f"{abl} test dim {test_data['z'].shape[1]} != {expected_dim}"
        assert not np.isnan(train_data["z"]).any(), f"{abl} train has NaNs"
        assert not np.isnan(test_data["z"]).any(), f"{abl} test has NaNs"

        features_by_ablation[abl] = {
            "train": train_data,
            "val": val_data,
            "test": test_data,
            "dim": expected_dim,
        }
        dt = time.time() - t0
        print(f"  - {abl:4s}: dim = {expected_dim:4d} | train={train_data['z'].shape} val={val_data['z'].shape} test={test_data['z'].shape} (built in {dt:.2f}s)")

    # 5. Training, Temperature Scaling, and Evaluation
    print("\n[Step 3 & 4] Training MLP heads, fitting temperature, and evaluating test set...")
    results = {}
    all_predictions_for_tests = {}

    for abl in ABLATIONS:
        print(f"\n--- Running Ablation: {abl} ---")
        abl_dir = RESULTS_DIR / abl
        abl_dir.mkdir(parents=True, exist_ok=True)

        feat = features_by_ablation[abl]
        z_tr, y_tr = feat["train"]["z"], feat["train"]["y"]
        z_va, y_va = feat["val"]["z"], feat["val"]["y"]
        z_te, y_te = feat["test"]["z"], feat["test"]["y"]

        # Instantiate Trainer
        w_raw_tr = feat["train"]["w_raw"] if abl == "A5" else None
        a_tilde_tr = feat["train"]["a_tilde"] if abl == "A5" else None
        nu = 0.05 if abl == "A5" else 0.0

        set_seed(SEED)
        trainer = Trainer(
            ablation=abl,
            z_train=z_tr,
            y_train=y_tr,
            z_val=z_va,
            y_val=y_va,
            w_raw_train=w_raw_tr,
            a_tilde_train=a_tilde_tr,
            lr=1e-4,
            batch_size=16,
            max_epochs=10,
            patience=3,
            nu=nu,
            seed=SEED,
        )

        # Train model
        train_hist = trainer.train()
        ckpt_path = trainer.save(RESULTS_DIR)
        save_json(train_hist, abl_dir / "training_history.json")

        # Post-hoc Temperature Scaling on Validation Logits (filtering supervised y >= 0)
        _, val_logits = trainer.predict(z_va)
        mask_va = (y_va >= 0)
        val_logits_sup = val_logits[mask_va]
        y_va_sup = y_va[mask_va]

        T = fit_temperature(val_logits_sup, y_va_sup)
        val_probs_raw = 1.0 / (1.0 + np.exp(-val_logits_sup))
        val_probs_cal = apply_temperature(val_logits_sup, T)

        temp_data = {
            "ablation": abl,
            "temperature_T": round(T, 5),
            "val_nll_before": round(float(compute_brier(y_va_sup, val_probs_raw)), 5),
            "val_nll_after": round(float(compute_brier(y_va_sup, val_probs_cal)), 5),
            "val_ece_before": round(float(compute_ece(y_va_sup, val_probs_raw)), 5),
            "val_ece_after": round(float(compute_ece(y_va_sup, val_probs_cal)), 5),
        }
        save_json(temp_data, abl_dir / "temperature.json")
        print(f"  Optimal Temperature T: {T:.4f} (Val ECE: {temp_data['val_ece_before']:.4f} -> {temp_data['val_ece_after']:.4f})")

        # Evaluate on Test Set (filtering supervised y >= 0)
        test_y_hat_raw, test_logits = trainer.predict(z_te)
        test_y_hat_cal = apply_temperature(test_logits, T)

        mask_te = (y_te >= 0)
        test_y_true_sup = y_te[mask_te].astype(int)
        test_y_hat_raw_sup = test_y_hat_raw[mask_te]
        test_y_hat_cal_sup = test_y_hat_cal[mask_te]

        metrics = compute_all_metrics(
            y_true=test_y_true_sup,
            y_hat=test_y_hat_raw_sup,
            y_hat_cal=test_y_hat_cal_sup,
            threshold=0.5,
            n_ece_bins=10,
        )
        save_json(metrics, abl_dir / "metrics.json")

        # Calculate uncertainty and save full predictions
        test_meta = feat["test"]["metadata"]
        predictions_record = []
        for i in range(len(y_te)):
            y_true_i = int(y_te[i])
            y_raw_i = float(test_y_hat_raw[i])
            y_cal_i = float(test_y_hat_cal[i])
            kappa_i = float(test_meta[i]["kappa_c"])
            u_i = compute_uncertainty(y_cal_i, kappa_i)
            predictions_record.append({
                "claim_id": test_meta[i]["claim_id"],
                "dataset": test_meta[i]["dataset"],
                "claim_text": test_meta[i]["claim_text"],
                "y_true": y_true_i,
                "y_pred_raw": round(y_raw_i, 5),
                "y_pred_cal": round(y_cal_i, 5),
                "y_pred_binary": int(y_cal_i >= 0.5) if y_true_i >= 0 else None,
                "kappa_c": round(kappa_i, 5),
                "uncertainty": round(u_i, 5),
            })

        save_json(predictions_record, abl_dir / "predictions.json")

        # Store for statistical tests
        all_predictions_for_tests[abl] = {
            "y_true": test_y_true_sup,
            "y_pred": (test_y_hat_cal_sup >= 0.5).astype(int),
            "y_hat": test_y_hat_cal_sup,
        }

        # Bootstrap 95% Confidence Intervals
        acc_ci = bootstrap_ci(test_y_true_sup, (test_y_hat_cal_sup >= 0.5).astype(int), lambda yt, yp: accuracy_score(yt, yp))
        f1_ci = bootstrap_ci(test_y_true_sup, (test_y_hat_cal_sup >= 0.5).astype(int), lambda yt, yp: f1_score(yt, yp, average="macro", zero_division=0))
        auc_ci = bootstrap_ci(test_y_true_sup, test_y_hat_cal_sup, lambda yt, yh: roc_auc_score(yt, yh))
        ece_ci = bootstrap_ci(test_y_true_sup, test_y_hat_cal_sup, lambda yt, yh: compute_ece(yt, yh, 10))
        brier_ci = bootstrap_ci(test_y_true_sup, test_y_hat_cal_sup, lambda yt, yh: compute_brier(yt, yh))

        results[abl] = {
            "ablation": abl,
            "input_dim": feat["dim"],
            "temperature_T": round(T, 4),
            "metrics": {
                "accuracy": round(metrics["accuracy"], 4),
                "accuracy_ci_95": [round(acc_ci[0], 4), round(acc_ci[1], 4)],
                "macro_f1": round(metrics["macro_f1"], 4),
                "macro_f1_ci_95": [round(f1_ci[0], 4), round(f1_ci[1], 4)],
                "auc_roc": round(metrics["auc_roc"], 4),
                "auc_roc_ci_95": [round(auc_ci[0], 4), round(auc_ci[1], 4)],
                "ece_raw": round(metrics["ece_raw"], 4),
                "ece_cal": round(metrics["ece_cal"], 4),
                "ece_cal_ci_95": [round(ece_ci[0], 4), round(ece_ci[1], 4)],
                "brier_raw": round(metrics["brier_raw"], 4),
                "brier_cal": round(metrics["brier_cal"], 4),
                "brier_cal_ci_95": [round(brier_ci[0], 4), round(brier_ci[1], 4)],
            },
        }

        print(f"  Test Accuracy: {metrics['accuracy']:.4f} [95% CI: {acc_ci[0]:.4f}, {acc_ci[1]:.4f}]")
        print(f"  Test Macro-F1: {metrics['macro_f1']:.4f} [95% CI: {f1_ci[0]:.4f}, {f1_ci[1]:.4f}]")
        print(f"  Test AUC-ROC:  {metrics['auc_roc']:.4f} [95% CI: {auc_ci[0]:.4f}, {auc_ci[1]:.4f}]")
        print(f"  Test Cal ECE:  {metrics['ece_cal']:.4f} [95% CI: {ece_ci[0]:.4f}, {ece_ci[1]:.4f}]")
        print(f"  Test Cal Brier:{metrics['brier_cal']:.4f} [95% CI: {brier_ci[0]:.4f}, {brier_ci[1]:.4f}]")

    # 6. Run Pre-registered Statistical Tests T1-T6
    print("\n[Step 5] Running Pre-registered Statistical Tests T1-T6 (Bonferroni alpha = 0.0083)...")
    stat_test_results = run_all_tests(all_predictions_for_tests)
    save_json(stat_test_results, ANALYSIS_DIR / "statistical_tests.json")

    for t_id, t_res in stat_test_results.items():
        comp = t_res["comparison"]
        p_val = t_res["mcnemar"]["p_value"]
        h_val = t_res["cohens_h"]
        sig = t_res["significant_after_bonferroni"]
        sig_str = "SIGNIFICANT (p < 0.0083)" if sig else "Not Significant (ns)"
        print(f"  {t_id} ({comp:9s}): p = {p_val:.5f}, Cohen's h = {h_val:.4f} -> {sig_str}")

    # 7. Compile Final Experiment Report
    print("\n[Step 6] Compiling Final Experiment Report and Outcome Classification...")
    final_report = {
        "title": "AI-Based News Credibility Assessment: Final Experimental Report",
        "date": "2026-09-01",
        "dataset_summary": {
            "total_claims": len(enc_cids),
            "multi_source_claims": splits["multi_source"]["total"],
            "split_counts": splits["multi_source"]["counts"],
        },
        "training_configuration": {
            "model_architecture": "MLP(input_dim -> 256 -> 1), GELU, Sigmoid",
            "optimizer": "AdamW(lr=1e-4, weight_decay=0.01)",
            "batch_size": 16,
            "max_epochs": 10,
            "patience": 3,
            "frozen_encoders": ["roberta-base", "all-mpnet-base-v2", "cross-encoder/nli-deberta-v3-large"],
            "random_seed": SEED,
        },
        "ablation_results": results,
        "statistical_tests": stat_test_results,
        "total_runtime_seconds": round(time.time() - t_start, 2),
    }
    save_json(final_report, ANALYSIS_DIR / "final_experiment_report.json")

    # 8. Generate Markdown Outcome Classification
    outcome_md = generate_outcome_markdown(final_report)
    with open(ANALYSIS_DIR / "outcome_classification.md", "w", encoding="utf-8") as f:
        f.write(outcome_md)

    print(f"\nAll tasks complete! Total elapsed time: {time.time() - t_start:.2f}s")
    print(f"Report saved to: {ANALYSIS_DIR / 'final_experiment_report.json'}")
    print(f"Outcome classification saved to: {ANALYSIS_DIR / 'outcome_classification.md'}")


def generate_outcome_markdown(report: dict) -> str:
    res = report["ablation_results"]
    tests = report["statistical_tests"]
    
    md = []
    md.append("# Experimental Outcome Classification and Findings Summary")
    md.append(f"**Date**: {report['date']}")
    md.append(f"**Total Multi-Source Benchmark Claims**: {report['dataset_summary']['multi_source_claims']} (Test Set: {report['dataset_summary']['split_counts']['test']} claims)\n")
    
    md.append("## 1. Ablation Results Table (Matched Test Set $n=356$)\n")
    md.append("| System | Input Dim | Accuracy [95% CI] | Macro-F1 [95% CI] | AUC-ROC [95% CI] | Cal. ECE [95% CI] | Cal. Brier | Temp $T$ |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for abl in ABLATIONS:
        r = res[abl]
        m = r["metrics"]
        acc_s = f"{m['accuracy']:.4f} [{m['accuracy_ci_95'][0]:.4f}, {m['accuracy_ci_95'][1]:.4f}]"
        f1_s = f"{m['macro_f1']:.4f} [{m['macro_f1_ci_95'][0]:.4f}, {m['macro_f1_ci_95'][1]:.4f}]"
        auc_s = f"{m['auc_roc']:.4f} [{m['auc_roc_ci_95'][0]:.4f}, {m['auc_roc_ci_95'][1]:.4f}]"
        ece_s = f"{m['ece_cal']:.4f} [{m['ece_cal_ci_95'][0]:.4f}, {m['ece_cal_ci_95'][1]:.4f}]"
        brier_s = f"{m['brier_cal']:.4f}"
        t_s = f"{r['temperature_T']:.4f}"
        md.append(f"| **{abl}** | {r['input_dim']} | {acc_s} | {f1_s} | {auc_s} | {ece_s} | {brier_s} | {t_s} |")

    md.append("\n## 2. Pre-Registered Hypothesis Testing (Bonferroni $\\alpha = 0.0083$)\n")
    md.append("| Test | Comparison | Research Question / Hypothesis | Acc A | Acc B | McNemar $p$-value | Cohen's $h$ | Significant? |")
    md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for t_id, t_data in tests.items():
        comp = t_data["comparison"]
        desc = t_data["description"]
        acc_a = t_data["accuracy_a"]
        acc_b = t_data["accuracy_b"]
        p_val = t_data["mcnemar"]["p_value"]
        h_val = t_data["cohens_h"]
        sig = "**YES** (p < 0.0083)" if t_data["significant_after_bonferroni"] else "No (ns)"
        md.append(f"| **{t_id}** | {comp} | {desc} | {acc_a:.4f} | {acc_b:.4f} | {p_val:.5f} | {h_val:.4f} | {sig} |")

    return "\n".join(md)


if __name__ == "__main__":
    main()
