"""Reconstruct a clean, deduplicated, conflict-free labeled cyberbullying dataset.

Combines the clean portions of the 4 raw CSV datasets into the standardized
cb_multi_labeled_balanced schema: (index, id, Text, Annotation, oh_label).

Key fixes over the raw combined datasets:
1. Excludes noisy casual profanity (`offensive_language` from labeled_data.csv)
   and mixed racial/homophobic `hate_speech` rows that collide with racism/gender.
2. Normalizes text (lowercase, strip URLs/@mentions/rt/punctuation/numbers) to
   detect near-duplicate retweets and drop empty/non-lexical tweets (< 2 words).
3. Drops every normalized text that appears with conflicting labels across or
   within files (such as `not_cyberbullying` vs `other_cyberbullying` and
   `ethnicity_racism` vs `religion`).
4. Deduplicates remaining rows so train/test splits have zero leakage.
"""
import argparse
import collections
import csv
import html
import os
import random
import re
import string

DEFAULT_INPUT_DIR = r"C:\Users\KAVIN\Downloads\new model"
DEFAULT_OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "cyberbullying_reconstructed.csv",
)

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@\w+")
RT_RE = re.compile(r"\brt\b")
NUMBER_RE = re.compile(r"\d+")
PUNCT_TABLE = str.maketrans("", "", string.punctuation)

LABEL_MAP = {
    "not_cyberbullying": "not_cyberbullying",
    "neither": "not_cyberbullying",
    "none": "not_cyberbullying",
    "sexism": "gender_sexism",
    "gender/sexual": "gender_sexism",
    "gender": "gender_sexism",
    "gender_sexism": "gender_sexism",
    "racism": "ethnicity_racism",
    "ethnicity/race": "ethnicity_racism",
    "ethnicity": "ethnicity_racism",
    "ethnicity_racism": "ethnicity_racism",
    "religion": "religion",
    "age": "age",
    "other_cyberbullying": "other_cyberbullying",
}

SOURCE_FILES = [
    "cb_multi_labeled_balanced.csv",
    "cyberbullying_tweets.csv",
    "twitter_parsed_dataset.csv",
    "labeled_data.csv",
]


def normalize_for_dedup(text: str) -> str:
    """Normalize text for duplicate/conflict detection."""
    t = html.unescape(str(text)).lower()
    t = URL_RE.sub(" ", t)
    t = MENTION_RE.sub(" ", t)
    t = RT_RE.sub(" ", t)
    t = t.translate(PUNCT_TABLE)
    t = NUMBER_RE.sub(" ", t)
    return " ".join(t.split())


def reconstruct_dataset(
    input_dir: str,
    output_path: str,
    include_hate_speech: bool = False,
    balance_per_class: int | None = None,
    seed: int = 42,
) -> None:
    label_map = dict(LABEL_MAP)
    if include_hate_speech:
        label_map["hate_speech"] = "other_cyberbullying"

    by_norm_labels: dict[str, set[str]] = collections.defaultdict(set)
    first_example: dict[str, tuple[str, str]] = {}
    stats = collections.Counter()

    for filename in SOURCE_FILES:
        path = os.path.join(input_dir, filename)
        if not os.path.exists(path):
            print(f"[WARN] Missing source file: {path}")
            continue

        file_rows = 0
        file_kept = 0
        with open(path, encoding="utf-8", errors="ignore", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                file_rows += 1
                raw_text = html.unescape((row.get("Text") or "").strip())
                raw_ann = (row.get("Annotation") or "").strip()

                if not raw_text or raw_ann not in label_map:
                    stats["skipped_unmapped_or_empty"] += 1
                    continue

                norm = normalize_for_dedup(raw_text)
                if len(norm.split()) < 2:
                    stats["skipped_too_short"] += 1
                    continue

                canon_label = label_map[raw_ann]
                by_norm_labels[norm].add(canon_label)
                if norm not in first_example:
                    first_example[norm] = (raw_text, canon_label)
                file_kept += 1

        stats["total_raw_rows"] += file_rows
        print(f"Read {filename:<32} raw={file_rows:>6}  eligible={file_kept:>6}")

    clean_rows = []
    class_counts = collections.Counter()
    conflict_pairs = collections.Counter()

    for norm, labels in by_norm_labels.items():
        if len(labels) > 1:
            conflict_pairs[tuple(sorted(labels))] += 1
            stats["dropped_conflicts"] += 1
            continue

        raw_text, canon_label = first_example[norm]
        oh_label = 0 if canon_label == "not_cyberbullying" else 1
        clean_rows.append((raw_text, canon_label, oh_label))
        class_counts[canon_label] += 1

    by_class: dict[str, list[tuple[str, str, int]]] = collections.defaultdict(list)
    for row in clean_rows:
        by_class[row[1]].append(row)

    output_rows = clean_rows
    if balance_per_class is not None:
        rng = random.Random(seed)
        balanced_rows = []
        print(f"\nBalancing every class to {balance_per_class:,} rows (seed={seed}):")
        for cls_name in sorted(by_class):
            cls_rows = list(by_class[cls_name])
            unique_n = len(cls_rows)
            if unique_n >= balance_per_class:
                selected = rng.sample(cls_rows, balance_per_class)
                mode = f"downsampled from {unique_n:,} unique"
            else:
                # Tile shuffled full passes evenly before sampling remainder
                selected = []
                while len(selected) + unique_n <= balance_per_class:
                    shuffled = list(cls_rows)
                    rng.shuffle(shuffled)
                    selected.extend(shuffled)
                rem = balance_per_class - len(selected)
                if rem > 0:
                    selected.extend(rng.sample(cls_rows, rem))
                mode = f"oversampled from {unique_n:,} unique (+{balance_per_class - unique_n:,})"
            balanced_rows.extend(selected)
            print(f"  {cls_name:<22} -> {len(selected):>7,} ({mode})")
        rng.shuffle(balanced_rows)
        output_rows = balanced_rows
        class_counts = collections.Counter(r[1] for r in output_rows)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "id", "Text", "Annotation", "oh_label"])
        for idx, (raw_text, canon_label, oh_label) in enumerate(output_rows):
            writer.writerow([idx, idx, raw_text, canon_label, oh_label])

    total_written = len(output_rows)
    clean_binary_0 = class_counts["not_cyberbullying"]
    clean_binary_1 = total_written - clean_binary_0

    print("\n--- Reconstruction Summary ---")
    print(f"Total raw rows read        : {stats['total_raw_rows']:,}")
    print(f"Skipped (unmapped/empty)   : {stats['skipped_unmapped_or_empty']:,}")
    print(f"Skipped (< 2 words)        : {stats['skipped_too_short']:,}")
    print(f"Dropped label conflicts    : {stats['dropped_conflicts']:,}")
    print(f"Unique clean rows pool     : {len(clean_rows):,}")
    print(f"Final rows written         : {total_written:,}")
    print(f"Binary balance             : clean(0)={clean_binary_0:,} ({clean_binary_0/total_written:.1%}) | bullying(1)={clean_binary_1:,} ({clean_binary_1/total_written:.1%})")
    print("\nFinal class distribution:")
    for cls_name, count in class_counts.most_common():
        print(f"  {cls_name:<22} {count:>7,} ({count/total_written:.1%})")

    print("\nTop conflict pairs removed:")
    for pair, count in conflict_pairs.most_common(6):
        print(f"  {pair}: {count:,}")
    print(f"\nSaved dataset -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reconstruct clean cyberbullying dataset.")
    parser.add_argument("--input-dir", default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output", default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--include-hate-speech", action="store_true")
    parser.add_argument("--balance-per-class", type=int, default=None)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    reconstruct_dataset(
        args.input_dir,
        args.output,
        include_hate_speech=args.include_hate_speech,
        balance_per_class=args.balance_per_class,
        seed=args.seed,
    )
