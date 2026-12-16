"""
scripts/generate_paper_figures.py

Generates all publication-quality figures for the NTCC research paper
using strictly verified experimental results and cached outputs.

Saves figures to paper/figures/
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FIG_DIR = Path("paper/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Set global publication styling
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'figure.titlesize': 14,
    'font.family': 'sans-serif',
    'figure.dpi': 300,
})

# Load verified experiment report
with open("experiments/analysis/final_experiment_report.json", "r") as f:
    report = json.load(f)

abl_res = report["ablation_results"]
ablations = ["A0", "A1", "A2", "A3", "A4", "A4b", "A5"]


def generate_fig2_ablation_performance():
    """Figure 2: Accuracy, Macro-F1, and AUC-ROC across A0–A5 with 95% CIs."""
    fig, ax = plt.subplots(figsize=(8, 4.5))

    x = np.arange(len(ablations))
    width = 0.25

    accs = [abl_res[a]["metrics"]["accuracy"] * 100 for a in ablations]
    acc_errs = [
        [accs[i] - abl_res[a]["metrics"]["accuracy_ci_95"][0] * 100 for i, a in enumerate(ablations)],
        [abl_res[a]["metrics"]["accuracy_ci_95"][1] * 100 - accs[i] for i, a in enumerate(ablations)]
    ]

    f1s = [abl_res[a]["metrics"]["macro_f1"] * 100 for a in ablations]
    f1_errs = [
        [f1s[i] - abl_res[a]["metrics"]["macro_f1_ci_95"][0] * 100 for i, a in enumerate(ablations)],
        [abl_res[a]["metrics"]["macro_f1_ci_95"][1] * 100 - f1s[i] for i, a in enumerate(ablations)]
    ]

    aucs = [abl_res[a]["metrics"]["auc_roc"] * 100 for a in ablations]
    auc_errs = [
        [aucs[i] - abl_res[a]["metrics"]["auc_roc_ci_95"][0] * 100 for i, a in enumerate(ablations)],
        [abl_res[a]["metrics"]["auc_roc_ci_95"][1] * 100 - aucs[i] for i, a in enumerate(ablations)]
    ]

    r1 = ax.bar(x - width, accs, width, yerr=acc_errs, capsize=3, label="Accuracy (%)", color="#1f77b4", alpha=0.85)
    r2 = ax.bar(x, f1s, width, yerr=f1_errs, capsize=3, label="Macro-F1 (%)", color="#ff7f0e", alpha=0.85)
    r3 = ax.bar(x + width, aucs, width, yerr=auc_errs, capsize=3, label="AUC-ROC (%)", color="#2ca02c", alpha=0.85)

    ax.set_ylabel("Score (%)")
    ax.set_title("Ablation Study: Credibility Assessment Performance (Test Set n=356)")
    ax.set_xticks(x)
    ax.set_xticklabels(ablations, fontweight='bold')
    ax.set_ylim(50, 80)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(loc='lower right')

    plt.tight_layout()
    out_path = FIG_DIR / "fig2_ablation_performance.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def generate_fig3_calibration_comparison():
    """Figure 3: ECE Before vs After Temperature Scaling."""
    fig, ax = plt.subplots(figsize=(7, 4.2))

    x = np.arange(len(ablations))
    width = 0.35

    ece_raw = [abl_res[a]["metrics"]["ece_raw"] for a in ablations]
    ece_cal = [abl_res[a]["metrics"]["ece_cal"] for a in ablations]

    ax.bar(x - width/2, ece_raw, width, label="Raw ECE (Uncalibrated)", color="#d62728", alpha=0.8)
    ax.bar(x + width/2, ece_cal, width, label="Calibrated ECE (Post-Hoc T)", color="#1f77b4", alpha=0.85)

    ax.set_ylabel("Expected Calibration Error (ECE)")
    ax.set_title("Calibration Improvement via Post-Hoc Temperature Scaling")
    ax.set_xticks(x)
    ax.set_xticklabels(ablations, fontweight='bold')
    ax.set_ylim(0, 0.12)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(loc='upper right')

    # Annotate percent reduction for A5
    diff_pct = (ece_raw[-1] - ece_cal[-1]) / ece_raw[-1] * 100
    ax.annotate(f"-{diff_pct:.1f}% ECE", xy=(6 + width/2, ece_cal[-1]), xytext=(5.6, 0.08),
                arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=5),
                fontweight='bold', color="#1f77b4")

    plt.tight_layout()
    out_path = FIG_DIR / "fig3_calibration_comparison.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def generate_fig4_reliability_diagrams():
    """Figure 4: Reliability diagrams for A0, A1, and A5."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)

    target_abls = ["A0", "A1", "A5"]
    titles = ["A0 (Claim-Only)", "A1 (Naive Uniform)", "A5 (Full Proposed)"]

    for idx, abl in enumerate(target_abls):
        pred_path = Path(f"experiments/results/{abl}/predictions.json")
        with open(pred_path, "r") as f:
            preds = json.load(f)
        sup = [p for p in preds if p["y_true"] in (0, 1)]
        y_true = np.array([p["y_true"] for p in sup])
        y_raw = np.array([p["y_pred_raw"] for p in sup])
        y_cal = np.array([p["y_pred_cal"] for p in sup])

        bins = np.linspace(0, 1, 11)
        
        def get_bin_stats(probs):
            confs, accs = [], []
            for lo, hi in zip(bins[:-1], bins[1:]):
                m = (probs >= lo) & (probs <= hi) if hi == 1.0 else (probs >= lo) & (probs < hi)
                if m.sum() > 0:
                    confs.append(probs[m].mean())
                    accs.append(y_true[m].mean())
            return confs, accs

        c_raw, a_raw = get_bin_stats(y_raw)
        c_cal, a_cal = get_bin_stats(y_cal)

        ax = axes[idx]
        ax.plot([0, 1], [0, 1], "k--", alpha=0.7, label="Perfect Calibration")
        ax.plot(c_raw, a_raw, "s-", color="#d62728", label="Raw Predictions", alpha=0.8)
        ax.plot(c_cal, a_cal, "o-", color="#1f77b4", label="Calibrated (T-Scaled)", linewidth=2)
        ax.set_title(titles[idx])
        ax.set_xlabel("Confidence")
        if idx == 0:
            ax.set_ylabel("Empirical Accuracy")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="lower right", fontsize=8)

    plt.tight_layout()
    out_path = FIG_DIR / "fig4_reliability_diagrams.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def generate_fig5_contradiction_distribution():
    """Figure 5: Contradiction score distribution kappa_c across datasets."""
    with open("experiments/analysis/m4_contradiction_report.json", "r") as f:
        m4_rep = json.load(f)

    fig, ax = plt.subplots(figsize=(7, 4))

    bins_labels = list(m4_rep["multifc_multi_art_kappa_stats"]["histogram"].keys())
    mfc_counts = list(m4_rep["multifc_multi_art_kappa_stats"]["histogram"].values())
    em_counts = list(m4_rep["emergent_multi_art_kappa_stats"]["histogram"].values())

    x = np.arange(len(bins_labels))
    width = 0.4

    ax.bar(x - width/2, mfc_counts, width, label="MultiFC (n=1499)", color="#1f77b4", alpha=0.85)
    ax.bar(x + width/2, em_counts, width, label="Emergent (n=277)", color="#ff7f0e", alpha=0.85)

    ax.set_ylabel("Number of Claims")
    ax.set_title(r"Distribution of Global Contradiction Signal ($\kappa_c$)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"[{i/10:.1f}, {(i+1)/10:.1f})" for i in range(10)], rotation=45, ha='right')
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(loc='upper left')

    plt.tight_layout()
    out_path = FIG_DIR / "fig5_contradiction_distribution.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def generate_fig6_independence_weights_distribution():
    """Figure 6: Distribution of raw w_i vs normalized w_bar_i independence weights."""
    with open("experiments/analysis/m3_independence_report.json", "r") as f:
        m3_rep = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    # Collect sample weights from weights files
    raw_w, norm_w = [], []
    for f in list(Path("data/processed/independence_weights").glob("*.json"))[:500]:
        with open(f, "r") as fp:
            d = json.load(fp)
        raw_w.extend(d["w_raw"])
        norm_w.extend(d["w_bar"])

    ax1.hist(raw_w, bins=20, color="#1f77b4", edgecolor="black", alpha=0.75)
    ax1.set_title("Raw Independence Weights ($w_i$)")
    ax1.set_xlabel("Weight Value")
    ax1.set_ylabel("Article Frequency")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    ax2.hist(norm_w, bins=20, color="#2ca02c", edgecolor="black", alpha=0.75)
    ax2.set_title(r"Normalized Independence Weights ($\bar{w}_i$)")
    ax2.set_xlabel("Normalized Weight Value")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    out_path = FIG_DIR / "fig6_independence_weights_distribution.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


def generate_fig8_statistical_tests_summary():
    """Figure 8: Statistical Hypothesis Testing Summary (McNemar p-values and Cohen's h)."""
    with open("experiments/analysis/statistical_tests.json", "r") as f:
        st = json.load(f)

    fig, ax1 = plt.subplots(figsize=(8, 4.2))

    test_keys = ["T1\n(A0 vs A1)", "T2\n(A1 vs A2)", "T3\n(A2 vs A3)", "T4\n(A2 vs A4)", "T5\n(A4 vs A4b)", "T6\n(A4b vs A5)"]
    p_vals = [st[f"T{i}"]["mcnemar"]["p_value"] for i in range(1, 7)]
    h_vals = [st[f"T{i}"]["cohens_h"] for i in range(1, 7)]

    x = np.arange(len(test_keys))
    width = 0.35

    # Log p-values for clear visual contrast
    log_p = [-np.log10(max(p, 1e-6)) for p in p_vals]
    threshold_log_p = -np.log10(0.0083)

    bars = ax1.bar(x - width/2, log_p, width, label=r"$-\log_{10}(p\text{-value})$", color="#1f77b4", alpha=0.85)
    ax1.axhline(threshold_log_p, color="#d62728", linestyle="--", label=r"Bonferroni Threshold ($\alpha=0.0083$)")
    ax1.set_ylabel(r"$-\log_{10}(p\text{-value})$")
    ax1.set_ylim(0, 6)

    ax2 = ax1.twinx()
    ax2.plot(x + width/2, h_vals, "o--", color="#ff7f0e", linewidth=2, label="Cohen's h (Effect Size)")
    ax2.set_ylabel("Cohen's h Effect Size")
    ax2.set_ylim(0, 0.05)

    ax1.set_xticks(x)
    ax1.set_xticklabels(test_keys)
    ax1.set_title("Pre-Registered Hypothesis Tests T1–T6: Significance & Effect Sizes")
    
    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

    plt.tight_layout()
    out_path = FIG_DIR / "fig8_statistical_tests_summary.png"
    plt.savefig(out_path)
    plt.close()
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    generate_fig2_ablation_performance()
    generate_fig3_calibration_comparison()
    generate_fig4_reliability_diagrams()
    generate_fig5_contradiction_distribution()
    generate_fig6_independence_weights_distribution()
    generate_fig8_statistical_tests_summary()
    print("\nAll publication figures successfully generated in paper/figures/.")
