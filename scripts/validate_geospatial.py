from pathlib import Path
import rasterio

ROOT = Path("data/raw/sentinel2")


def validate_geospatial():
    if not ROOT.exists():
        raise FileNotFoundError(f"Sentinel-2 data directory not found: {ROOT}")
    patch_dirs = sorted(p for p in ROOT.iterdir() if p.is_dir())
    if not patch_dirs:
        raise RuntimeError(f"No patch directories found in {ROOT}")

    for patch_dir in patch_dirs:
        for tif in sorted(patch_dir.glob("*.tif")):
            with rasterio.open(tif) as src:
                print(f"\n--- {tif.name} ---")
                print("CRS:", src.crs)
                print("Dimensions:", src.width, "x", src.height)
                print("Resolution:", src.res)
                print("Bounds:", src.bounds)
                print("Transform:", src.transform)


if __name__ == "__main__":
    validate_geospatial()
