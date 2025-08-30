from __future__ import annotations
import numpy as np
from ..core import Mod, State

class GlobalClockSequester(Mod):
    """
    Gently enforces a target *time-averaged* global clock rate by removing
    the running mean from dφ_global (or steering it toward target_mean).

    Mechanism:
      - Track an exponential moving average (EMA) μ(t) of dφ_global with time-constant τ.
      - Return dφ' = dφ - strength * (μ - target_mean)
    This acts like a global Lagrange-multiplier in the clock channel.

    Params:
      tau:       [time] EMA time-constant (how quickly the global mode is estimated)
      strength:  dimensionless gain for the correction
      target_mean: desired mean of dφ_global (default 0.0 => tries to neutralize DC)
                   For pure Λ (de Sitter), the GR baseline is dφ_global = -H (negative).
                   Leaving target_mean=None => do not bias, only remove drifts (set to 0.0).
    """
    name = "global_clock_sequester"

    def __init__(self, tau: float = 1.0, strength: float = 1.0, target_mean: float | None = 0.0):
        self.tau         = float(tau)
        self.strength    = float(strength)
        self.target_mean = target_mean
        self._mu         = 0.0   # EMA state

    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        if self.tau <= 0:
            return dphi_dt_global

        # Update EMA of the incoming signal
        alpha = state.dt / self.tau
        self._mu = self._mu + alpha * (dphi_dt_global - self._mu)

        # Target (default 0.0: remove DC); None => just remove μ without biasing to a target
        target = 0.0 if self.target_mean is None else float(self.target_mean)

        correction = self.strength * (self._mu - target)
        return dphi_dt_global - correction