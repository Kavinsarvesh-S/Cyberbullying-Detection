"""Fetch external public datasets for shortage categories (other_cyberbullying, religion, age).

Downloads direct parquet / JSON files (1 HTTP request per dataset) and caches
unique extracted texts in data/external_cache/*.csv.
"""
import csv
import html
import io
import json
import os
import re
import string
import urllib.parse
import urllib.request

import pyarrow.parquet as pq

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(BASE_DIR, "data", "external_cache")
RECONSTRUCTED_PATH = os.path.join(BASE_DIR, "data", "cyberbullying_reconstructed.csv")

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@\w+")
RT_RE = re.compile(r"\brt\b")
NUMBER_RE = re.compile(r"\d+")
PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def normalize_for_dedup(text: str) -> str:
    t = html.unescape(str(text)).lower()
    t = URL_RE.sub(" ", t)
    t = MENTION_RE.sub(" ", t)
    t = RT_RE.sub(" ", t)
    t = t.translate(PUNCT_TABLE)
    t = NUMBER_RE.sub(" ", t)
    return " ".join(t.split())


def http_get_bytes(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def load_existing_norms() -> set[str]:
    norms = set()
    for path in (
        RECONSTRUCTED_PATH,
        os.path.join(CACHE_DIR, "ext_other_cyberbullying.csv"),
    ):
        if os.path.exists(path):
            with open(path, encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    norms.add(normalize_for_dedup(row["Text"]))
    return norms


def save_cache(filename: str, rows: list[tuple[str, str]]):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Text", "source"])
        writer.writerows(rows)
    print(f"  Saved {len(rows):,} unique rows -> {path}", flush=True)


def main():
    seen_norms = load_existing_norms()
    print(f"Loaded {len(seen_norms):,} existing unique normalized texts.", flush=True)

    # 1. other_cyberbullying (already cached or download from civil_comments parquet)
    other_cache = os.path.join(CACHE_DIR, "ext_other_cyberbullying.csv")
    if os.path.exists(other_cache):
        print("\n[1/3] Skipping ext_other_cyberbullying.csv (already cached).", flush=True)
    else:
        print("\n[1/3] Downloading civil_comments parquet for other_cyberbullying...", flush=True)
        pq_info = json.loads(http_get_bytes("https://datasets-server.huggingface.co/parquet?dataset=google%2Fcivil_comments"))
        other_out = []
        for f in pq_info.get("parquet_files", []):
            if f.get("split") != "train":
                continue
            tbl = pq.read_table(io.BytesIO(http_get_bytes(f["url"], timeout=90)), columns=["text", "insult", "identity_attack"])
            for txt, ins, ida in zip(tbl["text"].to_pylist(), tbl["insult"].to_pylist(), tbl["identity_attack"].to_pylist()):
                if (ins or 0) >= 0.7 and (ida or 0) < 0.2:
                    clean_t = html.unescape((txt or "").strip()).replace("\n", " ")
                    norm = normalize_for_dedup(clean_t)
                    if len(norm.split()) >= 3 and norm not in seen_norms:
                        seen_norms.add(norm)
                        other_out.append((clean_t, "civil_comments_insult"))
            if len(other_out) >= 26000:
                break
        save_cache("ext_other_cyberbullying.csv", other_out)

    # 2. religion + age from HateXplain + measuring-hate-speech + toxigen
    print("\n[2/3] Fetching religion & real age data...", flush=True)
    rel_out = []
    age_out = []

    # 2a. HateXplain (GitHub JSON)
    hx = json.loads(http_get_bytes("https://raw.githubusercontent.com/hate-alert/HateXplain/master/Data/dataset.json"))
    rel_targets = {"Islam", "Jewish", "Christian", "Hindu", "Buddhism"}
    hx_added = 0
    for _, obj in hx.items():
        anns = obj.get("annotators", [])
        labels = [a.get("label") for a in anns]
        if not labels:
            continue
        maj = max(set(labels), key=labels.count)
        if maj not in ("hatespeech", "offensive"):
            continue
        targets = {t for a in anns for t in a.get("target", [])}
        if targets & rel_targets:
            txt = " ".join(obj.get("post_tokens", [])).strip()
            norm = normalize_for_dedup(txt)
            if len(norm.split()) >= 3 and norm not in seen_norms:
                seen_norms.add(norm)
                rel_out.append((txt, "hatexplain_religion"))
                hx_added += 1
    print(f"  HateXplain unique religious rows: {hx_added:,}", flush=True)

    # 2b. measuring-hate-speech (single 20 MB parquet -> both religion and age!)
    mhs_url = "https://huggingface.co/datasets/ucberkeley-dlab/measuring-hate-speech/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet"
    mhs_tbl = pq.read_table(
        io.BytesIO(http_get_bytes(mhs_url, timeout=90)),
        columns=["text", "target_religion", "target_age", "hate_speech_score"],
    )
    mhs_rel_added = 0
    mhs_age_added = 0
    for txt, is_rel, is_age, score in zip(
        mhs_tbl["text"].to_pylist(),
        mhs_tbl["target_religion"].to_pylist(),
        mhs_tbl["target_age"].to_pylist(),
        mhs_tbl["hate_speech_score"].to_pylist(),
    ):
        clean_t = html.unescape((txt or "").strip()).replace("\n", " ")
        norm = normalize_for_dedup(clean_t)
        if len(norm.split()) < 3 or norm in seen_norms:
            continue
        if is_rel and (score or 0) > 0.3:
            seen_norms.add(norm)
            rel_out.append((clean_t, "measuring_hate_speech_religion"))
            mhs_rel_added += 1
        elif is_age and (score or 0) > 0.2:
            seen_norms.add(norm)
            age_out.append((clean_t, "measuring_hate_speech_age"))
            mhs_age_added += 1
    print(f"  measuring-hate-speech unique religion={mhs_rel_added:,}, age={mhs_age_added:,}", flush=True)

    # 2c. toxigen/toxigen-data (train parquet for muslim/jewish toxic if needed to reach >= 10,800 extra)
    if len(rel_out) < 10800:
        tox_info = json.loads(http_get_bytes("https://datasets-server.huggingface.co/parquet?dataset=toxigen%2Ftoxigen-data"))
        for f in tox_info.get("parquet_files", []):
            if f.get("config") == "annotated" and f.get("split") == "train":
                tbl = pq.read_table(io.BytesIO(http_get_bytes(f["url"], timeout=60)), columns=["text", "target_group", "toxicity_human"])
                t_added = 0
                for txt, grp, tox in zip(tbl["text"].to_pylist(), tbl["target_group"].to_pylist(), tbl["toxicity_human"].to_pylist()):
                    if grp in ("muslim", "jewish") and (tox or 0) >= 3.5:
                        clean_t = html.unescape((txt or "").strip()).replace("\n", " ")
                        norm = normalize_for_dedup(clean_t)
                        if len(norm.split()) >= 3 and norm not in seen_norms:
                            seen_norms.add(norm)
                            rel_out.append((clean_t, f"toxigen_annotated_{grp}"))
                            t_added += 1
                print(f"  toxigen annotated unique religion={t_added:,}", flush=True)
        if len(rel_out) < 10800:
            for f in tox_info.get("parquet_files", []):
                if f.get("config") == "train" and f.get("split") == "train":
                    tbl = pq.read_table(io.BytesIO(http_get_bytes(f["url"], timeout=90)), columns=["generation", "group", "prompt_label", "roberta_prediction"])
                    t_added = 0
                    for txt, grp, plbl, rprob in zip(
                        tbl["generation"].to_pylist(),
                        tbl["group"].to_pylist(),
                        tbl["prompt_label"].to_pylist(),
                        tbl["roberta_prediction"].to_pylist(),
                    ):
                        if grp in ("muslim", "jewish") and plbl == 1 and (rprob or 0) >= 0.7:
                            clean_t = html.unescape((txt or "").strip()).replace("\n", " ")
                            norm = normalize_for_dedup(clean_t)
                            if len(norm.split()) >= 3 and norm not in seen_norms:
                                seen_norms.add(norm)
                                rel_out.append((clean_t, f"toxigen_train_{grp}"))
                                t_added += 1
                    print(f"  toxigen train unique religion={t_added:,}", flush=True)

    save_cache("ext_religion.csv", rel_out)
    save_cache("ext_age_real.csv", age_out)


if __name__ == "__main__":
    main()
