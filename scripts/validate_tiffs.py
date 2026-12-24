from pathlib import Path
import rasterio

ROOT = Path("data/raw/sentinel2")


def validate_tiffs():
    if not ROOT.exists():
        raise FileNotFoundError(f"Sentinel-2 data directory not found: {ROOT}")
    for tif in sorted(ROOT.rglob("*.tif")):
        try:
            with rasterio.open(tif) as src:
                print(f"{tif.name}: VALID")
                print(f"  Dimensions: {src.width} x {src.height}")
                print(f"  Data type: {src.dtypes}")
        except Exception as exc:
            print(f"{tif.name}: INVALID - {exc}")


if __name__ == "__main__":
    validate_tiffs()
