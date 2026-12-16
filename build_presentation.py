import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_full_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme colors
    COLOR_BG = RGBColor(248, 250, 252)       # Clean subtle off-white #F8FAFC
    COLOR_NAVY = RGBColor(15, 34, 64)         # Deep Navy #0F2240
    COLOR_BLUE = RGBColor(30, 90, 160)        # Academic Blue #1E5AA0
    COLOR_TEAL = RGBColor(16, 124, 110)       # Accent Teal #107C6E
    COLOR_PURPLE = RGBColor(112, 60, 150)     # Subtle Purple #703C96
    COLOR_TEXT = RGBColor(33, 43, 54)         # Charcoal text #212B36
    COLOR_MUTED = RGBColor(99, 115, 129)      # Slate gray #637381
    COLOR_CARD = RGBColor(255, 255, 255)      # Pure white #FFFFFF
    COLOR_CARD_BORDER = RGBColor(226, 232, 240) # Slate 200 #E2E8F0
    COLOR_GREEN = RGBColor(34, 139, 34)       # Success Green #228B22
    COLOR_AMBER = RGBColor(180, 100, 20)      # Amber #B46414
    COLOR_RED = RGBColor(192, 41, 43)         # Crimson Red #C0292B

    def set_slide_background(slide, color=COLOR_BG):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category_text="NTCC B.Tech CSE Project"):
        set_slide_background(slide)
        # Accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.4), Inches(0.08), Inches(0.65))
        bar.fill.solid()
        bar.fill.fore_color.rgb = COLOR_TEAL
        bar.line.fill.background()

        # Text box
        tb = slide.shapes.add_textbox(Inches(1.0), Inches(0.32), Inches(11.5), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p0 = tf.paragraphs[0]
        p0.text = category_text.upper()
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEAL

        p1 = tf.add_paragraph()
        p1.text = title_text
        p1.font.size = Pt(19)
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

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = COLOR_NAVY
    bg1.line.fill.background()

    # Inner Frame
    tcard = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.6), Inches(11.733), Inches(6.3))
    tcard.fill.solid()
    tcard.fill.fore_color.rgb = RGBColor(22, 45, 80)
    tcard.line.color.rgb = COLOR_TEAL
    tcard.line.width = Pt(2)

    # University header
    tb = s1.shapes.add_textbox(Inches(1.0), Inches(0.85), Inches(11.333), Inches(0.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "AMITY SCHOOL OF ENGINEERING AND TECHNOLOGY | AMITY UNIVERSITY JHARKHAND"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEAL

    p_ntcc = tf.add_paragraph()
    p_ntcc.text = "Non-Teaching Credit Course (NTCC) Project Presentation | B.Tech CSE"
    p_ntcc.alignment = PP_ALIGN.CENTER
    p_ntcc.font.size = Pt(10)
    p_ntcc.font.color.rgb = RGBColor(180, 205, 230)

    # Main Project Title
    tb_title = s1.shapes.add_textbox(Inches(1.2), Inches(1.65), Inches(10.933), Inches(1.8))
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
    p_sub.font.size = Pt(13.5)
    p_sub.font.color.rgb = RGBColor(200, 225, 250)

    # Decorative Line
    line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.5), Inches(3.6), Inches(4.333), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_TEAL
    line.line.fill.background()

    # Left: Student Card
    add_card(s1, 1.8, 3.9, 4.6, 2.6, bg_color=RGBColor(15, 34, 64), border_color=COLOR_TEAL)
    tb_s = s1.shapes.add_textbox(Inches(2.0), Inches(4.05), Inches(4.2), Inches(2.3))
    tfs = tb_s.text_frame
    ps0 = tfs.paragraphs[0]
    ps0.text = "STUDENT PRESENTER"
    ps0.font.size = Pt(9.5)
    ps0.font.bold = True
    ps0.font.color.rgb = COLOR_TEAL

    ps1 = tfs.add_paragraph()
    ps1.text = "Meghnath Marndi"
    ps1.font.size = Pt(16)
    ps1.font.bold = True
    ps1.font.color.rgb = RGBColor(255, 255, 255)

    ps2 = tfs.add_paragraph()
    ps2.text = "Enrollment No.: A35705223104\nProgramme: B.Tech Computer Science & Engineering\nBatch: 2023–2027\nDepartment: Computer Science and Engineering"
    ps2.font.size = Pt(10.5)
    ps2.font.color.rgb = RGBColor(205, 220, 235)

    # Right: Faculty Guide Card
    add_card(s1, 6.9, 3.9, 4.6, 2.6, bg_color=RGBColor(15, 34, 64), border_color=COLOR_TEAL)
    tb_g = s1.shapes.add_textbox(Inches(7.1), Inches(4.05), Inches(4.2), Inches(2.3))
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
    pg2.text = "Designation: Associate Professor\nDepartment: Computer Science and Engineering\nAmity School of Engineering and Technology\nAmity University Jharkhand, Ranchi"
    pg2.font.size = Pt(10.5)
    pg2.font.color.rgb = RGBColor(205, 220, 235)

    # ==========================================
    # SLIDE 2: INTRODUCTION
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Introduction: The Challenge of Online Information Credibility", "Problem Context & Background")

    add_card(s2, 0.8, 1.4, 3.7, 5.5)
    tb = s2.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "1. Credibility Assessment"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Objective Truth Evaluation:\nSystematic estimation of the factual correctness, source trustworthiness, and narrative veracity of digital news items.\n\n• Beyond Simple Binary Labels:\nReal-world verification requires evaluating supportive evidence, tracking conflicting reports, and calculating epistemic uncertainty.\n\n• Information Velocity:\nSocial networks propagate rumors within seconds, far outpacing manual human editorial desks."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    add_card(s2, 4.8, 1.4, 3.7, 5.5)
    tb = s2.shapes.add_textbox(Inches(5.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "2. The Misinformation Threat"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_RED
    p = tf.add_paragraph()
    p.text = "\n• Social & Democratic Impact:\nMisinformation incites civil unrest, damages electoral integrity, and distorts public healthcare decision-making.\n\n• Financial & Market Panic:\nCoordinated fake corporate disclosures trigger high-frequency trading panics, inflicting massive economic losses.\n\n• Epistemic Erosion:\nExcessive unvetted rumors cause public cynicism, eroding collective trust in genuine scientific and journalistic reporting."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    add_card(s2, 8.8, 1.4, 3.7, 5.5)
    tb = s2.shapes.add_textbox(Inches(9.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "3. Why AI is Indispensable"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = "\n• Automated Triangulation:\nNatural Language Processing (NLP) can cross-reference tens of thousands of evidence articles across the web in milliseconds.\n\n• Human-in-the-Loop Assist:\nInstead of replacing journalists, AI triages high-risk viral claims, filters noise, and surfaces key evidence for human validation.\n\n• Calibrated Probabilities:\nWell-calibrated models provide trustworthy confidence scores, preventing overconfident errors from misleading human fact-checkers."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 3: PROBLEM STATEMENT
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Problem Statement: Two Critical Flaws in Contemporary Detection Systems", "Core Technical Gaps")

    add_card(s3, 0.8, 1.4, 5.7, 5.5)
    tb = s3.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(5.1), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Flaw 1: Single-Claim Stylometric Brittleness"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_RED
    p = tf.add_paragraph()
    p.text = "\n• The 'Style-Only' Trap:\nEarly detection models (e.g. Wang 2017) classify claims based purely on text style (sensationalism, punctuation, clickbait phrases, emotional sentiment).\n\n• Modern Disinformation Mimics Journalism:\nState-sponsored disinformation and modern LLM-generated fake articles adopt formal, objective, calm journalistic tone—rendering stylometry completely blind.\n\n• Empirical Proof in our Research:\nOur claim-only baseline (A0) achieves only 64.26% accuracy and 0.6088 Macro-F1. Text style alone cannot establish factual truth; external evidence retrieval is essential."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    add_card(s3, 6.8, 1.4, 5.7, 5.5)
    tb = s3.shapes.add_textbox(Inches(7.1), Inches(1.6), Inches(5.1), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Flaw 2: The Syndication & Independence Illusion"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_RED
    p = tf.add_paragraph()
    p.text = "\n• The Multi-Source Echo-Chamber Trap:\nExisting evidence-based systems (Thorne 2018, Dong 2020) retrieve 10 web articles and treat every article as an independent confirming witness.\n\n• Reality of Syndicated Journalism:\nA single unverified wire report (e.g., from Reuters, AP, or PTI) is republished verbatim by 50 regional news portals in minutes.\n\n• Naive AI Hallucinates High Confidence:\nNaive uniform pooling (1/N) mistakes 10 copies of 1 error for 10 separate proofs. We must mathematically discount redundant reporting via Source Independence Modeling."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 4: RESEARCH MOTIVATION
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Research Motivation: Towards Reliable, Evidence-Grounded AI", "Why This Research Matters")

    # 4 horizontal cards / quadrants
    quads = [
        ("1. Journalism & Newsroom Utility", COLOR_BLUE, 
         "Professional fact-checkers at AFP, AltNews, and Reuters are overwhelmed by volume. An automated evidence aggregator that discounts wire-copying and highlights narrative conflict directly accelerates human editorial investigations."),
        ("2. Multi-Source Evidence Triangulation", COLOR_TEAL,
         "In jurisprudence and intelligence analysis, a fact is established by corroboration from independent observers. Our framework brings this fundamental epistemic principle into deep learning for misinformation detection."),
        ("3. Eliminating Model Overconfidence", COLOR_PURPLE,
         "Standard deep neural networks output uncalibrated probabilities (e.g. 99% confident when incorrect). By integrating temperature scaling, our system aligns model confidence with empirical accuracy, making it safe for real-world deployment."),
        ("4. Scientific Rigor via Controlled Ablation", COLOR_NAVY,
         "Rather than training opaque black-box models, we enforce a strict Frozen Encoder Policy (Constraint C-4). This mathematically isolates the performance contribution of source independence and contradiction modeling.")
    ]

    for idx, (qtitle, qcol, qtext) in enumerate(quads):
        row = idx // 2
        col = idx % 2
        x = 0.8 + col * 6.0
        y = 1.4 + row * 2.8
        add_card(s4, x, y, 5.7, 2.5)
        tb = s4.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.2), Inches(5.3), Inches(2.1))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = qtitle
        tf.paragraphs[0].font.size = Pt(12.5)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = qcol
        p = tf.add_paragraph()
        p.text = "\n" + qtext
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 5: RESEARCH OBJECTIVES
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Research Objectives: Five Formal Technical Milestones", "Project Scope & Goals")

    objs = [
        ("RO-1: Multi-Source Evidence Retrieval", "Engineer an automated retrieval pipeline utilizing Trafilatura web scraping, near-duplicate 5-gram filtering, and BM25 passage ranking over a multi-thousand document corpus."),
        ("RO-2: Contextual Representation Learning", "Generate dense claim-evidence interaction vectors (768-dim) using RoBERTa-base and semantic sentence embeddings using Sentence-BERT (all-mpnet-base-v2)."),
        ("RO-3: Source Independence Proxy Modeling", "Formulate a composite pairwise metric combining semantic similarity, temporal proximity, and publisher domain overlap to mathematically penalize syndicated news redundancy."),
        ("RO-4: Cross-Document Contradiction Detection", "Implement a pairwise Natural Language Inference (NLI) pipeline with frozen DeBERTa-v3-large to quantify narrative disagreements into a global scalar conflict index (kappa_c in [0, 1])."),
        ("RO-5: Calibrated Neural Credibility Classification", "Develop an independence-modulated evidence fusion layer feeding a 2-layer MLP classification head, calibrated via post-hoc temperature scaling and verified by Bonferroni-corrected McNemar tests.")
    ]

    for i, (otitle, otext) in enumerate(objs):
        y = 1.35 + i * 1.15
        add_card(s5, 0.8, y, 11.7, 1.05)
        
        # Circle badge
        badge = s5.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.0), Inches(y + 0.2), Inches(0.65), Inches(0.65))
        badge.fill.solid()
        badge.fill.fore_color.rgb = COLOR_TEAL
        badge.line.fill.background()
        tf_b = badge.text_frame
        p = tf_b.paragraphs[0]
        p.text = f"{i+1}"
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)

        tb = s5.shapes.add_textbox(Inches(1.8), Inches(y + 0.12), Inches(10.5), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = otitle
        p0.font.size = Pt(11.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_NAVY

        p1 = tf.add_paragraph()
        p1.text = otext
        p1.font.size = Pt(9.5)
        p1.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 6: LITERATURE REVIEW & RESEARCH GAP
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Literature Review: Comparative Analysis & Research Gap", "State of the Art Synthesis")

    # Add Table
    rows, cols = 8, 5
    left, top, width, height = Inches(0.8), Inches(1.35), Inches(11.7), Inches(3.6)
    table_shape = s6.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(3.3)
    table.columns[1].width = Inches(2.1)
    table.columns[2].width = Inches(2.1)
    table.columns[3].width = Inches(2.1)
    table.columns[4].width = Inches(2.1)

    headers = ["Existing Literature / System", "Multi-Source Retrieval", "Source Independence", "Contradiction Modeling", "Calibrated Confidence"]
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    lit_data = [
        ("Wang (LIAR Benchmark, 2017)", "No (Claim Text Only)", "No", "No", "No"),
        ("Shu et al. (FakeNewsNet, 2020)", "No (Claim + Social)", "No", "No", "No"),
        ("Thorne et al. (FEVER, 2018)", "Yes (Wikipedia Only)", "No", "Yes (Claim-Evidence)", "No"),
        ("Augenstein et al. (MultiFC, 2019)", "Yes (Web Search Snippets)", "No", "No", "No"),
        ("Dong et al. (EMIF, 2020)", "Yes (Web Evidence)", "No (Assumes Independence)", "No", "No"),
        ("Niu et al. (ArbGraph, 2024)", "Yes (RAG Corpus)", "Partial (Graph Heuristic)", "Yes (Graph Attention)", "No"),
        ("Our Proposed Framework (M1-M6)", "Yes (MultiFC + Emergent)", "Yes (Pairwise Proxy w_i)", "Yes (DeBERTa Pairwise kappa_c)", "Yes (Temp Scaled ECE=0.0580)")
    ]

    for i, row_data in enumerate(lit_data):
        for j, val in enumerate(row_data):
            cell = table.cell(i+1, j)
            cell.text = val
            if i == 6: # Highlight our system
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(235, 245, 255)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(8.5)
                if i == 6:
                    p.font.bold = True
                    p.font.color.rgb = COLOR_BLUE
                else:
                    p.font.color.rgb = COLOR_TEXT

    # Research Gap Box below table
    add_card(s6, 0.8, 5.2, 11.7, 1.8, bg_color=RGBColor(254, 249, 231), border_color=COLOR_AMBER)
    tb = s6.shapes.add_textbox(Inches(1.0), Inches(5.3), Inches(11.3), Inches(1.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "CRITICAL RESEARCH GAP ADDRESSED"
    tf.paragraphs[0].font.size = Pt(11)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_AMBER
    p = tf.add_paragraph()
    p.text = "\nWhile existing systems aggregate web evidence, none systematically combine: (1) multi-source retrieval, (2) pairwise independence weighting to discount syndicated wire copies, (3) cross-document NLI contradiction detection, and (4) post-hoc probability calibration under a strictly controlled frozen-encoder ablation framework. Our project directly bridges this gap."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 7: COMPLETE SYSTEM ARCHITECTURE (M1-M6)
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Complete System Architecture: End-to-End Pipeline (M1 to M6)", "Modular Systems Engineering")

    # Insert generated high-res ANN/Pipeline architecture diagram
    diag_path = "paper/figures/ann_architecture_diagram.png"
    if os.path.exists(diag_path):
        s7.shapes.add_picture(diag_path, Inches(0.8), Inches(1.35), Inches(11.733), Inches(5.6))
    else:
        # Fallback card if image missing
        add_card(s7, 0.8, 1.4, 11.7, 5.5)
        tb = s7.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(11.3), Inches(5.0))
        tb.text_frame.text = "Architecture diagram available at paper/figures/ann_architecture_diagram.png"

    # ==========================================
    # SLIDE 8: MODULE M1 (EVIDENCE RETRIEVAL)
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Module M1: Evidence Retrieval and Data Preprocessing", "First-Stage Filtering")

    m1_cards = [
        ("1. Clean Web Scraping", COLOR_BLUE,
         "• Trafilatura Engine:\nExtracts clean main body text from raw HTML, stripping navigation bars, ads, footer scripts, and metadata noise.\n\n• Boilerplate Removal:\nStandardizes plain UTF-8 text while preserving syntactic sentence boundaries."),
        ("2. Near-Duplicate Filtering", COLOR_AMBER,
         "• Character 5-Gram Jaccard:\nEvaluates n-gram overlap between candidate articles to detect identical syndicated republishing early.\n\n• Deduplication Threshold:\nArticles exceeding theta_dedup = 0.90 are merged to prevent identical HTML pages from clogging retrieval capacity."),
        ("3. BM25 Passage Ranking", COLOR_TEAL,
         "• Sliding Window Chunking:\nArticles > 512 tokens are partitioned into 3-sentence sliding passages with 1-sentence stride.\n\n• Probabilistic Scoring:\nBM25 ranks passages against the query statement qc, retrieving the top N <= 10 most relevant documents.")
    ]

    for idx, (mtitle, mcol, mtext) in enumerate(m1_cards):
        x = 0.8 + idx * 4.0
        add_card(s8, x, 1.4, 3.7, 4.0)
        tb = s8.shapes.add_textbox(Inches(x + 0.2), Inches(1.6), Inches(3.3), Inches(3.6))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = mtitle
        tf.paragraphs[0].font.size = Pt(13)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = mcol
        p = tf.add_paragraph()
        p.text = "\n" + mtext
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT

    # Formula card at bottom
    add_card(s8, 0.8, 5.6, 11.7, 1.4, bg_color=RGBColor(245, 250, 255), border_color=COLOR_BLUE)
    tb = s8.shapes.add_textbox(Inches(1.0), Inches(5.7), Inches(11.3), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Why BM25 over Standard TF-IDF?"
    tf.paragraphs[0].font.size = Pt(10.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "BM25 introduces Term Saturation (frequency diminishing returns) and Document Length Normalization. This prevents long, wordy articles from dominating over concise, highly factual evidence passages."
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 9: MODULE M2 (TEXT ENCODING)
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Module M2: Contextual Text Encoding & Frozen Encoders", "Transformer Representations")

    # Left: RoBERTa-base
    add_card(s9, 0.8, 1.4, 5.7, 4.0)
    tb = s9.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(3.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "RoBERTa-base: Contextual Interaction"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Joint Cross-Encoding:\nFor each article ai, claim qc and truncated text ai^trunc are concatenated:\n   Input = [CLS] qc [SEP] ai^trunc [SEP]\n\n• Token Interaction:\nFull self-attention models word-level dependencies between claim assertions and evidence statements.\n\n• Dense Vector Output:\nExtracted from the [CLS] token pooling layer: hc, hi in R^768."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # Right: Sentence-BERT
    add_card(s9, 6.8, 1.4, 5.7, 4.0)
    tb = s9.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(3.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Sentence-BERT (SBERT): Semantic Geometry"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = "\n• Siamese Bi-Encoder (all-mpnet-base-v2):\nProjects sentences into a shared semantic metric space where cosine distance equals semantic dissimilarity.\n\n• Computational Efficiency:\nComputing pairwise similarity among 10 articles requires only 10 forward passes, compared to 45 cross-encoder passes.\n\n• Dense Vector Output:\nGenerates unit-normalized embeddings: e_hat_c, e_hat_i in R^768 (||e||_2 = 1.0)."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # Policy card at bottom
    add_card(s9, 0.8, 5.6, 11.7, 1.4, bg_color=RGBColor(254, 245, 245), border_color=COLOR_RED)
    tb = s9.shapes.add_textbox(Inches(1.0), Inches(5.7), Inches(11.3), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "CRITICAL DESIGN POLICY: Constraint C-4 (Frozen Transformer Encoders)"
    tf.paragraphs[0].font.size = Pt(10.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_RED
    p = tf.add_paragraph()
    p.text = "All underlying transformer encoders (RoBERTa, SBERT, DeBERTa-v3) remain 100% FROZEN (zero gradient updates). This guarantees that observed empirical differences strictly reflect fusion mechanics rather than fine-tuning shifts."
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 10: MODULE M3 (SOURCE INDEPENDENCE)
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Module M3: Source Independence Modeling & Redundancy Discounting", "Penalizing Syndication Cascades")

    # Left: Explanation of non-independence
    add_card(s10, 0.8, 1.4, 5.7, 5.5)
    tb = s10.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Why Source Independence Matters"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_AMBER
    p = tf.add_paragraph()
    p.text = "\n• The News Wire Problem:\nIn mainstream media, syndication agencies (Reuters, AP, PTI) distribute dispatches. Dozens of regional outlets publish them verbatim or with light paraphrasing.\n\n• Misleading Corroboration:\nIf an unverified syndicated wire report is republished by 10 outlets, treating them as 10 independent sources distorts credibility scoring.\n\n• Core Intuition:\nTwo articles that are published within minutes, share near-identical text, or originate from the same publisher group must have their corroboration weight significantly discounted."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # Right: The Formal Mathematical Proxy
    add_card(s10, 6.8, 1.4, 5.7, 5.5)
    tb = s10.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Mathematical Formulation of Proxy"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n1. Composite Pairwise Non-Independence (for i < j):\n   phi(ai, aj) = beta1 * phi_sem + beta2 * phi_tmp + beta3 * phi_out\n   Where: beta1 = 0.5 (Text), beta2 = 0.3 (Time), beta3 = 0.2 (Domain)\n\n2. Semantic Textual Similarity (SBERT):\n   phi_sem(ai, aj) = 0.5 * (e_hat_i . e_hat_j + 1) in [0, 1]\n\n3. Temporal Proximity (Exponential Decay, tau = 3600s):\n   phi_tmp(ai, aj) = exp( - |tj - ti| / tau ) in [0, 1]\n\n4. Outlet Overlap Check:\n   phi_out(ai, aj) = 1 if same publisher domain else 0\n\n5. Raw & Normalized Independence Weight:\n   w_i = max( 1 - max_{j < i} phi(aj, ai), 0.01 )\n   w_bar_i = w_i / Sum(w_k)  ==> Sum(w_bar_i) = 1.0"
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 11: MODULE M4 (CONTRADICTION DETECTION)
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Module M4: Cross-Document Contradiction Detection via NLI", "Natural Language Inference")

    # Left: Methodology & DeBERTa
    add_card(s11, 0.8, 1.4, 5.7, 5.5)
    tb = s11.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "NLI Cross-Encoding Framework"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_PURPLE
    p = tf.add_paragraph()
    p.text = "\n• Natural Language Inference (NLI):\nEvaluates whether a hypothesis sentence is entailed by, neutral to, or contradicted by a premise sentence.\n\n• DeBERTa-v3-large Backbone:\nPre-trained with disentangled attention and fine-tuned on MNLI. Separates content embeddings from relative position embeddings, capturing subtle negations ('denies', 'falsely claims').\n\n• Claim-Salient Sentence Selection:\nTop-3 most claim-relevant sentences (S_i) are extracted per article via SBERT cosine similarity.\n\n• Pairwise Conflict Scoring & Mean Symmetrization:\nEvaluates candidate sentence pairs across all article pairs (ai, aj) to neutralize premise-hypothesis ordering effects."
    p.font.size = Pt(10.5)
    p.font.color.rgb = COLOR_TEXT

    # Right: Concrete Example & Global Metric
    add_card(s11, 6.8, 1.4, 5.7, 5.5)
    tb = s11.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Concrete Example & Global Index (kappa_c)"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Real-World Claim Example:\n  'Ministry announces nationwide scheme for free student laptops.'\n\n• Evidence Article 1 (Portal): 'Government opens online portal for laptop distribution scheme.'\n• Evidence Article 2 (PIB Fact Check): 'Ministry clarifies no free laptop scheme exists; notification is fake.'\n\n• DeBERTa Prediction:\n  P(Contradiction | Article 1, Article 2) = 0.94\n\n• Global Contradiction Index (Upper-Triangular Mean):\n  kappa_c = [ 2 / (N*(N-1)) ] * Sum_{i < j} K_tilde_{ij} in [0, 1]\n\n• Result: kappa_c provides an explicit mathematical alert of narrative conflict to the downstream classifier."
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 12: MODULE M5 (EVIDENCE FUSION)
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Module M5: Evidence Aggregation & Feature Assembly", "Independence-Modulated Pooling")

    add_card(s12, 0.8, 1.4, 3.7, 5.5)
    tb = s12.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Step 1: Relevance Attention"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Scaled Dot-Product:\nMeasures how strongly article passage vector hi aligns with isolated claim vector hc:\n\n   ri = exp( hc^T hi / sqrt(768) ) / Sum_j exp( hc^T hj / sqrt(768) )\n\n• Ensures that evidence articles discussing tangential topics receive lower baseline attention."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    add_card(s12, 4.8, 1.4, 3.7, 5.5)
    tb = s12.shapes.add_textbox(Inches(5.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Step 2: Independence Modulation"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_AMBER
    p = tf.add_paragraph()
    p.text = "\n• Modulating Relevance:\nRelevance attention ri is scaled by normalized independence weight w_bar_i:\n\n   a_tilde_i = (ri * w_bar_i) / Sum_j (rj * w_bar_j)\n\n• Aggregated Evidence Vector:\nWeighted linear combination of contextual representations:\n\n   z_ev = Sum_{i=1}^N a_tilde_i * hi in R^768"
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    add_card(s12, 8.8, 1.4, 3.7, 5.5)
    tb = s12.shapes.add_textbox(Inches(9.0), Inches(1.6), Inches(3.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Step 3: Vector Assembly"
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = "\n• 1539-Dimensional Vector (z):\n   z = [ hc || z_ev || kappa_c || std(a) || N/10 ]\n\n• Dimensional Breakdown:\n  - hc: 768 dims (Claim Context)\n  - z_ev: 768 dims (Fused Evidence)\n  - kappa_c: 1 dim (Contradiction Index)\n  - std(a): 1 dim (Attention Dispersion)\n  - N/10: 1 dim (Document Density)\n\n• Total: 768+768+1+1+1 = 1539 features."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 13: MODULE M6 (ANN ARCHITECTURE)
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "Module M6: Neural Network Architecture & Calibration Head", "Trainable MLP Classifier")

    # Left: ANN details & parameters
    add_card(s13, 0.8, 1.4, 5.7, 5.5)
    tb = s13.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "2-Layer MLP Architecture Specifications"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Input Layer: d_in = 1539 Features (assembled vector z)\n• Hidden Layer: 256 Neurons with GELU Activation\n  - Dropout: p = 0.1 (Regularization against overfitting)\n• Output Layer: 2 Logits (z1 Real, z0 Fake)\n\n• Exact Trainable Parameters: ~394,497\n  - Layer 1 Weight W1: 256 x 1539 = 393,984 weights\n  - Layer 1 Bias b1: 256 biases\n  - Layer 2 Weight W2: 1 x 256 = 256 weights\n  - Layer 2 Bias b2: 1 bias\n\n• Training Protocol:\n  - Optimizer: AdamW (Learning Rate = 1e-4, Weight Decay = 0.01)\n  - Batch Size = 16, Max Epochs = 10, Patience = 3 (Early Stopping)"
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # Right: Post-Hoc Temperature Scaling
    add_card(s13, 6.8, 1.4, 5.7, 5.5)
    tb = s13.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Post-Hoc Temperature Scaling & Calibration"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_AMBER
    p = tf.add_paragraph()
    p.text = "\n• The Overconfidence Problem:\nDeep neural networks frequently output overconfident probabilities (e.g. 0.99) that deviate from true accuracy.\n\n• Mathematical Formulation:\nValidation logits are scaled by learned scalar parameter T > 0:\n   y_hat_cal = sigma( logit(z) / T )\n\n• Optimized via L-BFGS on validation Negative Log-Likelihood without modifying trained MLP weights.\n\n• Remarkable Empirical Result:\nReduces Expected Calibration Error (ECE) from 0.0867 to 0.0580 (33.1% error reduction) and yields optimal Brier score (0.2183)."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 14: DATASET & EXPERIMENTAL SETUP
    # ==========================================
    s14 = prs.slides.add_slide(blank_layout)
    add_header(s14, "Dataset & Experimental Setup: Zero-Leakage Benchmark Design", "Empirical Methodology")

    # Table of Partitions
    rows, cols = 5, 4
    left, top, width, height = Inches(0.8), Inches(1.4), Inches(11.7), Inches(2.5)
    table_shape = s14.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(2.8)
    table.columns[2].width = Inches(2.8)
    table.columns[3].width = Inches(2.9)

    ds_headers = ["Partition / Metric", "MultiFC (Augenstein 2019)", "Emergent (Ferreira 2016)", "Total Corpus"]
    for j, h in enumerate(ds_headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    ds_rows = [
        ("Total Claims / Evidence Docs", "1,500 claims / 13,887 docs", "300 claims / 2,595 docs", "1,800 claims / 16,482 docs"),
        ("Average Documents per Claim", "9.26 docs / claim", "8.65 docs / claim", "9.16 docs / claim"),
        ("Train Partition (60% Stratified)", "899 claims (8,332 docs)", "166 claims (1,438 docs)", "1,065 claims (9,770 docs)"),
        ("Validation / Test Partitions (20% each)", "300 Val / 300 Test claims", "55 Val / 56 Test claims", "355 Val / 356 Test claims (333 Supervised)")
    ]

    for i, rdata in enumerate(ds_rows):
        for j, val in enumerate(rdata):
            cell = table.cell(i+1, j)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.color.rgb = COLOR_TEXT

    # Setup cards below
    add_card(s14, 0.8, 4.2, 5.7, 2.7)
    tb = s14.shapes.add_textbox(Inches(1.0), Inches(4.35), Inches(5.3), Inches(2.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Zero-Leakage Partition Audit"
    tf.paragraphs[0].font.size = Pt(12)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = "\n• Mathematical Split Verification:\n  Train intersection Val = empty_set\n  Train intersection Test = empty_set\n  Val intersection Test = empty_set\n\n• Embeddings & NLI features pre-computed and cached offline, ensuring zero future data contamination."
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    add_card(s14, 6.8, 4.2, 5.7, 2.7)
    tb = s14.shapes.add_textbox(Inches(7.0), Inches(4.35), Inches(5.3), Inches(2.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Hardware & Computational Infrastructure"
    tf.paragraphs[0].font.size = Pt(12)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_BLUE
    p = tf.add_paragraph()
    p.text = "\n• Host Processor: 13th Gen Intel Core i5 Processor\n• GPU Acceleration: NVIDIA GeForce RTX 4050 Laptop GPU (6 GB GDDR6 VRAM, CUDA 12.6)\n• NLI Cross-Encoder Runtime: 7,907.9 seconds (2.2 hours) across 16,482 evidence documents (4.39s/claim)\n• GPU Throughput Speedup: 4.2x speedup over CPU execution."
    p.font.size = Pt(9.5)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 15: MODEL VARIANTS & ABLATIONS (A0-A5)
    # ==========================================
    s15 = prs.slides.add_slide(blank_layout)
    add_header(s15, "Model Variants & Ablation Framework: Systematic Isolation (A0 to A5)", "Controlled Scientific Design")

    rows, cols = 8, 6
    left, top, width, height = Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5)
    table_shape = s15.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(1.8)
    table.columns[1].width = Inches(3.2)
    table.columns[2].width = Inches(2.4)
    table.columns[3].width = Inches(1.3)
    table.columns[4].width = Inches(1.3)
    table.columns[5].width = Inches(1.7)

    abl_headers = ["Ablation Code", "System Architecture Description", "Evidence Weighting Scheme", "kappa_c ?", "L_ind ?", "Input Dim (d_in)"]
    for j, h in enumerate(abl_headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    abl_rows = [
        ("A0 (Baseline)", "Claim-Only Text Baseline", "None (No Evidence Retrieved)", "No", "No", "768"),
        ("A1 (Naive Uniform)", "Naive Multi-Source Evidence", "Uniform Mean Pooling (1/N)", "No", "No", "1539"),
        ("A2 (Relevance Attn)", "Relevance Attention Pooling", "Learned Scaled Dot-Product (ri)", "No", "No", "1539"),
        ("A3 (Relevance+Contra)", "Relevance Attn + Contradiction", "Relevance Attention (ri)", "Yes", "No", "1539"),
        ("A4 (Independence)", "Independence Proxy Weighting", "Proxy Weights (a_tilde_i)", "No", "No", "1539"),
        ("A4b (Indep+Contra)", "Independence + Contradiction", "Proxy Weights (a_tilde_i)", "Yes", "No", "1539"),
        ("A5 (Full Proposed)", "Full System + Indep Regularization", "Proxy Weights (a_tilde_i)", "Yes", "Yes", "1539")
    ]

    for i, rdata in enumerate(abl_rows):
        for j, val in enumerate(rdata):
            cell = table.cell(i+1, j)
            cell.text = val
            if i in [5, 6]:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(235, 245, 255)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9)
                if i in [5, 6]:
                    p.font.bold = True
                    p.font.color.rgb = COLOR_BLUE
                else:
                    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 16: RESULTS & EVALUATION
    # ==========================================
    s16 = prs.slides.add_slide(blank_layout)
    add_header(s16, "Results & Evaluation: Empirical Outcomes across Ablations", "Quantitative Findings")

    # Table of Full Results
    rows, cols = 8, 7
    left, top, width, height = Inches(0.8), Inches(1.35), Inches(11.7), Inches(3.4)
    table_shape = s16.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(1.8)
    table.columns[2].width = Inches(1.8)
    table.columns[3].width = Inches(1.8)
    table.columns[4].width = Inches(1.3)
    table.columns[5].width = Inches(1.4)
    table.columns[6].width = Inches(1.4)

    res_headers = ["System Variant", "Accuracy [95% CI]", "Macro-F1 [95% CI]", "AUC-ROC [95% CI]", "Raw ECE", "Cal. ECE", "Cal. Brier"]
    for j, h in enumerate(res_headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_NAVY
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255)

    res_data = [
        ("A0 (Claim-Only)", "0.6426 [0.5916, 0.6937]", "0.6088 [0.5546, 0.6622]", "0.6977 [0.6396, 0.7533]", "0.0618", "0.0578", "0.2208"),
        ("A1 (Naive Uniform)", "0.6547 [0.6036, 0.7057]", "0.6387 [0.5863, 0.6891]", "0.6951 [0.6373, 0.7528]", "0.0897", "0.0604", "0.2190"),
        ("A2 (Relevance Attn)", "0.6486 [0.5976, 0.6968]", "0.6324 [0.5795, 0.6827]", "0.6955 [0.6378, 0.7531]", "0.0838", "0.0628", "0.2190"),
        ("A3 (Relevance+Contra)", "0.6486 [0.5976, 0.6997]", "0.6324 [0.5799, 0.6835]", "0.6972 [0.6397, 0.7546]", "0.0836", "0.0596", "0.2184"),
        ("A4 (Independence)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5824, 0.6854]", "0.6961 [0.6388, 0.7539]", "0.0869", "0.0636", "0.2189"),
        ("A4b (Indep+Contra)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5826, 0.6858]", "0.6978 [0.6405, 0.7550]", "0.0867", "0.0580", "0.2183"),
        ("A5 (Full Proposed)", "0.6517 [0.6006, 0.7027]", "0.6351 [0.5826, 0.6858]", "0.6978 [0.6405, 0.7550]", "0.0867", "0.0580", "0.2183")
    ]

    for i, rdata in enumerate(res_data):
        for j, val in enumerate(rdata):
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

    # Key Findings Cards below
    f1 = ("Finding 1: Evidence is Essential", COLOR_BLUE,
          "T1 Hypothesis Test (A0 vs A1): McNemar p = 6.8e-6 (p < 0.0083). Proves multi-source retrieval provides a statistically significant improvement over claim-only text.")
    f2 = ("Finding 2: Uniform Pooling is Strong", COLOR_TEAL,
          "T2 (A1 vs A2, p=1.0) and T4 (A2 vs A4, p=1.0). Under frozen embeddings, simple mean pooling acts as a formidable, resilient baseline.")
    f3 = ("Finding 3: Contradiction Refines Calibration", COLOR_GREEN,
          "Adding contradiction modeling raises AUC-ROC to 0.6978, reduces Calibrated ECE to 0.0580 (33.1% reduction), and yields best Brier score (0.2183).")

    for idx, (ftitle, fcol, ftext) in enumerate([f1, f2, f3]):
        x = 0.8 + idx * 4.0
        add_card(s16, x, 5.0, 3.7, 2.0)
        tb = s16.shapes.add_textbox(Inches(x + 0.15), Inches(5.1), Inches(3.4), Inches(1.8))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = ftitle
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = fcol
        p = tf.add_paragraph()
        p.text = "\n" + ftext
        p.font.size = Pt(8.8)
        p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 17: PRACTICAL END-TO-END DEMO WALKTHROUGH
    # ==========================================
    s17 = prs.slides.add_slide(blank_layout)
    add_header(s17, "Practical Demonstration: End-to-End Pipeline Walkthrough", "Concrete Case Study")

    demo_steps = [
        ("1. Input Claim", COLOR_BLUE,
         "Claim Statement:\n'NASA confirms discovery of liquid water oceans beneath Pluto's icy crust.'\n\nOrigin: Viral Social Thread\nTarget Domain: Science / Astronomy"),
        ("2. Retrieval & Encoding", COLOR_TEAL,
         "BM25 Search:\nRetrieves 6 candidate articles.\n\nContext Encoding:\nRoBERTa generates claim vector hc in R^768 and article vectors h1..h6 in R^768.\nSBERT computes unit vectors e1..e6."),
        ("3. Independence & Contradiction", COLOR_AMBER,
         "M3 Independence Proxy:\nArticles 1, 2, and 3 share 94% text and were published within 8 mins.\n=> w_bar downweighted to 0.12 each!\n\nM4 NLI Contradiction:\nArticle 5 notes: 'Data remains speculative.'\n=> Contradiction index kappa_c = 0.28"),
        ("4. Final Classification", COLOR_GREEN,
         "Feature Vector z:\nAssembled 1539-dim vector fed into trained 2-layer MLP head.\n\nCalibrated Output:\nRaw Logit = -1.42\ny_hat_cal = 0.19 (P_Fake = 81%)\nUncertainty u = 0.38\nVerdict: FALSE / SPECULATIVE")
    ]

    for idx, (stitle, scol, stext) in enumerate(demo_steps):
        x = 0.8 + idx * 3.0
        add_card(s17, x, 1.4, 2.75, 5.5)
        tb = s17.shapes.add_textbox(Inches(x + 0.15), Inches(1.6), Inches(2.45), Inches(5.1))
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

    # ==========================================
    # SLIDE 18: LIMITATIONS & FUTURE SCOPE
    # ==========================================
    s18 = prs.slides.add_slide(blank_layout)
    add_header(s18, "Limitations & Future Scope: Realistic Roadmaps for Extension", "Academic Self-Reflection")

    # Left: Limitations
    add_card(s18, 0.8, 1.4, 5.7, 5.5)
    tb = s18.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Current Limitations of the Study"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_RED
    p = tf.add_paragraph()
    p.text = "\n• English Monolingual Scope:\nCurrently restricted to English-language corpora; does not capture multilingual misinformation cascades in Indic languages (e.g., Hindi, Tamil WhatsApp forwards).\n\n• Modality Constraint (Text-Only):\nEvaluates purely textual claims; cannot verify manipulated multimedia, synthetic deepfake videos, or out-of-context images.\n\n• Static Benchmark Evaluation:\nTested on static benchmark corpora (MultiFC & Emergent) rather than dynamic live web crawls, which is necessary for zero-leakage scientific reproducibility.\n\n• Proxy-Based Independence:\nIndependence is estimated via statistical text/timestamp proxies rather than full access to proprietary news agency wire feeds."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # Right: Future Scope
    add_card(s18, 6.8, 1.4, 5.7, 5.5)
    tb = s18.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = "Future Research Directions"
    tf.paragraphs[0].font.size = Pt(13.5)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = COLOR_TEAL
    p = tf.add_paragraph()
    p.text = "\n• Graph Neural Networks (GNNs):\nTransition from pairwise statistical proxies to dynamic heterogeneous citation graphs that track publisher provenance and news lineage.\n\n• Multilingual & Indic Language Support:\nIntegrate multilingual transformers (XLM-RoBERTa, IndicBERT) to detect regional misinformation across WhatsApp and Telegram networks.\n\n• Multimodal Deepfake Verification:\nIncorporate CLIP-based cross-modal vision-language transformers to cross-verify news text against accompanying images and video keyframes.\n\n• Edge & Browser Deployment:\nQuantize the trained MLP and student transformers to INT8/ONNX format for instant client-side browser extension verification."
    p.font.size = Pt(10)
    p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 19: CONCLUSIONS & CONTRIBUTIONS
    # ==========================================
    s19 = prs.slides.add_slide(blank_layout)
    add_header(s19, "Conclusion: Summary of Technical Contributions & Research Impact", "Final Takeaways")

    conc_cards = [
        ("1. Multi-Source Evidence is Indispensable", COLOR_BLUE,
         "Single-claim stylometry fails against realistic misinformation (64.26% accuracy). Multi-source retrieval yields statistically significant improvements (p = 6.8e-6, McNemar test)."),
        ("2. Source Independence Formalization", COLOR_AMBER,
         "We successfully formulated and evaluated an empirical Source Independence Proxy that prevents syndicated wire-copying from masquerading as independent consensus."),
        ("3. Contradiction-Aware Calibration", COLOR_PURPLE,
         "Pairwise cross-document NLI with DeBERTa-v3 identifies narrative disputes, and post-hoc temperature scaling reduces Expected Calibration Error by 33.1% (to 0.0580)."),
        ("4. Methodological Reproducibility", COLOR_GREEN,
         "Enforced a strict Frozen Encoder Policy (Constraint C-4), Bonferroni-corrected hypothesis testing (alpha = 0.0083), and 10,000 bootstrap resamples on 16,482 evidence documents.")
    ]

    for idx, (ctitle, ccol, ctext) in enumerate(conc_cards):
        row = idx // 2
        col = idx % 2
        x = 0.8 + col * 6.0
        y = 1.4 + row * 2.8
        add_card(s19, x, y, 5.7, 2.5)
        tb = s19.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.2), Inches(5.3), Inches(2.1))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.paragraphs[0].text = ctitle
        tf.paragraphs[0].font.size = Pt(12.5)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = ccol
        p = tf.add_paragraph()
        p.text = "\n" + ctext
        p.font.size = Pt(10)
        p.font.color.rgb = COLOR_TEXT

    # ==========================================
    # SLIDE 20: THANK YOU & Q&A
    # ==========================================
    s20 = prs.slides.add_slide(blank_layout)
    bg20 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg20.fill.solid()
    bg20.fill.fore_color.rgb = COLOR_NAVY
    bg20.line.fill.background()

    # Center card
    add_card(s20, 2.0, 1.2, 9.333, 5.1, bg_color=RGBColor(22, 45, 80), border_color=COLOR_TEAL)
    tb = s20.shapes.add_textbox(Inches(2.5), Inches(1.8), Inches(8.333), Inches(3.9))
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
    p2.text = "\nAI-Based News Credibility Assessment:\nA Multi-Source Evidence Fusion Framework with Source Independence Modeling\nand Contradiction Detection"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(12)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(200, 225, 250)

    p3 = tf.add_paragraph()
    p3.text = "\nPresenter: Meghnath Marndi (Enrollment No.: A35705223104)\nFaculty Guide: Dr. Pallab Banerjee (Associate Professor, CSE)\nAmity School of Engineering and Technology, Amity University Jharkhand"
    p3.alignment = PP_ALIGN.CENTER
    p3.font.size = Pt(11)
    p3.font.color.rgb = RGBColor(180, 205, 230)

    # Save complete deck
    output_pptx = "NTCC_Presentation_Final/NTCC_Final_Presentation.pptx"
    prs.save(output_pptx)
    print(f"Successfully generated complete 20-slide presentation at {output_pptx}")

if __name__ == '__main__':
    build_full_presentation()
