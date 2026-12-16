import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
import numpy as np

# Set publication style
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['mathtext.fontset'] = 'dejavusans'

# Canvas setup - Landscape, 300 DPI publication quality
fig, ax = plt.subplots(figsize=(19, 10.8), dpi=300)
ax.set_xlim(0, 19)
ax.set_ylim(0, 10.8)
ax.axis('off')

# Color Palette (Professional academic blue & teal theme)
COLOR_BG_NEURAL = "#F0F7FA"
COLOR_ROBERTA = "#1A5276"          # Deep Navy
COLOR_SBERT = "#117864"            # Deep Teal
COLOR_DEBERTA = "#7D3C98"          # Purple
COLOR_MLP = "#2E86C1"              # Rich Blue
COLOR_NEURON_IN = "#3498DB"        # Input neuron blue
COLOR_NEURON_HIDDEN = "#1ABC9C"    # Hidden neuron teal
COLOR_NEURON_OUT = "#E67E22"       # Output neuron coral

# --- 1. TITLE & BANNER ---
ax.text(9.5, 10.35, "AI-BASED NEWS CREDIBILITY ASSESSMENT: ARTIFICIAL NEURAL NETWORK (ANN) ARCHITECTURE", 
        ha='center', va='center', fontsize=16, fontweight='bold', color='#1C2833')
ax.text(9.5, 10.05, "Multi-Source Evidence Fusion with Source Independence Modeling, NLI Contradiction, and Calibrated MLP Classification", 
        ha='center', va='center', fontsize=11, fontstyle='italic', color='#566573')
ax.plot([0.8, 18.2], [9.85, 9.85], color='#2980B9', lw=1.8)

# Helper function for fancy boxes
def draw_box(x, y, w, h, bg, border, title="", subtitle="", radius=0.2, lw=1.5, linestyle='-'):
    box = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad={radius}",
                         facecolor=bg, edgecolor=border, lw=lw, linestyle=linestyle, zorder=1)
    ax.add_patch(box)
    if title:
        ax.text(x + w/2, y + h - 0.28, title, ha='center', va='center', 
                fontsize=10.5, fontweight='bold', color=border, zorder=2)
    if subtitle:
        ax.text(x + w/2, y + h - 0.52, subtitle, ha='center', va='center', 
                fontsize=8, color='#5D6D7E', fontstyle='italic', zorder=2)

# --- 2. INPUT & EXTRACTION MODULE (M1) ---
draw_box(0.6, 4.4, 2.5, 5.0, "#FAFCFE", "#2C3E50", "M1: INPUT & RETRIEVAL", "BM25 Passage Ranking")

# Claim block
claim_box = FancyBboxPatch((0.75, 7.5), 2.2, 1.2, boxstyle="round,pad=0.1",
                           facecolor="#EAECEE", edgecolor="#2C3E50", lw=1.2, zorder=2)
ax.add_patch(claim_box)
ax.text(1.85, 8.35, "Claim Text (qc)", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#1C2833', zorder=3)
ax.text(1.85, 7.85, "Input Query Statement\n(e.g., Viral Social Claim)", ha='center', va='center', fontsize=7.5, color='#424949', zorder=3)

# Evidence block
ev_box = FancyBboxPatch((0.75, 4.7), 2.2, 2.5, boxstyle="round,pad=0.1",
                        facecolor="#EAECEE", edgecolor="#2C3E50", lw=1.2, zorder=2)
ax.add_patch(ev_box)
ax.text(1.85, 6.85, "Evidence Articles (Ac)", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#1C2833', zorder=3)
ax.text(1.85, 6.5, "Corpus: 16,482 Documents", ha='center', va='center', fontsize=7.5, fontstyle='italic', color='#566573', zorder=3)
ax.text(1.85, 5.85, "• Trafilatura Cleaned Text\n• 5-gram Deduplication\n• Top-N Passages (N <= 10)", 
        ha='center', va='center', fontsize=7.5, color='#2C3E50', zorder=3)
ax.text(1.85, 5.05, "Articles: a1, a2, ..., aN", ha='center', va='center', fontsize=8, fontweight='bold', color='#1A5276', zorder=3)

# --- 3. PRETRAINED FROZEN ENCODERS (M2) ---
draw_box(3.7, 4.4, 2.8, 5.0, "#F4F9F9", "#117864", "M2: TEXT ENCODING", "Frozen Encoders (Zero Backprop)")

# RoBERTa encoder box
rob_box = FancyBboxPatch((3.85, 7.2), 2.5, 1.5, boxstyle="round,pad=0.1",
                         facecolor="#E8F8F5", edgecolor="#1A5276", lw=1.4, zorder=2)
ax.add_patch(rob_box)
ax.text(5.1, 8.35, "RoBERTa-base Encoder", ha='center', va='center', fontsize=9, fontweight='bold', color='#1A5276', zorder=3)
ax.text(5.1, 7.95, "Joint [qc ; ai] Cross-Encoding", ha='center', va='center', fontsize=7.5, color='#566573', zorder=3)
ax.text(5.1, 7.5, "hc, hi in R^768 (CLS Token)", ha='center', va='center', fontsize=8, fontweight='bold', color='#1A5276', zorder=3)

# SBERT encoder box
sbert_box = FancyBboxPatch((3.85, 4.7), 2.5, 2.1, boxstyle="round,pad=0.1",
                          facecolor="#E8F8F5", edgecolor="#117864", lw=1.4, zorder=2)
ax.add_patch(sbert_box)
ax.text(5.1, 6.45, "Sentence-BERT (SBERT)", ha='center', va='center', fontsize=9, fontweight='bold', color='#117864', zorder=3)
ax.text(5.1, 6.1, "all-mpnet-base-v2", ha='center', va='center', fontsize=7.5, color='#566573', fontstyle='italic', zorder=3)
ax.text(5.1, 5.6, "Dense Semantic Vectors\nUnit-Normalized (L2 = 1.0)", ha='center', va='center', fontsize=7.5, color='#2C3E50', zorder=3)
ax.text(5.1, 5.05, "ec, ei in R^768", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#117864', zorder=3)

# --- 4. INDEPENDENCE PROXY (M3) & CONTRADICTION (M4) ---
# M3 Box
draw_box(7.1, 7.1, 3.1, 2.3, "#FEF9E7", "#B7950B", "M3: SOURCE INDEPENDENCE", "Discounts Syndicated Redundancy")
ax.text(8.65, 8.6, "Composite Pairwise Proxy phi(ai, aj):", ha='center', va='center', fontsize=7.8, fontweight='bold', color='#7D6608', zorder=3)
ax.text(8.65, 8.2, "0.5 phi_sem + 0.3 phi_tmp + 0.2 phi_out", 
        ha='center', va='center', fontsize=8, color='#1C2833', zorder=3)
ax.text(8.65, 7.8, "• SBERT Cosine Text Similarity\n• Exponential Temporal Decay\n• Matching Domain Check", 
        ha='center', va='center', fontsize=6.8, color='#566573', zorder=3)
ax.text(8.65, 7.35, "Normalized Weights: w_bar_i in [0, 1]", 
        ha='center', va='center', fontsize=8, fontweight='bold', color='#B7950B', zorder=3)

# M4 Box
draw_box(7.1, 4.4, 3.1, 2.3, "#F4ECF7", "#7D3C98", "M4: NLI CONTRADICTION", "Cross-Document Narrative Dispute")
ax.text(8.65, 5.95, "DeBERTa-v3-large Cross-Encoder", ha='center', va='center', fontsize=8.2, fontweight='bold', color='#6C3483', zorder=3)
ax.text(8.65, 5.55, "Evaluates Salient Sentence Pairs\nP(contradiction | premise, hypothesis)", ha='center', va='center', fontsize=7, color='#566573', zorder=3)
ax.text(8.65, 5.15, "Mean Symmetrization Across Outlets", ha='center', va='center', fontsize=7.2, color='#1C2833', zorder=3)
ax.text(8.65, 4.7, "Global Conflict Metric: kappa_c in [0, 1]", 
        ha='center', va='center', fontsize=8, fontweight='bold', color='#7D3C98', zorder=3)

# --- 5. EVIDENCE FUSION MODULE (M5) ---
draw_box(10.8, 4.4, 2.6, 5.0, "#EBF5FB", "#2E86C1", "M5: EVIDENCE FUSION", "Independence-Modulated Pooling")
ax.text(12.1, 8.5, "1. Relevance Attention (ri):", ha='center', va='center', fontsize=7.8, fontweight='bold', color='#1B4F72', zorder=3)
ax.text(12.1, 8.1, "ri = Softmax(hc^T hi / sqrt(768))", ha='center', va='center', fontsize=7.5, color='#1C2833', zorder=3)

ax.text(12.1, 7.55, "2. Independence Modulation:", ha='center', va='center', fontsize=7.8, fontweight='bold', color='#1B4F72', zorder=3)
ax.text(12.1, 7.15, "a_tilde_i = (ri * w_bar_i) / Sum(rj * w_bar_j)", ha='center', va='center', fontsize=7.2, color='#1B4F72', zorder=3)

ax.text(12.1, 6.55, "3. Weighted Vector Fusion:", ha='center', va='center', fontsize=7.8, fontweight='bold', color='#1B4F72', zorder=3)
ax.text(12.1, 6.15, "z_ev = Sum(a_tilde_i * hi) in R^768", ha='center', va='center', fontsize=7.5, color='#1C2833', zorder=3)

ax.text(12.1, 5.45, "Combined 1539-dim Feature z:", ha='center', va='center', fontsize=7.8, fontweight='bold', color='#2E86C1', zorder=3)
ax.text(12.1, 4.9, "[ hc (768) || z_ev (768) ||\n  kappa_c (1) || std(a) (1) || N/10 (1) ]\n=> Vector z in R^1539", 
        ha='center', va='center', fontsize=7.5, color='#154360', zorder=3)

# --- 6. NEURAL NETWORK CLASSIFICATION HEAD (M6) ---
draw_box(13.9, 3.8, 4.6, 5.6, "#FDFEFE", "#1F618D", "M6: TRAINABLE 2-LAYER MLP HEAD", "Classification & Temperature Scaling")

# Positions for ANN layers within M6
x_in = 14.6
x_hid = 16.0
x_out = 17.4

# Heights for layer labels
ax.text(x_in, 8.75, "Input Layer\n(d_in = 1539)", ha='center', va='center', fontsize=8, fontweight='bold', color='#2874A6')
ax.text(x_hid, 8.75, "Hidden Layer\n(256 Neurons)", ha='center', va='center', fontsize=8, fontweight='bold', color='#117864')
ax.text(x_out, 8.75, "Output Layer\n(2 Logits)", ha='center', va='center', fontsize=8, fontweight='bold', color='#D35400')

# Neuron coordinates
y_in = np.linspace(4.4, 8.1, 9)
y_hid = np.linspace(4.6, 7.9, 7)
y_out = np.array([6.8, 5.4])

# Draw Synapses (Lines between layers)
# Input to Hidden
for yi in y_in:
    for yh in y_hid:
        ax.plot([x_in, x_hid], [yi, yh], color='#D5D8DC', lw=0.45, zorder=2, alpha=0.7)

# Hidden to Output
for yh in y_hid:
    for yo in y_out:
        ax.plot([x_hid, x_out], [yh, yo], color='#AED6F1', lw=0.8, zorder=2, alpha=0.85)

# Draw Input Neurons
for i, yi in enumerate(y_in):
    circ = Circle((x_in, yi), 0.12, facecolor='#EBF5FB', edgecolor='#2980B9', lw=1.5, zorder=3)
    ax.add_patch(circ)

ax.text(x_in - 0.28, 6.25, "1539 Input Features", ha='right', va='center', fontsize=7.5, fontweight='bold', color='#1F618D', rotation=90)

# Draw Hidden Neurons (256 Neurons with GELU)
for i, yh in enumerate(y_hid):
    circ = Circle((x_hid, yh), 0.13, facecolor='#E8F8F5', edgecolor='#16A085', lw=1.5, zorder=3)
    ax.add_patch(circ)

ax.text(x_hid, 4.25, "GELU Activation\n+ Dropout (p=0.1)", ha='center', va='center', fontsize=7, color='#117864', fontweight='bold')

# Draw Output Neurons (Logits)
for i, yo in enumerate(y_out):
    circ = Circle((x_out, yo), 0.15, facecolor='#FDF2E9', edgecolor='#E67E22', lw=1.8, zorder=3)
    ax.add_patch(circ)

ax.text(x_out + 0.22, 6.8, "Logit z1\n(REAL)", ha='left', va='center', fontsize=8, fontweight='bold', color='#27AE60')
ax.text(x_out + 0.22, 5.4, "Logit z0\n(FAKE)", ha='left', va='center', fontsize=8, fontweight='bold', color='#C0392B')

# --- 7. POST-HOC TEMPERATURE SCALING & FINAL OUTPUT ---
temp_box = FancyBboxPatch((15.4, 1.4), 3.0, 1.9, boxstyle="round,pad=0.1",
                          facecolor="#FEF5E7", edgecolor="#E67E22", lw=1.5, zorder=2)
ax.add_patch(temp_box)
ax.text(16.9, 3.05, "Post-Hoc Temperature Scaling", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#B9770E', zorder=3)
ax.text(16.9, 2.65, "y_hat_cal = sigma(logit(z) / T),  T > 0", 
        ha='center', va='center', fontsize=8, color='#1C2833', zorder=3)
ax.text(16.9, 2.25, "Optimized via L-BFGS on Val NLL", ha='center', va='center', fontsize=7, fontstyle='italic', color='#7E5109', zorder=3)
ax.text(16.9, 1.9, "ECE Reduced by 33.1% (0.0867 -> 0.0580)", ha='center', va='center', fontsize=7.5, fontweight='bold', color='#27AE60', zorder=3)
ax.text(16.9, 1.55, "Final Output: Calibrated Credibility & Uncertainty (u)", ha='center', va='center', fontsize=7, color='#1C2833', zorder=3)

# Connect Output Logits to Temperature Box
arrow_to_temp = FancyArrowPatch((x_out, 5.1), (16.9, 3.4), arrowstyle='->',
                                 connectionstyle="arc3,rad=-0.15", color='#E67E22', lw=1.8, zorder=4)
ax.add_patch(arrow_to_temp)

# --- 8. CONNECTIONS & FLOW ARROWS ---
def add_arrow(p1, p2, rad=0.0, color="#566573", lw=1.4):
    arr = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=12,
                           connectionstyle=f"arc3,rad={rad}", color=color, lw=lw, zorder=4)
    ax.add_patch(arr)

# M1 to M2
add_arrow((3.1, 8.1), (3.85, 8.1), color='#1A5276') # Claim to RoBERTa
add_arrow((3.1, 7.6), (3.85, 6.0), rad=-0.1, color='#117864') # Claim to SBERT
add_arrow((3.1, 6.0), (3.85, 7.5), rad=0.1, color='#1A5276')  # Ev to RoBERTa
add_arrow((3.1, 5.6), (3.85, 5.6), color='#117864')  # Ev to SBERT

# M2 to M3 & M4
add_arrow((6.35, 5.7), (7.1, 7.9), rad=0.15, color='#B7950B')  # SBERT to M3
add_arrow((6.35, 5.3), (7.1, 5.5), color='#7D3C98')           # SBERT to M4

# M2 to M5 (RoBERTa vectors)
add_arrow((6.35, 7.8), (10.8, 8.2), rad=0.1, color='#1A5276') # h_c & h_i to M5

# M3 to M5 (w_i weights)
add_arrow((10.2, 7.8), (10.8, 7.3), color='#B7950B')

# M4 to M5 (kappa_c score)
add_arrow((10.2, 5.4), (10.8, 5.4), color='#7D3C98')

# M5 to M6 (z vector to Input Neurons)
add_arrow((13.4, 6.4), (x_in - 0.28, 6.4), color='#1F618D', lw=2.0)

# --- 9. SUMMARY & VIVA KEYNOTES BOX ---
draw_box(0.6, 1.4, 9.6, 2.6, "#FBFCFC", "#34495E", "ARCHITECTURAL HIGHLIGHTS FOR VIVA DEFENSE", radius=0.15)
summary_lines = [
    "• Constraint C-4 (Frozen Encoders): RoBERTa, SBERT, and DeBERTa backbones remain 100% frozen.",
    "• Trainable Parameters: Only the 2-layer MLP head (W1: 256x1539, W2: 1x256 ~ 394k weights) is trained.",
    "• M3 Redundancy Discounting: Penalizes syndicated wire stories masquerading as independent witnesses.",
    "• M4 Contradiction Index: Captures cross-article factual dispute into scalar conflict metric kappa_c in [0, 1].",
    "• Empirical Rigor: Tested across 1,800 claims & 16,482 evidence docs. Multi-source proven essential (p < 0.0083)."
]
for i, line in enumerate(summary_lines):
    ax.text(0.85, 3.4 - (i * 0.42), line, ha='left', va='center', fontsize=8, color='#2C3E50', zorder=3)

# --- 10. LEGEND BOX ---
draw_box(10.6, 1.4, 4.4, 2.6, "#FBFCFC", "#5D6D7E", "VISUAL NOTATION & LEGEND", radius=0.15)

# Legend items
# 1. Non-neural / Heuristic
b1 = FancyBboxPatch((10.85, 3.3), 0.35, 0.22, boxstyle="round,pad=0.04", facecolor="#FEF9E7", edgecolor="#B7950B", lw=1.2)
ax.add_patch(b1)
ax.text(11.35, 3.41, "Heuristic / Rule Module (BM25, M3 Proxy)", ha='left', va='center', fontsize=7.2, color='#2C3E50')

# 2. Pretrained Frozen Encoders
b2 = FancyBboxPatch((10.85, 2.85), 0.35, 0.22, boxstyle="round,pad=0.04", facecolor="#E8F8F5", edgecolor="#117864", lw=1.2)
ax.add_patch(b2)
ax.text(11.35, 2.96, "Pretrained Frozen Encoders (RoBERTa, SBERT, DeBERTa)", ha='left', va='center', fontsize=7.2, color='#2C3E50')

# 3. Trainable ANN Neurons
c1 = Circle((11.02, 2.52), 0.1, facecolor="#EBF5FB", edgecolor="#2980B9", lw=1.2)
ax.add_patch(c1)
ax.text(11.35, 2.52, "Trainable ANN Neurons (1539 -> 256 -> 2)", ha='left', va='center', fontsize=7.2, color='#2C3E50')

# 4. Calibration Box
b3 = FancyBboxPatch((10.85, 2.05), 0.35, 0.22, boxstyle="round,pad=0.04", facecolor="#FEF5E7", edgecolor="#E67E22", lw=1.2)
ax.add_patch(b3)
ax.text(11.35, 2.16, "Post-Hoc Probability Calibration Head", ha='left', va='center', fontsize=7.2, color='#2C3E50')

# 5. Information Flow Arrow
arr_leg = FancyArrowPatch((10.85, 1.72), (11.2, 1.72), arrowstyle='-|>', mutation_scale=10, color='#1A5276', lw=1.5)
ax.add_patch(arr_leg)
ax.text(11.35, 1.72, "Directional Tensor Flow & Feature Routing", ha='left', va='center', fontsize=7.2, color='#2C3E50')

# Save PNG and PDF versions
plt.savefig("paper/figures/ann_architecture_diagram.png", dpi=300, bbox_inches='tight')
plt.savefig("paper/figures/ann_architecture_diagram.pdf", bbox_inches='tight')
plt.savefig("Front page/ann_architecture_diagram.png", dpi=300, bbox_inches='tight')
print("Successfully generated high-resolution publication-quality ANN architecture diagrams!")
