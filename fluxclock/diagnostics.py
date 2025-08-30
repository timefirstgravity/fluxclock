import numpy as np

def slope_via_least_squares(x, y):
    x = np.asarray(x); y = np.asarray(y)
    A = np.vstack([x, np.ones_like(x)]).T
    m, b = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(m), float(b)

def redshift_drift_identity(z, H0, Omega_m, Omega_r, Omega_L):
    """
    Return dz/dt0 = H0*(1+z) - H(z),
    with H(z) = H0*sqrt(Ωm(1+z)^3 + Ωr(1+z)^4 + ΩΛ).
    """
    Hz = H0*np.sqrt(Omega_m*(1+z)**3 + Omega_r*(1+z)**4 + Omega_L)
    return H0*(1.0+z) - Hz