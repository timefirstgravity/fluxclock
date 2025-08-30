
from __future__ import annotations
import numpy as np
from ..core import Mod, State, wrap_compact

class CompactPhi(Mod):
    name="compact_phi"
    def __init__(self, period: float = 2*np.pi): self.period=float(period)
    def after_step(self, state: State):
        if state.phi_field is not None: state.phi_field = wrap_compact(state.phi_field, self.period)
        if state.a is not None:
            phi = -np.log(state.a); half=0.5*self.period
            phi_wrapped = ((phi + half) % self.period) - half
            state.a = float(np.exp(-phi_wrapped))
