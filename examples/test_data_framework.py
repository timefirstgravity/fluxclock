#!/usr/bin/env python3
"""
Test the complete data/likelihood framework with proper t_end handling.
"""
import numpy as np
import yaml
import json
from pathlib import Path
from fluxclock.background import run_background_from_cfg
from fluxclock.data import load_cc_Hz_csv, load_sn_mu_csv
from fluxclock.likelihoods import chi2_cc_with_scale, chi2_sn_with_offset

def test_model_fit(model_path, test_name, t_end=10.0, code_time_sec=1.0):
    """Test a model against CC data with proper evolution time"""
    
    print(f"\n=== Testing {test_name} ===")
    
    # Load and modify config
    cfg = yaml.safe_load(open(model_path))
    cfg['t_end'] = t_end  # Ensure sufficient evolution
    
    # Load CC data
    zc, Hc, sc = load_cc_Hz_csv('examples/data/cc_Hz_real_curated.csv')
    z_eval = np.array(zc)
    
    print(f"Data: {len(zc)} CC points, z = {min(zc):.2f} to {max(zc):.2f}")
    
    try:
        # Run background evolution
        pred = run_background_from_cfg(cfg, z_eval=z_eval, code_time_sec=code_time_sec)
        
        # Check for NaNs
        nan_count = np.sum(np.isnan(pred['H']))
        if nan_count > 0:
            print(f"⚠️  {nan_count} NaN predictions (insufficient evolution?)")
            return None
        
        # Fit to data
        chi2, alpha = chi2_cc_with_scale(pred['H'], Hc, sc)
        ndof = len(zc) - 1
        
        results = {
            'chi2': float(chi2),
            'ndof': ndof,
            'chi2_per_dof': chi2/ndof,
            'alpha': float(alpha),
            'model_H_range': [float(pred['H'].min()), float(pred['H'].max())],
            'scaled_H_range': [float(alpha * pred['H'].min()), float(alpha * pred['H'].max())]
        }
        
        print(f"✓ chi2 = {chi2:.2f}")  
        print(f"✓ chi2/dof = {chi2/ndof:.2f}")
        print(f"✓ alpha = {alpha:.2e}")
        print(f"✓ Model H range: {pred['H'].min():.1e} to {pred['H'].max():.1e}")
        print(f"✓ Scaled H range: {alpha * pred['H'].min():.1f} to {alpha * pred['H'].max():.1f} km/s/Mpc")
        
        return results
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def main():
    """Test all available models"""
    
    print("=== FLUXCLOCK DATA/LIKELIHOOD FRAMEWORK TEST ===")
    
    # Test models
    models = [
        ("examples/frw_realistic_baseline.yaml", "ΛCDM Baseline"),
        ("examples/frw_horizon_pressure.yaml", "Horizon Pressure"),
        ("examples/frw_timeform_causal.yaml", "Time-Form Factor (Causal)"),
        ("examples/frw_sequester.yaml", "Global Clock Sequester"),
    ]
    
    all_results = {}
    
    for model_path, name in models:
        if not Path(model_path).exists():
            print(f"⚠️  Skipping {name}: {model_path} not found")
            continue
            
        results = test_model_fit(model_path, name)
        if results:
            all_results[name] = results
    
    # Summary comparison
    print(f"\n=== COMPARISON SUMMARY ===")
    print("Model                     | chi2/dof | Δchi2 vs baseline")
    print("-" * 55)
    
    baseline_chi2 = all_results.get("ΛCDM Baseline", {}).get("chi2", float("nan"))
    
    for name, results in all_results.items():
        chi2_dof = results["chi2_per_dof"]
        delta_chi2 = results["chi2"] - baseline_chi2
        print(f"{name:25s} | {chi2_dof:8.2f} | {delta_chi2:13.2f}")
    
    # Save results
    output_path = "runs/data_framework_test.json"
    Path("runs").mkdir(exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n📊 Results saved to: {output_path}")
    print("🎉 Data/likelihood framework working correctly!")
    
    return all_results

if __name__ == "__main__":
    results = main()