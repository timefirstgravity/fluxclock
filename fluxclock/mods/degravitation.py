
from __future__ import annotations
import numpy as np
from ..core import Mod, State

class SpatialDegravitation(Mod):
    name="spatial_degravitation"
    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray:
        if dphi_dt.size==0: return dphi_dt
        spec = np.fft.rfft(dphi_dt); spec[0]=0.0
        return np.fft.irfft(spec, n=dphi_dt.size)
