"""Check file fingerprints. Run from any directory after downloading the repository."""
from pathlib import Path
import csv,hashlib
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'FILE_MANIFEST.csv').open()))
for row in rows:
    path=root/row['path']
    assert path.is_file(), f"Missing: {row['path']}"
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'], f"Changed: {row['path']}"
print(f"Verified {len(rows)} files against the manifest.")
