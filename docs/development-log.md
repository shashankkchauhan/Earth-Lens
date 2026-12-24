# EarthLens Development Log

This log records work evidenced by the project files and prior inspection. It separates completed work from pending implementation.

## 1. Project direction

EarthLens was defined as an offline AI-powered satellite imagery search project. The target interaction is natural-language search over satellite image patches, with a proposed pipeline based on geospatial preprocessing, a pretrained vision-language model, embeddings, and vector similarity search.

## 2. Dataset research and metadata

BigEarthNet-S2 was selected as the initial dataset direction. Other datasets investigated include EuroSAT, Sentinel-1, OSCD, and LEVIR-CD.

The inspected `metadata.parquet` contained 480,038 records and eight columns:
`patch_id`, `labels`, `split`, `country`, `s1_name`, `s2v1_name`, `contains_seasonal_snow`, and `contains_cloud_or_shadow`.

Recorded split distribution:
- Train: 237,871
- Validation: 122,342
- Test: 119,825

The selection script filters training records with both quality flags false and uses a greedy label-coverage score while limiting the number of patches per country. The project snapshot contains 100 selected patches.

The project contains acquisition and product manifests and an archive lookup with 1,200 expected band paths (100 patches × 12 bands).

A quality-metadata investigation found 69,450 records in the additional quality file and zero common patch IDs in the comparison against the main metadata. This remains an unresolved join issue; do not assume those quality records were merged successfully.

## 3. Archive acquisition and selective extraction

The Zenodo archive investigation recorded approximately 63.25 GB compressed content length and approximately 102.4 GB reported uncompressed frame size. The local storage constraint was approximately 30 GB.

An earlier streaming download attempt failed with an incomplete-read error and did not save the full compressed archive locally.

The project contains `scripts/remote_selective_extract.py`, which:
- reads the selected patch list and archive lookup;
- chooses a small pilot set or attempts all selected training patches;
- streams the Zstandard-compressed TAR from Zenodo;
- writes only matching TIFF members;
- uses temporary `.part` files before replacing final outputs;
- enforces a configurable `data/` size ceiling; and
- writes an extraction report.

The uploaded snapshot contains 12 original band TIFFs for one pilot patch. The complete 100-patch extraction should not be claimed as finished based on this snapshot.

## 4. GeoTIFF validation and multispectral stack

Validation scripts inspect file readability, dimensions, data type, CRS, resolution, bounds, and transform.

Recorded source examples:
- B01: 20 × 20 pixels at 60 m.
- B02: 120 × 120 pixels at 10 m.
- Inspected source CRS: EPSG:32633.

The uploaded project contains a derived 12-band float32 GeoTIFF. Its inspected properties are:
- 12 bands;
- 120 × 120 pixels;
- 10 m resolution;
- EPSG:32633;
- band descriptions in the order B01, B02, B03, B04, B05, B06, B07, B08, B8A, B09, B11, B12.

The stacking script reprojects each source band to the B02 reference grid using bilinear resampling. The original single-band TIFFs remain separately stored. Further validation of nodata handling, scaling, and per-band alignment is still required before model use.

## 5. Development environment

The project was developed on Windows using VS Code and a Python virtual environment. The uploaded archive included a local `.venv`; it is intentionally excluded from GitHub. Dependencies should be installed from the repository's requirements file instead.

## 6. Model and retrieval plan

GeoRSCLIP was identified as the first pretrained model candidate. RemoteCLIP was also considered. FAISS was identified as a candidate vector search engine.

At the time of this log, model integration, embedding generation, FAISS indexing, and end-to-end text-to-image retrieval were not present in the uploaded source tree.

## 7. Next milestones

1. Reconcile local extracted patch files with acquisition manifests and extraction reports.
2. Add tests for metadata selection and archive lookup generation.
3. Improve multispectral stack validation, including nodata and reflectance scaling.
4. Define model input requirements and integrate GeoRSCLIP.
5. Generate and validate image/text embeddings.
6. Build and test a FAISS index.
7. Implement text-query retrieval and evaluation.
8. Add an application interface after the ML pipeline is stable.
