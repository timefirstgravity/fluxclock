#!/usr/bin/env python3
"""
Causality and stability audit for FluxClock imagination mods
Tests impulse/step responses and Lyapunov stability
"""
import numpy as np
import matplotlib.pyplot as plt
import argparse
from pathlib import Path
import json

def impulse_signal(t, t_impulse=0.5, width=0.01):
    """Impulse function: narrow Gaussian pulse"""
    return np.exp(-((t - t_impulse) / width)**2) / (width * np.sqrt(np.pi))

def step_signal(t, t_step=0.5):
    """Step function"""
    return np.where(t >= t_step, 1.0, 0.0)

def ramp_signal(t, t_start=0.3, t_end=0.7):
    """Linear ramp signal"""
    result = np.zeros_like(t)
    mask = (t >= t_start) & (t <= t_end)
    result[mask] = (t[mask] - t_start) / (t_end - t_start)
    result[t > t_end] = 1.0
    return result

def create_test_configs(base_config, signal_type="impulse", signal_params=None):
    """Create test configurations with different input signals"""
    if signal_params is None:
        signal_params = {"t_impulse": 0.5, "width": 0.01} if signal_type == "impulse" else {"t_step": 0.5}
    
    configs = {}
    
    # Baseline (no mods)
    configs["baseline"] = base_config.copy()
    
    # Time form factor (original - potentially acausal)
    configs["time_form_original"] = base_config.copy()
    configs["time_form_original"]["mods"] = [
        {"name": "time_form_factor", "kwargs": {"tau": 0.2, "stages": 3}}
    ]
    
    # Time form factor (causal version)
    configs["time_form_causal"] = base_config.copy()
    configs["time_form_causal"]["mods"] = [
        {"name": "time_form_factor_causal", "kwargs": {"tau": 0.2, "stages": 3}}
    ]
    
    # Global clock sequester
    configs["sequester"] = base_config.copy() 
    configs["sequester"]["mods"] = [
        {"name": "global_clock_sequester", "kwargs": {"tau": 0.2, "strength": 0.5, "target_mean": None}}
    ]
    
    # Horizon pressure
    configs["horizon"] = base_config.copy()
    configs["horizon"]["mods"] = [
        {"name": "horizon_pressure", "kwargs": {"alpha": 0.05, "power": 2.0}}
    ]
    
    return configs

def run_causality_test(config_dict, test_name="impulse", output_dir="runs/causality_test"):
    """Run causality tests and analyze responses"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    results = {}
    
    print(f"\n=== CAUSALITY TEST: {test_name.upper()} ===")
    
    for mod_name, config in config_dict.items():
        print(f"Testing {mod_name}...")
        
        # Save config to temporary file
        import yaml
        config_path = f"{output_dir}/test_{mod_name}.yaml"
        with open(config_path, 'w') as f:
            yaml.dump(config, f)
        
        # Run simulation
        import subprocess
        outbase = f"{output_dir}/{test_name}_{mod_name}"
        cmd = f"python -m fluxclock.cli {config_path} --outbase {outbase}"
        
        try:
            result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                # Load results
                data = np.load(f"{outbase}.npz")
                results[mod_name] = {
                    "t": data["t"],
                    "phi_global": data.get("phi_global", np.array([])),
                    "a": data.get("a", np.array([])),
                    "success": True
                }
            else:
                print(f"  ERROR: {result.stderr}")
                results[mod_name] = {"success": False, "error": result.stderr}
        except Exception as e:
            print(f"  EXCEPTION: {e}")
            results[mod_name] = {"success": False, "error": str(e)}
    
    return results

def analyze_causality(results, signal_params, test_type="impulse"):
    """Analyze causality properties of responses"""
    print(f"\n=== CAUSALITY ANALYSIS ({test_type}) ===")
    
    causality_results = {}
    
    for mod_name, data in results.items():
        if not data.get("success", False):
            continue
        
        t = data["t"]
        phi = data["phi_global"]
        
        if len(phi) == 0:
            continue
        
        # Find signal timing
        if test_type == "impulse":
            t_signal = signal_params.get("t_impulse", 0.5)
        elif test_type == "step":
            t_signal = signal_params.get("t_step", 0.5)
        else:
            t_signal = 0.5
        
        # Check for pre-signal response (causality violation)
        pre_mask = t < t_signal
        post_mask = t >= t_signal
        
        if np.any(pre_mask) and np.any(post_mask):
            # Compute response metrics
            phi_pre = phi[pre_mask]
            phi_post = phi[post_mask]
            
            pre_response = np.std(phi_pre) if len(phi_pre) > 1 else 0
            post_response = np.std(phi_post) if len(phi_post) > 1 else 0
            
            # Peak response time
            phi_abs = np.abs(phi - phi[0])  # Remove DC offset
            peak_idx = np.argmax(phi_abs)
            t_peak = t[peak_idx]
            
            causality_results[mod_name] = {
                "pre_signal_std": pre_response,
                "post_signal_std": post_response,
                "peak_time": t_peak,
                "signal_time": t_signal,
                "causal": t_peak >= t_signal,
                "causality_delay": t_peak - t_signal,
                "response_ratio": post_response / (pre_response + 1e-15)
            }
            
            # Print results
            print(f"\n{mod_name}:")
            print(f"  Signal at t = {t_signal:.3f}")
            print(f"  Peak response at t = {t_peak:.3f}")
            print(f"  Causality delay: {t_peak - t_signal:.3f}")
            print(f"  Causal: {'✓' if t_peak >= t_signal else '✗ VIOLATION'}")
            print(f"  Pre/post response ratio: {pre_response:.6f} / {post_response:.6f}")
            
    return causality_results

def analyze_stability(results, perturbation_size=0.01):
    """Analyze Lyapunov-style stability by checking relaxation"""
    print(f"\n=== STABILITY ANALYSIS ===")
    
    stability_results = {}
    
    for mod_name, data in results.items():
        if not data.get("success", False):
            continue
        
        t = data["t"]
        phi = data["phi_global"]
        
        if len(phi) == 0:
            continue
        
        # Look at late-time behavior (last 20% of simulation)
        late_idx = int(0.8 * len(t))
        t_late = t[late_idx:]
        phi_late = phi[late_idx:]
        
        if len(phi_late) > 10:
            # Check for exponential relaxation or oscillation
            phi_detrended = phi_late - np.mean(phi_late)
            
            # Compute "energy" = variance over time
            window_size = max(5, len(phi_late) // 10)
            energy_evolution = []
            t_windows = []
            
            for i in range(0, len(phi_late) - window_size, window_size // 2):
                window = phi_detrended[i:i + window_size]
                energy = np.var(window)
                energy_evolution.append(energy)
                t_windows.append(t_late[i + window_size // 2])
            
            energy_evolution = np.array(energy_evolution)
            t_windows = np.array(t_windows)
            
            # Fit exponential decay: E(t) = E0 * exp(-t/τ)
            if len(energy_evolution) > 3 and np.all(energy_evolution > 0):
                # Linear fit to log(E) vs t
                try:
                    log_E = np.log(energy_evolution + 1e-15)
                    coeffs = np.polyfit(t_windows, log_E, 1)
                    decay_rate = -coeffs[0]  # -1/τ
                    
                    stability_results[mod_name] = {
                        "decay_rate": decay_rate,
                        "stable": decay_rate > 0,
                        "late_time_variance": np.var(phi_late),
                        "oscillatory": np.any(np.diff(np.sign(np.diff(phi_late))) != 0)
                    }
                    
                    print(f"\n{mod_name}:")
                    print(f"  Late-time variance: {np.var(phi_late):.6f}")
                    print(f"  Decay rate: {decay_rate:.6f}")
                    print(f"  Stable: {'✓' if decay_rate > 0 else '✗ UNSTABLE'}")
                    print(f"  Oscillatory: {'Yes' if stability_results[mod_name]['oscillatory'] else 'No'}")
                    
                except:
                    stability_results[mod_name] = {"stable": False, "error": "fit_failed"}
                    print(f"\n{mod_name}: Stability analysis failed")
            
    return stability_results

def plot_causality_responses(results, test_type, signal_params, output_path):
    """Plot causality test responses"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes = axes.flatten()
    
    colors = ['blue', 'orange', 'green', 'red']
    
    for i, (mod_name, data) in enumerate(results.items()):
        if not data.get("success", False) or len(data["phi_global"]) == 0:
            continue
        
        if i >= len(axes):
            break
            
        ax = axes[i]
        t = data["t"]
        phi = data["phi_global"]
        
        # Plot response
        ax.plot(t, phi, color=colors[i % len(colors)], linewidth=2, label=f'{mod_name} response')
        
        # Mark signal timing
        if test_type == "impulse":
            t_signal = signal_params.get("t_impulse", 0.5)
            ax.axvline(t_signal, color='red', linestyle='--', alpha=0.7, label='impulse')
        elif test_type == "step":
            t_signal = signal_params.get("t_step", 0.5) 
            ax.axvline(t_signal, color='red', linestyle='--', alpha=0.7, label='step')
        
        ax.set_xlabel('Time')
        ax.set_ylabel('φ_global response')
        ax.set_title(f'{mod_name.replace("_", " ").title()}')
        ax.grid(True, alpha=0.3)
        ax.legend()
    
    # Hide unused subplots
    for i in range(len([r for r in results.values() if r.get("success", False)]), len(axes)):
        axes[i].set_visible(False)
    
    plt.suptitle(f'Causality Test: {test_type.title()} Response')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    print(f"Response plots saved to {output_path}")

def main():
    ap = argparse.ArgumentParser(description="Causality and stability audit")
    ap.add_argument("--test-type", choices=["impulse", "step", "ramp"], default="impulse")
    ap.add_argument("--output-dir", default="runs/causality_test")
    args = ap.parse_args()
    
    print("=== CAUSALITY & STABILITY AUDIT ===")
    
    # Base configuration for testing
    base_config = {
        "mode": "frw",
        "t_end": 1.0,
        "dt": 0.001,
        "a0": 1.0,
        "params": {
            "frw": {"H0": 0.1, "Omega_m": 0.3, "Omega_r": 8.4e-5, "Omega_L": 0.7}
        },
        "mods": []
    }
    
    # Signal parameters
    if args.test_type == "impulse":
        signal_params = {"t_impulse": 0.4, "width": 0.02}
    elif args.test_type == "step":
        signal_params = {"t_step": 0.4}
    else:  # ramp
        signal_params = {"t_start": 0.3, "t_end": 0.5}
    
    # Create test configurations
    configs = create_test_configs(base_config, args.test_type, signal_params)
    
    # Run causality test
    results = run_causality_test(configs, args.test_type, args.output_dir)
    
    # Analyze causality
    causality_analysis = analyze_causality(results, signal_params, args.test_type)
    
    # Analyze stability  
    stability_analysis = analyze_stability(results)
    
    # Create plots
    plot_causality_responses(results, args.test_type, signal_params, 
                           f"{args.output_dir}/causality_responses.png")
    
    # Summary report
    print(f"\n=== AUDIT SUMMARY ===")
    print(f"Test type: {args.test_type}")
    print(f"Successful runs: {sum(1 for r in results.values() if r.get('success', False))}")
    
    causal_count = sum(1 for r in causality_analysis.values() if r.get('causal', False))
    stable_count = sum(1 for r in stability_analysis.values() if r.get('stable', False))
    
    print(f"Causal responses: {causal_count}/{len(causality_analysis)}")
    print(f"Stable responses: {stable_count}/{len(stability_analysis)}")
    
    # Save results
    audit_results = {
        "test_type": args.test_type,
        "signal_params": signal_params,
        "causality": causality_analysis,
        "stability": stability_analysis
    }
    
    with open(f"{args.output_dir}/audit_results.json", 'w') as f:
        json.dump(audit_results, f, indent=2)
    
    print(f"✅ Audit complete - results saved to {args.output_dir}/")
    return 0

if __name__ == "__main__":
    exit(main())