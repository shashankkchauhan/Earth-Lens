# Implementation Review Notes

This review is based on the uploaded EarthLens project snapshot. It records technical risks to resolve before treating the data pipeline as production-ready.

## Dataset selection

- The selector uses training records and filters out records whose two quality flags are true.
- It greedily prioritizes previously uncovered labels using inverse label frequency.
- The country cap begins at 15 and increases by five if no remaining candidate is eligible.
- The current selection is deterministic for a fixed metadata row order, but there is no explicit random sampling despite earlier project notes mentioning balanced selection.
- Add unit tests for label parsing, country-cap relaxation, duplicate IDs, and selected-count behavior.

## Quality metadata

The investigation script found zero common patch IDs between the main metadata and the additional quality metadata file in the examined snapshot. This needs investigation before the two files can be joined or their flags treated as interchangeable.

## Selective extraction

- The script reads a Zstandard-compressed TAR sequentially and writes only matching members.
- A small output selection does not imply a small download: the archive stream may need to pass through a large amount of data before requested members are encountered.
- The extraction report records extracted and missing members.
- The storage ceiling is conservative and includes existing data-directory content.
- A rerun currently does not implement a full resume/skip-existing strategy. Add explicit resume behavior and reconciliation against the report before relying on repeated runs.
- Validate every extracted TIFF after acquisition and reconcile the result with the manifest.

## Multispectral stack

The current implementation uses B02 as the 10 m reference grid and bilinear resampling for all 12 bands. The inspected output has 12 float32 bands at 120 × 120 pixels.

Before model training or inference:
- define and test nodata propagation;
- decide how digital numbers / reflectance values are scaled;
- document band-specific resampling choices;
- check that all source bands have matching CRS and valid georeferencing;
- test the output band's values and descriptions;
- preserve source TIFFs and write derived products separately.

## Dependency management

The uploaded environment contained packages used by the scripts that were missing from the old requirements file. The repository requirements now explicitly include `pyarrow`, `requests`, and `zstandard` in addition to the core NumPy, Pandas, Rasterio, and Matplotlib stack.

## ML integration

GeoRSCLIP is the first planned model candidate. Before implementation, record its exact checkpoint, model API, expected input channels, band order, spatial size, normalization, and text/image embedding compatibility. Do not feed the current 12-band stack to a model until its input contract is confirmed.
