
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class ZeroMeanConstraint(Mod):
    name="zero_mean_constraint"
    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray:
        if dphi_dt.size==0: return dphi_dt
        return dphi_dt - float(np.mean(dphi_dt))
