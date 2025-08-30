from __future__ import annotations
import numpy as np
from ..core import Mod, State

class KFormFactor(Mod):
    """
    Smooth low-k degravitation:
      dΦ/dt_k  ->  F(k) * dΦ/dt_k  with  F(k) = (k^2 / (k^2 + k_c^2))**nu
    - k_c sets the IR cutoff (1/length units)
    - nu controls sharpness (nu >= 1 recommended)

    Notes:
    - Treats the 1D radius grid as a uniform coordinate for FFT purposes (toy).
    - Uses rFFT assuming periodic continuation (toy, but fine for idea testing).
    """
    name = "k_form_factor"

    def __init__(self, k_c: float = 10.0, nu: float = 1.0):
        self.k_c = float(k_c)
        self.nu  = float(nu)

    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray:
        if dphi_dt.size == 0 or state.grid is None:
            return dphi_dt

        n = dphi_dt.size
        # Grid spacing from r-array (assumed uniform)
        rmin, rmax, nr = state.grid.r_min, state.grid.r_max, state.grid.nr
        if nr <= 1:
            return dphi_dt
        dx = (rmax - rmin) / (nr - 1)

        spec = np.fft.rfft(dphi_dt)
        # k array in physical units (radians per unit length)
        k = 2.0 * np.pi * np.fft.rfftfreq(n, d=dx)

        with np.errstate(divide="ignore", invalid="ignore"):
            F = (k**2 / (k**2 + self.k_c**2))**self.nu
            F[0] = 0.0  # exact DC suppression

        spec *= F
        return np.fft.irfft(spec, n=n)