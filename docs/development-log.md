# EarthLens Development Log

This log records work completed so far and separates it from future plans.

## 1. Project direction

EarthLens was defined as an offline AI-powered satellite imagery search project. The target interaction is natural-language search over satellite image patches, with a proposed pipeline based on geospatial preprocessing, a pretrained vision-language model, embeddings, and vector similarity search.

## 2. Dataset research

BigEarthNet-S2 was selected as the initial dataset direction. Other datasets investigated include EuroSAT, Sentinel-1, OSCD, and LEVIR-CD.

## 3. Metadata inspection

The inspected BigEarthNet-S2 metadata file, `metadata.parquet`, had:
- 480,038 records
- 8 columns: `patch_id`, `labels`, `split`, `country`, `s1_name`, `s2v1_name`, `contains_seasonal_snow`, and `contains_cloud_or_shadow`

Recorded split distribution:
- Train: 237,871
- Validation: 122,342
- Test: 119,825

An initial selection of 100 patches was made. A patch acquisition manifest was also prepared with product ID, patch count, countries, split, expected band files, and acquisition status.

A quality-metadata investigation found 69,450 quality records and zero common patch IDs in the comparison performed against the main metadata records. This mismatch remains an unresolved data-integration issue; the quality flags should not be assumed to have been joined to the main metadata.

## 4. Acquisition investigation

The Zenodo archive investigation recorded an HTTP content length of approximately 63.25 GB and a reported uncompressed frame size of approximately 102.4 GB. The local storage constraint was approximately 30 GB.

An earlier streaming attempt failed with an incomplete-read error and did not save the compressed archive locally. The project subsequently proceeded with archive acquisition and selective extraction work.

The intended selection budget was approximately 5 GB, with balanced patch selection and all spectral bands. The exact final extracted size and complete acquisition status should be verified before being reported as complete.

## 5. GeoTIFF inspection

Extracted Sentinel-2 TIFF files were inspected using Python geospatial tooling. The checks included dimensions, data type, CRS, spatial resolution, bounds, and affine transform.

Recorded examples:
- B01: 20 × 20 pixels, 60 m resolution.
- B02: 120 × 120 pixels, 10 m resolution.
- CRS in the inspected examples: EPSG:32633.

The original 12 TIFF band files are to be preserved. Any resampling or preprocessing should write derived outputs separately rather than overwrite the source rasters.

## 6. Development environment

Work so far has used Windows, VS Code, Python, and a project virtual environment (`.venv`). Rasterio and Pandas were used in the data inspection and metadata workflows.

## 7. Model and retrieval plan

GeoRSCLIP was identified as the intended first pretrained model to investigate for the image/text representation stage. RemoteCLIP was also considered. FAISS was identified as a candidate for vector similarity search.

At the time this log was created, model integration, embedding generation, FAISS indexing, and end-to-end text-to-image retrieval were still pending.

## 8. Next milestones

1. Verify the selected patch files and manifest against the local extracted data.
2. Add reproducible dataset validation scripts.
3. Implement preprocessing while preserving original TIFFs.
4. Load and test the chosen pretrained geospatial vision-language model.
5. Generate and validate image embeddings.
6. Build and test a FAISS index.
7. Implement text-query retrieval and evaluation.
8. Add application/backend components after the ML pipeline is stable.
