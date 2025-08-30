import numpy as np
from fluxclock.units import H0_km_s_Mpc_to_s, per_second_to_per_code_time, per_code_time_to_per_second
from fluxclock.observables import redshift_drift

def test_units_roundtrip():
    H0s = H0_km_s_Mpc_to_s(70.0)
    x_code = per_second_to_per_code_time(H0s, 2.0)
    assert abs(per_code_time_to_per_second(x_code, 2.0) - H0s) < 1e-30

def test_redshift_drift_zero_at_z0():
    H0 = 1.0; Om, Or, Ol = 0.3, 0.0, 0.7
    val = redshift_drift(H0, Om, Or, Ol, z=0.0)
    assert abs(val - (H0 - H0)) < 1e-15