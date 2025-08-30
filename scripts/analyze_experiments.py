#!/usr/bin/env python3
"""
Analyze and rank experimental results from FluxClock data confrontation.

This script parses all fit results and provides AIC/BIC-based model ranking.
"""

import json
import pathlib
import pandas as pd
import argparse
import numpy as np

def load_fit_result(fit_file):
    """Load and parse a fit result JSON file."""
    try:
        with open(fit_file, 'r') as f:
            data = json.load(f)
        return data.get('results', {})
    except Exception as e:
        print(f"Warning: Could not load {fit_file}: {e}")
        return None

def analyze_experiment_directory(exp_dir):
    """Analyze all fit results in an experiment directory."""
    exp_path = pathlib.Path(exp_dir)
    
    if not exp_path.exists():
        print(f"Experiment directory not found: {exp_dir}")
        return None
    
    print(f"Analyzing experiments in: {exp_dir}")
    
    results = []
    
    # Find all fit result files
    fit_files = list(exp_path.glob("**/fit_fit.json"))
    fit_files.extend(list(exp_path.glob("**/*_fit.json")))
    
    print(f"Found {len(fit_files)} fit result files")
    
    for fit_file in sorted(fit_files):
        result = load_fit_result(fit_file)
        if result is None:
            continue
            
        # Extract model info from path
        relative_path = fit_file.relative_to(exp_path)
        model_name = str(relative_path.parent) if relative_path.parent != pathlib.Path('.') else fit_file.stem
        
        # Extract combined statistics
        combined = result.get('combined', {})
        
        # Extract individual dataset results
        cc_result = result.get('cc', {})
        sn_result = result.get('sn', {})
        bao_result = result.get('bao', {})
        
        entry = {
            'model': model_name,
            'chi2': combined.get('chi2'),
            'AIC': combined.get('AIC'), 
            'BIC': combined.get('BIC'),
            'chi2_per_dof': combined.get('chi2_per_dof'),
            'N_data': combined.get('N'),
            'k_nuisance': combined.get('k_nuisance'),
            'cc_chi2': cc_result.get('chi2'),
            'sn_chi2': sn_result.get('chi2'),
            'bao_chi2': bao_result.get('chi2'),
            'sn_beta': sn_result.get('beta'),
            'cc_alpha': cc_result.get('alpha'),
            'bao_rd_Mpc': bao_result.get('r_d_Mpc'),
            'sn_covariance': sn_result.get('covariance_used', False),
            'file': str(fit_file)
        }
        
        results.append(entry)
    
    if not results:
        print("No valid results found")
        return None
        
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(results)
    
    # Remove rows with NaN values in critical columns
    valid_mask = df['AIC'].notna() & df['BIC'].notna() & df['chi2'].notna()
    df_valid = df[valid_mask].copy()
    
    if df_valid.empty:
        print("No valid results after filtering NaN values")
        return df
    
    # Calculate AIC and BIC differences from best model
    best_aic = df_valid['AIC'].min()
    best_bic = df_valid['BIC'].min()
    
    df_valid['Delta_AIC'] = df_valid['AIC'] - best_aic
    df_valid['Delta_BIC'] = df_valid['BIC'] - best_bic
    
    # Sort by AIC (lower is better)
    df_valid = df_valid.sort_values('AIC')
    
    return df_valid

def print_summary(df, top_n=10):
    """Print a summary of the best models."""
    if df is None or df.empty:
        print("No results to summarize")
        return
        
    print("\n" + "="*80)
    print("MODEL RANKING SUMMARY (by AIC)")
    print("="*80)
    
    print(f"{'Rank':<4} {'Model':<25} {'AIC':<8} {'ΔAIC':<8} {'BIC':<8} {'ΔBIC':<8} {'χ²/dof':<8}")
    print("-" * 80)
    
    for i, (idx, row) in enumerate(df.head(top_n).iterrows()):
        rank = i + 1
        model = row['model'][:24]  # Truncate long names
        aic = f"{row['AIC']:.1f}" if pd.notna(row['AIC']) else "NaN"
        delta_aic = f"{row['Delta_AIC']:.1f}" if pd.notna(row['Delta_AIC']) else "NaN"
        bic = f"{row['BIC']:.1f}" if pd.notna(row['BIC']) else "NaN"
        delta_bic = f"{row['Delta_BIC']:.1f}" if pd.notna(row['Delta_BIC']) else "NaN"
        chi2_dof = f"{row['chi2_per_dof']:.2f}" if pd.notna(row['chi2_per_dof']) else "NaN"
        
        print(f"{rank:<4} {model:<25} {aic:<8} {delta_aic:<8} {bic:<8} {delta_bic:<8} {chi2_dof:<8}")
    
    print("\n" + "="*80) 
    print("INTERPRETATION GUIDE")
    print("="*80)
    print("• ΔAIC ≤ 2: Substantial support")
    print("• ΔAIC 2-4: Less support") 
    print("• ΔAIC 4-7: Considerably less support")
    print("• ΔAIC > 10: Essentially no support")
    print("\n• χ²/dof ~ 1: Good fit")
    print("• χ²/dof >> 1: Poor fit (model inadequacy or underestimated errors)")
    print("• χ²/dof << 1: Overfitting or overestimated errors")

def print_detailed_results(df, model_name=None):
    """Print detailed results for a specific model or the best model."""
    if df is None or df.empty:
        return
        
    if model_name:
        row_data = df[df['model'].str.contains(model_name, case=False)]
        if row_data.empty:
            print(f"No model found matching: {model_name}")
            return
        row = row_data.iloc[0]
    else:
        row = df.iloc[0]  # Best model
    
    print("\n" + "="*60)
    print(f"DETAILED RESULTS: {row['model']}")
    print("="*60)
    
    print(f"Overall Statistics:")
    print(f"  • Combined χ² = {row['chi2']:.3f}")
    print(f"  • AIC = {row['AIC']:.3f} (ΔAIC = {row['Delta_AIC']:.3f})")
    print(f"  • BIC = {row['BIC']:.3f} (ΔBIC = {row['Delta_BIC']:.3f})")
    print(f"  • χ²/dof = {row['chi2_per_dof']:.3f}")
    print(f"  • N_data = {row['N_data']}, k_nuisance = {row['k_nuisance']}")
    
    print(f"\nDataset Contributions:")
    if pd.notna(row['cc_chi2']):
        print(f"  • Cosmic Chronometers: χ² = {row['cc_chi2']:.3f}, α = {row.get('cc_alpha', 'N/A')}")
    if pd.notna(row['sn_chi2']):
        cov_status = " (with covariance)" if row.get('sn_covariance') else " (diagonal only)"
        print(f"  • Supernovae: χ² = {row['sn_chi2']:.3f}, β = {row.get('sn_beta', 'N/A'):.3f}{cov_status}")
    if pd.notna(row['bao_chi2']):
        print(f"  • BAO: χ² = {row['bao_chi2']:.3f}, r_d = {row.get('bao_rd_Mpc', 'N/A'):.1e} Mpc")

def main():
    parser = argparse.ArgumentParser(description="Analyze FluxClock experimental results")
    parser.add_argument("--exp-dir", default="runs/exp1", help="Experiment directory")
    parser.add_argument("--top", type=int, default=10, help="Number of top models to show")
    parser.add_argument("--detail", help="Show detailed results for specific model")
    parser.add_argument("--save-csv", help="Save results to CSV file")
    
    args = parser.parse_args()
    
    # Analyze results
    df = analyze_experiment_directory(args.exp_dir)
    
    if df is not None and not df.empty:
        print_summary(df, args.top)
        
        if args.detail:
            print_detailed_results(df, args.detail)
        else:
            print_detailed_results(df)  # Show best model details
        
        if args.save_csv:
            df.to_csv(args.save_csv, index=False)
            print(f"\nResults saved to: {args.save_csv}")
    
    print(f"\nAnalysis complete. Found {len(df) if df is not None else 0} valid results.")

if __name__ == "__main__":
    main()