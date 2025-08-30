import numpy as np
from fluxclock.mods.global_clock_sequester import GlobalClockSequester
from fluxclock.core import State

def test_global_clock_sequester_drives_toward_target():
    st = State(t=0.0, dt=0.01, a=1.0)  # only need clock channel fields
    mod = GlobalClockSequester(tau=0.1, strength=1.0, target_mean=0.0)

    # Feed a constant input dφ/dt = -0.2 and confirm the mod tends to cancel its mean
    vals = []
    d = -0.2
    for _ in range(200):
        d_eff = mod.modify_dphidt_global(d, st)
        vals.append(d_eff)
        st.t += st.dt

    # Late-time average should be closer to zero than the raw input
    tail = np.array(vals[-50:])
    assert abs(tail.mean()) < 0.5*abs(d)