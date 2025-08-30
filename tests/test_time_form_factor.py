import numpy as np
from fluxclock.mods.time_form_factor import TimeFormFactor
from fluxclock.core import State

def test_time_form_factor_reduces_dc_component():
    st = State(t=0.0, dt=0.01, a=1.0)
    mod = TimeFormFactor(tau=0.1, stages=3)
    mod.setup(st)

    x = -0.2  # constant dφ/dt (DC)
    outs = []
    for _ in range(400):
        y = mod.modify_dphidt_global(x, st)
        outs.append(y)
        st.t += st.dt

    tail = np.array(outs[-100:])
    # Mean should be greatly reduced relative to input DC magnitude.
    assert abs(tail.mean()) < 0.2 * abs(x)