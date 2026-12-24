from pathlib import Path
import pandas as pd

MANIFEST_PATH = Path("data/metadata/acquisition_manifest.csv")
OUTPUT = Path("data/metadata/archive_lookup.csv")
BANDS = [
    "B01", "B02", "B03", "B04", "B05", "B06",
    "B07", "B08", "B09", "B11", "B12", "B8A",
]


def build_archive_lookup():
    df = pd.read_csv(MANIFEST_PATH)
    records = []
    for patch_id in df["patch_id"].astype(str):
        parts = patch_id.rsplit("_", 2)
        if len(parts) != 3:
            raise ValueError(f"Invalid patch ID: {patch_id}")
        product_id = parts[0]
        patch_dir = f"BigEarthNet-S2/{product_id}/{patch_id}"
        for band in BANDS:
            records.append({
                "patch_id": patch_id,
                "product_id": product_id,
                "band": band,
                "archive_path": f"{patch_dir}/{patch_id}_{band}.tif",
            })
    lookup = pd.DataFrame(records)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    lookup.to_csv(OUTPUT, index=False)
    print("Selected patches:", df["patch_id"].nunique())
    print("Expected band files:", len(lookup))
    print("Unique products:", df["patch_id"].apply(
        lambda x: x.rsplit("_", 2)[0]
    ).nunique())
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    build_archive_lookup()
