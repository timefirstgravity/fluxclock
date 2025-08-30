import numpy as np
from fluxclock.mods.time_form_factor_causal import TimeFormFactorCausal
from fluxclock.core import State

def test_impulse_causality():
    st = State(t=0.0, dt=1e-3, a=1.0)
    mod = TimeFormFactorCausal(tau=0.1, stages=2)
    mod.setup(st)

    # Build impulse at n0=400 (t0=0.4): x[n]=0 except x[n0]=A
    n0, N = 400, 1000
    A = 1.0
    out = []
    for n in range(N):
        x = A if n == n0 else 0.0
        y = mod.modify_dphidt_global(x, st)
        out.append(y)
        st.t += st.dt

    # No pre-echo: output must be ~0 before the impulse index
    assert np.max(np.abs(out[:n0])) < 1e-12
    # Nonzero after impulse
    assert np.max(np.abs(out[n0:])) > 0.0

def test_step_stability_decay():
    st = State(t=0.0, dt=1e-3, a=1.0)
    mod = TimeFormFactorCausal(tau=0.1, stages=3)
    mod.setup(st)

    # Step input x=1 for n>=n0
    n0, N = 100, 2000
    out = []
    for n in range(N):
        x = 1.0 if n >= n0 else 0.0
        y = mod.modify_dphidt_global(x, st)
        out.append(y)
        st.t += st.dt

    # After a while, HPF output should decay toward 0 (no divergence)
    tail = np.array(out[-500:])
    assert np.all(np.isfinite(tail))
    assert np.abs(np.mean(tail)) < 1e-2