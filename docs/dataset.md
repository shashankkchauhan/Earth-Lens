# Dataset Management

## Initial dataset

EarthLens currently uses BigEarthNet-S2 as its initial dataset direction. The main metadata parquet is expected at:

`data/raw/bigearthnet/metadata/metadata.parquet`

The additional quality metadata file, when available, is expected at:

`data/raw/bigearthnet/metadata/metadata_for_patches_with_snow_cloud_or_shadow.parquet`

These parquet files are local assets and are intentionally excluded from Git.

## Rebuild metadata outputs

Run commands from the repository root after installing requirements and placing the metadata parquet in the expected location.

```bash
python -m src.dataset_manager.inspect_metadata
python -m src.dataset_manager.check_quality_metadata
python -m src.dataset_manager.select_patches
python -m src.dataset_manager.create_acquisition_manifest
python -m src.dataset_manager.create_product_manifest
python -m src.dataset_manager.build_archive_lookup
```

The patch-selection utility currently targets 100 training patches and uses a greedy label-coverage score. It initially limits each country to 15 selections and relaxes that limit in increments of five if necessary.

Expected generated metadata:
- `selected_patches.csv`
- `acquisition_manifest.csv`
- `product_manifest.csv`
- `archive_lookup.csv`

The archive lookup contains one expected archive path for each selected patch and each of the 12 Sentinel-2 bands.

## Selective extraction

The extraction utility requires `selected_patches.csv` and `archive_lookup.csv`.

Pilot extraction:

```bash
python scripts/remote_selective_extract.py --pilot-size 5 --limit-gib 4.5
```

Attempt all selected training patches:

```bash
python scripts/remote_selective_extract.py --all --limit-gib 4.5
```

Important: the compressed TAR is streamed and processed sequentially. Selecting a small number of patches limits local output size, but it does not guarantee a proportionally small network transfer. Do not run a large extraction without checking disk space and network availability.

The script writes extracted TIFFs under `data/raw/sentinel2/`, a pilot list under `data/metadata/`, and a report named `remote_extraction_report.csv`.

## Raster validation and stacking

```bash
python scripts/validate_tiffs.py
python scripts/deep_validate.py
python scripts/validate_geospatial.py
python scripts/preview_patch.py
python scripts/create_multispectral_stack.py
```

The current stack utility aligns all 12 bands to the B02 reference grid using bilinear resampling. The output is written under `data/processed/multispectral/`. Original single-band TIFFs are not overwritten.

Before using the stack as model input, further work is required to establish nodata handling, reflectance scaling, band normalization, and the target model's exact input contract.
