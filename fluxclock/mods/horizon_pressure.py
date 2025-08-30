# FILE: fluxclock/mods/horizon_pressure.py
from __future__ import annotations
import numpy as np
from ..core import Mod, State, H_frw

class HorizonPressure(Mod):
    """
    Add a small boundary-like counterterm to dφ_global based on H(a):

        dφ' = dφ + alpha * H(a)**power

    With dφ (baseline) = -H, the added +alpha*H^power partially cancels the DC.
    Units are toy-model; keep alpha small (e.g., 0.0–0.2) to avoid runaway.

    Params:
      alpha:  dimensionless strength (positive => reduces |dφ| for de Sitter)
      power:  1.0, 2.0, ... 2.0 is a natural "pressure ~ H^2" heuristic
    """
    name = "horizon_pressure"

    def __init__(self, alpha: float = 0.05, power: float = 2.0):
        self.alpha = float(alpha)
        self.power = float(power)

    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        if state.a is None:
            return dphi_dt_global
        H = H_frw(state.a, state.params.get("frw", {}))
        correction = self.alpha * (H ** self.power)
        return dphi_dt_global + correction