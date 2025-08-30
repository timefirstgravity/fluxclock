# FILE: fluxclock/io.py
from __future__ import annotations
import csv, os, math
from typing import Dict, List, Any

_SERIES_KEYS = ["phi_global", "a", "phi_field_center", "flux_moment"]

def _pad_to_len(xs: List[Any], n: int, pad=float("nan")) -> List[Any]:
    xs = list(xs or [])
    if len(xs) < n:
        xs.extend([pad] * (n - len(xs)))
    return xs[:n]

def save_csv_wide(history: Dict[str, list], out_csv_path: str) -> None:
    """
    One 'wide' CSV: columns = t + all known series (missing values -> NaN).
    """
    t = list(history.get("t", []))
    n = len(t)
    rows = []
    cols = ["t"] + _SERIES_KEYS
    # Build rows
    series = {k: _pad_to_len(history.get(k, []), n) for k in _SERIES_KEYS}
    for i in range(n):
        rows.append([t[i]] + [series[k][i] for k in _SERIES_KEYS])
    # Ensure output dir
    os.makedirs(os.path.dirname(out_csv_path) or ".", exist_ok=True)
    with open(out_csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)

def save_csv_series(history: Dict[str, list], outdir: str, prefix: str = "") -> None:
    """
    Multiple 'series' CSVs: one file per metric with (t, metric).
    Filenames: <prefix><metric>.csv
    """
    t = list(history.get("t", []))
    n = len(t)
    os.makedirs(outdir or ".", exist_ok=True)
    for k in _SERIES_KEYS:
        y = _pad_to_len(history.get(k, []), n)
        path = os.path.join(outdir, f"{prefix}{k}.csv")
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t", k])
            w.writerows(zip(t, y))