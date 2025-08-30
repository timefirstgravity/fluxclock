# FILE: fluxclock/background.py
from __future__ import annotations
import numpy as np
from scipy import integrate
from typing import Dict, Any, List, Optional
from .core import build_frw_sim
from .registry import load_mods
from .units import per_code_time_to_per_second, H_s_to_km_s_Mpc, C_KM_S

def _central_diff(t: np.ndarray, y: np.ndarray) -> np.ndarray:
    dy = np.empty_like(y)
    dy[1:-1] = (y[2:] - y[:-2]) / (t[2:] - t[:-2])
    dy[0]    = (y[1]  - y[0])   / (t[1]  - t[0])
    dy[-1]   = (y[-1] - y[-2])  / (t[-1] - t[-2])
    return dy

def run_background_from_cfg(cfg: Dict[str, Any],
                            z_eval: np.ndarray,
                            code_time_sec: float = 1.0) -> Dict[str, np.ndarray]:
    """
    Evolve FRW with mods from YAML-like cfg and return H(z) [km/s/Mpc], D_M(z) [Mpc],
    D_H(z)=c/H(z) [Mpc], D_L(z) [Mpc], and mu(z).
    We start at a_min = 1/(1+z_max) and evolve forward to a=1, matching history to z_eval.
    """
    z_eval = np.asarray(z_eval, dtype=float)
    z_max = float(np.max(z_eval)) if z_eval.size else 2.0
    a_min = 1.0/(1.0 + z_max)
    # Build sim @ a0=a_min
    params = cfg.get("params", {})
    mods   = load_mods(cfg.get("mods", []))
    dt     = float(cfg.get("dt", 1e-3))
    sim    = build_frw_sim(dt=dt, a0=a_min, mods=mods, params=params)

    # Integrate until a ~ 1.0
    hist = sim.run(t_end=float(cfg.get("t_end", 5.0)))
    t   = np.asarray(hist["t"])
    a   = np.asarray(hist["a"])
    phi = np.asarray(hist["phi_global"])

    # Keep only monotonic-increasing a (defensive)
    m = np.isfinite(a) & (a>0)
    t, a, phi = t[m], a[m], phi[m]

    # Effective H = - d(phi)/dt  (code units 1/code_time)
    dphi_dt_code = _central_diff(t, phi)
    H_code = -dphi_dt_code
    # Convert to (km/s)/Mpc
    H_per_s = per_code_time_to_per_second(H_code, code_time_sec)
    H_km_s_Mpc = H_s_to_km_s_Mpc(H_per_s)

    # Map arrays to z via z = 1/a - 1
    z_arr = 1.0/a - 1.0
    # Sort by increasing z
    order = np.argsort(z_arr)
    z_arr, H_km_s_Mpc = z_arr[order], H_km_s_Mpc[order]

    # Interpolate to requested z_eval
    H_eval = np.interp(z_eval, z_arr, H_km_s_Mpc, left=np.nan, right=np.nan)

    # Distances: D_H=c/H, D_C(z)=∫0^z D_H(z') dz', D_M=D_C (k=0), D_L=(1+z)D_M
    # Build a fine z grid covering [0, z_max] for integration
    z_fine = np.linspace(0.0, max(z_max, np.max(z_eval)), 2000)
    H_fine = np.interp(z_fine, z_arr, H_km_s_Mpc)
    D_H_f  = C_KM_S / H_fine                   # [Mpc]
    D_C_f  = np.concatenate([[0.0], integrate.cumulative_trapezoid(D_H_f, z_fine)])  # [Mpc]
    D_M_f  = D_C_f
    D_L_f  = (1.0 + z_fine) * D_M_f
    mu_f   = 5.0*np.log10(np.maximum(D_L_f, 1e-30)) + 25.0

    # Interpolate to z_eval
    D_H = np.interp(z_eval, z_fine, D_H_f)
    D_M = np.interp(z_eval, z_fine, D_M_f)
    D_L = np.interp(z_eval, z_fine, D_L_f)
    mu  = np.interp(z_eval, z_fine, mu_f)

    return {"z": z_eval, "H": H_eval, "D_H": D_H, "D_M": D_M, "D_L": D_L, "mu": mu}