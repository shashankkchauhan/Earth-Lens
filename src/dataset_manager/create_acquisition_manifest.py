from pathlib import Path
import pandas as pd

INPUT = Path("data/metadata/selected_patches.csv")
OUTPUT = Path("data/metadata/acquisition_manifest.csv")


def create_manifest():
    df = pd.read_csv(INPUT)
    required = ["patch_id", "s2v1_name", "country", "labels", "split"]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if df["patch_id"].duplicated().any():
        raise ValueError("Duplicate patch IDs found.")
    if df["s2v1_name"].isna().any():
        raise ValueError("Missing Sentinel-2 identifiers.")

    manifest = df[required].copy()
    manifest["download_status"] = "pending"
    manifest["local_path"] = ""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(OUTPUT, index=False)

    print("\nEARTHLENS ACQUISITION MANIFEST")
    print("=" * 45)
    print("Total patches:", len(manifest))
    print("Unique patch IDs:", manifest.patch_id.nunique())
    print("Unique S2 identifiers:", manifest.s2v1_name.nunique())
    print("\nSample records:")
    print(manifest.head().to_string(index=False))
    print("\nSaved:", OUTPUT)


if __name__ == "__main__":
    create_manifest()
