# FILE: fluxclock/perturbations.py
from __future__ import annotations
import numpy as np
from typing import Dict, Any, Callable, Tuple, List
from scipy.integrate import solve_ivp
from .cosmology import extract_H_eff_from_history

def k_form_factor(k: float, k_c: float, nu: float) -> float:
    """K-dependent form factor: F(k) = 1 / (1 + (k/k_c)^nu)"""
    return 1.0 / (1.0 + (k / k_c)**nu)

def G_eff_function(k: float, mods: List[Dict[str, Any]]) -> float:
    """
    Compute effective gravitational coupling G_eff(k) from mods.
    For k-form factor: G_eff(k) = G * F(k)
    For clock-only mods: G_eff(k) = G (no k-dependence)
    """
    G_base = 1.0  # Normalized G = 1 in code units
    
    for mod in mods:
        if mod["name"] == "k_form_factor":
            kwargs = mod.get("kwargs", {})
            k_c = kwargs.get("k_c", 20.0)
            nu = kwargs.get("nu", 2.0)
            G_base *= k_form_factor(k, k_c, nu)
        # Clock mods (time_form_factor, horizon_pressure, etc.) don't affect G_eff(k)
    
    return G_base

def growth_ode(a: float, y: np.ndarray, H_func: Callable, rho_m: float, G_eff_k: float) -> np.ndarray:
    """
    Linear growth ODE: δ'' + 2H δ' - 4π G_eff(k) ρ_m δ = 0
    
    Transform to first-order system:
    y[0] = δ(a)
    y[1] = a * dδ/da = δ'
    
    Then:
    dy[0]/da = y[1]/a
    dy[1]/da = -2 * H/H * y[1] + 4π G_eff(k) ρ_m * a^2 / H^2 * y[0]
    """
    delta, delta_prime = y
    
    H = H_func(a)
    # H_dot = dH/da = dH/dt * dt/da = dH/dt * 1/(a*H)
    # For simplicity, approximate H_dot numerically or use analytic form
    
    # For ΛCDM: H^2 = H0^2 [Ω_m a^-3 + Ω_Λ]
    # dH/da = H0^2 * (-3/2) * Ω_m * a^-4 / H
    # This gives H_dot = H_dot_over_H * H where H_dot_over_H = -3/2 * Ω_m * a^-3 / H^2 * H0^2
    
    # Simplified: use H_dot ≈ -1.5 * Ω_m * H0^2 * a^-3 / H for matter era
    # More accurate: compute from H_eff directly
    
    # Growth equation: δ'' + (H'/H) δ' - 4π G_eff ρ_m δ / H^2 = 0
    # In terms of a: a^2 δ'' + 2 a H (H'/H) δ' - 4π G_eff ρ_m a^2 δ / H^2 = 0
    
    # Approximation for H'/H (works for ΛCDM-like)
    # H'/H ≈ -3/2 Ω_m(a) where Ω_m(a) = Ω_m0 * a^-3 / (H/H0)^2
    
    dyda = np.zeros(2)
    dyda[0] = delta_prime / a  # dδ/da
    
    # Growth source term
    source_term = 4.0 * np.pi * G_eff_k * rho_m / (H * H)
    
    # Friction term (simplified)
    friction = 2.0  # Approximate: 2 H/H for expanding universe
    
    dyda[1] = -friction * delta_prime + source_term * a * a * delta
    
    return dyda

def solve_growth_evolution(a_vals: np.ndarray, H_vals: np.ndarray, k_modes: np.ndarray, 
                          mods: List[Dict[str, Any]], Omega_m: float, H0: float) -> Dict[str, np.ndarray]:
    """
    Solve linear growth for multiple k-modes
    Returns δ(a,k) and f(a,k) = d ln δ / d ln a
    """
    results = {
        "a": a_vals,
        "k_modes": k_modes,
        "delta": np.zeros((len(k_modes), len(a_vals))),
        "f": np.zeros((len(k_modes), len(a_vals))),
        "G_eff": np.zeros(len(k_modes))
    }
    
    # Create H(a) interpolation function
    from scipy.interpolate import interp1d
    H_func = interp1d(a_vals, H_vals, kind='linear', bounds_error=False, fill_value='extrapolate')
    
    # Matter density parameter
    rho_m0 = Omega_m * H0 * H0  # Normalized matter density today
    
    for i, k in enumerate(k_modes):
        # Compute G_eff(k) for this mode
        G_eff_k = G_eff_function(k, mods)
        results["G_eff"][i] = G_eff_k
        
        # Matter density as function of a: ρ_m(a) = ρ_m0 * a^-3
        def rho_m_func(a):
            return rho_m0 * a**(-3)
        
        # Initial conditions: start in matter era with growing mode
        a_start = a_vals[0]
        delta_initial = a_start  # Growing mode δ ∝ a in matter era
        delta_prime_initial = a_start  # d(δ)/da = 1 for δ ∝ a
        
        y0 = [delta_initial, delta_prime_initial]
        
        # Solve ODE
        def ode_func(a, y):
            return growth_ode(a, y, H_func, rho_m_func(a), G_eff_k)
        
        try:
            sol = solve_ivp(ode_func, [a_vals[0], a_vals[-1]], y0, 
                           t_eval=a_vals, method='DOP853', rtol=1e-8)
            
            if sol.success:
                results["delta"][i] = sol.y[0]
                
                # Compute f = d ln δ / d ln a
                delta_vals = sol.y[0]
                ln_delta = np.log(np.abs(delta_vals) + 1e-15)
                ln_a = np.log(a_vals)
                f_vals = np.gradient(ln_delta, ln_a)
                results["f"][i] = f_vals
            else:
                print(f"Warning: Growth integration failed for k={k}")
                results["delta"][i] = np.nan
                results["f"][i] = np.nan
                
        except Exception as e:
            print(f"Error solving growth for k={k}: {e}")
            results["delta"][i] = np.nan
            results["f"][i] = np.nan
    
    return results

def compute_fsigma8(growth_results: Dict[str, np.ndarray], sigma8_norm: float = 0.8) -> Dict[str, np.ndarray]:
    """
    Compute f*σ8(z) from growth results
    Assumes σ8 normalization and scales with growth
    """
    a_vals = growth_results["a"]
    z_vals = 1.0 / a_vals - 1.0
    
    # Use k ≈ 0.1 h/Mpc as representative scale for σ8
    k_ref_idx = np.argmin(np.abs(growth_results["k_modes"] - 0.1))
    
    delta_k_ref = growth_results["delta"][k_ref_idx]
    f_k_ref = growth_results["f"][k_ref_idx]
    
    # Normalize σ8: σ8(z) = σ8_0 * δ(z) / δ(z=0)
    delta_z0 = delta_k_ref[-1]  # δ at z=0 (end of array)
    sigma8_z = sigma8_norm * delta_k_ref / delta_z0
    
    fsigma8 = f_k_ref * sigma8_z
    
    return {
        "z": z_vals,
        "f": f_k_ref,
        "sigma8": sigma8_z, 
        "fsigma8": fsigma8
    }

def analyze_perturbation_growth(cosmo_results: Dict[str, Any], mods: List[Dict[str, Any]], 
                               k_range: Tuple[float, float] = (0.01, 10.0), n_k: int = 10) -> Dict[str, Any]:
    """
    Complete perturbation growth analysis for a cosmological run
    """
    # Extract cosmological data
    a_vals = np.array(cosmo_results["a"])
    H_eff_vals = np.array(cosmo_results["H_eff"])
    
    # Default cosmological parameters (should come from config)
    Omega_m = 0.3
    H0 = 0.07
    
    # k-mode range
    k_modes = np.logspace(np.log10(k_range[0]), np.log10(k_range[1]), n_k)
    
    # Solve growth
    growth_results = solve_growth_evolution(a_vals, H_eff_vals, k_modes, mods, Omega_m, H0)
    
    # Compute fσ8
    fsigma8_results = compute_fsigma8(growth_results)
    
    return {
        "growth": growth_results,
        "fsigma8": fsigma8_results,
        "parameters": {"Omega_m": Omega_m, "H0": H0, "k_range": k_range}
    }