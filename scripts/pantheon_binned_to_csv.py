#!/usr/bin/env python3
"""
Convert Pantheon+ supernova data to FluxClock CSV format.

Supports both full unbinned data and binned data.

Usage: 
    python scripts/pantheon_binned_to_csv.py [--pantheon-path PATH] [--binned] [--subset N]
"""

import csv
import numpy as np
import sys
import pathlib
import argparse

def load_pantheon_full_data(pantheon_path):
    """
    Load full Pantheon+ data from the main data file.
    
    Args:
        pantheon_path: Path to Pantheon repository
        
    Returns:
        Tuple of (z, mu, sigma_diagonal, covariance_matrix)
    """
    pantheon_path = pathlib.Path(pantheon_path)
    
    # Look for main Pantheon+ data file
    data_dir = pantheon_path / "Pantheon+_Data" / "4_DISTANCES_AND_COVAR"
    
    if not data_dir.exists():
        raise FileNotFoundError(f"Pantheon+ data directory not found: {data_dir}")
    
    # Main data file
    data_file = data_dir / "Pantheon+SH0ES.dat"
    if not data_file.exists():
        raise FileNotFoundError(f"Main data file not found: {data_file}")
    
    print(f"Reading Pantheon+ data from: {data_file}")
    
    # Load data (skip header row)
    data = np.loadtxt(data_file, skiprows=1, dtype=str)
    print(f"Loaded {len(data)} supernovae from Pantheon+SH0ES.dat")
    
    # Extract columns by position (from README)
    # Column indices (0-based):
    # zHD (col 2), MU_SH0ES (col 10), MU_SH0ES_ERR_DIAG (col 11)
    z = data[:, 2].astype(float)          # zHD - Hubble Diagram Redshift
    mu = data[:, 10].astype(float)        # MU_SH0ES - distance modulus
    sigma_diag = data[:, 11].astype(float)  # MU_SH0ES_ERR_DIAG - diagonal uncertainties
    
    print(f"Redshift range: {z.min():.4f} - {z.max():.4f}")
    print(f"Distance modulus range: {mu.min():.3f} - {mu.max():.3f}")
    print(f"Diagonal uncertainty range: {sigma_diag.min():.4f} - {sigma_diag.max():.4f}")
    
    # Load covariance matrix
    cov_file = data_dir / "Pantheon+SH0ES_STAT+SYS.cov"
    if cov_file.exists():
        print(f"Loading full covariance matrix from: {cov_file}")
        
        # First line contains matrix size
        with open(cov_file, 'r') as f:
            n_matrix = int(f.readline().strip())
            
        # Load the matrix (skip first line)
        cov_data = np.loadtxt(cov_file, skiprows=1)
        
        if len(cov_data) == n_matrix * n_matrix:
            # Reshape to matrix form
            cov_matrix = cov_data.reshape(n_matrix, n_matrix)
            print(f"Loaded {n_matrix}x{n_matrix} covariance matrix")
            
            # Check if matrix size matches data
            if n_matrix == len(data):
                print("Covariance matrix size matches data perfectly")
            else:
                print(f"WARNING: Covariance matrix size ({n_matrix}) != data size ({len(data)})")
                print("Using diagonal uncertainties only")
                cov_matrix = None
        else:
            print(f"ERROR: Expected {n_matrix*n_matrix} elements, got {len(cov_data)}")
            cov_matrix = None
    else:
        print("No covariance matrix found, using diagonal uncertainties only")
        cov_matrix = None
    
    return z, mu, sigma_diag, cov_matrix

def create_binned_data(z, mu, sigma, n_bins=20):
    """
    Create binned version of the data for quick testing.
    
    Args:
        z: redshift array
        mu: distance modulus array  
        sigma: uncertainty array
        n_bins: number of redshift bins
        
    Returns:
        Tuple of (z_binned, mu_binned, sigma_binned)
    """
    print(f"Creating {n_bins} redshift bins...")
    
    # Create redshift bins
    z_edges = np.linspace(z.min(), z.max(), n_bins + 1)
    z_centers = 0.5 * (z_edges[1:] + z_edges[:-1])
    
    mu_binned = []
    sigma_binned = []
    z_binned = []
    
    for i in range(n_bins):
        mask = (z >= z_edges[i]) & (z < z_edges[i+1])
        
        if np.sum(mask) > 0:
            # Weighted average within bin (inverse variance weighting)
            weights = 1.0 / sigma[mask]**2
            mu_bin = np.average(mu[mask], weights=weights)
            
            # Uncertainty of weighted mean
            sigma_bin = 1.0 / np.sqrt(np.sum(weights))
            
            z_binned.append(z_centers[i])
            mu_binned.append(mu_bin)
            sigma_binned.append(sigma_bin)
    
    z_binned = np.array(z_binned)
    mu_binned = np.array(mu_binned)
    sigma_binned = np.array(sigma_binned)
    
    print(f"Created {len(z_binned)} bins")
    return z_binned, mu_binned, sigma_binned

def convert_pantheon_to_csv(pantheon_path, output_file=None, binned=False, n_bins=20, subset=None):
    """
    Convert Pantheon+ supernova data to FluxClock CSV format.
    
    Args:
        pantheon_path: Path to Pantheon repository
        output_file: Output CSV file path (optional)
        binned: Create binned version for quick testing
        n_bins: Number of bins if binned=True
        subset: Use only first N data points (for testing)
    
    Returns:
        Path to output file
    """
    # Load full Pantheon+ data
    z, mu, sigma_diag, cov_matrix = load_pantheon_full_data(pantheon_path)
    
    # Apply subset if requested
    if subset is not None:
        print(f"Using subset of first {subset} data points")
        z = z[:subset]
        mu = mu[:subset]
        sigma_diag = sigma_diag[:subset]
        if cov_matrix is not None:
            cov_matrix = cov_matrix[:subset, :subset]
    
    # Create binned version if requested
    if binned:
        z, mu, sigma_diag = create_binned_data(z, mu, sigma_diag, n_bins)
        cov_matrix = None  # Binning destroys covariance structure
        suffix = "_binned"
    else:
        suffix = "_full"
    
    # Determine output file
    if output_file is None:
        output_file = pathlib.Path(f"examples/data/sn_mu_pantheon{suffix}.csv")
    else:
        output_file = pathlib.Path(output_file)
    
    # Create output directory
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Write CSV file
    with open(output_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["z", "mu", "sigma"])
        writer.writerows(zip(z, mu, sigma_diag))
    
    print(f"Wrote {len(z)} data points to {output_file}")
    
    # Save covariance matrix if available
    if cov_matrix is not None:
        cov_file = output_file.parent / (output_file.stem + "_covariance.txt")
        print(f"Saving covariance matrix to {cov_file}")
        
        # Save in the same format as Pantheon+
        with open(cov_file, 'w') as f:
            f.write(f"{len(cov_matrix)}\n")
            np.savetxt(f, cov_matrix.flatten(), fmt='%.6e')
    
    return output_file

def main():
    parser = argparse.ArgumentParser(description="Convert Pantheon+ data to FluxClock CSV format")
    parser.add_argument("--pantheon-path", 
                       default="/Users/adam/Desktop/time_first_gravity/src/snfit_Pantheon/pantheon_official",
                       help="Path to Pantheon repository")
    parser.add_argument("--output", "-o",
                       help="Output CSV file path")
    parser.add_argument("--binned", action="store_true",
                       help="Create binned version for quick testing")
    parser.add_argument("--bins", type=int, default=20,
                       help="Number of redshift bins (default: 20)")
    parser.add_argument("--subset", type=int,
                       help="Use only first N data points (for testing)")
    
    args = parser.parse_args()
    
    try:
        output_file = convert_pantheon_to_csv(
            args.pantheon_path, 
            args.output, 
            binned=args.binned,
            n_bins=args.bins,
            subset=args.subset
        )
        
        suffix = "binned" if args.binned else "full"
        print(f"\nSuccess! Converted Pantheon+ {suffix} data to {output_file}")
        print("\nYou can now run:")
        print(f"python -m fluxclock.cli_fit --model examples/frw_realistic_baseline.yaml --sn {output_file} --report-aicbic --outbase runs/fit_pantheon_{suffix}")
        
        if not args.binned:
            cov_file = output_file.parent / (output_file.stem + "_covariance.txt")
            if cov_file.exists():
                print("\nFor full covariance analysis, use the enhanced likelihood functions (coming next).")
                
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()