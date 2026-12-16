import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

def generate_viva_docx():
    doc = docx.Document()
    
    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    COLOR_NAVY = RGBColor(15, 34, 64)
    COLOR_TEAL = RGBColor(16, 124, 110)
    COLOR_TEXT = RGBColor(33, 43, 54)
    COLOR_AMBER = RGBColor(180, 100, 20)

    # Title Header
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("NTCC VIVA VOCE EXAMINATION MASTER GUIDE\n35 Comprehensive Questions & High-Scoring Technical Answers")
    r_title.bold = True
    r_title.font.size = Pt(17)
    r_title.font.color.rgb = COLOR_NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("Project: AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework with Source Independence Modeling and Contradiction Detection\n")
    r_sub.italic = True
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = COLOR_TEAL

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run("Candidate: Meghnath Marndi (Enrollment No.: A35705223104) | B.Tech CSE (2023–2027)\nFaculty Guide: Dr. Pallab Banerjee (Associate Professor, CSE)\nAmity School of Engineering and Technology, Amity University Jharkhand, Ranchi")
    r_meta.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(14)

    # Viva Questions and Answers Data
    qna_list = [
        # CATEGORY 1: PROJECT MOTIVATION & GENERAL
        ("Q1: What motivated you to choose this particular project on News Credibility Assessment?",
         "Category: Motivation & Problem Formulation",
         "Most automated fake news detection models rely exclusively on text style (sensationalism, clickbait tone). However, modern disinformation—especially state-sponsored propaganda and AI-generated text—is written in sophisticated, objective journalistic language, making style-based detection fail. Furthermore, when systems pull external evidence, they blindly trust multiple articles without checking whether they simply copied a single wire report. I wanted to design an evidence-grounded framework that tackles syndicated copying and provides calibrated, trustworthy probabilities."),

        ("Q2: In one or two sentences, what is the core novelty of your research?",
         "Category: Project Novelty",
         "The core novelty is integrating a mathematical Source Independence Proxy to discount syndicated wire-copying redundancy, coupled with cross-document NLI contradiction detection and post-hoc temperature calibration, under a strictly controlled frozen-encoder ablation framework."),

        ("Q3: Why is single-claim veracity classification fundamentally flawed?",
         "Category: Theoretical Foundation",
         "Because veracity is an extrinsic property, not an intrinsic linguistic feature. The factual accuracy of an assertion (e.g., 'A specific bridge collapsed yesterday') cannot be determined by examining syntax or sentiment alone; it requires cross-referencing external world knowledge and independent corroborating evidence."),

        ("Q4: What is the 'Syndication Illusion' or 'Echo-Chamber Trap' in digital journalism?",
         "Category: Domain Understanding",
         "In modern journalism, wire services like Reuters, AP, or PTI issue dispatches that are republished verbatim or with slight paraphrasing by dozens of regional portals. An AI that treats each URL as an independent witness mistakenly interprets 10 copies of an unverified dispatch as 10 separate pieces of corroboration, falsely inflating confidence."),

        # CATEGORY 2: PIPELINE & ARCHITECTURE (M1–M6)
        ("Q5: Walk us through the six modules (M1 to M6) of your pipeline.",
         "Category: System Architecture",
         "Module M1 retrieves clean candidate articles using Trafilatura, 5-gram deduplication, and BM25 passage ranking. Module M2 encodes text into dense vectors using frozen RoBERTa and SBERT. Module M3 calculates pairwise source independence weights (w_i). Module M4 detects cross-document contradictions via DeBERTa-v3 cross-encoding. Module M5 fuses independence weights with relevance attention into a 1539-dim vector. Module M6 classifies the vector via a 2-layer MLP head calibrated with temperature scaling."),

        ("Q6: Why did you use BM25 in Module M1 instead of simple TF-IDF or full dense neural retrieval?",
         "Category: Module M1 (Retrieval)",
         "Full neural retrieval over tens of thousands of evidence articles is computationally prohibitive. BM25 provides an optimal first-stage filter because, unlike TF-IDF, it incorporates term frequency saturation (preventing keyword stuffing) and document length normalization (preventing long articles from unfairly dominating over concise, relevant passages)."),

        ("Q7: What is Trafilatura and why is boilerplate removal important?",
         "Category: Module M1 (Preprocessing)",
         "Trafilatura is a high-performance web-scraping library designed to extract clean body text from HTML. News web pages contain headers, cookie banners, navigation menus, and JavaScript ads. If these are fed into transformer tokenizers, they corrupt attention mechanisms and introduce severe lexical noise."),

        ("Q8: Why do you need BOTH RoBERTa-base and Sentence-BERT in Module M2?",
         "Category: Module M2 (Encoding)",
         "They serve fundamentally different computational roles: RoBERTa-base is used as a cross-encoder to model fine-grained word-level interactions between the claim and an evidence passage (generating h_c and h_i). SBERT (all-mpnet-base-v2) is a siamese bi-encoder that maps full sentences into a metric space, allowing rapid microsecond cosine similarity calculations for source independence and sentence selection."),

        ("Q9: What is the 'Frozen Encoder Policy' (Constraint C-4) and why was it enforced?",
         "Category: Scientific Rigor & Methodology",
         "We deliberately froze all 110M+ parameters of RoBERTa, SBERT, and DeBERTa. If we had fine-tuned these large models end-to-end, performance variations could simply be random gradient noise or catastrophic forgetting. Keeping encoders frozen ensures that all observed performance differences across ablations A0 to A5 stem strictly from our evidence fusion mechanics."),

        ("Q10: How does the Source Independence Proxy (Module M3) mathematically calculate weights?",
         "Category: Module M3 (Independence Modeling)",
         "For article pairs (a_i, a_j) with i < j, it computes a composite non-independence score: phi = 0.5*phi_sem + 0.3*phi_tmp + 0.2*phi_out, combining SBERT cosine similarity, exponential temporal decay (tau = 1 hour), and publisher domain overlap. The raw weight is w_i = max(1 - max_{j<i} phi, 0.01), which is then normalized so the sum of weights equals 1.0."),

        ("Q11: What happens in Module M3 if exact publication timestamps are missing?",
         "Category: Edge Case Handling",
         "If metadata timestamps are missing, temporal proximity phi_tmp defaults to 0.5, representing the maximum-entropy (neutral) prior. The system continues to evaluate semantic similarity and publisher domain overlap without crashing."),

        ("Q12: How does Module M4 detect contradictions between news sources?",
         "Category: Module M4 (NLI Contradiction)",
         "For each article, we extract the top-3 most claim-salient sentences using SBERT. We evaluate all cross-article sentence pairs using a frozen DeBERTa-v3-large cross-encoder fine-tuned on MNLI. We take the maximum contradiction probability for each pair, apply mean symmetrization to neutralize premise-hypothesis ordering, and compute the upper-triangular average to yield a global scalar conflict index kappa_c in [0, 1]."),

        ("Q13: Why is DeBERTa-v3 superior to standard BERT for contradiction detection?",
         "Category: Model Selection",
         "DeBERTa-v3 uses disentangled attention, meaning each word is represented by two separate vectors: one for its semantic content and one for its relative position. This makes it far more sensitive to structural syntactic shifts, negation words ('denies', 'unsupported'), and semantic oppositions than standard BERT."),

        ("Q14: Explain the exact breakdown of the 1539-dimensional feature vector z in Module M5.",
         "Category: Module M5 (Vector Assembly)",
         "The vector z is formed by concatenating five components: (1) isolated claim context vector h_c (768 dimensions), (2) independence-weighted evidence aggregation vector z_ev (768 dimensions), (3) scalar contradiction index kappa_c (1 dimension), (4) standard deviation of normalized attention weights std(a) (1 dimension), and (5) normalized document count N/10 (1 dimension). 768 + 768 + 1 + 1 + 1 = 1539 dimensions."),

        ("Q15: How does Module M5 combine relevance attention with independence weights?",
         "Category: Module M5 (Fusion Mechanics)",
         "First, raw relevance attention r_i is computed using scaled dot-product attention between claim vector h_c and article vector h_i. Then, r_i is multiplied by the normalized independence weight w_bar_i and re-normalized: a_tilde_i = (r_i * w_bar_i) / Sum(r_j * w_bar_j). An article only gets high attention if it is both topically relevant and independently reported."),

        # CATEGORY 3: TRAINABLE MLP & OPTIMIZATION
        ("Q16: Did you train the model or fine-tune it?",
         "Category: Model Training & Weights",
         "We used a Frozen Encoder with Trained MLP Head strategy. We did NOT fine-tune the 110M+ transformer backbones (RoBERTa, SBERT, DeBERTa). We TRAINED the lightweight 2-layer MLP classification head from scratch (394,497 parameters) using PyTorch and AdamW optimizer over our training partition."),

        ("Q17: Describe the exact architecture and layer parameters of the trainable MLP head.",
         "Category: Module M6 (ANN Architecture)",
         "Layer 1 is a linear layer mapping 1539 input features to 256 hidden neurons (1539 * 256 = 393,984 weights, 256 biases). This is followed by GELU activation and 10% Dropout (p=0.1). Layer 2 is a linear layer mapping 256 hidden neurons to 2 output logits (256 * 1 = 256 weights, 1 bias). Total trainable parameters = 394,497."),

        ("Q18: What is GELU activation and why did you use it instead of ReLU?",
         "Category: Deep Learning Theory",
         "GELU (Gaussian Error Linear Unit) scales inputs by the cumulative distribution function of the normal distribution, smoothly weighting inputs by their magnitude rather than abruptly zeroing negative values like ReLU. GELU is the standard activation function in modern transformer heads and prevents 'dead neuron' saturation during backpropagation."),

        ("Q19: What optimizer and hyperparameters were used during training?",
         "Category: Hyperparameter Details",
         "We used AdamW optimizer with a learning rate of 1e-4, weight decay of 0.01, batch size of 16, and maximum 10 epochs. Early stopping was monitored on validation Macro-F1 with a patience of 3 epochs. Random seed 42 was fixed across all runs for deterministic reproducibility."),

        ("Q20: What loss function did you optimize during training?",
         "Category: Loss Formulation",
         "For ablation models A0 to A4b, we minimized binary cross-entropy loss (BCEWithLogitsLoss). For model A5, we augmented BCE with an independence regularization penalty: L = L_BCE + nu * L_ind (with nu = 0.05), where L_ind penalizes assigning high attention to articles with low independence weights."),

        # CATEGORY 4: CALIBRATION & STATISTICAL RIGOR
        ("Q21: What is Temperature Scaling and why was it necessary?",
         "Category: Model Calibration",
         "Deep neural networks are notoriously overconfident, often predicting 99% certainty on incorrect classifications. Temperature scaling divides raw logits by a learned scalar T > 0: y_hat = sigma(logit / T). It preserves the model's accuracy and ranking while softening overconfident probabilities so that a 70% confidence score empirically corresponds to 70% accuracy."),

        ("Q22: How was the temperature parameter T optimized?",
         "Category: Calibration Optimization",
         "The scalar T was optimized post-hoc on validation logits using the L-BFGS quasi-Newton optimizer to minimize Negative Log-Likelihood (NLL). The trained weights of the MLP classification head remained strictly frozen during this calibration phase."),

        ("Q23: What is Expected Calibration Error (ECE) and what was your result?",
         "Category: Calibration Metrics",
         "ECE measures the average gap between model confidence and empirical accuracy across probability bins. Our uncalibrated models had an ECE of 0.0867. Post-hoc temperature scaling reduced ECE to 0.0580—a verified 33.1% error reduction."),

        ("Q24: What is the Brier Score?",
         "Category: Proper Scoring Rules",
         "The Brier score is the mean squared difference between predicted probabilities and actual binary outcomes. Unlike accuracy, it evaluates both calibration and sharpness. Our full calibrated system achieved the optimal Brier score of 0.2183."),

        ("Q25: Why did you use paired McNemar tests instead of simple t-tests?",
         "Category: Statistical Rigor",
         "T-tests assume independent, normally distributed samples. In our benchmark, all ablation models were evaluated on the exact same 333 supervised test claims. The paired McNemar test specifically analyzes discordant prediction pairs (where Model 1 is correct and Model 2 is incorrect), making it the gold standard for comparing paired classification models."),

        ("Q26: Why was Bonferroni correction necessary for hypothesis testing?",
         "Category: Statistical Testing",
         "When conducting multiple hypothesis tests across the same test set (tests T1 to T6), the probability of finding a false positive by pure chance increases (family-wise error rate). To maintain an overall alpha of 0.05 across 6 tests, the Bonferroni threshold was adjusted to alpha_corrected = 0.05 / 6 = 0.0083."),

        # CATEGORY 5: EXPERIMENTAL RESULTS & FINDINGS
        ("Q27: What was the result of Hypothesis Test T1 (A0 vs A1)?",
         "Category: Key Experimental Findings",
         "Test T1 compared the claim-only baseline A0 (64.26% accuracy) against naive multi-source evidence A1 (65.47% accuracy). The paired McNemar test yielded p = 6.8e-6, far below 0.0083. This formally proves that external evidence retrieval provides a statistically significant improvement over evaluating claims in isolation."),

        ("Q28: What surprising result did you discover regarding uniform pooling in Test T2 and T4?",
         "Category: Scientific Surprises & Honest Reporting",
         "We found that neither learned relevance attention (A2, p = 1.0) nor independence weighting (A4, p = 1.0) produced statistically significant improvements in thresholded accuracy over naive uniform pooling (A1). Under frozen embeddings, simple mean pooling is a remarkably strong, resilient baseline. Complex weighting methods do not automatically outperform uniform averaging unless combined with NLI contradiction modeling."),

        ("Q29: If independence and contradiction modeling didn't change binary accuracy, why are they useful?",
         "Category: Practical Value & Soft Ranking",
         "While they do not alter thresholded 0/1 accuracy, they significantly improve soft ranking and safety: adding contradiction increased AUC-ROC to 0.6978, reduced Brier score to 0.2183, and enabled a 33.1% drop in calibration error. In a newsroom, this means claims with high narrative dispute correctly bubble up to the top of the queue for human review."),

        ("Q30: Why is Macro-F1 more important than overall Accuracy in your benchmark?",
         "Category: Evaluation Metrics",
         "Real-world fact-checking datasets exhibit class imbalance between True and False claims. Accuracy can be artificially inflated by predicting the majority class. Macro-F1 calculates the unweighted mean of F1-scores across both classes, ensuring the model is penalized if it fails on the minority class."),

        # CATEGORY 6: DATASET & BENCHMARK VALIDATION
        ("Q31: What datasets did you use and what are their statistics?",
         "Category: Benchmark Datasets",
         "We used two verified benchmarks: MultiFC (1,500 claims from PolitiFact, 13,887 evidence documents, 9.26 docs/claim) and Emergent (300 rumor claims, 2,595 articles, 8.65 docs/claim). Total corpus = 1,800 claims and 16,482 evidence documents."),

        ("Q32: What is the 'Zero-Leakage Partition Audit'?",
         "Category: Data Integrity",
         "We mathematically audited the 60/20/20 train/validation/test split to guarantee that no claim appeared in multiple splits: Train intersection Val = empty_set, Train intersection Test = empty_set, Val intersection Test = empty_set. Features were pre-computed offline to ensure zero data leakage."),

        # CATEGORY 7: LIMITATIONS, FUTURE SCOPE & REAL-WORLD DEPLOYMENT
        ("Q33: Can your system be deployed as a real-time browser extension right now?",
         "Category: Deployment & Engineering",
         "Not directly without model optimization. Running DeBERTa-v3 pairwise cross-encoding takes approximately 4.39 seconds per claim on an RTX 4050 GPU, which is acceptable for an editorial dashboard but too slow for live browser client extensions. Future work will involve knowledge distillation into a lightweight student model or ONNX quantization."),

        ("Q34: How would your system handle news claims in Indian languages like Hindi or Bengali?",
         "Category: Future Scope & Multilingual Misinformation",
         "Currently, our system is evaluated on English corpora. To support Indic languages (where WhatsApp rumors thrive), we would replace RoBERTa and SBERT with multilingual encoders such as IndicBERT or XLM-RoBERTa, while retraining the DeBERTa NLI cross-encoder on translated NLI datasets (like XNLI)."),

        ("Q35: What happens if a claim is brand new ('zero-day news') and search engines return zero evidence?",
         "Category: Edge Case Robustness",
         "For boundary claims with N < 2 documents, our system sets contradiction index kappa_c = 0.0 and assigns w_1 = 1.0 by definition. In cases where no evidence exists at all, the system falls back to the A0 claim-only head, simultaneously outputting a maximum epistemic uncertainty flag to inform human analysts that external evidence is unavailable.")
    ]

    for q_num, (q_text, q_cat, a_text) in enumerate(qna_list):
        # Category tag
        p_cat = doc.add_paragraph()
        r_cat = p_cat.add_run(q_cat.upper())
        r_cat.bold = True
        r_cat.font.size = Pt(8.5)
        r_cat.font.color.rgb = COLOR_TEAL
        p_cat.paragraph_format.space_before = Pt(10)
        p_cat.paragraph_format.space_after = Pt(2)

        # Question heading
        p_q = doc.add_paragraph()
        r_q = p_q.add_run(q_text)
        r_q.bold = True
        r_q.font.size = Pt(11)
        r_q.font.color.rgb = COLOR_NAVY
        p_q.paragraph_format.space_after = Pt(3)

        # Answer text
        p_a = doc.add_paragraph()
        p_a.paragraph_format.left_indent = Inches(0.2)
        p_a.paragraph_format.right_indent = Inches(0.15)
        r_albl = p_a.add_run("Model Viva Answer: ")
        r_albl.bold = True
        r_albl.font.size = Pt(10)
        r_albl.font.color.rgb = COLOR_AMBER

        r_a = p_a.add_run(a_text)
        r_a.font.size = Pt(10)
        r_a.font.color.rgb = COLOR_TEXT
        p_a.paragraph_format.space_after = Pt(8)

    output_viva_docx = "NTCC_Presentation_Final/NTCC_Viva_Questions_and_Answers.docx"
    doc.save(output_viva_docx)
    print(f"Successfully generated DOCX viva guide with {len(qna_list)} questions at {output_viva_docx}")

if __name__ == '__main__':
    generate_viva_docx()
