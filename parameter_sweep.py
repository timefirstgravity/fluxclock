#!/usr/bin/env python3
"""
Parameter sweep script for FluxClock imagination mods
"""
import numpy as np
import yaml
import os
import subprocess
import json
from pathlib import Path

def create_config(base_config, mod_params, outname):
    """Create a configuration file with modified parameters"""
    config = base_config.copy()
    
    # Update mod parameters
    for i, mod in enumerate(config['mods']):
        if mod['name'] in mod_params:
            mod['kwargs'].update(mod_params[mod['name']])
    
    config_path = f"sweep_configs/{outname}.yaml"
    os.makedirs("sweep_configs", exist_ok=True)
    
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    return config_path

def run_simulation(config_path, outbase):
    """Run a single simulation"""
    cmd = f"python -m fluxclock.cli {config_path} --outbase {outbase}"
    result = subprocess.run(cmd.split(), capture_output=True, text=True)
    return result.returncode == 0

def analyze_result(npz_path):
    """Extract key metrics from simulation result"""
    try:
        data = np.load(npz_path)
        
        # Global slope analysis (only if phi_global has data)
        phi_global_slope = 0.0
        if 'phi_global' in data and len(data['phi_global']) > 1:
            phi_global_slope = np.polyfit(data['t'][:len(data['phi_global'])], data['phi_global'], 1)[0]
        
        # Flux analysis (if available)
        max_flux = 0.0
        if 'flux_moment' in data and len(data['flux_moment']) > 0:
            max_flux = np.max(np.abs(data['flux_moment']))
        
        return {
            'phi_global_slope': float(phi_global_slope),
            'max_flux_moment': float(max_flux),
            'success': True
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}

def time_form_factor_sweep():
    """Sweep time_form_factor parameters: tau and stages"""
    print("=== TIME FORM FACTOR SWEEP ===")
    
    base_config = {
        'mode': 'frw',
        't_end': 1.5,
        'dt': 0.001,
        'a0': 1.0,
        'params': {
            'frw': {'H0': 0.07, 'Omega_m': 0.0, 'Omega_r': 0.0, 'Omega_L': 1.0}
        },
        'mods': [
            {'name': 'time_form_factor', 'kwargs': {'tau': 0.2, 'stages': 3}}
        ]
    }
    
    # Parameter ranges
    tau_values = [0.05, 0.1, 0.2, 0.3, 0.5, 0.8]
    stage_values = [1, 2, 3, 4, 5]
    
    results = []
    
    for tau in tau_values:
        for stages in stage_values:
            params = {'time_form_factor': {'tau': tau, 'stages': stages}}
            outname = f"timeform_tau{tau}_s{stages}"
            
            config_path = create_config(base_config, params, outname)
            outbase = f"sweeps/{outname}"
            os.makedirs("sweeps", exist_ok=True)
            
            print(f"Running tau={tau}, stages={stages}...")
            if run_simulation(config_path, outbase):
                metrics = analyze_result(f"{outbase}.npz")
                metrics.update({'tau': tau, 'stages': stages})
                results.append(metrics)
            else:
                print(f"  Failed: tau={tau}, stages={stages}")
    
    return results

def horizon_pressure_sweep():
    """Sweep horizon_pressure parameters: alpha and power"""
    print("\n=== HORIZON PRESSURE SWEEP ===")
    
    base_config = {
        'mode': 'frw',
        't_end': 1.5,
        'dt': 0.001,
        'a0': 1.0,
        'params': {
            'frw': {'H0': 0.07, 'Omega_m': 0.0, 'Omega_r': 0.0, 'Omega_L': 1.0}
        },
        'mods': [
            {'name': 'horizon_pressure', 'kwargs': {'alpha': 0.05, 'power': 2.0}}
        ]
    }
    
    # Parameter ranges
    alpha_values = [0.01, 0.03, 0.05, 0.08, 0.1, 0.15, 0.2]
    power_values = [1.0, 1.5, 2.0, 2.5, 3.0]
    
    results = []
    
    for alpha in alpha_values:
        for power in power_values:
            params = {'horizon_pressure': {'alpha': alpha, 'power': power}}
            outname = f"horizon_a{alpha}_p{power}"
            
            config_path = create_config(base_config, params, outname)
            outbase = f"sweeps/{outname}"
            
            print(f"Running alpha={alpha}, power={power}...")
            if run_simulation(config_path, outbase):
                metrics = analyze_result(f"{outbase}.npz")
                metrics.update({'alpha': alpha, 'power': power})
                results.append(metrics)
            else:
                print(f"  Failed: alpha={alpha}, power={power}")
    
    return results

def k_form_factor_sweep():
    """Sweep k_form_factor parameters: k_c and nu"""
    print("\n=== K FORM FACTOR SWEEP ===")
    
    base_config = {
        'mode': 'local',
        't_end': 2.0,
        'dt': 0.002,
        'nr': 256,
        'r_min': 0.0,
        'r_max': 1.0,
        'params': {
            'local_source': {
                'A': 1.0, 't0': 1.0, 'sigma_t': 0.05, 
                'r0': 0.5, 'sigma_r': 0.08
            }
        },
        'mods': [
            {'name': 'k_form_factor', 'kwargs': {'k_c': 20.0, 'nu': 2.0}},
            {'name': 'flux_highpass', 'kwargs': {'tau': 0.05}}
        ]
    }
    
    # Parameter ranges
    k_c_values = [5.0, 10.0, 15.0, 20.0, 30.0, 50.0]
    nu_values = [1.0, 1.5, 2.0, 2.5, 3.0]
    
    results = []
    
    for k_c in k_c_values:
        for nu in nu_values:
            params = {'k_form_factor': {'k_c': k_c, 'nu': nu}}
            outname = f"kform_kc{k_c}_nu{nu}"
            
            config_path = create_config(base_config, params, outname)
            outbase = f"sweeps/{outname}"
            
            print(f"Running k_c={k_c}, nu={nu}...")
            if run_simulation(config_path, outbase):
                metrics = analyze_result(f"{outbase}.npz")
                metrics.update({'k_c': k_c, 'nu': nu})
                results.append(metrics)
            else:
                print(f"  Failed: k_c={k_c}, nu={nu}")
    
    return results

def save_sweep_results(results, filename):
    """Save sweep results to JSON"""
    with open(f"sweeps/{filename}", 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to sweeps/{filename}")

def main():
    """Run all parameter sweeps"""
    print("Starting FluxClock parameter sweeps...")
    
    # Time form factor sweep
    timeform_results = time_form_factor_sweep()
    save_sweep_results(timeform_results, 'timeform_sweep.json')
    
    # Horizon pressure sweep  
    horizon_results = horizon_pressure_sweep()
    save_sweep_results(horizon_results, 'horizon_sweep.json')
    
    # K form factor sweep
    kform_results = k_form_factor_sweep()
    save_sweep_results(kform_results, 'kform_sweep.json')
    
    print(f"\n=== SWEEP SUMMARY ===")
    print(f"Time form factor: {len(timeform_results)} successful runs")
    print(f"Horizon pressure: {len(horizon_results)} successful runs")
    print(f"K form factor: {len(kform_results)} successful runs")
    print(f"\nResults saved in sweeps/ directory")

if __name__ == "__main__":
    main()