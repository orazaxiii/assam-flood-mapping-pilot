# Results guide

C means 15 July 2026. D means 27 July 2026. A is the December reference and B is 3 July.

## Classification codes

| Code | Meaning |
| --- | --- |
| 0 | Outside district, raster nodata |
| 1 | Other classified ground, excluding separately drawn river labels |
| 2 | Missing a required A/B/date reading |
| 3 | Water like in A and the measurement date, outside river labels |
| 4 | Earlier B minus A exclusion footprint, including locations no longer dark on the later date |
| 5 | Candidate increase, dark on C or D and not dark on A or B |
| 6 | Valid December water attributed to mapped rivers |

The ledger combines map codes 1 and 6 into `other_non_flood`. Do not add river area to the ledger a second time. Grey does not prove dry ground. Water on two dates does not prove permanent water.

## Grid CSV columns

- `cell_id`: lower left corner in UTM metres, for example E650000_N2980000.
- `centroid_lat`, `centroid_lon`: cell centre in latitude and longitude.
- `district_fraction`, `district_area_ha`: how much of the geometric square is inside the district.
- `assigned_district_pixels`: district pixel centres assigned to that square.
- `valid_pixels`, `missing_pixels`: availability of all readings required by the comparison.
- `boundary`: whether the square crosses the district boundary.
- `eligible`: at least half of its geometric area is inside the district.
- `dropped_missing`: more than half of assigned district pixels have missing required readings.
- `percent_valid_pixels_below_threshold`: valid pixels dark on the measurement date, including earlier water.
- `percent_valid_pixels_flood_increase`: candidate pixels divided by valid district pixels, multiplied by 100.
- `flagged`: Y only when eligible, not dropped and candidate percentage is strictly above 50.
- `status`: reason a square was included or excluded.

Flagged whole square hectares equal flag count times 25. This includes noncandidate parts of selected squares and excludes candidate pixels in unflagged squares.

## Tables

`classification_ledger.csv` counts every district pixel once for C and D. `date_comparison.csv` keeps the July 3 and later definitions separate. Empty cells are not zero. DRIMS figures refer to crop area submerged, not confirmed crop loss.

`histogram_512.csv` contains lower/upper dB edges, centre and pixel count. All 512 groups span the full numerical range, about 64.333 dB, although plotted axes show only −35 to +10 dB. Counts are unsmoothed. `histogram_bin_sensitivity.csv` compares alternative bin counts.

`threshold_sensitivity.csv` reclassifies A, B and D at each threshold while holding river masks fixed. These alternatives are not accuracy bounds or confidence intervals.

`B_minus_A_worldcover_stats.csv` describes land cover in 2021 under the earlier July 3 signal. It is not the July 27 cropland share. `checks.json` records the internal checks and their limits.
