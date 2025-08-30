# FILE: fluxclock/mods/noise_clock.py
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class ClockGaussianNoise(Mod):
    """
    Add zero-mean Gaussian noise to dφ_global each step.
    sigma is in the same units as dφ/dt (code units).
    """
    name = "clock_gaussian_noise"
    def __init__(self, sigma: float = 1e-4, seed: int | None = None):
        self.sigma = float(sigma)
        self.rng = np.random.default_rng(seed)

    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        return dphi_dt_global + self.rng.normal(0.0, self.sigma)