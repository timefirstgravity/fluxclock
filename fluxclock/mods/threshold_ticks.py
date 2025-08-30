
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class ThresholdTicks(Mod):
    name="threshold_ticks"
    def __init__(self, threshold: float = 1e-3, tick: float = 1e-4):
        self.threshold=float(threshold); self.tick=float(tick); self.acc=0.0
    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray:
        if dphi_dt.size: self.acc += float(np.mean(dphi_dt))*state.dt
        return dphi_dt
    def after_step(self, state: State):
        if state.a is None: return
        while abs(self.acc) >= self.threshold:
            dphi = self.tick if self.acc>0 else -self.tick
            state.a = float(state.a * np.exp(-dphi))
            self.acc -= self.threshold * (1.0 if self.acc>0 else -1.0)
