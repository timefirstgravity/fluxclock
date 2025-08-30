# FILE: fluxclock/observables.py
from __future__ import annotations
import numpy as np

def slope_least_squares(t, y):
    t = np.asarray(t); y = np.asarray(y)
    A = np.vstack([t, np.ones_like(t)]).T
    m, b = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(m), float(b)

def redshift_drift(H0, Omega_m, Omega_r, Omega_L, z):
    """
    dz/dt0 = H0 * (1+z) - H(z)
    H(z) = H0 * sqrt(Ωm(1+z)^3 + Ωr(1+z)^4 + ΩΛ)
    Units: same as H0 (rate).
    """
    z = np.asarray(z)
    Hz = H0 * np.sqrt(Omega_m*(1+z)**3 + Omega_r*(1+z)**4 + Omega_L)
    return H0*(1.0 + z) - Hz