import numpy as np
from fluxclock.core import build_frw_sim

def test_desitter_phi_slope_matches_H0():
    H0 = 0.1
    params = {"frw": {"H0": H0, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}}
    sim = build_frw_sim(dt=5e-4, a0=1.0, mods=[], params=params)
    hist = sim.run(t_end=1.0)
    t  = np.array(hist["t"])
    ph = np.array(hist["phi_global"])
    # slope should be -H0 (within small numerical error)
    A = np.vstack([t, np.ones_like(t)]).T
    m, b = np.linalg.lstsq(A, ph, rcond=None)[0]
    assert abs(m + H0) < 5e-3