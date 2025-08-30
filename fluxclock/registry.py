from .mods.flux_filter import FluxHighPass
from .mods.global_constraint import ZeroMeanConstraint
from .mods.degravitation import SpatialDegravitation
from .mods.compact_phi import CompactPhi
from .mods.threshold_ticks import ThresholdTicks
from .mods.k_form_factor import KFormFactor
from .mods.global_clock_sequester import GlobalClockSequester
from .mods.time_form_factor import TimeFormFactor
from .mods.time_form_factor_causal import TimeFormFactorCausal
from .mods.horizon_pressure import HorizonPressure
from .mods.noise_clock import ClockGaussianNoise
from .mods.noise_flux import FluxGaussianNoise

MOD_REGISTRY = {
    "flux_highpass": FluxHighPass,
    "zero_mean_constraint": ZeroMeanConstraint,
    "spatial_degravitation": SpatialDegravitation,
    "compact_phi": CompactPhi,
    "threshold_ticks": ThresholdTicks,
    "k_form_factor": KFormFactor,
    "global_clock_sequester": GlobalClockSequester,
    "time_form_factor": TimeFormFactor,
    "time_form_factor_causal": TimeFormFactorCausal,
    "horizon_pressure": HorizonPressure,
    "clock_gaussian_noise": ClockGaussianNoise,
    "flux_gaussian_noise": FluxGaussianNoise,
}

def load_mods(cfg_list):
    mods = []
    for m in (cfg_list or []):
        name = m["name"]
        kwargs = m.get("kwargs", {})
        if name not in MOD_REGISTRY:
            raise ValueError(f"Unknown mod: {name}")
        mods.append(MOD_REGISTRY[name](**kwargs))
    return mods