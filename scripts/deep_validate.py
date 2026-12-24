from pathlib import Path
import numpy as np
import rasterio

ROOT = Path("data/raw/sentinel2")


def deep_validate():
    if not ROOT.exists():
        raise FileNotFoundError(f"Sentinel-2 data directory not found: {ROOT}")
    for tif in sorted(ROOT.rglob("*.tif")):
        try:
            with rasterio.open(tif) as src:
                data = src.read(1)
                print(f"\n{tif.name}")
                print("  Shape:", data.shape)
                print("  Dtype:", data.dtype)
                print("  Min:", data.min())
                print("  Max:", data.max())
                print("  Valid pixels:", np.count_nonzero(data))
                print("  CRS:", src.crs)
        except Exception as exc:
            print(f"{tif.name}: FAILED - {exc}")


if __name__ == "__main__":
    deep_validate()
