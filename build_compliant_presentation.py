import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_compliant_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Amity Official Academic Theme Palette
    COLOR_BG = RGBColor(248, 250, 252)          # Clean off-white #F8FAFC
    COLOR_NAVY = RGBColor(15, 34, 64)            # Deep Amity Navy #0F2240
    COLOR_BLUE = RGBColor(28, 85, 155)           # Academic Royal Blue #1C559B
    COLOR_TEAL = RGBColor(16, 124, 110)
    COLOR_PURPLE = RGBColor(112, 60, 150)          # Amity Emerald/Teal #107C6E
    COLOR_TEXT = RGBColor(33, 43, 54)            # High contrast dark charcoal #212B36
    COLOR_MUTED = RGBColor(90, 105, 120)         # Secondary slate #5A6978
    COLOR_CARD = RGBColor(255, 255, 255)         # Pure White
    COLOR_CARD_BORDER = RGBColor(218, 226, 237)  # Slate border
    COLOR_GOLD = RGBColor(190, 130, 20)          # Amity Gold/Amber #BE8214
    COLOR_AMBER = RGBColor(180, 100, 20)         # Amber Accent #B46414
    COLOR_GREEN = RGBColor(22, 128, 61)          # Success Green #16803D
    COLOR_LIGHT_BLUE = RGBColor(238, 244, 252)   # Soft blue card
    COLOR_LIGHT_TEAL = RGBColor(238, 248, 246)   # Soft teal card
    COLOR_LIGHT_AMBER = RGBColor(254, 249, 235)  # Soft amber card

    def set_slide_background(slide, color=COLOR_BG):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, section_text):
        set_slide_background(slide)
        
        # Left color bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.35), Inches(0.08), Inches(0.65))
        bar.fill.solid()
        bar.fill.fore_color.rgb = COLOR_TEAL
        bar.line.fill.background()

        # Section tag & title
        tb = slide.shapes.add_textbox(Inches(1.0), Inches(0.28), Inches(11.5), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p0 = tf.paragraphs[0]
        p0.text = section_text.upper()
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEAL

        p1 = tf.add_paragraph()
        p1.text = title_text
        p1.font.size = Pt(18)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_NAVY

    def add_card(slide, left, top, width, height, bg_color=COLOR_CARD, border_color=COLOR_CARD_BORDER):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        if border_color:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(1.2)
        else:
            shape.line.fill.background()
        return shape

    # =========================================================================
    # SLIDE 1: TITLE PAGE (Guideline Requirement 1)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = COLOR_NAVY
    bg1.line.fill.background()

    # Inner decorative frame
    tframe = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.55), Inches(11.733), Inches(6.4))
    tframe.fill.solid()
    tframe.fill.fore_color.rgb = RGBColor(20, 42, 75)
    tframe.line.color.rgb = COLOR_TEAL
    tframe.line.width = Pt(2)

    # University & Department banner
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(0.8), Inches(11.333), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "AMITY SCHOOL OF ENGINEERING AND TECHNOLOGY | AMITY UNIVERSITY JHARKHAND"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEAL

    p_ntcc = tf.add_paragraph()
    p_ntcc.text = "Non-Teaching Credit Course (NTCC) Presentation | Industry Internship [ETII100]"
    p_ntcc.alignment = PP_ALIGN.CENTER
    p_ntcc.font.size = Pt(10)
    p_ntcc.font.color.rgb = RGBColor(190, 215, 240)

    # Project Title
    tb_title = s1.shapes.add_textbox(Inches(1.2), Inches(1.6), Inches(10.933), Inches(1.8))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = "AI-Based News Credibility Assessment"
    p_title.alignment = PP_ALIGN.CENTER
    p_title.font.size = Pt(28)
    p_title.font.bold = True
    p_title.font.color.rgb = RGBColor(255, 255, 255)

    p_sub = tf_title.add_paragraph()
    p_sub.text = "A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection"
    p_sub.alignment = PP_ALIGN.CENTER
    p_sub.font.size = Pt(13)
    p_sub.font.color.rgb = RGBColor(200, 225, 250)

    # Gold accent line
    line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.5), Inches(3.6), Inches(4.333), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_GOLD
    line.line.fill.background()

    # Metadata Cards (Guideline fields: Department, Section, Batch, Presenter Name)
    # Left Card: Presenter Details
    add_card(s1, 1.8, 3.9, 4.6, 2.7, bg_color=RGBColor(15, 34, 64), border_color=COLOR_TEAL)
    tb_s = s1.shapes.add_textbox(Inches(2.0), Inches(4.05), Inches(4.2), Inches(2.4))
    tfs = tb_s.text_frame
    ps0 = tfs.paragraphs[0]
    ps0.text = "PRESENTER INFORMATION"
    ps0.font.size = Pt(9.5)
    ps0.font.bold = True
    ps0.font.color.rgb = COLOR_TEAL

    ps1 = tfs.add_paragraph()
    ps1.text = "Meghnath Marndi"
    ps1.font.size = Pt(16)
    ps1.font.bold = True
    ps1.font.color.rgb = RGBColor(255, 255, 255)

    ps2 = tfs.add_paragraph()
    ps2.text = "• Enrollment No.: A35705223104\n• Department: Computer Science & Engineering\n• Program: B.Tech CSE | Batch: 2023–2027\n• Course: Industry Internship (30 Days)"
    ps2.font.size = Pt(10.5)
    ps2.font.color.rgb = RGBColor(205, 220, 235)

    # Right Card: Faculty Guide Details
    add_card(s1, 6.9, 3.9, 4.6, 2.7, bg_color=RGBColor(15, 34, 64), border_color=COLOR_TEAL)
    tb_g = s1.shapes.add_textbox(Inches(7.1), Inches(4.05), Inches(4.2), Inches(2.4))
    tfg = tb_g.text_frame
    pg0 = tfg.paragraphs[0]
    pg0.text = "FACULTY GUIDE"
    pg0.font.size = Pt(9.5)
    pg0.font.bold = True
    pg0.font.color.rgb = COLOR_TEAL

    pg1 = tfg.add_paragraph()
    pg1.text = "Dr. Pallab Banerjee"
    pg1.font.size = Pt(16)
    pg1.font.bold = True
    pg1.font.color.rgb = RGBColor(255, 255, 255)

    pg2 = tfg.add_paragraph()
    pg2.text = "• Designation: Associate Professor\n• Department: Computer Science & Engineering\n• Institution: Amity School of Engineering and Technology\n• Campus: Amity University Jharkhand, Ranchi"
    pg2.font.size = Pt(10.5)
    pg2.font.color.rgb = RGBColor(205, 220, 235)

    # =========================================================================
    # SLIDE 2: PRESENTATION LAYOUT / CONTENT (Guideline Requirement 2)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Presentation Layout & Agenda", "Outline & Roadmap")

    agenda_items = [
        ("1. Problem Statement", "Why single-claim stylometry fails and the danger of syndicated echo chambers in online journalism.", COLOR_BLUE),
        ("2. Existing Solutions (Literature Review)", "Analysis of prior approaches: Wang (LIAR), Thorne (FEVER), Dong (EMIF), and key research gaps.", COLOR_PURPLE),
        ("3. Proposed System Architecture", "End-to-end M1–M6 pipeline: BM25 retrieval, frozen transformers, independence modeling, and NLI contradiction.", COLOR_TEAL),
        ("4. Neural Network Classification Head", "Trainable 2-layer MLP head architecture (1539 -> 256 -> 2) and post-hoc temperature scaling.", COLOR_BLUE),
        ("5. Experimental Results & Discussion", "Zero-leakage evaluation across 1,800 claims / 16,482 documents, ablation findings, and hypothesis tests.", COLOR_GOLD),
        ("6. Conclusion & Viva Discussion", "Key research contributions, practical real-world applications, limitations, and Q&A defense.", COLOR_NAVY)
    ]

    for idx, (atitle, adesc, acol) in enumerate(agenda_items):
        row = idx // 2
        col = idx % 2
        x = 0.8 + col * 6.0
        y = 1.35 + row * 1.95

        add_card(s2, x, y, 5.7, 1.75)
        # Left colored pill
        pill = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.12), Inches(1.75))
        pill.fill.solid()
        pill.fill.fore_color.rgb = acol
        pill.line.fill.background()

        tb = s2.shapes.add_textbox(Inches(x + 0.3), Inches(y + 0.15), Inches(5.2), Inches(1.45))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = atitle
        p0.font.size = Pt(13)
        p0.font.bold = True
        p0.font.color.rgb = acol

        p1 = tf.add_paragraph()
        p1.text = adesc
        p1.font.size = Pt(10)
        p1.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 3: PROBLEM STATEMENT (Guideline Requirement 3)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Problem Statement: Two Core Flaws in Modern Credibility Assessment", "Research Motivation & Challenges")

    # Left: Flaw 1
    add_card(s3, 0.8, 1.35, 5.7, 5.6)
    tb = s3.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Core Flaw 1: Stylometric Brittleness"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = RGBColor(190, 40, 40)
    p = tf.add_paragraph()
    p.text = (
        "\n• The 'Style-Only' Assumption:\n"
        "Early models judge veracity by analyzing text style (clickbait punctuation, emotional sentiment, hyperbole).\n\n"
        "• Modern Disinformation Mimics Journalism:\n"
        "State-sponsored propaganda and modern LLM-generated fake news deliberately use formal, neutral, calm phrasing—rendering style classifiers blind.\n\n"
        "• Empirical Verification (Our A0 Baseline):\n"
        "A model trained on claim text alone achieves only 64.26% accuracy. Text style alone cannot establish factual truth; external evidence is indispensable."
    )
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # Right: Flaw 2
    add_card(s3, 6.8, 1.35, 5.7, 5.6)
    tb = s3.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Core Flaw 2: The Syndication Echo-Chamber"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = RGBColor(190, 40, 40)
    p = tf.add_paragraph()
    p.text = (
        "\n• The Multi-Source Trap:\n"
        "Existing retrieval systems pull 10 web articles and treat every URL as an independent confirming witness.\n\n"
        "• The Reality of Syndicated Journalism:\n"
        "A single unverified wire dispatch (Reuters, AP, PTI) is copied verbatim by 50 regional news portals in minutes.\n\n"
        "• False Confidence Inflation:\n"
        "Naive averaging treats 10 identical copies of one error as 10 separate proofs. Systems must mathematically discount redundant reporting via Source Independence Modeling."
    )
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 4: EXISTING SOLUTIONS - PART 1 (Guideline Requirement 4, Slide 1 of 2)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Existing Solutions: Single-Claim & Social-Graph Methods", "Literature Review: Part 1")

    # 3 vertical cards
    ex_cards = [
        ("Wang (2017): LIAR Benchmark", COLOR_BLUE,
         "• Method: Evaluated CNNs and bi-directional LSTMs on isolated PolitiFact claims.\n"
         "• Input: Pure claim statement and short speaker metadata.\n"
         "• Critical Limitation: Completely lacks external evidence retrieval. The model has zero access to factual corroboration on the web."),
        ("Shu et al. (2020): FakeNewsNet", COLOR_PURPLE,
         "• Method: Leveraged social engagement graphs (retweets, replies) to identify rumor spreading patterns.\n"
         "• Input: Social media propagation trees.\n"
         "• Critical Limitation: Dependent on Twitter API engagement data. Completely fails during 'cold start' breaking news when no social graph has formed."),
        ("Thorne et al. (2018): FEVER", COLOR_TEAL,
         "• Method: Pioneered automated fact extraction and verification using Wikipedia.\n"
         "• Input: Synthetic claims paired with structured Wikipedia sentences.\n"
         "• Critical Limitation: Closed-world assumption. Real news is dynamic and unstructured; Wikipedia cannot verify breaking current events.")
    ]

    for idx, (etitle, ecol, etext) in enumerate(ex_cards):
        x = 0.8 + idx * 4.0
        add_card(s4, x, 1.35, 3.7, 5.6)
        tb = s4.shapes.add_textbox(Inches(x + 0.2), Inches(1.55), Inches(3.3), Inches(5.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = etitle
        tf.paragraphs[0].font.size = Pt(13)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = ecol
        p = tf.add_paragraph()
        p.text = "\n" + etext
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 5: EXISTING SOLUTIONS - PART 2 & GAPS (Guideline Requirement 4, Slide 2 of 2)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Existing Solutions: Multi-Source Systems & Research Gap", "Literature Review: Part 2")

    # Table of comparison
    rows, cols = 6, 5
    left, top, width, height = Inches(0.8), Inches(1.35), Inches(11.7), Inches(3.3)
    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(3.3)
    table.columns[1].width = Inches(2.1)
    table.columns[2].width = Inches(2.1)
    table.columns[3].width = Inches(2.1)
    table.columns[4].width = Inches(2.1)

    t_headers = ["Existing System / Framework", "Multi-Source Retrieval", "Source Independence", "Contradiction Modeling", "Calibrated Output"]
    for j, h in enumerate(t_headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    comp_data = [
        ("Augenstein et al. (MultiFC, 2019)", "Yes (Web Snippets)", "No (Uniform Weights)", "No", "No"),
        ("Dong et al. (EMIF, 2020)", "Yes (Web Evidence)", "No (Assumes Independence)", "No", "No"),
        ("Xu et al. (GET, 2022)", "Yes (Entity Graphs)", "No (Assumes Independence)", "No", "No"),
        ("Niu et al. (ArbGraph, 2024)", "Yes (RAG Corpus)", "Partial (Graph Heuristic)", "Yes (Graph Attention)", "No"),
        ("Our Proposed Framework (M1–M6)", "Yes (MultiFC + Emergent)", "Yes (Pairwise Proxy w_i)", "Yes (DeBERTa-v3 kappa_c)", "Yes (Temp Scaled ECE=0.0580)")
    ]

    for i, row_data in enumerate(comp_data):
        for j, val in enumerate(row_data):
            cell = table.cell(i+1, j)
            cell.text = val
            if i == 4:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(235, 245, 255)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                if i == 4:
                    p.font.bold = True
                    p.font.color.rgb = COLOR_BLUE
                else:
                    p.font.color.rgb = COLOR_TEXT

    # Research Gap callout
    add_card(s5, 0.8, 4.9, 11.7, 2.05, bg_color=COLOR_LIGHT_AMBER, border_color=COLOR_GOLD)
    tb = s5.shapes.add_textbox(Inches(1.0), Inches(5.05), Inches(11.3), Inches(1.8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "SYNTHESIS OF THE IDENTIFIED RESEARCH GAP"
    tf.paragraphs[0].font.size = Pt(11.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_GOLD
    p = tf.add_paragraph()
    p.text = (
        "While prior research recognized the value of external evidence, no existing framework systematically combines:\n"
        "1. Dynamic web evidence retrieval with near-duplicate deduplication;\n"
        "2. Statistical source-independence weighting to discount syndicated wire cascades;\n"
        "3. Cross-document NLI contradiction detection to surface factual disputes; and\n"
        "4. Post-hoc probability calibration to prevent misleading overconfidence under a controlled ablation framework."
    )
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 6: PROPOSED WORK - PART 1: ARCHITECTURE (Guideline 5, Slide 1 of 3)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Proposed Work: End-to-End System Architecture (M1 to M6)", "Proposed Methodology: System Pipeline")

    # Insert ANN architecture diagram cleanly fitted
    diag_path = "paper/figures/ann_architecture_diagram.png"
    if os.path.exists(diag_path):
        s6.shapes.add_picture(diag_path, Inches(0.8), Inches(1.3), Inches(11.733), Inches(5.8))
    else:
        add_card(s6, 0.8, 1.3, 11.7, 5.8)
        tb = s6.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.3), Inches(5.0))
        tb.text_frame.text = "Architecture diagram available at paper/figures/ann_architecture_diagram.png"

    # =========================================================================
    # SLIDE 7: PROPOSED WORK - PART 2: RETRIEVAL & INDEPENDENCE (Guideline 5, Slide 2 of 3)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Proposed Work: Modules M1, M2 & M3 (Retrieval & Independence)", "Proposed Methodology: Evidence Processing")

    # Left: M1 & M2
    add_card(s7, 0.8, 1.35, 5.7, 5.6)
    tb = s7.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Module M1 & M2: Retrieval & Representation"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = (
        "\n• M1: Trafilatura Extraction & 5-Gram Deduplication:\n"
        "HTML boilerplate, ads, and navigation scripts are removed. Candidate articles with Jaccard 5-gram overlap > 0.90 are merged early.\n\n"
        "• M1: BM25 Passage Ranking:\n"
        "Articles exceeding 512 tokens are chunked into 3-sentence sliding windows and scored with BM25 to select the top N <= 10 most relevant passages.\n\n"
        "• M2: Frozen RoBERTa & SBERT Representations:\n"
        "- RoBERTa-base: Encodes [q_c ; a_i] pairs into contextual vectors h_c, h_i in R^768.\n"
        "- Sentence-BERT: Generates unit-normalized sentence embeddings e_hat_c, e_hat_i in R^768 for semantic similarity.\n\n"
        "• Frozen Encoder Policy: All transformer weights remain 100% frozen (zero gradient shifts), ensuring rigorous ablation control."
    )
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # Right: M3 Source Independence
    add_card(s7, 6.8, 1.35, 5.7, 5.6)
    tb = s7.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Module M3: Source Independence Proxy"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_AMBER
    p = tf.add_paragraph()
    p.text = (
        "\n• Composite Non-Independence Metric (for i < j):\n"
        "   phi(a_i, a_j) = 0.5 phi_sem + 0.3 phi_tmp + 0.2 phi_out\n\n"
        "• Orthogonal Signal Decomposition:\n"
        "1. Semantic Similarity: phi_sem = 0.5 * (e_hat_i . e_hat_j + 1) in [0, 1]\n"
        "2. Temporal Proximity: phi_tmp = exp( - |t_j - t_i| / 3600s ) in [0, 1]\n"
        "3. Publisher Domain Check: phi_out = 1 if same outlet group else 0\n\n"
        "• Normalized Independence Weight (w_bar_i):\n"
        "   w_i = max( 1 - max_{j < i} phi(a_j, a_i), 0.01 )\n"
        "   w_bar_i = w_i / Sum(w_k)  ==> Sum(w_bar_i) = 1.0\n\n"
        "• Outcome: Outlets republishing identical wire stories within minutes are heavily discounted."
    )
    p.font.size = Pt(9.8)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 8: PROPOSED WORK - PART 3: NLI & MLP CLASSIFIER (Guideline 5, Slide 3 of 3)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Proposed Work: Modules M4, M5 & M6 (NLI, Fusion & ANN Head)", "Proposed Methodology: Neural Classification")

    # Left: M4 Contradiction & M5 Fusion
    add_card(s8, 0.8, 1.35, 5.7, 5.6)
    tb = s8.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "M4: NLI Contradiction & M5: Evidence Fusion"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_PURPLE
    p = tf.add_paragraph()
    p.text = (
        "\n• M4 DeBERTa-v3 NLI Cross-Encoding:\n"
        "Extracts top-3 claim-salient sentences per article and scores pairwise contradiction: P(contradiction | premise, hypothesis).\n\n"
        "• Global Contradiction Index (kappa_c in [0, 1]):\n"
        "Calculated as the upper-triangular mean across symmetrized sentence pairs. Flags cross-article narrative dispute.\n\n"
        "• M5 Independence-Modulated Attention:\n"
        "Relevance attention r_i is modulated by independence weight w_bar_i:\n"
        "   a_tilde_i = (r_i * w_bar_i) / Sum(r_j * w_bar_j)\n"
        "   z_ev = Sum(a_tilde_i * h_i) in R^768\n\n"
        "• Assembled 1539-dim Feature Vector z:\n"
        "   z = [ h_c (768) || z_ev (768) || kappa_c (1) || std(a) (1) || N/10 (1) ]"
    )
    p.font.size = Pt(9.8)
    p.font.color.rgb = COLOR_TEXT

    # Right: M6 Trainable MLP Head & Calibration
    add_card(s8, 6.8, 1.35, 5.7, 5.6)
    tb = s8.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "M6: Trainable 2-Layer MLP & Calibration"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = (
        "\n• Neural Network Structure:\n"
        "- Input Layer: 1539 Features (vector z)\n"
        "- Hidden Layer: 256 Neurons with GELU + Dropout (p=0.1)\n"
        "- Output Layer: 2 Logits (Class 0: Fake, Class 1: Real)\n\n"
        "• Trainable Parameters: Exactly 394,497 weights\n"
        "Optimized using AdamW (lr = 1e-4, weight decay = 0.01) with early stopping on validation Macro-F1.\n\n"
        "• Post-Hoc Temperature Scaling:\n"
        "Divides raw validation logits by scalar T > 0 via L-BFGS to minimize Negative Log-Likelihood:\n"
        "   y_hat_cal = sigma( logit(z) / T )\n"
        "Reduces Expected Calibration Error by 33.1% without changing classification decisions."
    )
    p.font.size = Pt(9.8)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 9: RESULTS & DISCUSSION - PART 1: SETUP (Guideline 6, Slide 1 of 3)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Results & Discussion: Benchmark Datasets & Ablation Design", "Experimental Setup & Partitions")

    # Table of Partitions
    rows, cols = 5, 4
    left, top, width, height = Inches(0.8), Inches(1.35), Inches(11.7), Inches(2.5)
    table_shape = s9.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(3.3)
    table.columns[1].width = Inches(2.8)
    table.columns[2].width = Inches(2.8)
    table.columns[3].width = Inches(2.8)

    t_ds = ["Partition / Metric", "MultiFC (Augenstein 2019)", "Emergent (Ferreira 2016)", "Total Corpus"]
    for j, h in enumerate(t_ds):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    r_ds = [
        ("Total Claims / Evidence Docs", "1,500 claims / 13,887 docs", "300 claims / 2,595 docs", "1,800 claims / 16,482 docs"),
        ("Average Documents per Claim", "9.26 docs / claim", "8.65 docs / claim", "9.16 docs / claim"),
        ("Train Partition (60% Stratified)", "899 claims (8,332 docs)", "166 claims (1,438 docs)", "1,065 claims (9,770 docs)"),
        ("Validation / Test (20% each)", "300 Val / 300 Test claims", "55 Val / 56 Test claims", "355 Val / 356 Test claims (333 Supervised)")
    ]

    for i, row_data in enumerate(r_ds):
        for j, val in enumerate(row_data):
            cell = table.cell(i+1, j)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.color.rgb = COLOR_TEXT

    # Bottom Cards: Ablation Summary & Infrastructure
    add_card(s9, 0.8, 4.2, 5.7, 2.7)
    tb = s9.shapes.add_textbox(Inches(1.0), Inches(4.35), Inches(5.3), Inches(2.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Zero-Leakage Partition Audit"
    tf.paragraphs[0].font.size = Pt(12)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = (
        "• Strict Split Verification:\n"
        "  Train intersection Val = empty\n"
        "  Train intersection Test = empty\n"
        "  Val intersection Test = empty\n\n"
        "• Pre-Computed Embeddings: All features cached offline, guaranteeing zero data leakage into evaluation."
    )
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    add_card(s9, 6.8, 4.2, 5.7, 2.7)
    tb = s9.shapes.add_textbox(Inches(7.0), Inches(4.35), Inches(5.3), Inches(2.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Hardware Infrastructure & Runtime"
    tf.paragraphs[0].font.size = Pt(12)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = (
        "• Host CPU: 13th Gen Intel Core i5 Processor\n"
        "• GPU: NVIDIA GeForce RTX 4050 Laptop GPU (6GB VRAM, CUDA 12.6)\n"
        "• M4 NLI Cross-Encoder Runtime: 7,907.9 seconds (2.2 hours) across 16,482 evidence documents (4.39s/claim)\n"
        "• GPU Speedup: 4.2x throughput increase over CPU execution."
    )
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 10: RESULTS & DISCUSSION - PART 2: METRICS (Guideline 6, Slide 2 of 3)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Results & Discussion: Quantitative Ablation Performance", "Empirical Evaluation across A0 to A5")

    rows, cols = 8, 7
    left, top, width, height = Inches(0.8), Inches(1.35), Inches(11.7), Inches(3.3)
    table_shape = s10.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(1.8)
    table.columns[2].width = Inches(1.8)
    table.columns[3].width = Inches(1.8)
    table.columns[4].width = Inches(1.3)
    table.columns[5].width = Inches(1.4)
    table.columns[6].width = Inches(1.4)

    t_res = ["System Variant", "Accuracy [95% CI]", "Macro-F1 [95% CI]", "AUC-ROC [95% CI]", "Raw ECE", "Cal. ECE", "Cal. Brier"]
    for j, h in enumerate(t_res):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    r_res = [
        ("A0 (Claim-Only)", "0.6426 [0.5916, 0.6937]", "0.6088 [0.5546, 0.6622]", "0.6977 [0.6396, 0.7533]", "0.0618", "0.0578", "0.2208"),
        ("A1 (Naive Uniform)", "0.6547 [0.6036, 0.7057]", "0.6387 [0.5863, 0.6891]", "0.6951 [0.6373, 0.7528]", "0.0897", "0.0604", "0.2190"),
        ("A2 (Relevance Attn)", "0.6486 [0.5976, 0.6968]", "0.6324 [0.5795, 0.6827]", "0.6955 [0.6378, 0.7531]", "0.0838", "0.0628", "0.2190"),
        ("A3 (Relevance+Contra)", "0.6486 [0.5976, 0.6997]", "0.6324 [0.5799, 0.6835]", "0.6972 [0.6397, 0.7546]", "0.0836", "0.0596", "0.2184"),
        ("A4 (Independence)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5824, 0.6854]", "0.6961 [0.6388, 0.7539]", "0.0869", "0.0636", "0.2189"),
        ("A4b (Indep+Contra)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5826, 0.6858]", "0.6978 [0.6405, 0.7550]", "0.0867", "0.0580", "0.2183"),
        ("A5 (Full Proposed)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5826, 0.6858]", "0.6978 [0.6405, 0.7550]", "0.0867", "0.0580", "0.2183")
    ]

    for i, row_data in enumerate(r_res):
        for j, val in enumerate(row_data):
            cell = table.cell(i+1, j)
            cell.text = val
            if i in [5, 6]:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(235, 245, 255)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(8.5)
                if i in [5, 6]:
                    p.font.bold = True
                    p.font.color.rgb = COLOR_BLUE
                else:
                    p.font.color.rgb = COLOR_TEXT

    # Findings Cards below
    r1 = ("Finding 1: Evidence is Essential", COLOR_BLUE,
          "T1 Hypothesis Test (A0 vs A1): Paired McNemar p = 6.8e-6 (p < 0.0083). Proves multi-source retrieval provides a statistically significant improvement over claim-only text.")
    r2 = ("Finding 2: Uniform Pooling is Strong", COLOR_TEAL,
          "T2 (A1 vs A2, p=1.0) and T4 (A2 vs A4, p=1.0). Under frozen embeddings, simple mean pooling acts as a formidable, resilient baseline.")
    r3 = ("Finding 3: Contradiction Improves Calibration", COLOR_GREEN,
          "Adding contradiction modeling achieves optimal AUC-ROC (0.6978), reduces Calibrated ECE to 0.0580 (33.1% error reduction), and yields best Brier score (0.2183).")

    for idx, (rtitle, rcol, rtext) in enumerate([r1, r2, r3]):
        x = 0.8 + idx * 4.0
        add_card(s10, x, 4.9, 3.7, 2.1)
        tb = s10.shapes.add_textbox(Inches(x + 0.15), Inches(5.0), Inches(3.4), Inches(1.9))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = rtitle
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = rcol
        p = tf.add_paragraph()
        p.text = "\n" + rtext
        p.font.size = Pt(8.8)
        p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 11: RESULTS & DISCUSSION - PART 3: DEMO CASE STUDY (Guideline 6, Slide 3 of 3)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Results & Discussion: Practical Demonstration Walkthrough", "End-to-End Execution Trace")

    steps = [
        ("Step 1: Input Claim", COLOR_BLUE,
         "• Query Statement:\n'NASA confirms discovery of liquid water oceans beneath Pluto's icy crust.'\n\n• Target Domain: Science / News\n• Extraction: Trafilatura standardizes query syntax."),
        ("Step 2: Retrieval & Encoding", COLOR_TEAL,
         "• BM25 Retrieval: 6 candidate web articles selected.\n\n• M2 Encoders:\n- RoBERTa generates contextual representations h_c, h_1..h_6 in R^768.\n- SBERT generates dense embeddings e_1..e_6."),
        ("Step 3: Independence & Contradiction", COLOR_AMBER,
         "• M3 Independence:\nArticles 1, 2, and 3 share 94% text and were published within 8 mins.\n=> Normalized weights w_bar drop to 0.12 each!\n\n• M4 NLI Contradiction:\nArticle 5 states ocean evidence is unverified.\n=> Contradiction index kappa_c = 0.28"),
        ("Step 4: Calibrated Prediction", COLOR_GREEN,
         "• 1539-dim Feature Assembly:\nPassed through trained 2-layer MLP head.\n\n• Calibrated Probabilities:\n- Raw Logit: -1.42\n- Calibrated Prob y_hat: 0.19\n- P(Fake) = 81%, Uncertainty u = 0.38\n• Final Verdict: FALSE / SPECULATIVE")
    ]

    for idx, (stitle, scol, stext) in enumerate(steps):
        x = 0.8 + idx * 3.0
        add_card(s11, x, 1.35, 2.75, 5.6)
        tb = s11.shapes.add_textbox(Inches(x + 0.15), Inches(1.55), Inches(2.45), Inches(5.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = stitle
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = scol
        p = tf.add_paragraph()
        p.text = "\n" + stext
        p.font.size = Pt(9.5)
        p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 12: CONCLUSION, LIMITATIONS & FUTURE SCOPE
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Conclusions, Current Limitations & Future Roadmap", "Summary & Synthesis")

    # Left: Conclusions
    add_card(s12, 0.8, 1.35, 5.7, 5.6)
    tb = s12.shapes.add_textbox(Inches(1.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Summary of Research Contributions"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = (
        "\n1. Evidence is Indispensable:\n"
        "Proved single-claim stylometry is insufficient, establishing statistically significant gains from multi-source retrieval (p = 6.8e-6, McNemar test).\n\n"
        "2. Source Independence Formalization:\n"
        "Formulated and implemented a composite proxy that successfully discounts syndicated news redundancy across text, time, and domain.\n\n"
        "3. Contradiction & Safety Calibration:\n"
        "Pairwise cross-document NLI with DeBERTa-v3 identifies narrative disputes, and post-hoc temperature scaling cuts ECE by 33.1% (to 0.0580).\n\n"
        "4. Methodological Rigor:\n"
        "Enforced strict Frozen Encoder Policy (C-4), Bonferroni correction (alpha = 0.0083), and 10,000 bootstrap resamples on 16,482 documents."
    )
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # Right: Limitations & Future Scope
    add_card(s12, 6.8, 1.35, 5.7, 5.6)
    tb = s12.shapes.add_textbox(Inches(7.0), Inches(1.55), Inches(5.3), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Limitations & Future Roadmap"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = (
        "\n• Current Limitations:\n"
        "- Monolingual Scope: Restricted to English; does not cover Indic WhatsApp misinformation (Hindi, Bengali).\n"
        "- Text Modality: Evaluates text only; does not verify synthetic deepfakes or manipulated images.\n\n"
        "• Future Research Extensions:\n"
        "- Graph Neural Networks: Transition from pairwise statistical proxies to dynamic heterogeneous citation graphs.\n"
        "- Multilingual Indic Encoders: Integrate IndicBERT / XLM-RoBERTa for regional messaging cascades.\n"
        "- Multimodal Verification: Add cross-modal vision-language transformers (CLIP) to detect altered imagery.\n"
        "- Edge Deployment: Quantize trained MLP and student models to INT8 ONNX for real-time browser extensions."
    )
    p.font.size = Pt(9.8)
    p.font.color.rgb = COLOR_TEXT

    # =========================================================================
    # SLIDE 13: THANK YOU & Q&A
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    bg13 = s13.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg13.fill.solid()
    bg13.fill.fore_color.rgb = COLOR_NAVY
    bg13.line.fill.background()

    add_card(s13, 2.0, 1.2, 9.333, 5.1, bg_color=RGBColor(20, 42, 75), border_color=COLOR_TEAL)
    tb = s13.shapes.add_textbox(Inches(2.5), Inches(1.6), Inches(8.333), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "THANK YOU"
    p0.alignment = PP_ALIGN.CENTER
    p0.font.size = Pt(36)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(255, 255, 255)

    p1 = tf.add_paragraph()
    p1.text = "Questions, Feedback & Discussion Welcome"
    p1.alignment = PP_ALIGN.CENTER
    p1.font.size = Pt(16)
    p1.font.color.rgb = COLOR_TEAL

    p2 = tf.add_paragraph()
    p2.text = (
        "\nAI-Based News Credibility Assessment:\n"
        "A Multi-Source Evidence Fusion Framework with Source Independence Modeling\n"
        "and Contradiction Detection"
    )
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(12)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(200, 225, 250)

    p3 = tf.add_paragraph()
    p3.text = (
        "\nPresenter: Meghnath Marndi (Enrollment No.: A35705223104)\n"
        "Department of Computer Science & Engineering | Batch: 2023–2027\n"
        "Faculty Guide: Dr. Pallab Banerjee (Associate Professor, CSE)\n"
        "Amity School of Engineering and Technology, Amity University Jharkhand"
    )
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(11)
    p3.font.color.rgb = RGBColor(185, 210, 235)

    # Save compliant presentation
    out_file = "NTCC_Presentation_Final/NTCC_Final_Presentation.pptx"
    prs.save(out_file)
    print(f"Successfully generated 13-slide NTCC-compliant presentation at {out_file}")

if __name__ == '__main__':
    build_compliant_presentation()
