"""
scripts/generate_architecture_diagram.py

Generates fig1_pipeline_architecture.png illustrating the complete M1–M6 pipeline.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

FIG_DIR = Path("paper/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(10, 6.2), dpi=300)
ax.axis('off')

# Color palette
c_input = "#E1F5FE"
c_enc = "#E8F5E9"
c_proc = "#FFF3E0"
c_fusion = "#EDE7F6"
c_out = "#FCE4EC"
c_border = "#37474F"

def draw_box(x, y, w, h, text, subtitle, color):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                  facecolor=color, edgecolor=c_border, linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h*0.62, text, ha='center', va='center', fontsize=10.5, fontweight='bold', color='#212121')
    ax.text(x + w/2, y + h*0.28, subtitle, ha='center', va='center', fontsize=8.2, style='italic', color='#424242')

def draw_arrow(x1, y1, x2, y2, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#37474F"))
    if label:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.03, label, ha='center', va='center', fontsize=8.5, color='#1565C0', fontweight='bold')

# Layer 1: Inputs
draw_box(0.05, 0.78, 0.40, 0.16, "Claim Input Statement (qc)", "Text query from fact-check benchmark", c_input)
draw_box(0.55, 0.78, 0.40, 0.16, "Retrieved Evidence Set (Ac)", "N news articles, timestamps, and outlet domains", c_input)

# Layer 2: M2 Encoding (Frozen)
draw_box(0.05, 0.52, 0.40, 0.16, "M2: Claim Encodings (Frozen)", "hc in R^768 (RoBERTa), e_hat_c in R^768 (SBERT)", c_enc)
draw_box(0.55, 0.52, 0.40, 0.16, "M2: Article Encodings (Frozen)", "hi in R^768 (RoBERTa), e_hat_i in R^768 (SBERT)", c_enc)

draw_arrow(0.25, 0.78, 0.25, 0.68)
draw_arrow(0.75, 0.78, 0.75, 0.68)

# Layer 3: Intermediate Processors (M3 & M4)
draw_box(0.05, 0.26, 0.40, 0.16, "M3: Source Independence Proxy", "Pairwise non-independence phi_ij -> normalized w_bar_i", c_proc)
draw_box(0.55, 0.26, 0.40, 0.16, "M4: Contradiction Detection", "Top-3 sentence NLI (DeBERTa-v3-large) -> kappa_c in [0,1]", c_proc)

draw_arrow(0.25, 0.52, 0.25, 0.42)
draw_arrow(0.75, 0.52, 0.75, 0.42)
draw_arrow(0.75, 0.52, 0.25, 0.42) # articles to M3

# Layer 4: M5 Aggregation & M6 Scoring Head
draw_box(0.05, 0.02, 0.40, 0.16, "M5: Evidence Aggregation", "z = [hc || z_ev || kappa_c || std(a) || N/10] in R^1539", c_fusion)
draw_box(0.55, 0.02, 0.40, 0.16, "M6: Credibility Head & Calibration", "MLP(1539 -> 256 -> 1) -> y_cal = sigmoid(logit / T)", c_out)

draw_arrow(0.25, 0.26, 0.25, 0.18, "w_bar")
draw_arrow(0.75, 0.26, 0.25, 0.18, "kappa_c")
draw_arrow(0.45, 0.10, 0.55, 0.10, "z vector")

plt.tight_layout()
out_path = FIG_DIR / "fig1_pipeline_architecture.png"
plt.savefig(out_path)
plt.close()
print(f"Saved: {out_path}")
