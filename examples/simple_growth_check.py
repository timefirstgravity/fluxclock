#!/usr/bin/env python3
"""
Simple growth check focusing on G_eff(k) modifications from k-form factor
"""
import numpy as np
import matplotlib.pyplot as plt
import json
import argparse

def k_form_factor(k, k_c=20.0, nu=2.0):
    """K-dependent form factor"""
    return 1.0 / (1.0 + (k / k_c)**nu)

def analyze_G_eff_modifications(mods_list, k_range=(0.01, 10.0), n_k=50):
    """Analyze G_eff(k) modifications for different mod combinations"""
    k_vals = np.logspace(np.log10(k_range[0]), np.log10(k_range[1]), n_k)
    results = {}
    
    for label, mods in mods_list:
        G_eff_vals = np.ones_like(k_vals)  # Start with G_eff = G = 1
        
        for mod in mods:
            if mod["name"] == "k_form_factor":
                kwargs = mod.get("kwargs", {})
                k_c = kwargs.get("k_c", 20.0)
                nu = kwargs.get("nu", 2.0)
                
                # Apply k-form factor: G_eff(k) *= F(k)
                form_factors = np.array([k_form_factor(k, k_c, nu) for k in k_vals])
                G_eff_vals *= form_factors
        
        results[label] = {
            "k": k_vals,
            "G_eff": G_eff_vals,
            "max_deviation": np.max(np.abs(G_eff_vals - 1.0)),
            "has_k_dependence": np.any(np.abs(G_eff_vals - 1.0) > 1e-10)
        }
    
    return results

def plot_G_eff_analysis(results, output_path="runs/growth_analysis/G_eff_analysis.png"):
    """Plot G_eff(k) analysis"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Plot 1: G_eff(k) 
    for label, data in results.items():
        k_vals = data["k"]
        G_eff = data["G_eff"]
        ax1.semilogx(k_vals, G_eff, label=label, linewidth=2)
    
    ax1.axhline(1.0, color='k', linestyle='--', alpha=0.5, label='GR baseline')
    ax1.set_xlabel('k [h/Mpc]')
    ax1.set_ylabel('G_eff(k) / G')
    ax1.set_title('Effective Gravitational Coupling')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(0, 1.1)
    
    # Plot 2: Deviation from GR
    for label, data in results.items():
        k_vals = data["k"]
        G_eff = data["G_eff"]
        deviation = (G_eff - 1.0) * 100  # Percent deviation
        ax2.semilogx(k_vals, deviation, label=label, linewidth=2)
    
    ax2.axhline(0, color='k', linestyle='--', alpha=0.5)
    ax2.set_xlabel('k [h/Mpc]')
    ax2.set_ylabel('(G_eff - G) / G [%]')
    ax2.set_title('Deviation from General Relativity')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    print(f"G_eff analysis plot saved to {output_path}")

def estimate_growth_impact(G_eff_results):
    """Estimate impact on linear growth from G_eff modifications"""
    print("\n=== GROWTH IMPACT ESTIMATES ===")
    
    for label, data in G_eff_results.items():
        has_k_dep = data["has_k_dependence"]
        max_dev = data["max_deviation"]
        
        print(f"\n{label}:")
        print(f"  Has k-dependence: {has_k_dep}")
        print(f"  Max G_eff deviation: {max_dev:.3f}")
        
        if has_k_dep:
            # Estimate impact on growth
            k_vals = data["k"]
            G_eff = data["G_eff"]
            
            # Key scales
            k_eq_idx = np.argmin(np.abs(k_vals - 0.01))  # Equality scale ~0.01 h/Mpc
            k_nl_idx = np.argmin(np.abs(k_vals - 0.2))   # Nonlinear scale ~0.2 h/Mpc
            
            print(f"  G_eff at k~0.01 h/Mpc: {G_eff[k_eq_idx]:.3f} (δ growth ∝ √G_eff)")
            print(f"  G_eff at k~0.2 h/Mpc: {G_eff[k_nl_idx]:.3f}")
            
            # Growth rate modification estimate: δ ∝ √(G_eff)
            growth_mod_large = np.sqrt(G_eff[k_eq_idx])
            growth_mod_small = np.sqrt(G_eff[k_nl_idx])
            
            print(f"  Growth modification (large scales): {growth_mod_large:.3f}")
            print(f"  Growth modification (small scales): {growth_mod_small:.3f}")
            
            # fσ8 estimate (f ≈ Ωm^0.55, σ8 ∝ growth)
            f_base = 0.3**0.55  # ≈ 0.8 for Ωm=0.3
            sigma8_mod = growth_mod_small
            fsigma8_mod = f_base * sigma8_mod
            
            print(f"  Estimated fσ8 modification: {fsigma8_mod:.3f} (baseline ≈ 0.6)")
        else:
            print(f"  → Clock-only mod: No direct G_eff modification")
            print(f"  → Growth changes only via modified H(t) background")

def main():
    ap = argparse.ArgumentParser(description="Simple growth analysis via G_eff(k)")
    ap.add_argument("--output-dir", default="runs/growth_analysis", help="Output directory")
    args = ap.parse_args()
    
    # Define mod combinations to analyze
    mods_list = [
        ("ΛCDM baseline", []),  # No mods
        ("Time-form (clock only)", [{"name": "time_form_factor", "kwargs": {"tau": 0.2, "stages": 3}}]),
        ("Horizon pressure (clock only)", [{"name": "horizon_pressure", "kwargs": {"alpha": 0.05, "power": 2.0}}]),
        ("K-form factor (flux)", [{"name": "k_form_factor", "kwargs": {"k_c": 20.0, "nu": 2.0}}]),
        ("Combined (clock + flux)", [
            {"name": "time_form_factor", "kwargs": {"tau": 0.2, "stages": 3}},
            {"name": "k_form_factor", "kwargs": {"k_c": 20.0, "nu": 2.0}}
        ])
    ]
    
    print("=== G_EFF(K) MODIFICATION ANALYSIS ===")
    
    # Analyze G_eff modifications
    results = analyze_G_eff_modifications(mods_list)
    
    # Create output directory
    import os
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Plot results
    plot_G_eff_analysis(results, f"{args.output_dir}/G_eff_analysis.png")
    
    # Estimate growth impacts
    estimate_growth_impact(results)
    
    # Save results
    results_serializable = {}
    for label, data in results.items():
        results_serializable[label] = {
            "k": data["k"].tolist(),
            "G_eff": data["G_eff"].tolist(),
            "max_deviation": data["max_deviation"],
            "has_k_dependence": data["has_k_dependence"]
        }
    
    with open(f"{args.output_dir}/G_eff_analysis.json", 'w') as f:
        json.dump(results_serializable, f, indent=2)
    
    print(f"\n✅ G_eff analysis complete - results saved to {args.output_dir}/")
    return 0

if __name__ == "__main__":
    exit(main())