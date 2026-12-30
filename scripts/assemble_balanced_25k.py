"""Assemble a zero-duplication 25,000-per-class (150,000 total) balanced dataset CSV.

Combines:
- Clean reconstructed base data (data/cyberbullying_reconstructed.csv)
- Cached external datasets (data/external_cache/*.csv)
- Diverse synthetic age-bullying data for the remaining age shortage
"""
import collections
import csv
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.generate_synthetic_age import generate_synthetic_age, normalize_for_dedup

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECONSTRUCTED_PATH = os.path.join(BASE_DIR, "data", "cyberbullying_reconstructed.csv")
CACHE_DIR = os.path.join(BASE_DIR, "data", "external_cache")
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "cyberbullying_balanced_25k.csv")

TARGET_PER_CLASS = 25000
SEED = 42


def load_cache_csv(filename: str) -> list[tuple[str, str]]:
    path = os.path.join(CACHE_DIR, filename)
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                rows.append((row["Text"], row["source"]))
    return rows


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

    # 2. Add cached external real data
    ext_map = {
        "other_cyberbullying": "ext_other_cyberbullying.csv",
        "religion": "ext_religion.csv",
        "age": "ext_age_real.csv",
    }
    for cls, fname in ext_map.items():
        for txt, src in load_cache_csv(fname):
            norm = normalize_for_dedup(txt)
            if len(norm.split()) >= 3 and norm not in seen_norms:
                seen_norms.add(norm)
                pools[cls].append((txt, src))

    # 3. Fill remaining age gap with diverse synthetic age cyberbullying
    age_needed = max(0, TARGET_PER_CLASS - len(pools["age"]))
    if age_needed > 0:
        syn_rows = generate_synthetic_age(age_needed, seen_norms, seed=SEED)
        pools["age"].extend(syn_rows)

    # 4. Sample exact TARGET_PER_CLASS unique rows per category
    final_rows = []
    print(f"Building zero-duplication balanced dataset ({TARGET_PER_CLASS:,} per class):")
    for cls in sorted(pools):
        items = pools[cls]
        avail = len(items)
        if avail < TARGET_PER_CLASS:
            raise RuntimeError(f"Class '{cls}' only has {avail:,} unique rows (< {TARGET_PER_CLASS:,}).")
        selected = rng.sample(items, TARGET_PER_CLASS)
        src_breakdown = collections.Counter(src for _, src in selected)
        oh_label = 0 if cls == "not_cyberbullying" else 1
        for txt, _ in selected:
            final_rows.append((txt, cls, oh_label))
        print(f"  {cls:<22} selected={len(selected):>6,} / {avail:>6,} unique | sources={dict(src_breakdown)}")

    rng.shuffle(final_rows)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "id", "Text", "Annotation", "oh_label"])
        for idx, (txt, cls, oh) in enumerate(final_rows):
            writer.writerow([idx, idx, txt, cls, oh])

    # Verify zero duplicate normalized texts in output
    out_norms = {normalize_for_dedup(r[0]) for r in final_rows}
    print(f"\nTotal rows written: {len(final_rows):,}")
    print(f"Unique normalized texts in output: {len(out_norms):,} (duplicates={len(final_rows) - len(out_norms)})")
    print(f"Saved -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
