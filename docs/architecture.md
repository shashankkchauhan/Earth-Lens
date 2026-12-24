# EarthLens Architecture

## Goal

Build an offline semantic retrieval system for satellite image patches using natural-language queries.

## Proposed components

### 1. Dataset layer
- BigEarthNet-S2 patch metadata and Sentinel-2 raster assets.
- Local dataset manifest and validation.
- Keep original spectral-band TIFFs immutable.

### 2. Preprocessing layer
- Read geospatial raster bands.
- Validate CRS, dimensions, resolution, and nodata.
- Define a documented band selection and resampling strategy.
- Write derived tensors or image products separately from source TIFFs.

### 3. Model layer
- Evaluate pretrained GeoRSCLIP as the first candidate.
- Compare with RemoteCLIP if needed.
- Confirm model input requirements before implementing transforms.

### 4. Embedding layer
- Generate normalized image embeddings.
- Encode natural-language queries in the compatible text embedding space.
- Store metadata alongside embeddings so results can be traced to source patches.

### 5. Retrieval layer
- Build a FAISS index over image embeddings.
- Retrieve top-k nearest image vectors for a text query.
- Return patch identifiers and associated metadata.

### 6. Application layer
- Provide a query interface and display retrieved patches with metadata.
- Keep application functionality separate from model and retrieval logic.

## Current status

Dataset metadata inspection, patch selection, acquisition planning, and initial GeoTIFF validation have been performed. The model, embedding, retrieval, and application layers are proposed and not yet implemented.

## Design constraints

- Preserve original source TIFF files.
- Avoid committing large datasets, archives, and model weights to Git.
- Record preprocessing parameters and model versions for reproducibility.
- Validate each stage independently before connecting the complete pipeline.
