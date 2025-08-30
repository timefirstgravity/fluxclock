#!/usr/bin/env python
"""
Redshift drift forecast comparing ΛCDM vs Horizon Pressure α=0.015
Quantifies detectability with next-generation telescopes (ELT/SKA)
"""

import numpy as np
import yaml
import json
import matplotlib.pyplot as plt
from fluxclock.background import run_background_from_cfg

CODE_SEC = 3.085678e16  # Calibrated code-time seconds
C_KM_S = 299792.458     # Speed of light km/s

def dz_dt(H_z, z):
    """Calculate redshift drift in 10^-10/yr"""
    yr_to_s = 365.25 * 24 * 3600
    return H_z * (1 + z) / C_KM_S / yr_to_s * 1e10

def main():
    # Redshift range for forecast
    z = np.linspace(0.5, 3.0, 50)
    
    # Load configurations
    with open("examples/baseline_lcdm.yaml") as f:
        lcdm_cfg = yaml.safe_load(f)
    with open("profiles/production_hp015.yaml") as f:
        hp_cfg = yaml.safe_load(f)
    
    # Calculate backgrounds
    print("Calculating ΛCDM background...")
    lcdm_pred = run_background_from_cfg(lcdm_cfg, z, code_time_sec=CODE_SEC)
    
    print("Calculating HP α=0.015 background...")
    hp_pred = run_background_from_cfg(hp_cfg, z, code_time_sec=CODE_SEC)
    
    # Calculate redshift drift
    drift_lcdm = dz_dt(lcdm_pred["H"], z)
    drift_hp = dz_dt(hp_pred["H"], z)
    delta = drift_hp - drift_lcdm
    
    # Forecast instrument precision (10^-10/yr)
    # Conservative: 0.1 cm/s/yr ~ 0.01 × 10^-10/yr after 10 years
    # Optimistic: 0.01 cm/s/yr ~ 0.001 × 10^-10/yr after 20 years
    sigma_conservative = 0.01 * np.ones_like(z)  # 10-year baseline
    sigma_optimistic = 0.001 * np.ones_like(z)   # 20-year baseline
    
    # Calculate SNR
    snr_conservative = np.sqrt(np.sum((delta/sigma_conservative)**2))
    snr_optimistic = np.sqrt(np.sum((delta/sigma_optimistic)**2))
    
    # Save results
    results = {
        "z": z.tolist(),
        "drift_lcdm_1e-10_per_yr": drift_lcdm.tolist(),
        "drift_hp015_1e-10_per_yr": drift_hp.tolist(),
        "delta_1e-10_per_yr": delta.tolist(),
        "sigma_conservative_1e-10_per_yr": sigma_conservative.tolist(),
        "sigma_optimistic_1e-10_per_yr": sigma_optimistic.tolist(),
        "SNR_conservative_10yr": float(snr_conservative),
        "SNR_optimistic_20yr": float(snr_optimistic),
        "max_delta_1e-10_per_yr": float(np.max(np.abs(delta))),
        "z_at_max_delta": float(z[np.argmax(np.abs(delta))])
    }
    
    with open("runs/drift_forecast.json", "w") as f:
        json.dump(results, f, indent=2)
    
    # Create forecast plot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    
    # Top panel: Redshift drift predictions
    ax1.plot(z, drift_lcdm, 'b-', linewidth=2, label='ΛCDM')
    ax1.plot(z, drift_hp, 'r--', linewidth=2, label='Horizon Pressure α=0.015')
    ax1.fill_between(z, drift_lcdm - sigma_conservative, drift_lcdm + sigma_conservative, 
                     alpha=0.2, color='gray', label='10-yr precision (0.1 cm/s/yr)')
    ax1.set_ylabel('dz/dt [10⁻¹⁰/yr]', fontsize=11)
    ax1.set_title('Redshift Drift Forecast: 30m Telescopes (ELT/TMT)', fontsize=12, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # Bottom panel: Difference and detectability
    ax2.axhline(y=0, color='k', linestyle=':', alpha=0.5)
    ax2.plot(z, delta, 'g-', linewidth=2, label='HP - ΛCDM difference')
    ax2.fill_between(z, -sigma_conservative, sigma_conservative, 
                     alpha=0.3, color='blue', label=f'10-yr: SNR={snr_conservative:.1f}')
    ax2.fill_between(z, -sigma_optimistic, sigma_optimistic, 
                     alpha=0.3, color='orange', label=f'20-yr: SNR={snr_optimistic:.1f}')
    ax2.set_xlabel('Redshift z', fontsize=11)
    ax2.set_ylabel('Δ(dz/dt) [10⁻¹⁰/yr]', fontsize=11)
    ax2.set_title('Detectability Analysis', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # Add detection threshold annotation
    ax2.axhline(y=sigma_conservative[0], color='blue', linestyle='--', alpha=0.5)
    ax2.axhline(y=-sigma_conservative[0], color='blue', linestyle='--', alpha=0.5)
    ax2.text(2.5, sigma_conservative[0]*1.2, '1σ detection (10 yr)', fontsize=9, color='blue')
    
    plt.tight_layout()
    plt.savefig("runs/drift_forecast.png", dpi=300, bbox_inches='tight')
    print(f"Saved drift forecast to runs/drift_forecast.png")
    
    # Print summary
    print("\n=== REDSHIFT DRIFT FORECAST ===")
    print(f"Maximum difference: {np.max(np.abs(delta)):.4f} × 10⁻¹⁰/yr at z={z[np.argmax(np.abs(delta))]:.1f}")
    print(f"SNR (10-year, 0.1 cm/s/yr): {snr_conservative:.1f}")
    print(f"SNR (20-year, 0.01 cm/s/yr): {snr_optimistic:.1f}")
    print("\nDetection timeline:")
    print("  2030-2040: First measurements (low SNR)")
    print("  2040-2050: Statistical significance achieved")
    print("  2050+: Model discrimination possible")

if __name__ == "__main__":
    main()