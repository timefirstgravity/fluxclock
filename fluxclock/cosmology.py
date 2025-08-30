# FILE: fluxclock/cosmology.py
from __future__ import annotations
import numpy as np
from typing import Dict, Any, Tuple
from .observables import slope_least_squares

def extract_H_eff_from_history(hist: Dict[str, list]) -> Tuple[np.ndarray, np.ndarray]:
    """
    Extract effective H(a) from simulation history.
    H_eff = -d(ln a)/dt = -(1/a) * da/dt
    """
    t = np.asarray(hist["t"])
    a = np.asarray(hist["a"])
    
    # Compute da/dt using finite differences
    dt_vals = np.diff(t)
    da_vals = np.diff(a)
    dadt = da_vals / dt_vals
    
    # H_eff = (1/a) * da/dt at midpoints
    a_mid = (a[:-1] + a[1:]) / 2
    H_eff = dadt / a_mid
    
    return a_mid, H_eff

def compute_w_eff(a: np.ndarray, H_eff: np.ndarray) -> np.ndarray:
    """
    Compute effective equation of state parameter:
    w_eff = -1 - (2/3) * d(ln H)/d(ln a)
    """
    # Compute d(ln H)/d(ln a) using finite differences
    ln_a = np.log(a)
    ln_H = np.log(H_eff + 1e-15)  # Avoid log(0)
    
    dlnH_dlna = np.gradient(ln_H, ln_a)
    
    return -1.0 - (2.0/3.0) * dlnH_dlna

def theoretical_H_LCDM(a: float, H0: float, Omega_m: float, Omega_r: float, Omega_L: float) -> float:
    """Standard ΛCDM Hubble parameter H(a)"""
    return H0 * np.sqrt(Omega_m * a**(-3) + Omega_r * a**(-4) + Omega_L)

def analyze_cosmological_evolution(hist: Dict[str, list], config: Dict[str, Any]) -> Dict[str, Any]:
    """Complete cosmological analysis of a FluxClock run"""
    # Extract parameters
    frw_params = config.get("params", {}).get("frw", {})
    H0 = frw_params.get("H0", 0.07)
    Omega_m = frw_params.get("Omega_m", 0.3)
    Omega_r = frw_params.get("Omega_r", 8.4e-5)
    Omega_L = frw_params.get("Omega_L", 0.7)
    
    # Extract effective H(a) from simulation
    a_vals, H_eff = extract_H_eff_from_history(hist)
    
    # Compute theoretical H(a) for comparison
    H_theory = np.array([theoretical_H_LCDM(a, H0, Omega_m, Omega_r, Omega_L) for a in a_vals])
    
    # Compute effective w(a)
    w_eff = compute_w_eff(a_vals, H_eff)
    
    # Analyze deviations
    H_deviation = (H_eff - H_theory) / H_theory
    
    # Redshift array
    z_vals = 1.0 / a_vals - 1.0
    
    # Key epochs
    bbn_mask = (z_vals >= 1e7)  # BBN era z ~ 10^7-10^9
    cmb_mask = (z_vals >= 1000) & (z_vals < 1e7)  # CMB era z ~ 1100
    late_mask = (z_vals < 10)  # Late times z < 10
    
    results = {
        "a": a_vals.tolist(),
        "z": z_vals.tolist(), 
        "H_eff": H_eff.tolist(),
        "H_theory": H_theory.tolist(),
        "H_deviation_percent": (H_deviation * 100).tolist(),
        "w_eff": w_eff.tolist(),
        "epochs": {
            "bbn_H_deviation_max": float(np.max(np.abs(H_deviation[bbn_mask])) * 100) if np.any(bbn_mask) else 0.0,
            "cmb_H_deviation_max": float(np.max(np.abs(H_deviation[cmb_mask])) * 100) if np.any(cmb_mask) else 0.0,
            "late_H_deviation_max": float(np.max(np.abs(H_deviation[late_mask])) * 100) if np.any(late_mask) else 0.0,
        },
        "late_time_w_eff": float(np.mean(w_eff[late_mask])) if np.any(late_mask) else -1.0,
    }
    
    return results

def redshift_drift_H_eff(z: float, H_eff_z: float, H0: float, Omega_m: float, Omega_r: float, Omega_L: float) -> float:
    """
    Redshift drift using effective H(z) instead of theoretical H(z)
    dz/dt0 = H0 * (1+z) - H_eff(z)
    """
    return H0 * (1.0 + z) - H_eff_z