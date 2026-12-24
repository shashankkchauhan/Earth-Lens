from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import rasterio

ROOT = Path("data/raw/sentinel2")
BANDS = ["B04", "B03", "B02"]


def preview_patch():
    patch_dirs = sorted(p for p in ROOT.iterdir() if p.is_dir())
    if not patch_dirs:
        raise RuntimeError(f"No satellite patch found in {ROOT}")
    patch_dir = patch_dirs[0]

    channels = []
    for band in BANDS:
        with rasterio.open(patch_dir / f"{band}.tif") as src:
            channels.append(src.read(1).astype(np.float32))
    rgb = np.stack(channels, axis=-1)

    display = np.zeros_like(rgb)
    for i in range(3):
        low, high = np.percentile(rgb[:, :, i], [2, 98])
        if high > low:
            display[:, :, i] = np.clip((rgb[:, :, i] - low) / (high - low), 0, 1)

    output = Path("outputs") / f"{patch_dir.name}_rgb.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(7, 7))
    plt.imshow(display)
    plt.title(f"EarthLens - {patch_dir.name}")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(output, dpi=150)
    plt.close()
    print("Saved:", output)


if __name__ == "__main__":
    preview_patch()
