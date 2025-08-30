import os, io
from fluxclock.core import build_frw_sim
from fluxclock.report import build_report_markdown

def test_report_contains_clock_section(tmp_path):
    params = {"frw": {"H0": 0.05, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}}
    sim = build_frw_sim(dt=1e-3, a0=1.0, mods=[], params=params)
    hist = sim.run(t_end=0.2)
    meta = {"config": {"mode": "frw", "params": params, "mods": []}}
    md = build_report_markdown(hist, meta, outbase=None, code_time_sec=1.0, H0_km_s_Mpc=None, attach_plots=False)
    assert "Clock Channel (phi_global)" in md and "slope" in md.lower()