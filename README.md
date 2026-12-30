# Cyberbullying Detection System

A Flask web application that uses Machine Learning and NLP to detect cyberbullying in social media text and screenshots. It uses a **Two-Stage + Checkpoint (v5)** pipeline to classify messages as **Non-Cyberbullying** or one of **5 cyberbullying subtypes** (`age`, `ethnicity_racism`, `gender_sexism`, `other_cyberbullying`, `religion`) and highlights the words that drove the result.

## Features
- **Analyse page:** paste a message, get the verdict, Stage 1 / Checkpoint 2 / Stage 2 confidence breakdown, and a highlighted copy showing which words pushed the verdict
- **Batch page:** upload a CSV (up to 2,000 rows), filter flagged rows, download the results as CSV
- **Image Analysis page:** upload a screenshot (`PNG`, `JPG`, `WEBP`), extract text with fine-tuned EasyOCR (`ui_small_text`), and run cyberbullying detection
- **Evaluation page:** view precision, recall, F1-score, and confusion matrix plots
- **About page:** pipeline architecture, categories, and limitations
- **REST API:** `/api/analyze`, `/api/batch`, `/api/ocr-analyze`, `/api/model-info`, `/api/health`
- Recent checks saved in the browser, responsive layout, light and dark mode, keyboard accessible
- Unit tests for the backend

## Project Structure
```text
Cyberbullying_Detection/
├── app.py                        # Flask app: preprocessing, Two-Stage + Checkpoint inference, API
├── ocr_pipeline.py               # Fine-tuned small-text EasyOCR pipeline (auto-fallbacks if weights missing)
├── run.bat                       # Windows one-click launcher
├── requirements.txt
├── README.md
├── DESIGN.md
├── models/
│   ├── stage1_svm.pkl            # Stage 1: Calibrated LinearSVC (Clean vs. Bullying)
│   ├── stage1_vectorizer.pkl     # Stage 1 TF-IDF vectorizer (35,000 features, 1-3 n-grams)
│   ├── checkpoint_lr6.pkl        # Checkpoint 2: 6-class LogisticRegression (p_clean >= 60% rescue)
│   ├── stage2_lr.pkl             # Stage 2: 5-class LogisticRegression (bullying subtypes)
│   ├── stage2_vectorizer.pkl     # Shared TF-IDF vectorizer for Checkpoint 2 & Stage 2
│   └── ocr/                      # Bundled custom EasyOCR weights (craft_mlt_25k, ui_small_text)
├── templates/
│   ├── base.html                 # Shared layout and navigation
│   ├── index.html                # Analyse page
│   ├── batch.html                # CSV upload page
│   ├── image_analysis.html       # Screenshot EasyOCR analysis page
│   ├── evaluation.html           # Model evaluation charts page
│   └── about.html                # Pipeline and limitations
├── static/
│   ├── style.css
│   ├── app.js                    # Front-end logic (fetch, rendering, history, CSV download)
│   ├── sample_batch.csv          # Example file for the batch page
│   └── images/                   # Evaluation plots (precision, recall, f1-score, confusion-matrix)
├── sample/                       # Sample screenshots for EasyOCR testing
├── scripts/                      # Dataset building and augmentation scripts
├── docs/                         # Reports, templates, basepaper, and export scripts
├── presentation/                 # Slide deck and builder script
└── tests/
    └── test_app.py
```

## Pipeline (v5 Two-Stage + Checkpoint)
1. **Text Cleaning:** lowercase, remove URLs, `@mentions`, `rt`, punctuation, numbers, and NLTK English stopwords.
2. **Stage 1 (`stage1_svm.pkl` — Calibrated `LinearSVC`):** binary Clean vs. Bullying gate trained on a 50/50 balanced `100k` dataset (`38k` Twitter clean + `12k` `google/civil_comments` clean vs. `50k` bullying). Clean messages (`p_bully < 50%`) stop immediately — Stage 2 is not called.
3. **Checkpoint 2 (`checkpoint_lr6.pkl` — 6-class `LogisticRegression`):** runs only on messages flagged by Stage 1. If `p_clean >= 60%`, the false alarm is rescued back to Clean and Stage 2 is skipped.
4. **Stage 2 (`stage2_lr.pkl` — 5-class `LogisticRegression`):** runs only on confirmed bullying messages for sharp, undiluted probabilities across `age`, `ethnicity_racism`, `gender_sexism`, `other_cyberbullying`, and `religion`.
5. **Explainability:** word attribution weights come from the active stage (`-coef` from averaged Stage 1 SVM folds when clean, Checkpoint 2 `not_cyberbullying` `coef_` when rescued, and Stage 2 subtype `coef_` when flagged).

## Installation
Requires Python 3.9+.

```bash
git clone https://github.com/Kavinsarvesh-S/Cyberbullying-Detection.git
cd Cyberbullying-Detection
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python -c "import nltk; nltk.download('stopwords')"
```

## Run

### Windows (One-Click)
Double-click `run.bat` (or run `.\run.bat` in the terminal). It activates the virtual environment, launches the browser at `http://127.0.0.1:5000`, and starts the server.

### Manual
```bash
python app.py
```
Open http://127.0.0.1:5000

## Run the tests
```bash
python -m unittest discover -s tests
```

To also run the real EasyOCR screenshot test:
```bash
set RUN_OCR_TESTS=1
python -m unittest discover -s tests
```
