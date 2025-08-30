
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class FluxHighPass(Mod):
    name="flux_highpass"
    def __init__(self, tau: float = 0.5):
        self.tau=float(tau); self._lpf_field=None; self._lpf_global=0.0
    def setup(self, state: State):
        if state.phi_field is not None: self._lpf_field = np.zeros_like(state.phi_field)
        self._lpf_global=0.0
    def _hp(self, x, y, dt):
        if self.tau<=0: return x, y
        alpha=dt/self.tau; y_new = y + alpha*(x - y); return x - y_new, y_new
    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray:
        if self._lpf_field is None: self._lpf_field = np.zeros_like(dphi_dt)
        hp, self._lpf_field = self._hp(dphi_dt, self._lpf_field, state.dt); return hp
    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float:
        hp, self._lpf_global = self._hp(dphi_dt_global, self._lpf_global, state.dt); return hp
