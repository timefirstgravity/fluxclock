#!/usr/bin/env python3
"""
Analyze realistic cosmology runs with H(a) and w_eff(a) evolution
"""
import argparse
import numpy as np
import matplotlib.pyplot as plt
import json
import yaml
from pathlib import Path
from fluxclock.cosmology import analyze_cosmological_evolution

def load_run_data(npz_path: str, json_path: str):
    """Load simulation data and config"""
    with np.load(npz_path) as data:
        hist = {k: data[k].tolist() for k in data.files}
    
    with open(json_path, 'r') as f:
        meta = json.load(f)
    
    return hist, meta.get("config", {})

def plot_cosmological_analysis(results_dict: dict, output_dir: str = "runs/cosmology_analysis"):
    """Create comprehensive cosmological analysis plots"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Plot 1: H(a) comparison
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    for label, results in results_dict.items():
        a = np.array(results["a"])
        z = np.array(results["z"])
        H_eff = np.array(results["H_eff"])
        H_theory = np.array(results["H_theory"])
        
        # Plot H(z) in upper panel
        ax1.loglog(1+z, H_eff, label=f"{label} (effective)")
        if label == "baseline":  # Only show theory once
            ax1.loglog(1+z, H_theory, 'k--', alpha=0.5, label="ΛCDM theory")
    
    ax1.set_xlabel("1+z")
    ax1.set_ylabel("H(z)")
    ax1.set_title("Effective Hubble Parameter Evolution")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Plot H deviations in lower panel  
    for label, results in results_dict.items():
        z = np.array(results["z"])
        H_dev = np.array(results["H_deviation_percent"])
        ax2.semilogx(1+z, H_dev, label=label)
    
    ax2.set_xlabel("1+z")
    ax2.set_ylabel("(H_eff - H_theory)/H_theory [%]")
    ax2.set_title("Hubble Parameter Deviations")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.axhline(0, color='k', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/hubble_evolution.png", dpi=150)
    plt.close()
    
    # Plot 2: w_eff(a) evolution
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for label, results in results_dict.items():
        z = np.array(results["z"])
        w_eff = np.array(results["w_eff"])
        # Remove infinities and very large values for plotting
        mask = np.isfinite(w_eff) & (np.abs(w_eff) < 10)
        if np.any(mask):
            ax.semilogx(1+z[mask], w_eff[mask], label=label)
    
    ax.set_xlabel("1+z")
    ax.set_ylabel("w_eff(z)")
    ax.set_title("Effective Equation of State Evolution")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.axhline(-1, color='k', linestyle='--', alpha=0.5, label="Λ (w=-1)")
    ax.axhline(-1/3, color='r', linestyle='--', alpha=0.5, label="Radiation (w=1/3)")
    ax.set_ylim(-2, 1)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/w_eff_evolution.png", dpi=150)
    plt.close()
    
    print(f"Plots saved to {output_dir}/")

def main():
    ap = argparse.ArgumentParser(description="Analyze realistic cosmology with imagination mods")
    ap.add_argument("--runs", nargs="+", required=True, help="Base paths for runs (without .npz/.json)")
    ap.add_argument("--labels", nargs="+", help="Labels for runs")
    ap.add_argument("--output-dir", default="runs/cosmology_analysis", help="Output directory")
    args = ap.parse_args()
    
    if args.labels and len(args.labels) != len(args.runs):
        print("ERROR: Number of labels must match number of runs")
        return 1
    
    labels = args.labels or [f"run_{i}" for i in range(len(args.runs))]
    
    results_dict = {}
    
    print("=== REALISTIC COSMOLOGY ANALYSIS ===\n")
    
    for run_base, label in zip(args.runs, labels):
        npz_path = f"{run_base}.npz"
        json_path = f"{run_base}.json"
        
        print(f"Analyzing {label}...")
        
        try:
            hist, config = load_run_data(npz_path, json_path)
            results = analyze_cosmological_evolution(hist, config)
            results_dict[label] = results
            
            # Print key metrics
            epochs = results["epochs"]
            print(f"  BBN era (z>10^7) max H deviation: {epochs['bbn_H_deviation_max']:.3f}%")
            print(f"  CMB era (1000<z<10^7) max H deviation: {epochs['cmb_H_deviation_max']:.3f}%")
            print(f"  Late times (z<10) max H deviation: {epochs['late_H_deviation_max']:.3f}%")
            print(f"  Late-time w_eff: {results['late_time_w_eff']:.3f}")
            
        except Exception as e:
            print(f"  ERROR: {e}")
            continue
    
    if results_dict:
        plot_cosmological_analysis(results_dict, args.output_dir)
        
        # Save detailed results
        output_path = f"{args.output_dir}/cosmology_analysis.json"
        with open(output_path, 'w') as f:
            json.dump(results_dict, f, indent=2)
        print(f"\nDetailed results saved to {output_path}")
    
    return 0

if __name__ == "__main__":
    exit(main())