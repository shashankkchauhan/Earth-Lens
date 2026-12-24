# EarthLens

**Offline AI-powered semantic search for satellite imagery.**

EarthLens is an academic research and development project exploring natural-language search over Earth-observation imagery. The intended system combines geospatial data processing, pretrained vision-language models, image embeddings, and vector similarity search to retrieve satellite image patches relevant to a user's text description.

## Objective

EarthLens aims to let users describe the satellite imagery they want in natural language and retrieve semantically relevant image patches instead of manually browsing a large dataset.

Example target queries:
- Find dense forest areas.
- Show agricultural regions.
- Find urban settlements near water.

The complete text-to-image retrieval pipeline is not yet implemented.

## Proposed workflow

1. Acquire and organize Sentinel-2 imagery.
2. Inspect and preprocess geospatial raster data.
3. Integrate a pretrained geospatial vision-language model.
4. Generate image and text embeddings.
5. Build a vector similarity index using FAISS.
6. Retrieve and present relevant satellite image patches.

## Dataset

The initial dataset is **BigEarthNet-S2**, based on Sentinel-2 multispectral imagery.

Other datasets investigated include EuroSAT, Sentinel-1, OSCD, and LEVIR-CD.

## Model research

- **GeoRSCLIP:** candidate primary pretrained geospatial vision-language model.
- **RemoteCLIP:** alternative remote-sensing vision-language model.
- **FAISS:** planned vector similarity-search library.

These are research and implementation targets, not yet claimed as integrated components.

## Current progress

### Dataset and metadata
- Inspected BigEarthNet-S2 metadata: 480,038 records and 8 columns.
- Recorded split distribution: 237,871 train, 122,342 validation, and 119,825 test records.
- Selected 100 training patches using a label-coverage-oriented selection routine with a per-country cap that can be relaxed.
- Generated an acquisition manifest, product manifest, and archive lookup containing 1,200 expected band-member paths.
- Investigated a quality-metadata file; the tested patch-ID comparison returned zero overlap with the main metadata. This remains an unresolved metadata-join issue.

### Acquisition and raster processing
- Investigated the Zenodo BigEarthNet-S2 Zstandard-compressed TAR archive.
- Implemented a streaming selective-extraction script that writes requested TIFF members without saving the full compressed archive locally.
- The uploaded project snapshot contains 12 original Sentinel-2 band TIFFs for one pilot patch.
- Validated raster dimensions, data types, CRS, spatial resolution, bounds, and transforms for inspected files.
- Generated a 12-band float32 GeoTIFF aligned to the B02 10 m reference grid. The inspected output is 120 × 120 pixels, EPSG:32633, with band descriptions.
- Original band TIFFs are retained separately from the derived stack.

### Model and retrieval
- GeoRSCLIP and RemoteCLIP have been researched.
- Model integration, embedding generation, FAISS indexing, and end-to-end text-to-image retrieval remain pending.

## Repository structure

- `src/dataset_manager/`: metadata selection and manifest utilities.
- `scripts/`: selective extraction and raster processing utilities.
- `docs/`: architecture and development history.
- `data/metadata/`: small project manifests may be versioned.
- Large source datasets, extracted imagery, archives, model weights, and generated artifacts must remain outside Git.

## Setup

Use Python 3.11+ and create a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Project status

EarthLens is under active development. Dataset metadata processing, patch selection, acquisition planning, selective extraction tooling, initial TIFF validation, and one 12-band stack generation are present. The semantic ML retrieval pipeline is the next major phase.

## Disclaimer

This README distinguishes observed project work from proposed functionality. Results and completion claims will be updated as modules are tested.
