"""Recreate the 16 survey IDs and first checks from the saved per-square rankings."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
table = root / "results/survey/Sivasagar_509_Cell_Cropland_Comparison.csv"
with table.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
if len({row["cell_id"] for row in rows}) != 509 or len(rows) != 509:
    raise ValueError("Expected 509 distinct survey candidates")

def top_ids(column):
    return {row["cell_id"] for row in rows if float(row[column]) <= 16}

esa = top_ids("worldcover_rank")
esri = top_ids("esri_rank")
dynamic = top_ids("dynamic_world_2025_ha_rank")
first = esa & esri & dynamic
if (len(esa), len(esri), len(dynamic), len(esa & esri), len(esa & dynamic), len(first)) != (16, 16, 16, 13, 3, 2):
    raise ValueError("Shortlist counts differ from the published comparison")
for cell in sorted(esa, key=lambda cell: (cell not in first, cell)):
    print("Check first" if cell in first else "Also visit", cell)
