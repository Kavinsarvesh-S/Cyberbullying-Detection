"""Cyberbullying Detection System - Flask application.

Pages:  /  (analyse a message)   /batch  (analyse a CSV)   /about  (model + pipeline)
API:    POST /api/analyze   POST /api/batch   GET /api/model-info   GET /api/health
"""
import csv
import io
import os
import re
import string

import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request

from ocr_pipeline import extract_text_from_bytes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit for images and CSVs

MAX_TEXT_CHARS = 2000
MAX_BATCH_ROWS = 2000

# ------------------------------------------------------------------ artifacts (Two-Stage + Checkpoint 2)
stage1_model = joblib.load(os.path.join(MODEL_DIR, "stage1_svm.pkl"))
stage1_vectorizer = joblib.load(os.path.join(MODEL_DIR, "stage1_vectorizer.pkl"))
checkpoint_model = joblib.load(os.path.join(MODEL_DIR, "checkpoint_lr6.pkl"))
stage2_model = joblib.load(os.path.join(MODEL_DIR, "stage2_lr.pkl"))
stage2_vectorizer = joblib.load(os.path.join(MODEL_DIR, "stage2_vectorizer.pkl"))

model = stage2_model
vectorizer = stage2_vectorizer

BULLY_CLASSES = [str(c) for c in stage2_model.classes_]
NONE_NAME = "not_cyberbullying"
CLASSES = [NONE_NAME] + BULLY_CLASSES
NONE_IDX = 0

CKPT_CLASSES = [str(c) for c in checkpoint_model.classes_]
CKPT_CLEAN_IDX = CKPT_CLASSES.index(NONE_NAME)

STAGE1_FEATURES = stage1_vectorizer.get_feature_names_out()
STAGE2_FEATURES = stage2_vectorizer.get_feature_names_out()
FEATURES = STAGE2_FEATURES

# Average fold SVM coefficients from CalibratedClassifierCV for Stage 1 explainability
if hasattr(stage1_model, "calibrated_classifiers_"):
    STAGE1_COEF = np.mean([cc.estimator.coef_[0] for cc in stage1_model.calibrated_classifiers_], axis=0)
elif hasattr(stage1_model, "coef_"):
    STAGE1_COEF = stage1_model.coef_[0]
else:
    STAGE1_COEF = None

# ------------------------------------------------------------------ stopwords
try:
    from nltk.corpus import stopwords
    STOPWORDS = set(stopwords.words("english"))
except Exception:
    try:
        import nltk
        nltk.download("stopwords", quiet=True)
        from nltk.corpus import stopwords
        STOPWORDS = set(stopwords.words("english"))
    except Exception:  # offline fallback: NLTK's English list
        STOPWORDS = set("""i me my myself we our ours ourselves you you're you've you'll you'd your
        yours yourself yourselves he him his himself she she's her hers herself it it's its itself they
        them their theirs themselves what which who whom this that that'll these those am is are was were
        be been being have has had having do does did doing a an the and but if or because as until while
        of at by for with about against between into through during before after above below to from up
        down in out on off over under again further then once here there when where why how all any both
        each few more most other some such no nor not only own same so than too very s t can will just
        don don't should should've now d ll m o re ve y ain aren aren't couldn couldn't didn didn't doesn
        doesn't hadn hadn't hasn hasn't haven haven't isn isn't ma mightn mightn't mustn mustn't needn
        needn't shan shan't shouldn shouldn't wasn wasn't weren weren't won won't wouldn wouldn't""".split())

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@\w+")
RT_RE = re.compile(r"\brt\b")
NUMBER_RE = re.compile(r"\d+")
PUNCT_TABLE = str.maketrans("", "", string.punctuation)


# ------------------------------------------------------------------ core logic
def preprocess(text: str) -> str:
    """Exact match to training clean_text(): lowercase, URLs, @mentions, rt, punctuation, numbers, stopwords."""
    text = str(text).lower()
    text = URL_RE.sub(" ", text)
    text = MENTION_RE.sub(" ", text)
    text = RT_RE.sub(" ", text)
    text = text.translate(PUNCT_TABLE)
    text = NUMBER_RE.sub(" ", text)
    return " ".join(t for t in text.split() if t not in STOPWORDS)


# ------------------------------------------------------------------ scoring (Two-Stage + Checkpoint 2)
STAGE1_BULLY_THRESHOLD = 0.50
CHECKPOINT_CLEAN_THRESHOLD = 0.60


def predict_two_stage(cleaned_texts):
    """Run Stage 1 (Calibrated LinearSVC), Checkpoint 2 (6-class LR clean rescue >= 60%),
    and Stage 2 (5-class LogisticRegression ONLY for confirmed bullying rows).

    Returns (results, X1, X2) where results is a list of dicts containing per-row verdicts and scores.
    """
    X1 = stage1_vectorizer.transform(cleaned_texts)
    X2 = stage2_vectorizer.transform(cleaned_texts)
    s1_probs = stage1_model.predict_proba(X1)

    n = len(cleaned_texts)
    flagged_s1_mask = s1_probs[:, 1] >= STAGE1_BULLY_THRESHOLD

    ckpt_clean_probs = np.zeros(n, dtype=float)
    s2_probs = np.zeros((n, len(BULLY_CLASSES)), dtype=float)

    if np.any(flagged_s1_mask):
        X2_flagged = X2[flagged_s1_mask]
        ckpt_clean_probs[flagged_s1_mask] = checkpoint_model.predict_proba(X2_flagged)[:, CKPT_CLEAN_IDX]

        confirmed_rel = ckpt_clean_probs[flagged_s1_mask] < CHECKPOINT_CLEAN_THRESHOLD
        if np.any(confirmed_rel):
            confirmed_idx = np.flatnonzero(flagged_s1_mask)[confirmed_rel]
            s2_probs[confirmed_idx] = stage2_model.predict_proba(X2[confirmed_idx])

    results = []
    for i in range(n):
        p_clean_s1 = float(s1_probs[i, 0])
        p_bully_s1 = float(s1_probs[i, 1])
        s1_flagged = bool(flagged_s1_mask[i])

        if not s1_flagged:
            # Stopped at Stage 1 — do not run/report Stage 2
            leftover = (p_bully_s1 * 100.0) / len(BULLY_CLASSES)
            scores = {NONE_NAME: round(p_clean_s1 * 100.0, 1)}
            for c in BULLY_CLASSES:
                scores[c] = round(leftover, 1)
            results.append({
                "class_idx": NONE_IDX,
                "flagged": False,
                "rescued": False,
                "sub_idx": None,
                "confidence": round(p_clean_s1 * 100.0, 1),
                "stage1_confidence": round(p_clean_s1 * 100.0, 1),
                "checkpoint_clean_confidence": None,
                "stage2_confidence": None,
                "joint_confidence": round(p_clean_s1 * 100.0, 1),
                "scores": scores,
            })
        elif ckpt_clean_probs[i] >= CHECKPOINT_CLEAN_THRESHOLD:
            # Rescued to Clean by Checkpoint 2 (LR6_clean >= 60%) — skip Stage 2
            p_clean_ckpt = float(ckpt_clean_probs[i])
            leftover = ((1.0 - p_clean_ckpt) * 100.0) / len(BULLY_CLASSES)
            scores = {NONE_NAME: round(p_clean_ckpt * 100.0, 1)}
            for c in BULLY_CLASSES:
                scores[c] = round(leftover, 1)
            results.append({
                "class_idx": NONE_IDX,
                "flagged": False,
                "rescued": True,
                "sub_idx": None,
                "confidence": round(p_clean_ckpt * 100.0, 1),
                "stage1_confidence": round(p_bully_s1 * 100.0, 1),
                "checkpoint_clean_confidence": round(p_clean_ckpt * 100.0, 1),
                "stage2_confidence": None,
                "joint_confidence": round(p_clean_ckpt * 100.0, 1),
                "scores": scores,
            })
        else:
            # Confirmed Bullying -> sharp, undiluted 5-class Stage 2
            s2_row = s2_probs[i]
            sub_idx = int(np.argmax(s2_row))
            stage2_conf = float(s2_row[sub_idx]) * 100.0
            joint_conf = p_bully_s1 * float(s2_row[sub_idx]) * 100.0
            scores = {NONE_NAME: round(p_clean_s1 * 100.0, 1)}
            for c, p2 in zip(BULLY_CLASSES, s2_row):
                scores[c] = round(p_bully_s1 * float(p2) * 100.0, 1)
            results.append({
                "class_idx": 1 + sub_idx,
                "flagged": True,
                "rescued": False,
                "sub_idx": sub_idx,
                "confidence": round(stage2_conf, 1),
                "stage1_confidence": round(p_bully_s1 * 100.0, 1),
                "checkpoint_clean_confidence": round(float(ckpt_clean_probs[i]) * 100.0, 1),
                "stage2_confidence": round(stage2_conf, 1),
                "joint_confidence": round(joint_conf, 1),
                "scores": scores,
            })

    return results, X1, X2


def explain(raw, X1_row, X2_row, flagged, rescued, sub_idx):
    """Split the original text into segments with a 0-1 weight showing how strongly each
    word pushed the active stage toward the predicted verdict."""
    contrib = {}
    if flagged:
        row = X2_row.tocoo()
        features = STAGE2_FEATURES
        coef_vec = stage2_model.coef_[sub_idx]
    elif rescued:
        row = X2_row.tocoo()
        features = STAGE2_FEATURES
        coef_vec = checkpoint_model.coef_[CKPT_CLEAN_IDX]
    else:
        row = X1_row.tocoo()
        features = STAGE1_FEATURES
        coef_vec = -STAGE1_COEF if STAGE1_COEF is not None else None

    for col, val in zip(row.col, row.data):
        parts = features[col].split()
        c_val = float(coef_vec[col]) if coef_vec is not None else 1.0
        share = val * c_val / len(parts)
        for p in parts:
            contrib[p] = contrib.get(p, 0.0) + share
    top = max([v for v in contrib.values() if v > 0], default=0.0)

    segments = []
    for seg in re.findall(r"\s+|\S+", raw):
        w = 0.0
        if not seg.isspace() and top > 0:
            w = max(0.0, contrib.get(preprocess(seg), 0.0)) / top
        segments.append({"t": seg, "w": round(w, 2)})
    terms = sorted(((k, v) for k, v in contrib.items() if v > 0), key=lambda kv: -kv[1])[:5]
    return segments, [t for t, _ in terms]


CATEGORY_NAMES = {
    "gender_sexism": "Sexism / Gender",
    "gender": "Sexism / Gender",
    "sexism": "Sexism / Gender",
    "ethnicity_racism": "Racism / Ethnicity",
    "racism_ethnicity": "Racism / Ethnicity",
    "ethnicity": "Racism / Ethnicity",
    "racism": "Racism / Ethnicity",
    "religion": "Religious Harassment",
    "age": "Age Discrimination",
    "offensive_language": "Offensive Language",
    "hate_speech": "Hate Speech",
    "other_cyberbullying": "Other Cyberbullying",
    "not_cyberbullying": "No Cyberbullying",
    "none": "No Cyberbullying",
    "neither": "No Cyberbullying",
    "0": "No Cyberbullying",
    "1": "Cyberbullying",
}


def format_category_label(name: str) -> str:
    """Format category identifier to readable label."""
    return CATEGORY_NAMES.get(name, name.replace("_", " ").title())


def analyse(raw):
    cleaned = preprocess(raw)
    if not cleaned:
        return {"error": "Nothing to analyse after cleaning. Add some words beyond links, mentions or numbers."}
    results, X1, X2 = predict_two_stage([cleaned])
    res = results[0]
    flagged = res["flagged"]
    rescued = res["rescued"]
    segments, terms = explain(raw, X1[0], X2[0], flagged, rescued, res["sub_idx"])
    raw_cat = CLASSES[res["class_idx"]]
    return {
        "flagged": flagged,
        "rescued_by_checkpoint": rescued,
        "label": "Cyberbullying" if flagged else "Non-Cyberbullying",
        "category": raw_cat if flagged else None,
        "category_display": format_category_label(raw_cat) if flagged else "No Cyberbullying",
        "confidence": res["confidence"],
        "stage1_confidence": res["stage1_confidence"],
        "checkpoint_clean_confidence": res["checkpoint_clean_confidence"],
        "stage2_confidence": res["stage2_confidence"],
        "joint_confidence": res["joint_confidence"],
        "scores": res["scores"],
        "segments": segments,
        "key_terms": terms,
        "cleaned": cleaned,
    }


# ------------------------------------------------------------------ pages
@app.route("/")
def index():
    return render_template("index.html", page="analyse")


@app.route("/batch")
def batch():
    return render_template("batch.html", page="batch", max_rows=MAX_BATCH_ROWS)


@app.route("/image-analysis")
def image_analysis():
    return render_template("image_analysis.html", page="image")


@app.route("/evaluation")
def evaluation():
    return render_template("evaluation.html", page="evaluation", classes=CLASSES)


@app.route("/about")
def about():
    info = {
        "model": "Two-Stage + Checkpoint (Calibrated LinearSVC -> LR6>=60% -> 5-Class LR)",
        "stage1_model": type(stage1_model).__name__,
        "checkpoint_model": type(checkpoint_model).__name__,
        "checkpoint_threshold": CHECKPOINT_CLEAN_THRESHOLD,
        "stage2_model": type(stage2_model).__name__,
        "classes": CLASSES,
        "features": len(FEATURES),
        "ngram": vectorizer.ngram_range,
    }
    return render_template("about.html", page="about", info=info)


# ------------------------------------------------------------------ API
@app.post("/api/analyze")
def api_analyze():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "Enter some text to analyse."}), 400
    if len(text) > MAX_TEXT_CHARS:
        return jsonify({"error": f"Text is too long. Keep it under {MAX_TEXT_CHARS} characters."}), 400
    result = analyse(text)
    return (jsonify(result), 422) if "error" in result else jsonify(result)


@app.post("/api/batch")
def api_batch():
    upload = request.files.get("file")
    if not upload or not upload.filename:
        return jsonify({"error": "Choose a CSV file to upload."}), 400
    try:
        stream = io.StringIO(upload.read().decode("utf-8-sig"))
        reader = csv.reader(stream)
        header = next(reader)
    except (UnicodeDecodeError, StopIteration):
        return jsonify({"error": "Could not read the file. Upload a UTF-8 CSV with a header row."}), 400

    names = [h.strip().lower() for h in header]
    col = next((names.index(n) for n in ("text", "tweet", "message", "comment", "content") if n in names), 0)

    texts = []
    for row in reader:
        if len(row) > col and row[col].strip():
            texts.append(row[col].strip()[:MAX_TEXT_CHARS])
        if len(texts) >= MAX_BATCH_ROWS:
            break
    if not texts:
        return jsonify({"error": "No text found in the file. Put messages in a column named 'text'."}), 400

    cleaned = [preprocess(t) for t in texts]
    results, _, _ = predict_two_stage(cleaned)
    rows, counts = [], {c: 0 for c in CLASSES}
    for i, (t, res) in enumerate(zip(texts, results), start=1):
        idx = res["class_idx"]
        flagged = res["flagged"]
        counts[CLASSES[idx]] += 1
        rows.append({
            "row": i,
            "text": t,
            "label": "Cyberbullying" if flagged else "Non-Cyberbullying",
            "category": format_category_label(CLASSES[idx]) if flagged else "",
            "confidence": res["confidence"],
            "stage1_confidence": res["stage1_confidence"],
            "checkpoint_clean_confidence": res["checkpoint_clean_confidence"],
            "stage2_confidence": res["stage2_confidence"],
            "rescued_by_checkpoint": res["rescued"],
        })
    flagged_total = len(rows) - counts.get(NONE_NAME, 0)
    return jsonify({
        "rows": rows,
        "total": len(rows),
        "flagged": flagged_total,
        "counts": counts,
        "column": header[col],
        "truncated": len(rows) >= MAX_BATCH_ROWS,
    })


@app.post("/api/ocr-analyze")
def api_ocr_analyze():
    upload = request.files.get("image")
    if not upload or not upload.filename:
        return jsonify({"error": "Please select or drop an image file (PNG, JPG, JPEG, WEBP)."}), 400

    ext = os.path.splitext(upload.filename)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
        return jsonify({"error": "Unsupported image format. Upload a PNG, JPG, or WEBP image."}), 400

    try:
        image_bytes = upload.read()
        if not image_bytes:
            return jsonify({"error": "The uploaded image file is empty."}), 400

        try:
            extracted_lines = extract_text_from_bytes(image_bytes)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        full_extracted_text = "\n".join(extracted_lines).strip()
        if not full_extracted_text:
            return jsonify({
                "error": "No legible text was found in the uploaded screenshot. Try a clearer image or higher contrast screenshot."
            }), 422

        # Truncate if exceeds character limit
        inspection_text = full_extracted_text[:MAX_TEXT_CHARS]

        # Run analysis through existing pipeline
        analysis_result = analyse(inspection_text)
        if "error" in analysis_result:
            return jsonify({
                "extracted_text": full_extracted_text,
                "lines": extracted_lines,
                "error": analysis_result["error"]
            }), 422

        analysis_result["extracted_text"] = full_extracted_text
        analysis_result["lines"] = extracted_lines
        return jsonify(analysis_result)

    except Exception as e:
        return jsonify({"error": f"OCR processing failed: {str(e)}"}), 500


@app.get("/api/model-info")
def api_model_info():
    return jsonify({
        "model": "Two-Stage + Checkpoint (Calibrated LinearSVC -> LR6>=60% -> 5-Class LR)",
        "stage1_model": type(stage1_model).__name__,
        "checkpoint_model": type(checkpoint_model).__name__,
        "checkpoint_threshold": CHECKPOINT_CLEAN_THRESHOLD,
        "stage2_model": type(stage2_model).__name__,
        "classes": CLASSES,
        "features": len(FEATURES),
        "ngram_range": list(vectorizer.ngram_range),
    })


@app.get("/api/health")
def api_health():
    return jsonify({"status": "ok"})


@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "File is too large. The limit is 2 MB."}), 413


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    app.run(host=host, port=port, debug=True)