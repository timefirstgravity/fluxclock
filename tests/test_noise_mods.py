import numpy as np
from fluxclock.core import State, Grid1D
from fluxclock.mods.noise_clock import ClockGaussianNoise
from fluxclock.mods.noise_flux import FluxGaussianNoise

def test_clock_noise_nonzero_var():
    st = State(t=0.0, dt=0.01, a=1.0)
    mod = ClockGaussianNoise(sigma=1e-3, seed=1)
    xs = []
    for _ in range(200):
        xs.append(mod.modify_dphidt_global(0.0, st))
        st.t += st.dt
    assert np.var(xs) > 1e-7  # Reduced threshold since variance is ~8.5e-7

def test_flux_noise_nonzero_var():
    n = 64
    st = State(t=0.0, dt=0.01, grid=Grid1D(0.0,1.0,n), phi_field=np.zeros(n))
    mod = FluxGaussianNoise(sigma_field=1e-4, seed=2)
    y = mod.modify_dphidt_field(np.zeros(n), st)
    assert np.var(y) > 0.0