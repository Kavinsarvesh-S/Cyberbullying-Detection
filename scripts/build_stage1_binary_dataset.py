"""Build an equal 50/50 (50,000 Clean vs 50,000 Cyberbullying) binary dataset for Stage 1.

Follows the exact `cb_multi_labeled_balanced.csv` schema:
  index, id, Text, Annotation, oh_label

Key improvements:
1. Equal binary balance: 50,000 `not_cyberbullying` (oh_label=0) vs 50,000
   `cyberbullying` (oh_label=1, 10,000 from each of the 5 bullying categories).
2. Domain alignment for `not_cyberbullying`: mixes 38,000 clean Twitter tweets
   with 12,000 clean `google/civil_comments` rows (toxicity<0.05, insult<0.05,
   identity_attack<0.05) so forum/news tone is not confused with `other_cyberbullying`.
3. Prioritizes real human-written rows over synthetic rows for `age` (8,330 real
   + 1,670 synthetic).
4. Enforces zero duplicate normalized texts across all 100,000 rows.
"""
import collections
import csv
import html
import io
import os
import random
import sys
import urllib.request

import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.generate_synthetic_age import generate_synthetic_age, normalize_for_dedup

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECONSTRUCTED_PATH = os.path.join(BASE_DIR, "data", "cyberbullying_reconstructed.csv")
CACHE_DIR = os.path.join(BASE_DIR, "data", "external_cache")
CLEAN_CC_CACHE = os.path.join(CACHE_DIR, "ext_clean_civil_comments.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "cyberbullying_binary_stage1_100k.csv")

SEED = 42
CLEAN_TWITTER_TARGET = 38000
CLEAN_CC_TARGET = 12000
PER_BULLY_CAT = 10000


def fetch_clean_civil_comments(existing_norms: set[str], target: int = 14000) -> list[tuple[str, str]]:
    if os.path.exists(CLEAN_CC_CACHE):
        rows = []
        with open(CLEAN_CC_CACHE, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                rows.append((r["Text"], r["source"]))
        print(f"Loaded {len(rows):,} cached clean civil_comments -> {CLEAN_CC_CACHE}", flush=True)
        return rows

    print("Downloading google/civil_comments parquet shard for clean rows...", flush=True)
    pq_url = "https://huggingface.co/datasets/google/civil_comments/resolve/refs%2Fconvert%2Fparquet/default/train/0001.parquet"
    req = urllib.request.Request(pq_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    print(f"Downloaded {len(data)/(1024*1024):.1f} MB, filtering clean rows...", flush=True)

    tbl = pq.read_table(io.BytesIO(data), columns=["text", "toxicity", "insult", "identity_attack"])
    out = []
    local_seen = set(existing_norms)
    for txt, tox, ins, ida in zip(
        tbl["text"].to_pylist(),
        tbl["toxicity"].to_pylist(),
        tbl["insult"].to_pylist(),
        tbl["identity_attack"].to_pylist(),
    ):
        if (tox or 0) < 0.05 and (ins or 0) < 0.05 and (ida or 0) < 0.05:
            clean_t = html.unescape((txt or "").strip()).replace("\n", " ")
            norm = normalize_for_dedup(clean_t)
            if 4 <= len(norm.split()) <= 120 and norm not in local_seen:
                local_seen.add(norm)
                out.append((clean_t, "civil_comments_clean"))
                if len(out) >= target:
                    break

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(CLEAN_CC_CACHE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Text", "source"])
        w.writerows(out)
    print(f"Cached {len(out):,} clean civil_comments -> {CLEAN_CC_CACHE}", flush=True)
    return out


def main():
    rng = random.Random(SEED)
    pools: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    seen_norms: set[str] = set()

    # 1. Load clean reconstructed base data
    with open(RECONSTRUCTED_PATH, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            txt = row["Text"]
            cls = row["Annotation"]
            norm = normalize_for_dedup(txt)
            if norm not in seen_norms:
                seen_norms.add(norm)
                pools[cls].append((txt, "reconstructed_base"))

    # 2. Load cached external bullying data
    ext_map = {
        "other_cyberbullying": "ext_other_cyberbullying.csv",
        "religion": "ext_religion.csv",
        "age": "ext_age_real.csv",
    }
    for cls, fname in ext_map.items():
        path = os.path.join(CACHE_DIR, fname)
        if os.path.exists(path):
            with open(path, encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    txt, src = row["Text"], row["source"]
                    norm = normalize_for_dedup(txt)
                    if len(norm.split()) >= 3 and norm not in seen_norms:
                        seen_norms.add(norm)
                        pools[cls].append((txt, src))

    # 3. Fetch clean civil_comments for clean domain balance
    clean_cc_rows = fetch_clean_civil_comments(seen_norms, target=CLEAN_CC_TARGET + 2000)
    clean_cc_unique = []
    for txt, src in clean_cc_rows:
        norm = normalize_for_dedup(txt)
        if norm not in seen_norms:
            seen_norms.add(norm)
            clean_cc_unique.append((txt, src))

    # 4. Select 50,000 Clean (oh_label = 0)
    twitter_clean_sel = rng.sample(pools["not_cyberbullying"], CLEAN_TWITTER_TARGET)
    cc_clean_sel = rng.sample(clean_cc_unique, CLEAN_CC_TARGET)
    final_rows = []
    clean_sources = collections.Counter()
    for txt, src in twitter_clean_sel + cc_clean_sel:
        final_rows.append((txt, "not_cyberbullying", 0))
        clean_sources[src] += 1

    # 5. Select 50,000 Cyberbullying (10,000 per category, prioritizing real age rows)
    bully_classes = ["age", "ethnicity_racism", "gender_sexism", "other_cyberbullying", "religion"]
    bully_sources = {}
    for cls in bully_classes:
        items = list(pools[cls])
        if cls == "age":
            # Take all real age rows first, fill remainder with synthetic
            if len(items) < PER_BULLY_CAT:
                syn_needed = PER_BULLY_CAT - len(items)
                items.extend(generate_synthetic_age(syn_needed, seen_norms, seed=SEED))
            selected = items[:PER_BULLY_CAT] if len(items) == PER_BULLY_CAT else rng.sample(items, PER_BULLY_CAT)
        else:
            selected = rng.sample(items, PER_BULLY_CAT)

        bully_sources[cls] = collections.Counter(src for _, src in selected)
        for txt, _ in selected:
            final_rows.append((txt, cls, 1))

    rng.shuffle(final_rows)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "id", "Text", "Annotation", "oh_label"])
        for idx, (txt, ann, oh) in enumerate(final_rows):
            writer.writerow([idx, idx, txt, ann, oh])

    out_norms = {normalize_for_dedup(r[0]) for r in final_rows}
    oh_counts = collections.Counter(r[2] for r in final_rows)
    ann_counts = collections.Counter(r[1] for r in final_rows)

    print("\n=== STAGE 1 BINARY DATASET SUMMARY ===")
    print(f"Saved -> {OUTPUT_PATH}")
    print(f"Total rows written          : {len(final_rows):,}")
    print(f"Unique normalized texts     : {len(out_norms):,} (duplicates={len(final_rows) - len(out_norms)})")
    print(f"Binary oh_label distribution: 0 (Clean)={oh_counts[0]:,} ({oh_counts[0]/len(final_rows):.1%}) | 1 (Bullying)={oh_counts[1]:,} ({oh_counts[1]/len(final_rows):.1%})")
    print(f"\nClean sources (50,000)      : {dict(clean_sources)}")
    print("\nCyberbullying breakdown (50,000 total):")
    for cls in bully_classes:
        print(f"  {cls:<22} {ann_counts[cls]:>6,} | sources={dict(bully_sources[cls])}")


if __name__ == "__main__":
    main()
