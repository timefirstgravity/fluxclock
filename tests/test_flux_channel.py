import numpy as np
from fluxclock.core import build_local_sim

def zero_source(t, r, cfg):  # custom T_tr = 0
    return np.zeros_like(r)

def test_local_zero_source_keeps_phi_zero():
    sim = build_local_sim(nr=64, r_min=0.0, r_max=1.0, dt=1e-3, mods=[], params={}, T_tr_fn=zero_source)
    hist = sim.run(t_end=0.5)
    phi = np.array(hist["phi_field_center"])
    assert np.allclose(phi, 0.0, atol=1e-12)