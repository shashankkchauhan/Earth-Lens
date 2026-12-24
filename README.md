# EarthLens

**Offline AI-powered semantic search for satellite imagery.**

EarthLens is an academic research and development project exploring natural-language search over Earth-observation imagery. The intended system combines geospatial data processing, pretrained vision-language models, image embeddings, and vector similarity search to retrieve satellite image patches relevant to a user's text description.

## Project objective

Traditional satellite imagery exploration often involves manually browsing datasets, inspecting metadata, or relying on predefined labels. EarthLens aims to let users describe the imagery they want in natural language and retrieve semantically relevant satellite image patches.

Example queries:
- Find dense forest areas.
- Show agricultural regions.
- Find urban settlements near water.

These are target use cases; the end-to-end semantic retrieval pipeline is not yet implemented.

## Proposed workflow

1. Acquire and organize satellite imagery.
2. Inspect and preprocess geospatial raster data.
3. Integrate a pretrained geospatial vision-language model.
4. Generate image and text embeddings.
5. Build a vector similarity index using FAISS.
6. Retrieve and present relevant satellite image patches.

## Dataset direction

The initial dataset is **BigEarthNet-S2**, based on Sentinel-2 multispectral imagery.

Other datasets investigated during project research include:
- EuroSAT
- Sentinel-1
- OSCD
- LEVIR-CD

## Model and retrieval research

- **GeoRSCLIP:** candidate primary pretrained geospatial vision-language model.
- **RemoteCLIP:** alternative remote-sensing vision-language model.
- **FAISS:** planned vector similarity-search library.

These are research and implementation targets, not yet claimed as integrated components.

## Progress to date

### Completed
- Investigated BigEarthNet-S2 metadata and dataset splits.
- Selected an initial set of 100 patches.
- Created a patch acquisition manifest.
- Investigated archive acquisition and selective extraction.
- Inspected extracted Sentinel-2 GeoTIFF files.
- Validated raster dimensions, CRS, spatial resolution, bounds, and data types for inspected files.
- Established the requirement to preserve the original 12 spectral-band TIFF files.

### In progress
- Dataset acquisition and organization.
- Selective extraction and validation of selected patches.
- Preparing the data for model integration.

### Planned
- Implement multispectral preprocessing.
- Integrate pretrained GeoRSCLIP.
- Generate image and text embeddings.
- Build a FAISS index.
- Implement natural-language image retrieval.
- Develop an application interface and evaluate retrieval quality.

## Technology direction

Python · PyTorch · GeoRSCLIP · FAISS · Rasterio · Pandas · Sentinel-2 · BigEarthNet

## Repository structure

The codebase will be organized into dataset management, preprocessing, model integration, embeddings, retrieval, evaluation, and application components as those modules are implemented.

## Data and model files

Large satellite imagery, downloaded archives, generated embeddings, and model weights should not be committed to Git. Keep data locally and document reproducible acquisition/preparation steps.

## Project status

EarthLens is under active development. Dataset investigation, metadata processing, acquisition planning, and initial GeoTIFF validation have been completed. The deep-learning retrieval pipeline remains a planned implementation phase.

## Disclaimer

This repository documents the actual project progress and distinguishes completed work from planned functionality.
