from pathlib import Path
import pandas as pd

BASE = Path("data/raw/bigearthnet/metadata")
MAIN_PATH = BASE / "metadata.parquet"
QUALITY_PATH = BASE / "metadata_for_patches_with_snow_cloud_or_shadow.parquet"


def investigate_quality_metadata():
    main = pd.read_parquet(MAIN_PATH)
    quality = pd.read_parquet(QUALITY_PATH)

    print("\nQUALITY METADATA INVESTIGATION")
    print("=" * 55)
    flag_columns = ["contains_seasonal_snow", "contains_cloud_or_shadow"]
    print("\nMain metadata flags:")
    print(main[flag_columns].value_counts(dropna=False))
    print("\nAdditional metadata flags:")
    print(quality[flag_columns].value_counts(dropna=False))

    main_ids = set(main["patch_id"])
    quality_ids = set(quality["patch_id"])
    overlap = main_ids.intersection(quality_ids)

    print("\nPATCH ID COMPARISON")
    print("Main records:", len(main_ids))
    print("Quality records:", len(quality_ids))
    print("Common patch IDs:", len(overlap))
    print("Quality IDs missing from main:", len(quality_ids - main_ids))

    print("\nDUPLICATE CHECK")
    print("Main duplicates:", main["patch_id"].duplicated().sum())
    print("Quality duplicates:", quality["patch_id"].duplicated().sum())

    clean = main[~main["patch_id"].isin(quality_ids)]
    print("\nCLEAN CANDIDATES")
    print("Records remaining:", len(clean))
    print("\nRemaining split distribution:")
    print(clean["split"].value_counts())


if __name__ == "__main__":
    investigate_quality_metadata()
