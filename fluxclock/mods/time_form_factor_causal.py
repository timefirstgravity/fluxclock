# FILE: fluxclock/mods/time_form_factor_causal.py
from __future__ import annotations
import math
import numpy as np
from ..core import Mod, State

class TimeFormFactorCausal(Mod):
    """
    Causal, BIBO-stable high-pass cascade for the clock channel.
    Each stage is the ODE   τ y' = x - y   (stable LPF),  HPF = x - y.
    Discretization uses the exact exponential integrator:
        alpha = 1 - exp(-dt/τ),  y_{n+1} = y_n + alpha * (x_n - y_n)
    Output is strictly causal by using the *previous* state in HPF:
        h_n = x_n - y_n        (no pre-echo).
    Params
      tau:    time constant per stage (>0)
      stages: number of cascaded stages (>=1)
      gain:   overall scalar on the final HPF output
      clamp:  optional safety clamp on modification magnitude (0..1); 1.0 = no clamp
    """
    name = "time_form_factor_causal"

    def __init__(self, tau: float = 1.0, stages: int = 2, gain: float = 1.0, clamp: float = 1.0):
        assert tau > 0 and stages >= 1
        self.tau = float(tau)
        self.stages = int(stages)
        self.gain = float(gain)
        self.clamp = float(clamp)
        self._y = None  # LPF states

    def setup(self, state: State):
        self._y = [0.0 for _ in range(self.stages)]

    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        if self._y is None or self.tau <= 0:
            return dphi_dt_global
        x = float(dphi_dt_global)
        # exact exponential alpha (0<alpha<1 for dt>0, tau>0) -> unconditional stability
        alpha = 1.0 - math.exp(-state.dt / self.tau)

        for i in range(self.stages):
            y = self._y[i]
            # Strictly causal HPF uses *previous* state:
            h = x - y
            # Update LPF state after using it:
            self._y[i] = y + alpha * (x - y)
            x = h  # feed next stage

        out = self.gain * x

        # Optional clamp to prevent sign flips or over-aggressive modification
        if self.clamp < 1.0:
            base = float(dphi_dt_global)
            delta = out - base
            max_delta = self.clamp * (abs(base) + 1e-30)
            if abs(delta) > max_delta:
                out = base + np.sign(delta) * max_delta

        return out