#!/usr/bin/env python3
"""
Generate redshift drift prediction cards for winning FluxClock models.

This script creates falsifiable observational signatures by computing
the predicted redshift drift for different imagination modifications.
"""

import numpy as np
import matplotlib.pyplot as plt
import yaml
import argparse
import pathlib
import sys
import os

# Add FluxClock to path
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from fluxclock.background import run_background_from_cfg

def generate_redshift_drift_prediction(config_file, output_file, model_name="Model", H0_kmsmpc=70.0):
    """
    Generate redshift drift prediction card for a given model configuration.
    
    Args:
        config_file: Path to YAML configuration file
        output_file: Output PNG file path
        model_name: Descriptive name for the model
        H0_kmsmpc: Hubble constant in km/s/Mpc units
    """
    # Load configuration
    with open(config_file, 'r') as f:
        cfg = yaml.safe_load(f)
    
    # Ensure sufficient evolution time
    if cfg.get('t_end', 0) < 12.0:
        cfg['t_end'] = 12.0
    
    print(f"Generating prediction for {model_name}...")
    
    # Evaluate model over redshift range
    z = np.linspace(0, 2.0, 200)
    try:
        pred = run_background_from_cfg(cfg, z_eval=z, code_time_sec=1.0)
        
        # Compute redshift drift: ż = H₀(1+z) - H(z)
        # This is the observable quantity for next-generation telescopes
        z_dot = H0_kmsmpc * (1 + z) - pred["H"]  # km/s/Mpc units
        
        # Create prediction card plot
        plt.figure(figsize=(10, 6))
        plt.plot(z, z_dot, 'b-', linewidth=2, label=f'{model_name}')
        plt.axhline(0, ls='--', color='gray', alpha=0.7, label='No drift (standard)')
        
        plt.xlabel('Redshift z', fontsize=12)
        plt.ylabel('Redshift Drift ż [km/s/Mpc]', fontsize=12)
        plt.title(f'Redshift Drift Prediction: {model_name}', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=11)
        
        # Add annotation about observability
        plt.text(0.05, 0.95, 'Observable with:\n• ELT (~2030)\n• TMT (~2028)\n• 39m telescopes', 
                transform=plt.gca().transAxes, fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        # Calculate key statistics
        z_drift_max = np.max(np.abs(z_dot))
        z_at_max = z[np.argmax(np.abs(z_dot))]
        
        print(f"✓ Generated {output_file}")
        print(f"  Max |drift|: {z_drift_max:.3f} km/s/Mpc at z={z_at_max:.3f}")
        
        return {
            'max_drift': z_drift_max,
            'z_at_max_drift': z_at_max,
            'model_name': model_name,
            'config_file': str(config_file)
        }
        
    except Exception as e:
        print(f"✗ Failed to generate prediction for {model_name}: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate redshift drift prediction cards")
    parser.add_argument("--config", required=True, help="YAML configuration file")
    parser.add_argument("--output", required=True, help="Output PNG file")
    parser.add_argument("--name", default="Model", help="Model name for plot title")
    parser.add_argument("--H0", type=float, default=70.0, help="H0 in km/s/Mpc")
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    output_path = pathlib.Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate prediction card
    result = generate_redshift_drift_prediction(
        args.config, args.output, args.name, args.H0
    )
    
    if result:
        print(f"\nPrediction card ready: {args.output}")
        print(f"Peak falsifiable signature: {result['max_drift']:.3f} km/s/Mpc at z={result['z_at_max_drift']:.3f}")
    else:
        print(f"\nFailed to generate prediction card")
        sys.exit(1)

if __name__ == "__main__":
    main()