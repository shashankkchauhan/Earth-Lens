from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

ROOT = Path("data/raw/sentinel2")
OUTPUT_DIR = Path("data/processed/multispectral")
BAND_NAMES = [
    "B01", "B02", "B03", "B04", "B05", "B06",
    "B07", "B08", "B8A", "B09", "B11", "B12",
]


def create_stack(patch_dir: Path):
    reference_path = patch_dir / "B02.tif"
    if not reference_path.is_file():
        raise FileNotFoundError(f"Missing reference band: {reference_path}")

    with rasterio.open(reference_path) as ref:
        profile = ref.profile.copy()
        height, width = ref.height, ref.width
        transform, crs = ref.transform, ref.crs

    stack = np.zeros((len(BAND_NAMES), height, width), dtype=np.float32)
    for index, band in enumerate(BAND_NAMES):
        source_path = patch_dir / f"{band}.tif"
        if not source_path.is_file():
            raise FileNotFoundError(f"Missing source band: {source_path}")
        with rasterio.open(source_path) as src:
            reproject(
                source=rasterio.band(src, 1),
                destination=stack[index],
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=crs,
                resampling=Resampling.bilinear,
            )
        print("Processed", band)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{patch_dir.name}_12band.tif"
    profile.update(
        driver="GTiff",
        height=height,
        width=width,
        count=len(BAND_NAMES),
        dtype="float32",
        transform=transform,
        crs=crs,
        compress="deflate",
    )
    with rasterio.open(output_path, "w", **profile) as dst:
        for index, band in enumerate(BAND_NAMES):
            dst.write(stack[index], index + 1)
            dst.set_band_description(index + 1, band)

    print("\nMULTISPECTRAL STACK CREATED")
    print("Output:", output_path)
    print("Dimensions:", stack.shape)
    print("Data type:", stack.dtype)
    print("CRS:", crs)


def main():
    if not ROOT.exists():
        raise FileNotFoundError(f"Sentinel-2 data directory not found: {ROOT}")
    patch_dirs = sorted(p for p in ROOT.iterdir() if p.is_dir())
    if not patch_dirs:
        raise RuntimeError("No satellite patch found.")
    for patch_dir in patch_dirs:
        create_stack(patch_dir)


if __name__ == "__main__":
    main()
