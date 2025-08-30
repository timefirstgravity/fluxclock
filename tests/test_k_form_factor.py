import numpy as np
from fluxclock.mods.k_form_factor import KFormFactor
from fluxclock.core import State, Grid1D

def test_k_form_factor_reduces_mean_component():
    n = 256
    grid = Grid1D(r_min=0.0, r_max=1.0, nr=n)
    # dΦ/dt = DC + sinusoid
    r = grid.r()
    dphi = 1.0 + 0.1*np.sin(2*np.pi*10*r)  # strong DC + small oscillation

    mod = KFormFactor(k_c=20.0, nu=2.0)
    st  = State(t=0.0, dt=1e-3, grid=grid, phi_field=np.zeros(n))
    out = mod.modify_dphidt_field(dphi, st)

    # Mean should be greatly reduced by the k-form factor (DC ~ removed)
    assert abs(np.mean(out)) < 0.1*abs(np.mean(dphi))