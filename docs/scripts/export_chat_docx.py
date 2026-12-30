import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import datetime
import os

def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_document():
    doc = docx.Document()
    
    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Styling colors
    PRIMARY = RGBColor(30, 58, 138)     # Deep Blue / Navy
    SECONDARY = RGBColor(71, 85, 105)   # Slate Grey
    TEXT_DARK = RGBColor(15, 23, 42)    # Dark Charcoal
    USER_BG = "F1F5F9"                  # Slate 100
    ASSISTANT_BG = "FFFFFF"             # White
    BORDER_COLOR = RGBColor(203, 213, 225)
    
    # Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p_title.add_run("Cyberbullying Detection System")
    run_title.font.name = "Calibri"
    run_title.font.size = Pt(24)
    run_title.font.bold = True
    run_title.font.color.rgb = PRIMARY
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = p_sub.add_run("Complete Technical Architecture, Pipeline, and Algorithm Q&A Discussion")
    run_sub.font.name = "Calibri"
    run_sub.font.size = Pt(13)
    run_sub.font.color.rgb = SECONDARY
    
    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_date = p_date.add_run(f"Exported on: {datetime.date.today().strftime('%B %d, %Y')}")
    run_date.font.name = "Calibri"
    run_date.font.size = Pt(10)
    run_date.font.italic = True
    run_date.font.color.rgb = SECONDARY
    
    doc.add_paragraph() # spacing

    # Conversation history items
    dialogue = [
        {
            "q_num": 1,
            "user": "what algorithm tfidf uses",
            "sections": [
                {
                    "title": "TF-IDF Statistical Weighting & Vectorization Algorithm",
                    "content": [
                        "TF-IDF (Term Frequency–Inverse Document Frequency) is not a single standalone machine learning model—it is a statistical weighting and text vectorization algorithm used to convert raw unstructured text into numerical feature vectors.",
                        "It scores how important a word (term t) is to a specific document (d) across an entire collection of documents (corpus D) through two primary components:"
                    ],
                    "bullets": [
                        ("Term Frequency (TF)", "Measures how frequently a term appears in a document:\nTF(t, d) = (count of t in d) / (total terms in d). Logarithmic scaling 1 + log(tf) is also commonly used to dampen the impact of repeated words."),
                        ("Inverse Document Frequency (IDF)", "Measures how rare or informative a term is across the entire corpus:\nIDF(t, D) = log(N / df(t)), where N is total documents and df(t) is documents containing term t. In scikit-learn, smoothed IDF is applied: log((1 + N) / (1 + df(t))) + 1 to avoid division by zero."),
                        ("Combined TF-IDF Score & L2 Normalization", "TF-IDF(t, d, D) = TF(t, d) * IDF(t, D). The final document vector is row-normalized using the L2 norm so document length does not skew classification.")
                    ]
                }
            ]
        },
        {
            "q_num": 2,
            "user": "explain every steps and every module it used",
            "sections": [
                {
                    "title": "1. Modules Used in Scikit-Learn TF-IDF",
                    "bullets": [
                        ("sklearn.feature_extraction.text.TfidfVectorizer", "The high-level unified class converting text into a TF-IDF matrix. It wraps CountVectorizer and TfidfTransformer together."),
                        ("CountVectorizer", "Performs string preprocessing, regex-based tokenization, n-gram extraction, vocabulary creation, and raw term counting."),
                        ("TfidfTransformer", "Takes raw integer frequency matrices and applies IDF weighting and L2 vector normalization."),
                        ("scipy.sparse.csr_matrix", "Compressed Sparse Row matrix format used to store the resulting vectors in memory without allocating billions of zeros."),
                        ("numpy & re", "NumPy provides numerical vector arithmetic; Python's standard 're' module supplies regex token matching (default: r'(?u)\\b\\w\\w+\\b').")
                    ]
                },
                {
                    "title": "2. Step-by-Step TF-IDF Execution",
                    "steps": [
                        ("Step 1: Preprocessing & Lowercasing", "Raw text is lowercased and stripped of accents/special characters."),
                        ("Step 2: Tokenization & N-gram Extraction", "Regex extracts individual word tokens. Unigrams, bigrams, or trigrams are formed depending on ngram_range."),
                        ("Step 3: Vocabulary Building (fit)", "The training corpus is scanned to assign a fixed column index to unique tokens meeting min_df / max_df thresholds."),
                        ("Step 4: Term Frequency Counting", "Each document is converted into an integer count vector of vocabulary terms."),
                        ("Step 5: Inverse Document Frequency Calculation", "IDF weights are computed based on document occurrence frequencies across the dataset."),
                        ("Step 6: Weighting", "Each term's frequency count is multiplied by its corpus-wide IDF weight."),
                        ("Step 7: L2 Normalization", "Document vectors are scaled to unit Euclidean length so short and long messages can be compared equally.")
                    ]
                }
            ]
        },
        {
            "q_num": 3,
            "user": "i mean every modules entirly in project and what are the algorithms it used and how it solves a problem etc etc.,",
            "sections": [
                {
                    "title": "Project Architecture & Problem-Solving Flow",
                    "content": [
                        "The Cyberbullying Detection System is an end-to-end NLP, OCR, and Web Content Moderation platform. Instead of simply performing binary 'good vs. bad' flagging, it solves multi-class cyberbullying categorization (Sexism, Racism, Religion, Age, Other Cyberbullying, Clean) with real-time token attribution across text, CSV batches, and screenshots."
                    ]
                },
                {
                    "title": "Summary of All Algorithms Used",
                    "table_data": [
                        ["Component", "Algorithm / Library", "Role & Configuration"],
                        ["Image Text Extraction", "EasyOCR (PyTorch)", "Deep-learning scene text detector (CRAFT) and recognizer (CRNN) run on CPU with confidence filter > 0.15."],
                        ["Text Cleaning", "Regex + NLTK Stopwords", "Strips URLs, user mentions, retweet tags, punctuation, digits, and uninformative English stopwords."],
                        ["Feature Extraction", "TfidfVectorizer", "ngram_range=(1, 3), max_features=35,000, sublinear_tf=True, smooth_idf=True, norm='l2'."],
                        ["Classification", "LinearSVC (scikit-learn)", "One-vs-Rest Linear Support Vector Machine, C=0.5, squared_hinge loss, balanced class weights."],
                        ["Margin Calibration", "Offset Subtraction", "Subtracts 0.25 from non-cyberbullying decision score to reduce false-negative risk on subtle insults."],
                        ["Probability Mapping", "Stable Softmax", "Transforms geometric hyperplane distances into 0-100% confidence percentages for UI display."],
                        ["Explainability (XAI)", "Linear Feature Attribution", "Multiplies active TF-IDF values by class SVM hyperplane weights to highlight influential words."]
                    ]
                },
                {
                    "title": "File & Module Structure Breakdown",
                    "bullets": [
                        ("app.py", "Flask application providing routing for web pages (/, /batch, /image-analysis, /evaluation, /about) and REST APIs (/api/analyze, /api/batch, /api/ocr-analyze, /api/model-info)."),
                        ("models/cyberbullying_model.pkl", "Trained LinearSVC classifier model weights and decision boundaries across 6 classes."),
                        ("models/tfidf_vectorizer.pkl", "Fitted 35,000-vocabulary TF-IDF vectorizer (unigram, bigram, trigram)."),
                        ("templates/ & static/", "Jinja2 HTML templates with vanilla JavaScript (app.js) and CSS (style.css). Features responsive dark/light mode, clipboard screenshot pasting, CSV export, and evaluation curve modal viewers."),
                        ("tests/test_app.py", "Unittest test suite verifying preprocessing, model inference, validation, and batch processing.")
                    ]
                }
            ]
        },
        {
            "q_num": 4,
            "user": "explain each module used in 1 & 2 elabroatly and step by step",
            "sections": [
                {
                    "title": "In-Depth Step-by-Step Module Analysis",
                    "steps": [
                        ("Module 0: Startup & Artifact Loading (joblib, os, flask, nltk)", "Flask initializes with a 10MB upload limit. Joblib deserializes cyberbullying_model.pkl and tfidf_vectorizer.pkl into memory once. 35,000 vocabulary feature names and 6 classes are cached. NLTK stopwords are prepared with an offline fallback."),
                        ("Module 1: Screenshot OCR Extraction (easyocr)", "Triggered by image upload. Validates PNG/JPG/WEBP format. Lazy-loads EasyOCR on CPU. Executes CRAFT text detection and CRNN character recognition. Discards detections with confidence <= 0.15, merges tokens into text up to 2,000 characters."),
                        ("Module 2: Text Preprocessing & Normalization (re, string, nltk)", "Executes clean_text() logic: str.lower() -> URL_RE strip -> MENTION_RE strip -> RT_RE strip -> ASCII punctuation table deletion -> NUMBER_RE strip -> split & filter stopwords."),
                        ("Module 3: TF-IDF Feature Vectorizer (TfidfVectorizer, scipy.sparse)", "Builds (1, 3) n-grams from cleaned tokens. Looks up indices in 35,000-term vocabulary. Applies logarithmic sublinear TF (1 + ln(tf)). Multiplies by smoothed IDF weights. Normalizes row to unit Euclidean length (L2 norm), outputting a 1x35,000 CSR sparse matrix."),
                        ("Module 4: Multi-Class Linear SVM & Calibration (LinearSVC, numpy)", "Computes signed distances to 6 class hyperplanes: s_k = w_k^T * x + b_k. Subtracts 0.25 calibration offset from clean class score. np.argmax(scores) determines predicted category."),
                        ("Module 5: Softmax Confidence Approximation (numpy)", "Converts unbounded signed SVM margin scores into relative 0-100% probabilities using numerically stable softmax: P(k) = exp(s_k - max(s)) / sum(exp(s - max(s)))."),
                        ("Module 6: Word Influence & Explainability (explain(), scipy.sparse, re)", "Iterates active non-zero features in the input vector. Multiplies TF-IDF values by the SVM coefficients for the winning class. Normalizes weights into a 0.0 to 1.0 range. Maps scores back to raw original tokens for UI <mark> visual highlighting and extracts top 5 key terms."),
                        ("Module 7: Vectorized Batch CSV Engine (csv, io)", "Parses uploaded CSV with utf-8-sig encoding. Auto-detects text column ('text', 'tweet', 'message', 'comment'). Vectorizes up to 2,000 rows in a single batch pass, running predictions via C-optimized matrix routines in milliseconds.")
                    ]
                }
            ]
        },
        {
            "q_num": 5,
            "user": "why we used rf,svm,lr,nb algorithms rather than other ? why its best",
            "sections": [
                {
                    "title": "Why These 4 Algorithms Were Evaluated",
                    "bullets": [
                        ("Naive Bayes (MultinomialNB)", "Baseline probabilistic algorithm. Exceptionally fast and natural for word counts, but fails on word order and context due to its conditional independence assumption."),
                        ("Logistic Regression (LR)", "Strong linear benchmark optimizing cross-entropy loss. Handles sparse high-dimensional data well, but optimizes across the whole dataset rather than focusing on tough borderline margins."),
                        ("Random Forest (RF)", "Non-linear tree ensemble. Struggles severely with 35,000-dimensional sparse data because random tree splits often land on all-zero features. Also heavy on memory and slow on inference."),
                        ("Linear SVM (LinearSVC) - WINNER", "Finds the maximum-margin hyperplane separating classes. Mathematically optimal for high-dimensional sparse text. Focuses purely on support vectors (difficult boundary cases), runs in <10ms on CPU, and provides direct coefficient weights for explainability.")
                    ]
                },
                {
                    "title": "Why Not Other Alternatives (Deep Learning, KNN)?",
                    "bullets": [
                        ("K-Nearest Neighbors (KNN)", "Suffers from the curse of dimensionality; distance metrics become meaningless in 35,000-dimensional space. Distance calculations against all training samples make real-time inference unfeasibly slow."),
                        ("Deep Learning / Transformers (BERT, RoBERTa)", "While highly accurate, transformers require 500MB-1.5GB+ model sizes, costly dedicated GPUs, have 200ms-1500ms latency, and behave as black boxes that are difficult to explain to human moderators.")
                    ]
                }
            ]
        },
        {
            "q_num": 6,
            "user": "simpler words",
            "sections": [
                {
                    "title": "Simplified Executive Summary",
                    "bullets": [
                        ("The Core Challenge", "Text turns into a giant dictionary of 35,000 words, but each tweet only has 10-20 words. Almost everything is empty space (zeros)."),
                        ("Naive Bayes", "Counts word occurrences, but treats every word like it is alone. It misses two-word phrases like 'go back'."),
                        ("Logistic Regression", "Gives scores to words and adds them up, but tries to please easy examples rather than focusing on tough insults."),
                        ("Random Forest", "Builds hundreds of decision trees, but gets lost when choosing among 35,000 words. Slow and heavy."),
                        ("Linear SVM (The Champion)", "Draws the cleanest dividing line between clean and abusive messages. It concentrates on the hardest borderline comments, decides in under 10 milliseconds on a standard laptop, and highlights the exact abusive words like a marker.")
                    ]
                }
            ]
        }
    ]

    for item in dialogue:
        # Question Card Header
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.5)
        set_cell_background(cell, USER_BG)
        set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r_lbl = p.add_run(f"User Prompt #{item['q_num']}: ")
        r_lbl.font.name = "Calibri"
        r_lbl.font.bold = True
        r_lbl.font.size = Pt(11)
        r_lbl.font.color.rgb = PRIMARY
        
        r_txt = p.add_run(f'"{item["user"]}"')
        r_txt.font.name = "Calibri"
        r_txt.font.italic = True
        r_txt.font.size = Pt(11)
        r_txt.font.color.rgb = TEXT_DARK

        doc.add_paragraph() # Spacing

        # Assistant Response Content
        for sec in item["sections"]:
            if "title" in sec:
                p_h = doc.add_paragraph()
                p_h.paragraph_format.space_before = Pt(8)
                p_h.paragraph_format.space_after = Pt(4)
                p_h.paragraph_format.keep_with_next = True
                r_h = p_h.add_run(sec["title"])
                r_h.font.name = "Calibri"
                r_h.font.bold = True
                r_h.font.size = Pt(13)
                r_h.font.color.rgb = PRIMARY

            if "content" in sec:
                for para in sec["content"]:
                    p_c = doc.add_paragraph()
                    p_c.paragraph_format.space_after = Pt(4)
                    p_c.paragraph_format.line_spacing = 1.15
                    r_c = p_c.add_run(para)
                    r_c.font.name = "Calibri"
                    r_c.font.size = Pt(10.5)
                    r_c.font.color.rgb = TEXT_DARK

            if "bullets" in sec:
                for b_title, b_desc in sec["bullets"]:
                    p_b = doc.add_paragraph(style='List Bullet')
                    p_b.paragraph_format.space_after = Pt(3)
                    p_b.paragraph_format.line_spacing = 1.15
                    r_bt = p_b.add_run(f"{b_title}: ")
                    r_bt.font.name = "Calibri"
                    r_bt.font.bold = True
                    r_bt.font.size = Pt(10.5)
                    r_bt.font.color.rgb = TEXT_DARK
                    
                    r_bd = p_b.add_run(b_desc)
                    r_bd.font.name = "Calibri"
                    r_bd.font.size = Pt(10.5)
                    r_bd.font.color.rgb = TEXT_DARK

            if "steps" in sec:
                for s_title, s_desc in sec["steps"]:
                    p_s = doc.add_paragraph()
                    p_s.paragraph_format.left_indent = Inches(0.2)
                    p_s.paragraph_format.space_after = Pt(4)
                    p_s.paragraph_format.line_spacing = 1.15
                    r_st = p_s.add_run(f"• {s_title}\n")
                    r_st.font.name = "Calibri"
                    r_st.font.bold = True
                    r_st.font.size = Pt(10.5)
                    r_st.font.color.rgb = PRIMARY
                    
                    r_sd = p_s.add_run(s_desc)
                    r_sd.font.name = "Calibri"
                    r_sd.font.size = Pt(10)
                    r_sd.font.color.rgb = TEXT_DARK

            if "table_data" in sec:
                t_data = sec["table_data"]
                tbl_sec = doc.add_table(rows=len(t_data), cols=len(t_data[0]))
                tbl_sec.alignment = WD_TABLE_ALIGNMENT.CENTER
                tbl_sec.autofit = True
                
                # Format header
                for col_idx, cell_text in enumerate(t_data[0]):
                    c = tbl_sec.cell(0, col_idx)
                    set_cell_background(c, "1E3A8A")
                    set_cell_margins(c, top=100, bottom=100, left=120, right=120)
                    cp = c.paragraphs[0]
                    cr = cp.add_run(cell_text)
                    cr.font.name = "Calibri"
                    cr.font.bold = True
                    cr.font.size = Pt(10)
                    cr.font.color.rgb = RGBColor(255, 255, 255)
                    
                # Format body rows
                for row_idx, row in enumerate(t_data[1:], start=1):
                    bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
                    for col_idx, cell_text in enumerate(row):
                        c = tbl_sec.cell(row_idx, col_idx)
                        set_cell_background(c, bg)
                        set_cell_margins(c, top=80, bottom=80, left=120, right=120)
                        cp = c.paragraphs[0]
                        cr = cp.add_run(cell_text)
                        cr.font.name = "Calibri"
                        cr.font.size = Pt(9.5)
                        cr.font.color.rgb = TEXT_DARK
                        if col_idx == 0:
                            cr.font.bold = True
                            
                doc.add_paragraph() # space after table

        # Horizontal rule separator between Q&As
        p_div = doc.add_paragraph()
        p_div.paragraph_format.space_before = Pt(6)
        p_div.paragraph_format.space_after = Pt(12)
        r_div = p_div.add_run("―" * 55)
        r_div.font.color.rgb = BORDER_COLOR
        r_div.font.size = Pt(10)

    # Save output
    output_path = os.path.join(os.getcwd(), "docs", "Cyberbullying_Detection_Complete_Chat.docx")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print("Document successfully created at:", output_path)

if __name__ == "__main__":
    create_document()
