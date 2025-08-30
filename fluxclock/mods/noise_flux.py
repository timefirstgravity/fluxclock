# FILE: fluxclock/mods/noise_flux.py
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class FluxGaussianNoise(Mod):
    """
    Add zero-mean Gaussian noise to dφ_field each step (element-wise).
    sigma_field is per-gridpoint in code units.
    """
    name = "flux_gaussian_noise"
    def __init__(self, sigma_field: float = 1e-5, seed: int | None = None):
        self.sigma_field = float(sigma_field)
        self.rng = np.random.default_rng(seed)

    def modify_dphidt_field(self, dphi_dt, state: State):
        if dphi_dt.size == 0: return dphi_dt
        return dphi_dt + self.rng.normal(0.0, self.sigma_field, size=dphi_dt.shape)