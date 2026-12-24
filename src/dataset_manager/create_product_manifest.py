from pathlib import Path
import pandas as pd

MANIFEST_PATH = Path("data/metadata/acquisition_manifest.csv")
OUTPUT = Path("data/metadata/product_manifest.csv")


def create_product_manifest():
    df = pd.read_csv(MANIFEST_PATH)
    df["product_id"] = df["patch_id"].apply(lambda x: x.rsplit("_", 2)[0])
    products = (
        df.groupby("product_id")
        .agg(
            patch_count=("patch_id", "count"),
            countries=("country", lambda x: ", ".join(sorted(set(x)))),
            split=("split", "first"),
        )
        .reset_index()
    )
    products["expected_band_files"] = products["patch_count"] * 12
    products["acquisition_status"] = "pending"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    products.to_csv(OUTPUT, index=False)
    print(products.to_string(index=False))
    print("\nUnique products:", len(products))
    print("Selected patches:", products["patch_count"].sum())
    print("Expected TIFF files:", products["expected_band_files"].sum())
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    create_product_manifest()
