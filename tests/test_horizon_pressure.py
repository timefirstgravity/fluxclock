import numpy as np
from fluxclock.core import State, H_frw
from fluxclock.mods.horizon_pressure import HorizonPressure

def test_horizon_pressure_reduces_magnitude():
    st = State(t=0.0, dt=0.01, a=1.0, params={"frw": {"H0": 0.07, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}})
    mod = HorizonPressure(alpha=0.1, power=2.0)

    H = H_frw(st.a, st.params["frw"])
    base = -H  # GR: dφ = -H
    adj  = mod.modify_dphidt_global(base, st)

    assert abs(adj) < abs(base)  # magnitude reduced