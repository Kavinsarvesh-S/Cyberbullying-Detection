"""
Production PPTX Generator for Automated Multi-Class Cyberbullying Detection
Central Polytechnic College, Chennai - Department of Computer Engineering
Generates a 12-slide, 16:9 presentation deck optimized for live presentation projection:
- 100% uniform humanized fonts (Segoe UI / Calibri)
- Presentation-scale font sizes: Minimum font size >= 13pt across all slides
- Clear visual hierarchy: 26-36pt titles, 14-18pt headings, 13-14pt body, 36-40pt metrics
- Professional Light Theme (WCAG AA contrast)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# ---------------------------------------------------------
# LIGHT THEME PALETTE (Clean Academic Standard)
# ---------------------------------------------------------
BG_COLOR       = RGBColor(248, 250, 252)  # #F8FAFC Slate-50 Clean Canvas
CARD_BG        = RGBColor(255, 255, 255)  # #FFFFFF Pure White Surface
CARD_ALT_BG    = RGBColor(241, 245, 249)  # #F1F5F9 Slate-100 Elevated Surface
CARD_BORDER    = RGBColor(226, 232, 240)  # #E2E8F0 Slate-200 Hairline Border
ACCENT_INDIGO  = RGBColor(67, 56, 202)    # #4338CA Deep Indigo Primary Accent
ACCENT_CYAN    = RGBColor(2, 132, 199)    # #0284C7 Sky Blue Technical Accent
ACCENT_EMERALD = RGBColor(5, 150, 105)    # #059669 Emerald Safe Accent
ACCENT_ROSE    = RGBColor(225, 29, 72)    # #E11D48 Rose Alert Accent
TEXT_PRIMARY   = RGBColor(15, 23, 42)     # #0F172A Deep Charcoal (High Contrast)
TEXT_MUTED     = RGBColor(71, 85, 105)    # #475569 Slate-600 Subdued
TEXT_BODY      = RGBColor(30, 41, 59)     # #1E293B Slate-800 Body Text

def build_deck(font_family="Segoe UI"):
    """
    Builds the 12-slide presentation with presentation-scale viewable font sizes.
    All fonts >= 13pt for clear visibility during a live presentation.
    """
    FONT_UNIFORM = font_family

    prs = Presentation()
    prs.slide_width  = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_card(slide, left, top, width, height, bg=CARD_BG, border=CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg
        card.line.color.rgb = border
        card.line.width = Pt(1)
        return card

    def add_header(slide, tag_text, title_text, subtitle_text=""):
        # Eyebrow / Category Tag
        tb_tag = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(11.7), Inches(0.35))
        tf_tag = tb_tag.text_frame
        tf_tag.word_wrap = True
        tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = tag_text.upper()
        p_tag.font.name = FONT_UNIFORM
        p_tag.font.size = Pt(13)
        p_tag.font.bold = True
        p_tag.font.color.rgb = ACCENT_INDIGO

        # Main Title (Large, clear for projection)
        tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(11.7), Inches(0.6))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = FONT_UNIFORM
        p_title.font.size = Pt(26)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_PRIMARY

        # Subtitle
        if subtitle_text:
            tb_sub = slide.shapes.add_textbox(Inches(0.8), Inches(1.36), Inches(11.7), Inches(0.4))
            tf_sub = tb_sub.text_frame
            tf_sub.word_wrap = True
            tf_sub.margin_left = tf_sub.margin_top = tf_sub.margin_right = tf_sub.margin_bottom = 0
            p_sub = tf_sub.paragraphs[0]
            p_sub.text = subtitle_text
            p_sub.font.name = FONT_UNIFORM
            p_sub.font.size = Pt(14)
            p_sub.font.color.rgb = TEXT_MUTED

    # ==============================================================================
    # SLIDE 01: TITLE SLIDE
    # ==============================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(0.1), Inches(4.8))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_INDIGO
    bar.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.15), Inches(1.2), Inches(11.4), Inches(2.9))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "ACADEMIC PROJECT • NATURAL LANGUAGE PROCESSING • EXPLAINABLE AI"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(14)

    p = tf1.add_paragraph()
    p.text = "Automated Multi-Class Cyberbullying Detection"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = TEXT_PRIMARY
    p.space_after = Pt(14)

    p = tf1.add_paragraph()
    p.text = "An Interpretable, Low-Latency Web Architecture for Real-Time Lexical Telemetry,\nMulti-Class Classification (6 Categories), and Auditable Batch Moderation"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(16)
    p.font.color.rgb = TEXT_MUTED

    card_w = Inches(5.6)
    card_h = Inches(2.4)
    top_y  = Inches(4.5)

    # Team Card
    add_card(s1, Inches(1.15), top_y, card_w, card_h)
    tb_team = s1.shapes.add_textbox(Inches(1.35), top_y + Inches(0.2), card_w - Inches(0.4), card_h - Inches(0.4))
    tf_team = tb_team.text_frame
    tf_team.word_wrap = True

    p = tf_team.paragraphs[0]
    p.text = "PROJECT TEAM (CANDIDATES)"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(10)

    members = [
        ("Kavin Sarvesh S", "Reg. No: 502125512"),
        ("Dilliganesh K", "Reg. No: 5021255"),
        ("Seenu G", "Reg. No: 502125538"),
        ("Aravindh B", "Reg. No: 502125507")
    ]
    for name, reg in members:
        pm = tf_team.add_paragraph()
        pm.text = f"• {name}  ({reg})"
        pm.font.name = FONT_UNIFORM
        pm.font.size = Pt(13.5)
        pm.font.color.rgb = TEXT_BODY
        pm.space_after = Pt(4)

    # Institution Card
    add_card(s1, Inches(6.95), top_y, card_w, card_h)
    tb_inst = s1.shapes.add_textbox(Inches(7.15), top_y + Inches(0.2), card_w - Inches(0.4), card_h - Inches(0.4))
    tf_inst = tb_inst.text_frame
    tf_inst.word_wrap = True

    p = tf_inst.paragraphs[0]
    p.text = "INSTITUTION & SUPERVISOR"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(10)

    inst_lines = [
        "Department: Department of Computer Engineering",
        "Institution: Central Polytechnic College, Chennai",
        "Affiliation: Directorate of Technical Education (DOTE)",
        "Guide: [Faculty Advisor / Head of Department]"
    ]
    for il in inst_lines:
        pi = tf_inst.add_paragraph()
        pi.text = il
        pi.font.name = FONT_UNIFORM
        pi.font.size = Pt(13)
        pi.font.color.rgb = TEXT_BODY
        pi.space_after = Pt(4)

    # ==============================================================================
    # SLIDE 02: 02 • ABSTRACT
    # ==============================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "02 • ABSTRACT", "Fast enough for real-time moderation. Transparent enough for human review.",
               "Supervised NLP Machine Learning Architecture Operating on Commodity Hardware")

    left_w = Inches(7.4)
    add_card(s2, Inches(0.8), Inches(1.85), left_w, Inches(5.1))
    tb_abs = s2.shapes.add_textbox(Inches(1.05), Inches(2.05), left_w - Inches(0.5), Inches(4.7))
    tf_abs = tb_abs.text_frame
    tf_abs.word_wrap = True

    p = tf_abs.paragraphs[0]
    p.text = "CORE RESEARCH METHODOLOGY & ENGINE"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(10)

    p = tf_abs.add_paragraph()
    p.text = "Natural Language Processing and supervised machine learning power a lightweight Flask moderation workbench built around 10,000 sublinear TF-IDF unigram/bigram features and a multi-class One-vs-Rest Linear Support Vector Classifier (LinearSVC)."
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_BODY
    p.space_after = Pt(12)

    p = tf_abs.add_paragraph()
    p.text = "The architecture delivers real-time single-comment toxicity scoring, calibrated softmax confidence distributions, high-throughput CSV batch auditing, and token-level feature attribution heatmaps—without GPU dependence."
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.color.rgb = TEXT_BODY
    p.space_after = Pt(16)

    add_card(s2, Inches(1.05), Inches(5.15), left_w - Inches(0.5), Inches(1.5), bg=CARD_ALT_BG, border=ACCENT_EMERALD)
    tb_out = s2.shapes.add_textbox(Inches(1.2), Inches(5.25), left_w - Inches(0.8), Inches(1.3))
    tf_out = tb_out.text_frame
    tf_out.word_wrap = True
    po_hdr = tf_out.paragraphs[0]
    po_hdr.text = "OPERATIONAL OUTCOME & AUDIT READINESS"
    po_hdr.font.name = FONT_UNIFORM
    po_hdr.font.size = Pt(13)
    po_hdr.font.bold = True
    po_hdr.font.color.rgb = ACCENT_EMERALD
    po_hdr.space_after = Pt(6)
    po = tf_out.add_paragraph()
    po.text = "Sub-10 ms CPU inference across six harassment categories with transparent token weight scoring, RESTful JSON endpoints, and downloadable CSV compliance audit reports."
    po.font.name = FONT_UNIFORM
    po.font.size = Pt(13)
    po.font.color.rgb = TEXT_PRIMARY

    right_x = Inches(8.5)
    right_w = Inches(4.0)

    # Metric 1
    add_card(s2, right_x, Inches(1.85), right_w, Inches(2.4))
    tb_m1 = s2.shapes.add_textbox(right_x + Inches(0.3), Inches(2.05), right_w - Inches(0.6), Inches(2.0))
    tf_m1 = tb_m1.text_frame
    tf_m1.word_wrap = True
    p = tf_m1.paragraphs[0]
    p.text = "CORE LATENCY BENCHMARK"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p = tf_m1.add_paragraph()
    p.text = "<10 ms"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p = tf_m1.add_paragraph()
    p.text = "Per-message CPU execution time under active sublinear TF-IDF + LinearSVC prediction."
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_MUTED

    # Metric 2
    add_card(s2, right_x, Inches(4.55), right_w, Inches(2.4))
    tb_m2 = s2.shapes.add_textbox(right_x + Inches(0.3), Inches(4.75), right_w - Inches(0.6), Inches(2.0))
    tf_m2 = tb_m2.text_frame
    tf_m2.word_wrap = True
    p = tf_m2.paragraphs[0]
    p.text = "HARASSMENT TAXONOMY"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p = tf_m2.add_paragraph()
    p.text = "6 Classes"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p = tf_m2.add_paragraph()
    p.text = "Granular classification: Clean, Gender, Ethnicity, Religion, Age, and Other Harassment."
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_MUTED

    # ==============================================================================
    # SLIDE 03: 03 • INTRODUCTION
    # ==============================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "03 • INTRODUCTION", "Why Moderation Needs a New Operating Model",
               "High-Velocity Online Toxicity Confronting Scale, Governance, and Latency Limits")

    col_w = Inches(5.6)
    add_card(s3, Inches(0.8), Inches(1.85), col_w, Inches(5.1))
    tb_dw = s3.shapes.add_textbox(Inches(1.05), Inches(2.05), col_w - Inches(0.5), Inches(4.7))
    tf_dw = tb_dw.text_frame
    tf_dw.word_wrap = True

    p = tf_dw.paragraphs[0]
    p.text = "DUAL WORKBENCH ARCHITECTURE"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13.5)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(8)

    p = tf_dw.add_paragraph()
    p.text = "Two Integrated Review Modes (UI + REST API)"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = TEXT_PRIMARY
    p.space_after = Pt(10)

    p = tf_dw.add_paragraph()
    p.text = "Traditional tools offer either an offline script or an opaque black-box cloud API. Our architecture bridges both operational paradigms:"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_BODY
    p.space_after = Pt(12)

    modes = [
        ("1. Real-Time Diagnostics:", "Single-comment inspector rendering instant confidence scores, probability distributions, and token attribution heatmaps."),
        ("2. High-Throughput Batch Audits:", "Bulk CSV audit processor handling up to 2,000 comments per upload with instant category filtering and CSV export."),
        ("3. Programmatic API Integration:", "Standardized JSON endpoints allowing direct integration into social streams, chat rooms, and forum gateways.")
    ]
    for m_title, m_desc in modes:
        p = tf_dw.add_paragraph()
        p.text = m_title + " "
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = ACCENT_INDIGO
        r = p.add_run()
        r.text = m_desc
        r.font.name = FONT_UNIFORM
        r.font.bold = False
        r.font.color.rgb = TEXT_BODY
        p.space_after = Pt(8)

    ry = Inches(1.85)
    rh = Inches(1.55)
    drivers = [
        ("01  CONTENT SCALE & LATENCY", "High-velocity user comment streams overwhelm manual human moderators, causing delayed intervention and harm escalation before toxic content is remediated.", ACCENT_ROSE),
        ("02  REGULATORY & GOVERNANCE PRESSURE", "Digital safety mandates require proactive, repeatable, and mathematically auditable content safeguards rather than arbitrary subjective flags.", ACCENT_CYAN),
        ("03  HUMAN-IN-THE-LOOP TRIAGE", "Automated triage prioritizes severe flags while token highlights equip human reviewers with immediate decision context, eliminating cognitive fatigue.", ACCENT_EMERALD)
    ]
    for tag, desc, col in drivers:
        add_card(s3, Inches(6.9), ry, col_w, rh)
        tb = s3.shapes.add_textbox(Inches(7.15), ry + Inches(0.15), col_w - Inches(0.5), rh - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(4)
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_UNIFORM
        p2.font.size = Pt(13)
        p2.font.color.rgb = TEXT_BODY
        ry += Inches(1.75)

    # ==============================================================================
    # SLIDE 04: 04 • PROBLEM STATEMENT & OBJECTIVES
    # ==============================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "04 • PROBLEM STATEMENT & OBJECTIVES", "From Opaque Detection to Accountable Decisions",
               "Bridging Academic Machine Learning with Production-Grade Moderation Governance")

    add_card(s4, Inches(0.8), Inches(1.85), Inches(11.7), Inches(0.85), bg=CARD_ALT_BG, border=ACCENT_INDIGO)
    tb_gap = s4.shapes.add_textbox(Inches(1.05), Inches(1.92), Inches(11.2), Inches(0.7))
    tf_gap = tb_gap.text_frame
    tf_gap.word_wrap = True
    p = tf_gap.paragraphs[0]
    p.text = "IDENTIFIED RESEARCH GAP:"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(3)
    p2 = tf_gap.add_paragraph()
    p2.text = "Existing moderation tools rarely combine real-time CPU latency, multi-class precision, mathematical explainability, and auditable batch workflows in a single deployable architecture."
    p2.font.name = FONT_UNIFORM
    p2.font.size = Pt(13.5)
    p2.font.color.rgb = TEXT_PRIMARY

    ox = [Inches(0.8), Inches(6.8)]
    oy = [Inches(2.9), Inches(5.05)]
    ow = Inches(5.7)
    oh = Inches(1.95)

    objs = [
        ("01  6-CLASS GRANULAR TAXONOMY",
         "Replaces blunt binary detection ('toxic vs. clean') with 6 distinct categories: Not Cyberbullying, Gender/Sexism, Ethnicity/Racism, Religion, Age, and Other Targeted Harassment.",
         ACCENT_CYAN),
        ("02  LINEAR HYPERPLANE EXPLAINABILITY",
         "Feature attribution isolates token contribution by projecting the winning class hyperplane vector onto TF-IDF features, extracting top-5 offending tokens with normalized opacity scores.",
         ACCENT_INDIGO),
        ("03  DUAL MODERATION WORKFLOW",
         "Provides an interactive single-comment inspector with softmax probability distributions alongside high-throughput CSV bulk processing supporting up to 2,000 rows with audit reports.",
         ACCENT_EMERALD),
        ("04  PRODUCTION REST SURFACE",
         "Implements standardized JSON endpoints (POST /analyze, POST /batch, GET /model-info, GET /health) with sub-10ms response times, enabling plug-and-play social platform integration.",
         ACCENT_ROSE)
    ]
    for idx, (title, desc, col) in enumerate(objs):
        cx = ox[idx % 2]
        cy = oy[idx // 2]
        add_card(s4, cx, cy, ow, oh)
        tb = s4.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.18), ow - Inches(0.5), oh - Inches(0.35))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(6)
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY

    # ==============================================================================
    # SLIDE 05: 05 • LITERATURE SURVEY & EXISTING SYSTEM
    # ==============================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "05 • LITERATURE SURVEY & EXISTING SYSTEM", "Existing Systems Trade Capability for Cost",
               "Comparative Analysis: Algorithmic Limitations vs. Operational & Product Gaps")

    col_w = Inches(5.7)
    add_card(s5, Inches(0.8), Inches(1.85), col_w, Inches(5.1))
    tb_alg = s5.shapes.add_textbox(Inches(1.05), Inches(2.05), col_w - Inches(0.5), Inches(4.7))
    tf_alg = tb_alg.text_frame
    tf_alg.word_wrap = True

    p = tf_alg.paragraphs[0]
    p.text = "ALGORITHMIC & APPROACH LIMITATIONS"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_ROSE
    p.space_after = Pt(12)

    alg_points = [
        ("Static Keyword & Regex Blacklists",
         "Catastrophically fail against intentional character obfuscation, leetspeak (e.g., 'b!tch', 'k1ll'), and slang. High false-positive rates on reclaimed vernacular."),
        ("Unigram Bag-of-Words & Naive Bayes",
         "Ignores bigram context and conditional term dependencies ('not bad' treated identical to 'bad'). Low minority recall on nuanced harassment."),
        ("Deep Transformer Models (BERT / RoBERTa)",
         "Heavy compute overhead exceeding 150–400 ms latency per query. Requires dedicated multi-gigabyte GPU VRAM, making continuous stream processing expensive.")
    ]
    for title, body in alg_points:
        p = tf_alg.add_paragraph()
        p.text = "× " + title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(3)
        p = tf_alg.add_paragraph()
        p.text = body
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_MUTED
        p.space_after = Pt(10)

    add_card(s5, Inches(6.8), Inches(1.85), col_w, Inches(5.1))
    tb_ops = s5.shapes.add_textbox(Inches(7.05), Inches(2.05), col_w - Inches(0.5), Inches(4.7))
    tf_ops = tb_ops.text_frame
    tf_ops.word_wrap = True

    p = tf_ops.paragraphs[0]
    p.text = "OPERATIONAL & PRODUCT GAPS"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(12)

    ops_points = [
        ("Coarse Binary Classification",
         "Collapsing abuse into binary ('toxic vs. clean') obscures critical harassment categories (sexism, racism, religion, age), preventing legal prioritization."),
        ("Opaque Black-Box Decision Making",
         "Deep models yield uninterpretable embeddings without token attribution, severely slowing down human review, compliance audits, and user appeals."),
        ("Fragmented Research Artifacts",
         "Academic literature predominantly provides isolated Python notebooks lacking full-stack web dashboards, bulk CSV auditing, and production REST APIs.")
    ]
    for title, body in ops_points:
        p = tf_ops.add_paragraph()
        p.text = "× " + title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(3)
        p = tf_ops.add_paragraph()
        p.text = body
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_MUTED
        p.space_after = Pt(10)

    # ==============================================================================
    # SLIDE 06: 06 • PROPOSED SYSTEM
    # ==============================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "06 • PROPOSED SYSTEM", "A Lightweight System with Heavyweight Accountability",
               "Four Core Architectural Pillars Delivering High Precision, Sub-10ms Speed, and XAI Telemetry")

    pw = Inches(5.7)
    ph = Inches(2.4)
    px = [Inches(0.8), Inches(6.8)]
    py = [Inches(1.85), Inches(4.55)]

    pillars = [
        ("PILLAR 01 • N-GRAM LEXICAL INTELLIGENCE",
         "10,000-Dimensional Sublinear TF-IDF",
         "Combines unigrams and adjacent bigrams (1,2-grams) with sublinear term-frequency scaling (1 + log(tf)). Paired with L2-regularized One-vs-Rest LinearSVC margin separation for high discrimination on sparse text.",
         ACCENT_CYAN),
        ("PILLAR 02 • EXPLAINABLE DECISION MARGINS",
         "Mathematical Hyperplane Attribution",
         "Hyperplane decision function s_k = w_k·x + b_k decomposes into individual feature-weight products (w_k,i · x_i), isolating the exact top-5 lexical triggers driving classification with normalized opacity scores.",
         ACCENT_INDIGO),
        ("PILLAR 03 • CPU-FIRST INFERENCE SPEED",
         "Sub-10ms Latency on Commodity Hardware",
         "Sparse matrix vector dot-products execute in <10 ms per comment on standard dual/quad-core CPUs. Eliminates expensive multi-gigabyte GPU VRAM requirements and cloud infrastructure overhead.",
         ACCENT_EMERALD),
        ("PILLAR 04 • AUDIT-READY MODERATION UX",
         "Full-Stack Web Workbench & REST Gateway",
         "Production Flask interface featuring real-time DOM telemetry, softmax confidence distribution bars, highlighted text heatmaps, and high-throughput CSV bulk batch auditing supporting up to 2,000 rows.",
         ACCENT_ROSE)
    ]
    for idx, (tag, title, body, col) in enumerate(pillars):
        cx = px[idx % 2]
        cy = py[idx // 2]
        add_card(s6, cx, cy, pw, ph)
        tb = s6.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.18), pw - Inches(0.5), ph - Inches(0.35))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(3)
        p = tf.add_paragraph()
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(5)
        p = tf.add_paragraph()
        p.text = body
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY

    # ==============================================================================
    # SLIDE 07: 07 • SYSTEM ARCHITECTURE / BLOCK DIAGRAM
    # ==============================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "07 • SYSTEM ARCHITECTURE / BLOCK DIAGRAM", "End-to-End System Architecture",
               "7-Tier Functional Pipeline and Bounded Production Operational Constraints")

    tiers = [
        ("1. INPUT", "Web UI &\nREST API", ACCENT_CYAN),
        ("2. GATEWAY", "Schema &\nLength Guard", ACCENT_INDIGO),
        ("3. NORMAL", "Regex Clean &\nNLTK Stopwords", ACCENT_CYAN),
        ("4. VECTOR", "10K TF-IDF\n(1,2 N-Grams)", ACCENT_INDIGO),
        ("5. LINEARSVC", "6-Class OvR\nHyperplanes", ACCENT_EMERALD),
        ("6. POST-PROC", "Softmax &\nTop-5 Tokens", ACCENT_CYAN),
        ("7. OUTPUT", "UI Heatmap &\nCSV Export", ACCENT_INDIGO)
    ]
    bw = Inches(1.53)
    bh = Inches(2.2)
    bx = Inches(0.8)
    for tag, desc, col in tiers:
        add_card(s7, bx, Inches(1.85), bw, bh, bg=CARD_ALT_BG)
        tb = s7.shapes.add_textbox(bx + Inches(0.08), Inches(1.95), bw - Inches(0.16), bh - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(12)
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.alignment = PP_ALIGN.CENTER
        bx += Inches(1.7)

    add_card(s7, Inches(0.8), Inches(4.35), Inches(11.7), Inches(2.6))
    tb_bnd = s7.shapes.add_textbox(Inches(1.1), Inches(4.45), Inches(11.1), Inches(2.4))
    tf_bnd = tb_bnd.text_frame
    tf_bnd.word_wrap = True

    p = tf_bnd.paragraphs[0]
    p.text = "SYSTEM OPERATIONAL BOUNDS & TELEMETRY SPECIFICATIONS"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(8)

    p = tf_bnd.add_paragraph()
    p.text = "The application enforces strict architectural guardrails to guarantee sub-10ms responsiveness and prevent resource starvation:"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_MUTED
    p.space_after = Pt(10)

    b_cols = [
        ("2,000 Characters", "Maximum single-comment input payload length guard. Prevents buffer attacks and ensures instant text preprocessing.", ACCENT_CYAN),
        ("2 MB / 2,000 Rows", "Maximum CSV batch upload capacity. Streaming CSV reader processes rows in chunks, enabling dynamic client-side filtering.", ACCENT_INDIGO),
        ("<10 ms / Comment", "Guaranteed end-to-end CPU inference time across all 6 classes. Enables live integration without message queue delay.", ACCENT_EMERALD)
    ]
    bx2 = Inches(1.1)
    bw2 = Inches(3.5)
    for title, desc, col in b_cols:
        add_card(s7, bx2, Inches(5.25), bw2, Inches(1.45), bg=CARD_ALT_BG, border=col)
        t = s7.shapes.add_textbox(bx2 + Inches(0.15), Inches(5.32), bw2 - Inches(0.3), Inches(1.3))
        tff = t.text_frame
        tff.word_wrap = True
        p = tff.paragraphs[0]
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(4)
        p = tff.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        bx2 += Inches(3.8)

    # ==============================================================================
    # SLIDE 08: 08 • METHODOLOGY / WORKFLOW
    # ==============================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "08 • METHODOLOGY / WORKFLOW", "Methodology: From Raw Text to Auditable Evidence",
               "Sequential 6-Step Mathematical Pipeline Transforming Input Text into Explainable Predictions")

    add_card(s8, Inches(0.8), Inches(1.85), Inches(11.7), Inches(0.9), bg=CARD_ALT_BG, border=ACCENT_INDIGO)
    tb_mb = s8.shapes.add_textbox(Inches(1.05), Inches(1.92), Inches(11.2), Inches(0.8))
    tf_mb = tb_mb.text_frame
    tf_mb.word_wrap = True
    p = tf_mb.paragraphs[0]
    p.text = "MATHEMATICAL INFERENCE FLOW:"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(3)
    p2 = tf_mb.add_paragraph()
    p2.text = "Raw Text → Lowercase & UTF-8 Clean → Regex Strip URLs/@mentions/punct → NLTK Stopwords → Sublinear TF-IDF (1,2-gram) → One-vs-Rest LinearSVC Margins (s_k = w_k·x + b_k) → Softmax Calibration & Opacity Heatmap"
    p2.font.name = FONT_UNIFORM
    p2.font.size = Pt(13)
    p2.font.color.rgb = TEXT_PRIMARY

    sx = [Inches(0.8), Inches(4.75), Inches(8.7)]
    sy = [Inches(2.9), Inches(5.05)]
    sw = Inches(3.8)
    sh = Inches(2.0)

    steps = [
        ("STEP 01 • INGEST & VALIDATE", "UTF-8 Sanitization & Length Guard", "Ingests single string or CSV rows. Validates schema and enforces the 2,000-character ceiling to prevent buffer attacks.", ACCENT_CYAN),
        ("STEP 02 • REGEX NORMALIZE", "Deterministic Text Cleansing", "Converts to lowercase. Strips URLs (http\\S+), user mentions (@\\w+), numerical digits, punctuation, and standard NLTK English stopwords.", ACCENT_INDIGO),
        ("STEP 03 • TF-IDF VECTORIZE", "10,000-Dimensional Sparse Projection", "Maps sanitized tokens into a sparse matrix using fitted unigrams and bigrams with sublinear logarithmic scaling (1 + log(tf)).", ACCENT_CYAN),
        ("STEP 04 • LINEARSVC MARGIN", "6-Class OvR Hyperplane Scoring", "Computes signed geometric distances to hyperplanes: s_k = w_k^T · x + b_k. The highest score determines the predicted category.", ACCENT_EMERALD),
        ("STEP 05 • TOP-5 ATTRIBUTION", "Active Feature-Weight Decomposition", "Calculates element-wise product (w_k,i · x_i) for active vocabulary features. Normalizes values [0.0 - 1.0] and isolates top-5 offending tokens.", ACCENT_ROSE),
        ("STEP 06 • SOFTMAX & TELEMETRY", "Calibrated Confidence & Heatmap UI", "Maps raw geometric decision margins through softmax function. Renders visual keyword opacity heatmaps and dispatches structured JSON.", ACCENT_CYAN)
    ]
    for idx, (tag, title, desc, col) in enumerate(steps):
        cx = sx[idx % 3]
        cy = sy[idx // 3]
        add_card(s8, cx, cy, sw, sh)
        tb = s8.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.15), sw - Inches(0.4), sh - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(2)
        p = tf.add_paragraph()
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(4)
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY

    # ==============================================================================
    # SLIDE 09: 09 • HARDWARE & SOFTWARE REQUIREMENTS
    # ==============================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "09 • HARDWARE & SOFTWARE REQUIREMENTS", "Runs on Practical, Cost-Effective Infrastructure",
               "Software & Library Dependencies vs. Compute & Hardware Operating Profile")

    dw = Inches(5.7)
    dh = Inches(5.1)

    # Left: Software Stack
    add_card(s9, Inches(0.8), Inches(1.85), dw, dh)
    tb_sw = s9.shapes.add_textbox(Inches(1.05), Inches(2.05), dw - Inches(0.5), dh - Inches(0.4))
    tf_sw = tb_sw.text_frame
    tf_sw.word_wrap = True

    p = tf_sw.paragraphs[0]
    p.text = "SOFTWARE & LIBRARY STACK"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(12)

    sw_items = [
        ("Backend Web Runtime", "Python 3.11.x (or 3.9+) · Flask 3.1.3 WSGI Web Framework with Werkzeug routing."),
        ("Machine Learning & Math", "scikit-learn 1.6.1 (Pinned for model artifact serialization) · NumPy 1.26.4 · SciPy Sparse."),
        ("NLP & Corpus Utilities", "NLTK (Natural Language Toolkit) with English Stopwords · Joblib 1.4.2 model persistence."),
        ("Application Server", "Gunicorn / Werkzeug WSGI server supporting concurrent request processing."),
        ("Frontend Telemetry UI", "Semantic HTML5, CSS3 variables (dark/light themes), and Vanilla ES6+ JavaScript.")
    ]
    for title, desc in sw_items:
        p = tf_sw.add_paragraph()
        p.text = "• " + title + ":"
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_INDIGO
        p.space_after = Pt(2)
        p = tf_sw.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        p.space_after = Pt(8)

    # Right: Hardware Profile
    add_card(s9, Inches(6.8), Inches(1.85), dw, dh)
    tb_hw = s9.shapes.add_textbox(Inches(7.05), Inches(2.05), dw - Inches(0.5), dh - Inches(0.4))
    tf_hw = tb_hw.text_frame
    tf_hw.word_wrap = True

    p = tf_hw.paragraphs[0]
    p.text = "COMPUTE & HARDWARE PROFILE"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_EMERALD
    p.space_after = Pt(12)

    hw_items = [
        ("Minimum Host CPU", "Dual-Core x86_64 or ARM Processor @ 2.0 GHz (Standard commodity laptop/desktop)."),
        ("Minimum System Memory", "2 GB System RAM · 500 MB Free Disk Space for model weights, vectorizer, and virtualenv."),
        ("Recommended Processor", "Quad-Core Intel Core i5 / AMD Ryzen 5 for high-concurrency batch processing queues."),
        ("Optimal Memory Profile", "4–8 GB System RAM · 2 GB NVMe SSD Storage for historical CSV batch auditing logs."),
        ("Discrete GPU Requirement", "ZERO DISCRETE GPU REQUIRED. Operates with sub-10ms latency entirely on standard CPU instruction sets.")
    ]
    for title, desc in hw_items:
        p = tf_hw.add_paragraph()
        p.text = "• " + title + ":"
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        p.space_after = Pt(2)
        p = tf_hw.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        p.space_after = Pt(8)

    # ==============================================================================
    # SLIDE 10: 10 • MODULES DESCRIPTION
    # ==============================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "10 • MODULES DESCRIPTION", "Six Integrated Modules. One Moderation Workbench.",
               "Modular Software Architecture Enabling Independent Testing, Upgrades, and Maintenance")

    mw = Inches(3.8)
    mh = Inches(2.4)
    mx = [Inches(0.8), Inches(4.75), Inches(8.7)]
    my = [Inches(1.85), Inches(4.55)]

    mods = [
        ("MODULE 01 • PREPROCESSING", "Text Preprocessing Engine",
         "Executes deterministic lowercase conversion, regex URL stripping (http\\S+), user mention removal (@\\w+), digit removal, punctuation stripping, and NLTK stopword filtering.", ACCENT_CYAN),
        ("MODULE 02 • VECTORIZER", "TF-IDF Feature Engine",
         "Extracts unigram and bigram feature pairs across a curated 10,000-term vocabulary with sublinear term-frequency scaling, converting text into compressed sparse row matrices.", ACCENT_INDIGO),
        ("MODULE 03 • CLASSIFIER", "LinearSVC Classification Engine",
         "Implements multi-class One-vs-Rest Linear Support Vector Classification, computing signed hyperplane margins (s_k = w_k^T·x + b_k) to predict the highest-scoring category.", ACCENT_EMERALD),
        ("MODULE 04 • EXPLAINABILITY", "Token Attribution Engine",
         "Calculates word importance weights by multiplying active TF-IDF values by winning hyperplane coefficients, outputting normalized weights [0.0 - 1.0] and top-5 keywords.", ACCENT_ROSE),
        ("MODULE 05 • BATCH & API", "Batch Processor & REST Gateway",
         "Exposes production-ready JSON endpoints (/analyze, /batch, /model-info, /health) and processes multi-column CSV uploads up to 2,000 rows with dynamic error handling.", ACCENT_CYAN),
        ("MODULE 06 • TELEMETRY UI", "Moderator Workbench Interface",
         "Full-stack web interface featuring interactive real-time comment analysis, probability distribution gauges, visual keyword heatmaps, and downloadable CSV compliance audit reports.", ACCENT_INDIGO)
    ]
    for idx, (tag, title, desc, col) in enumerate(mods):
        cx = mx[idx % 3]
        cy = my[idx // 3]
        add_card(s10, cx, cy, mw, mh)
        tb = s10.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.18), mw - Inches(0.4), mh - Inches(0.35))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(2)
        p = tf.add_paragraph()
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(5)
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY

    # ==============================================================================
    # SLIDE 11: 11 • PROJECT TIMELINE
    # ==============================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "11 • PROJECT TIMELINE", "14 Weeks from Problem Formulation to Deployment",
               "Phased Engineering Roadmap with Structured Milestone Checkpoints and Verification Gates")

    tw = Inches(2.78)
    th = Inches(3.6)
    tx = Inches(0.8)

    phases = [
        ("PHASE 01 • WEEKS 1–3", "Requirements & Scope",
         "• Literature survey & benchmarking\n• 6-category taxonomy definition\n• Dataset curation (47k+ posts)\n• SRS documentation approval\n\nMilestone M1: Scope Approved", ACCENT_CYAN),
        ("PHASE 02 • WEEKS 4–7", "NLP & Model Training",
         "• Regex cleaning pipeline & stopwords\n• 10,000-term TF-IDF parameter tuning\n• One-vs-Rest LinearSVC training\n• Stratified cross-validation\n\nMilestone M2: Weights Frozen", ACCENT_INDIGO),
        ("PHASE 03 • WEEKS 8–11", "Explainability & API",
         "• Mathematical attribution algorithm\n• Normalized opacity heatmap engine\n• Flask REST endpoints (/analyze, /batch)\n• Asynchronous batch CSV streaming\n\nMilestone M3: API Verified", ACCENT_EMERALD),
        ("PHASE 04 • WEEKS 12–14", "Benchmark & Deploy",
         "• Comprehensive unit testing\n• Sub-10ms CPU latency benchmarking\n• Responsive WCAG AA telemetry UI\n• Production defense & final presentation\n\nMilestone M4: Final Defense", ACCENT_ROSE)
    ]
    for tag, title, desc, col in phases:
        add_card(s11, tx, Inches(1.85), tw, th)
        tb = s11.shapes.add_textbox(tx + Inches(0.18), Inches(2.0), tw - Inches(0.36), th - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tag
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = col
        p.space_after = Pt(4)
        p = tf.add_paragraph()
        p.text = title
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(8)
        p = tf.add_paragraph()
        p.text = desc
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        tx += Inches(2.97)

    add_card(s11, Inches(0.8), Inches(5.65), Inches(11.7), Inches(1.3), bg=CARD_ALT_BG, border=ACCENT_INDIGO)
    tb_sm = s11.shapes.add_textbox(Inches(1.05), Inches(5.75), Inches(11.2), Inches(1.1))
    tf_sm = tb_sm.text_frame
    tf_sm.word_wrap = True
    p = tf_sm.paragraphs[0]
    p.text = "ENGINEERING GOVERNANCE & REPRODUCIBILITY CONTROLS"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(4)
    p = tf_sm.add_paragraph()
    p.text = "Every development phase concludes with a reviewable deliverable: SRS documentation, versioned dataset manifests, serialized model checkpoints (cyberbullying_model.pkl), unit test suites, and sub-10ms latency verification benchmarks."
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(13)
    p.font.color.rgb = TEXT_PRIMARY

    # ==============================================================================
    # SLIDE 12: 12 • REFERENCES
    # ==============================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)
    add_header(s12, "12 • REFERENCES", "References & Foundational Literature",
               "Peer-Reviewed Academic Foundations, Machine Learning Frameworks, and Web Standards")

    rw = Inches(5.7)
    rh = Inches(5.1)

    add_card(s12, Inches(0.8), Inches(1.85), rw, rh)
    tb_ref1 = s12.shapes.add_textbox(Inches(1.05), Inches(2.05), rw - Inches(0.5), rh - Inches(0.4))
    tf_ref1 = tb_ref1.text_frame
    tf_ref1.word_wrap = True

    p = tf_ref1.paragraphs[0]
    p.text = "FOUNDATIONAL ML & STATISTICAL THEORY"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_INDIGO
    p.space_after = Pt(10)

    refs_left = [
        ("[1] V. N. Vapnik", "The Nature of Statistical Learning Theory, 2nd ed., Springer-Verlag, New York, 2000. (Support Vector Machine statistical foundation)."),
        ("[2] R.-E. Fan, K.-W. Chang, et al.", "“LIBLINEAR: A Library for Large Linear Classification,” Journal of Machine Learning Research (JMLR), vol. 9, pp. 1871–1874, 2008."),
        ("[3] G. Salton and C. Buckley", "“Term-Weighting Approaches in Automatic Text Retrieval,” Information Processing & Management, 1988. (TF-IDF sublinear scaling)."),
        ("[4] F. Pedregosa et al.", "“Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research (JMLR), vol. 12, pp. 2825–2830, 2011.")
    ]
    for auth, cite in refs_left:
        p = tf_ref1.add_paragraph()
        p.text = auth
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(2)
        p = tf_ref1.add_paragraph()
        p.text = cite
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        p.space_after = Pt(8)

    add_card(s12, Inches(6.8), Inches(1.85), rw, rh)
    tb_ref2 = s12.shapes.add_textbox(Inches(7.05), Inches(2.05), rw - Inches(0.5), rh - Inches(0.4))
    tf_ref2 = tb_ref2.text_frame
    tf_ref2.word_wrap = True

    p = tf_ref2.paragraphs[0]
    p.text = "EXPLAINABLE AI, NLP & PRODUCTION WEB"
    p.font.name = FONT_UNIFORM
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p.space_after = Pt(10)

    refs_right = [
        ("[5] M. T. Ribeiro, S. Singh, and C. Guestrin", "“Why Should I Trust You?: Explaining the Predictions of Any Classifier,” ACM SIGKDD, pp. 1135–1144, 2016."),
        ("[6] E. Bird, E. Loper, and S. Klein", "Natural Language Processing with Python: Analyzing Text with NLTK, O’Reilly Media, 2009."),
        ("[7] M. Grinberg", "Flask Web Development: Developing Web Applications with Python, 2nd ed., O’Reilly Media, 2018."),
        ("[8] Institutional Governance Standards", "Project Guidelines & Curriculum Reference Manual, Dept of Computer Eng., Central Polytechnic College, Chennai, DOTE.")
    ]
    for auth, cite in refs_right:
        p = tf_ref2.add_paragraph()
        p.text = auth
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = TEXT_PRIMARY
        p.space_after = Pt(2)
        p = tf_ref2.add_paragraph()
        p.text = cite
        p.font.name = FONT_UNIFORM
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_BODY
        p.space_after = Pt(8)

    return prs

# ==============================================================================
# EXECUTION & EXPORT
# ==============================================================================
if __name__ == "__main__":
    # Generate presentation-scale deck with uniform Segoe UI
    prs_segoe = build_deck(font_family="Segoe UI")
    segoe_path = os.path.abspath("Cyberbullying_Detection_Presentation_SegoeUI.pptx")
    prs_segoe.save(segoe_path)
    print(f"Segoe UI presentation-scale deck saved to: {segoe_path}")

    # Also generate Calibri edition with the same presentation-scale sizes
    prs_calibri = build_deck(font_family="Calibri")
    calibri_path = os.path.abspath("Cyberbullying_Detection_Presentation_Calibri.pptx")
    prs_calibri.save(calibri_path)
    print(f"Calibri presentation-scale deck saved to: {calibri_path}")
