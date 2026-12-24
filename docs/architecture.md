# EarthLens Architecture

## Goal

Build an offline semantic retrieval system for satellite image patches using natural-language queries.

## Current data layer

- BigEarthNet-S2 metadata inspection and patch selection utilities.
- Acquisition manifest, product manifest, and archive lookup generation.
- Streaming selective extraction utility for Sentinel-2 TIFF members.
- Local original TIFFs and a derived multispectral stack.

The actual imagery and parquet source metadata are local data assets and are not committed to Git.

## Proposed processing and retrieval layers

### 1. Preprocessing
- Read geospatial raster bands.
- Validate CRS, dimensions, resolution, nodata, and data ranges.
- Define a documented band selection and resampling strategy.
- Keep original TIFFs immutable and write derived products separately.

### 2. Model
- Evaluate pretrained GeoRSCLIP as the first candidate.
- Compare with RemoteCLIP if required.
- Confirm model input requirements before implementing transforms.

### 3. Embeddings
- Generate normalized image embeddings.
- Encode natural-language queries in the compatible text embedding space.
- Store patch identifiers and metadata alongside embeddings.

### 4. Retrieval
- Build a FAISS index over image embeddings.
- Retrieve top-k nearest image vectors for a text query.
- Return patch identifiers and associated metadata.

### 5. Application
- Provide a query interface and display retrieved patches with metadata.
- Keep application logic separate from model and retrieval logic.

## Current status

Dataset metadata inspection, patch selection, manifest generation, archive lookup generation, selective extraction tooling, initial GeoTIFF validation, and one 12-band stack are present. The model, embedding, retrieval, and application layers remain proposed work.

## Design constraints

- Preserve original source TIFF files.
- Avoid committing large datasets, archives, and model weights.
- Record preprocessing parameters and model versions for reproducibility.
- Validate each stage independently before connecting the full pipeline.
