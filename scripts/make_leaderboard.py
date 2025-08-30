#!/usr/bin/env python
"""
Generate a leaderboard of all model fits ranked by BIC/AIC
Auto-summarizes all *_fit.json files in runs/
"""

import json
import glob
import os
import sys

def extract_model_info(filepath):
    """Extract model information from fit file"""
    try:
        with open(filepath) as f:
            data = json.load(f)
        
        # Get results
        res = data.get("results", {}).get("combined", {})
        
        # Extract model name from path
        model_name = os.path.basename(filepath).replace("_fit.json", "")
        dir_name = os.path.basename(os.path.dirname(filepath))
        
        # Special handling for known models
        if "baseline" in model_name or "lcdm" in model_name.lower():
            model_type = "ΛCDM"
        elif "hp" in model_name or "horizon" in model_name:
            model_type = "Horizon Pressure"
            # Try to extract alpha value
            if "a0." in model_name:
                alpha = model_name.split("a")[1].split("_")[0]
                model_type = f"HP α={alpha}"
        elif "timeform" in model_name or "tf" in model_name:
            model_type = "Time-Form Factor"
        elif "sequester" in model_name:
            model_type = "Clock Sequester"
        else:
            model_type = model_name
        
        return {
            "model": model_type,
            "name": model_name,
            "dir": dir_name,
            "BIC": res.get("BIC", 1e9),
            "AIC": res.get("AIC", 1e9),
            "chi2": res.get("chi2", 1e9),
            "chi2_per_dof": res.get("chi2_per_dof", 1e9),
            "N": res.get("N", 0),
            "file": filepath
        }
    except Exception as e:
        print(f"Warning: Could not parse {filepath}: {e}", file=sys.stderr)
        return None

def main():
    # Find all fit files
    fit_files = glob.glob("runs/**/*_fit.json", recursive=True)
    
    if not fit_files:
        print("No fit files found in runs/")
        return
    
    # Extract info from each file
    rows = []
    for filepath in fit_files:
        info = extract_model_info(filepath)
        if info and info["BIC"] < 1e8:  # Filter out failed fits
            rows.append(info)
    
    if not rows:
        print("No valid fit results found")
        return
    
    # Sort by BIC (lower is better)
    rows.sort(key=lambda x: x["BIC"])
    
    # Print markdown table
    print("# FluxClock Model Leaderboard")
    print(f"\nTotal models evaluated: {len(rows)}")
    print("\n## Ranking by BIC (Bayesian Information Criterion)\n")
    print("| Rank | Model | BIC | AIC | χ²/dof | N | Directory |")
    print("|-----:|:------|----:|----:|-------:|--:|:----------|")
    
    best_bic = rows[0]["BIC"]
    for i, row in enumerate(rows, 1):
        delta_bic = row["BIC"] - best_bic
        star = "⭐" if delta_bic < 2 else ""
        print(f"| {i} | {row['model']} {star} | {row['BIC']:.2f} | {row['AIC']:.2f} | "
              f"{row['chi2_per_dof']:.2f} | {row['N']} | `{row['dir']}` |")
    
    # Print interpretation guide
    print("\n## Interpretation Guide\n")
    print("- ⭐ indicates ΔBIC < 2 (statistically equivalent to best model)")
    print("- ΔBIC < 2: No preference")
    print("- 2 < ΔBIC < 6: Positive evidence against model")
    print("- 6 < ΔBIC < 10: Strong evidence against model")
    print("- ΔBIC > 10: Very strong evidence against model")
    
    # Print top models summary
    print("\n## Top Models Summary\n")
    equivalent_models = [r for r in rows if r["BIC"] - best_bic < 2]
    print(f"**{len(equivalent_models)} statistically equivalent models** (ΔBIC < 2):\n")
    for row in equivalent_models:
        delta = row["BIC"] - best_bic
        print(f"- **{row['model']}**: BIC = {row['BIC']:.2f} (ΔBIC = {delta:.2f})")
    
    # Save as JSON for programmatic access
    output = {
        "leaderboard": rows,
        "best_model": rows[0],
        "equivalent_models": equivalent_models,
        "ranking_criterion": "BIC"
    }
    
    with open("runs/leaderboard.json", "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nJSON leaderboard saved to runs/leaderboard.json")

if __name__ == "__main__":
    main()