# Inputs and reproduction

## Inputs

- `boundaries/`: the analysis district polygons in UTM zone 46 north, EPSG:32646.
- `osm/`: retained OpenStreetMap responses in longitude and latitude. These are the source snapshots read by the code.
- `river_guides/`: convenient geographic line files for all four rivers, in WGS84 longitude and latitude.
- `masks/`: the four river masks in raster and geographic polygon form. A selected raster pixel has value 1; do not treat all nonzero values as selected because nodata values may also be present.
- `raw_inputs_manifest.json`: satellite filenames and SHA256 fingerprints. A fingerprint checks that a file has not changed.

## Raw satellite files

The four raw VV exports are in the separate `Assam_Flood_Raw_Inputs.zip` release asset. Extract that archive into this repository's root so the four TIFF files appear in `data/raw/`. The inputs contain linear radar values, not dB values. Their export names supply the analysis dates. The TIFF metadata do not independently verify the stated orbit, acquisition time or processing history.

## Run the analytical script

Use Python 3.11 or 3.12 and compatible binary packages. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyse.py
```

On Windows activate with `.venv\Scripts\activate` instead. Results are written to `reproduced/`, leaving the published results intact. Dependency names are listed, not a tested environment lock.

The script regenerates the Disang and Burhi Dihing masks and C/D classifications, histogram, sensitivity tables and diagnostic figures. It uses the supplied Brahmaputra and Dikhou mask inputs. It also consumes the retained grid CSVs for geometric eligibility and original flag coordinates; it is not an independent reconstruction of every grid boundary decision. Candidate percentages and original eligibility rules are documented in the methods.

## Reproduction boundaries

The July 3 WorldCover overlap is supplied as a table and figure. Its original land cover raster and complete overlay preparation are not bundled. To repeat that result independently, obtain ESA WorldCover 2021 v200 and document the spatial alignment and class sampling procedure. Do not assume that the summary table alone reproduces that analysis.

The source bulletins are cited in the documents and source guide, rather than redistributed here. The package's internally checked radar results are not field validated flood or damage labels. The source pipeline is provided for inspection; it was not rerun end to end in the final packaging environment. Packaged arrays, ledgers, grid counts, mask overlaps and histogram totals were checked directly.
