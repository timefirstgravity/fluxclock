# FILE: fluxclock/mods/time_form_factor.py
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class TimeFormFactor(Mod):
    """
    Time-domain high-pass form factor for the global (clock) channel.
    Implements an N-stage one-pole HPF cascade:

        HPF(x) = x - LPF_tau(x)
        Cascade stages times: result = HPF( HPF( ... HPF(x) ... ) )

    Params:
      tau:     [time] EMA time-constant for each stage (sets cutoff ~ 1/tau)
      stages:  integer >= 1; more stages => steeper low-frequency suppression
    """
    name = "time_form_factor"

    def __init__(self, tau: float = 1.0, stages: int = 2):
        self.tau = float(tau)
        self.stages = int(stages)
        self._ema = None  # list of EMA states, length = stages

    def setup(self, state: State):
        self._ema = [0.0 for _ in range(max(1, self.stages))]

    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        if self.tau <= 0 or self._ema is None:
            return dphi_dt_global
        x = float(dphi_dt_global)
        alpha = state.dt / self.tau
        # cascade
        for i in range(len(self._ema)):
            self._ema[i] = self._ema[i] + alpha * (x - self._ema[i])  # LPF
            x = x - self._ema[i]                                       # HPF output
        return x