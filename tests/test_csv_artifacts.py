import os, numpy as np
from fluxclock.core import build_frw_sim
from fluxclock.io import save_csv_wide, save_csv_series

def test_csv_wide_written(tmp_path):
    params = {"frw": {"H0": 0.07, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}}
    sim = build_frw_sim(dt=0.01, a0=1.0, mods=[], params=params)
    hist = sim.run(t_end=0.1)
    out_csv = tmp_path / "wide.csv"
    save_csv_wide(hist, str(out_csv))
    assert out_csv.exists()
    # Check header
    head = out_csv.read_text().splitlines()[0]
    assert "t,phi_global,a,phi_field_center,flux_moment" in head.replace(" ", "")

def test_csv_series_written(tmp_path):
    params = {"frw": {"H0": 0.07, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}}
    sim = build_frw_sim(dt=0.01, a0=1.0, mods=[], params=params)
    hist = sim.run(t_end=0.1)
    outdir = tmp_path / "series"
    save_csv_series(hist, str(outdir))
    assert (outdir / "phi_global.csv").exists()