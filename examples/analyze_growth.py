#!/usr/bin/env python3
"""
Analyze linear perturbation growth with G_eff(k) modifications
"""
import argparse
import numpy as np
import matplotlib.pyplot as plt
import json
from pathlib import Path
from fluxclock.cosmology import analyze_cosmological_evolution
from fluxclock.perturbations import analyze_perturbation_growth

def load_run_data(npz_path: str, json_path: str):
    """Load simulation data and config"""
    with np.load(npz_path) as data:
        hist = {k: data[k].tolist() for k in data.files}
    
    with open(json_path, 'r') as f:
        meta = json.load(f)
    
    return hist, meta.get("config", {})

def plot_growth_analysis(growth_dict: dict, output_dir: str = "runs/growth_analysis"):
    """Create growth analysis plots"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Plot 1: δ(a,k) evolution
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    for label, results in growth_dict.items():
        growth = results["growth"]
        a_vals = growth["a"]
        k_modes = growth["k_modes"]
        
        # Plot few representative k-modes
        k_indices = [0, len(k_modes)//2, -1]  # Low, mid, high k
        
        for i in k_indices:
            k = k_modes[i]
            delta = growth["delta"][i]
            if not np.all(np.isnan(delta)):
                ax1.loglog(a_vals, np.abs(delta), label=f"{label} k={k:.2f}")
    
    ax1.set_xlabel("Scale factor a")
    ax1.set_ylabel("|δ(a,k)|")
    ax1.set_title("Linear Growth Evolution")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: f(z) = d ln δ / d ln a
    for label, results in growth_dict.items():
        fsigma8 = results["fsigma8"]
        z_vals = fsigma8["z"]
        f_vals = fsigma8["f"]
        
        # Only plot valid values
        mask = np.isfinite(f_vals) & (z_vals >= 0) & (z_vals <= 3)
        if np.any(mask):
            ax2.plot(z_vals[mask], f_vals[mask], label=f"{label}")
    
    ax2.set_xlabel("Redshift z")
    ax2.set_ylabel("f(z) = d ln δ / d ln a")
    ax2.set_title("Growth Rate Evolution")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(0, 3)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/growth_evolution.png", dpi=150)
    plt.close()
    
    # Plot 3: G_eff(k) and fσ8(z)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # G_eff(k) comparison
    for label, results in growth_dict.items():
        growth = results["growth"]
        k_modes = growth["k_modes"]
        G_eff = growth["G_eff"]
        
        ax1.semilogx(k_modes, G_eff, 'o-', label=label)
    
    ax1.set_xlabel("k [h/Mpc]")
    ax1.set_ylabel("G_eff(k) / G")
    ax1.set_title("Effective Gravitational Coupling")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.axhline(1.0, color='k', linestyle='--', alpha=0.5, label="G (baseline)")
    
    # fσ8(z) comparison
    for label, results in growth_dict.items():
        fsigma8 = results["fsigma8"]
        z_vals = fsigma8["z"]
        fsigma8_vals = fsigma8["fsigma8"]
        
        mask = np.isfinite(fsigma8_vals) & (z_vals >= 0) & (z_vals <= 2)
        if np.any(mask):
            ax2.plot(z_vals[mask], fsigma8_vals[mask], label=label)
    
    ax2.set_xlabel("Redshift z")
    ax2.set_ylabel("fσ8(z)")
    ax2.set_title("Structure Growth Observable")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(0, 2)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/growth_observables.png", dpi=150)
    plt.close()
    
    print(f"Growth plots saved to {output_dir}/")

def main():
    ap = argparse.ArgumentParser(description="Analyze linear perturbation growth")
    ap.add_argument("--runs", nargs="+", required=True, help="Base paths for runs")
    ap.add_argument("--labels", nargs="+", help="Labels for runs")
    ap.add_argument("--output-dir", default="runs/growth_analysis", help="Output directory")
    ap.add_argument("--k-range", nargs=2, type=float, default=[0.01, 1.0], help="k range [h/Mpc]")
    ap.add_argument("--n-k", type=int, default=8, help="Number of k modes")
    args = ap.parse_args()
    
    if args.labels and len(args.labels) != len(args.runs):
        print("ERROR: Number of labels must match number of runs")
        return 1
    
    labels = args.labels or [f"run_{i}" for i in range(len(args.runs))]
    
    growth_dict = {}
    
    print("=== LINEAR PERTURBATION GROWTH ANALYSIS ===\n")
    
    for run_base, label in zip(args.runs, labels):
        npz_path = f"{run_base}.npz"
        json_path = f"{run_base}.json"
        
        print(f"Analyzing growth for {label}...")
        
        try:
            # Load data
            hist, config = load_run_data(npz_path, json_path)
            
            # Cosmological analysis
            cosmo_results = analyze_cosmological_evolution(hist, config)
            
            # Extract mods for G_eff(k) computation
            mods = config.get("mods", [])
            
            # Growth analysis
            growth_results = analyze_perturbation_growth(
                cosmo_results, mods, 
                k_range=tuple(args.k_range), n_k=args.n_k
            )
            
            growth_dict[label] = growth_results
            
            # Print key results
            fsigma8 = growth_results["fsigma8"]
            z_mask = (np.array(fsigma8["z"]) <= 1.0) & (np.array(fsigma8["z"]) >= 0)
            if np.any(z_mask):
                f_z0 = fsigma8["f"][-1] if len(fsigma8["f"]) > 0 else np.nan
                fsig8_z0 = fsigma8["fsigma8"][-1] if len(fsigma8["fsigma8"]) > 0 else np.nan
                print(f"  f(z=0): {f_z0:.3f}")
                print(f"  fσ8(z=0): {fsig8_z0:.3f}")
                
                # Check for G_eff modifications
                G_eff_vals = growth_results["growth"]["G_eff"]
                G_eff_deviation = np.max(np.abs(G_eff_vals - 1.0))
                print(f"  Max G_eff deviation: {G_eff_deviation:.3f}")
            
        except Exception as e:
            print(f"  ERROR: {e}")
            continue
    
    if growth_dict:
        plot_growth_analysis(growth_dict, args.output_dir)
        
        # Save results
        output_path = f"{args.output_dir}/growth_analysis.json"
        # Convert numpy arrays to lists for JSON serialization
        growth_dict_serializable = {}
        for label, results in growth_dict.items():
            growth_dict_serializable[label] = {
                "fsigma8": {k: (v.tolist() if isinstance(v, np.ndarray) else v) 
                           for k, v in results["fsigma8"].items()},
                "parameters": results["parameters"]
            }
        
        with open(output_path, 'w') as f:
            json.dump(growth_dict_serializable, f, indent=2)
        print(f"\nGrowth results saved to {output_path}")
    
    return 0

if __name__ == "__main__":
    exit(main())