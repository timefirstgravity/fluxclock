# FILE: fluxclock/units.py
from __future__ import annotations

# --- Constants (SI) ---
MPC_M = 3.0856775814913673e22  # meters
KM = 1_000.0                   # meters per km

def H0_km_s_Mpc_to_s(H0_km_s_Mpc: float) -> float:
    """
    Convert H0 from (km/s)/Mpc to 1/s.
    Example: ~70 (km/s)/Mpc -> ~2.2683e-18 s^-1.
    """
    return (H0_km_s_Mpc * KM) / MPC_M

def per_second_to_per_code_time(x_s: float, code_time_unit_s: float) -> float:
    """
    Convert a rate [1/s] to code rate [1/code_time], given the mapping
    1 code time unit = code_time_unit_s seconds.
    """
    return x_s * code_time_unit_s

def per_code_time_to_per_second(x_code: float, code_time_unit_s: float) -> float:
    return x_code / code_time_unit_s

# Speed of light (km/s)
C_KM_S = 299_792.458

def H_s_to_km_s_Mpc(H_s: float) -> float:
    """Convert H from 1/s to (km/s)/Mpc."""
    return H_s * (MPC_M / KM)