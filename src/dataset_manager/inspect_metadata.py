from pathlib import Path
import pandas as pd

METADATA_DIR = Path("data/raw/bigearthnet/metadata")
FILES = [
    "metadata.parquet",
    "metadata_for_patches_with_snow_cloud_or_shadow.parquet",
]


def inspect_metadata():
    for filename in FILES:
        file_path = METADATA_DIR / filename
        print("\n" + "=" * 60)
        print("FILE:", filename)
        print("=" * 60)
        if not file_path.exists():
            print("File not found:", file_path)
            continue
        df = pd.read_parquet(file_path)
        print("\nShape:", df.shape)
        print("\nColumns:")
        for column in df.columns:
            print("-", column)
        print("\nData types:")
        print(df.dtypes)
        print("\nFirst 5 records:")
        print(df.head().to_string())
        print("\nMissing values:")
        print(df.isnull().sum())


if __name__ == "__main__":
    inspect_metadata()
