from pathlib import Path
from collections import Counter
import json

import numpy as np
import pandas as pd

METADATA_PATH = Path("data/raw/bigearthnet/metadata/metadata.parquet")
OUTPUT_PATH = Path("data/metadata/selected_patches.csv")
TARGET_PATCHES = 100
MAX_PER_COUNTRY = 15


def parse_labels(value):
    if isinstance(value, (list, tuple, np.ndarray)):
        return [str(x) for x in value]
    return []


def select_patches():
    print("\nEARTHLENS PATCH SELECTION V2")
    print("=" * 55)
    df = pd.read_parquet(METADATA_PATH)

    required = {
        "patch_id", "labels", "split", "country",
        "contains_seasonal_snow", "contains_cloud_or_shadow",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Metadata missing columns: {sorted(missing)}")

    clean = df[
        (df["split"] == "train")
        & (~df["contains_seasonal_snow"])
        & (~df["contains_cloud_or_shadow"])
    ].copy()
    clean["labels"] = clean["labels"].apply(parse_labels)
    clean = clean[clean["labels"].apply(len) > 0].copy()

    print("Total metadata:", len(df))
    print("Clean training candidates:", len(clean))
    if clean.empty:
        raise RuntimeError("No eligible training records found.")

    label_frequency = Counter(
        label for labels in clean["labels"] for label in labels
    )
    remaining = clean.to_dict("records")
    selected, selected_labels = [], set()
    country_counts = Counter()
    max_per_country = MAX_PER_COUNTRY

    while remaining and len(selected) < TARGET_PATCHES:
        best_index, best_score = None, -1
        for i, record in enumerate(remaining):
            country = record["country"]
            if country_counts[country] >= max_per_country:
                continue
            new_labels = set(record["labels"]) - selected_labels
            score = sum(
                1 / label_frequency[label]
                for label in new_labels
                if label_frequency[label] > 0
            )
            if score > best_score:
                best_score, best_index = score, i

        if best_index is None:
            max_per_country += 5
            print("Country limit increased to:", max_per_country)
            continue

        chosen = remaining.pop(best_index)
        selected.append(chosen)
        selected_labels.update(chosen["labels"])
        country_counts[chosen["country"]] += 1

    result = pd.DataFrame(selected)
    result["labels"] = result["labels"].apply(json.dumps)
    result["download_status"] = "not_downloaded"
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_PATH, index=False)

    print("\nSelected patches:", len(result))
    print("Unique patch IDs:", result["patch_id"].nunique())
    print("\nCountry distribution:")
    print(result["country"].value_counts())
    print("\nUnique land-cover categories:", len(selected_labels))
    print("Saved:", OUTPUT_PATH)


if __name__ == "__main__":
    select_patches()
