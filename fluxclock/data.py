# FILE: fluxclock/data.py
from __future__ import annotations
import csv, math
import pathlib
import numpy as np
from typing import Tuple, List, Optional, Dict, Any

def load_cc_Hz_csv(path: str) -> Tuple[List[float], List[float], List[float]]:
    """Cosmic chronometer: CSV with columns z,H,sigma."""
    z, H, s = [], [], []
    with open(path, "r") as f:
        r = csv.DictReader(f)
        for row in r:
            z.append(float(row["z"]))
            H.append(float(row["H"]))
            s.append(float(row["sigma"]))
    return z, H, s

def load_sn_mu_csv(path: str) -> Tuple[List[float], List[float], List[float]]:
    """Supernovae binned: CSV with columns z,mu,sigma."""
    z, mu, s = [], [], []
    with open(path, "r") as f:
        r = csv.DictReader(f)
        for row in r:
            z.append(float(row["z"]))
            mu.append(float(row["mu"]))
            s.append(float(row["sigma"]))
    return z, mu, s

def load_bao_csv(path: str):
    """
    Load BAO points from CSV with columns:
      z,type,value,sigma
    where type ∈ {DM_over_rd, DH_over_rd, DV_over_rd}.
    Lines starting with '#' are ignored.
    Returns list of dicts: {"z":..., "type":..., "value":..., "sigma":...}
    """
    rows = []
    with open(path, "r") as f:
        import csv
        r = csv.DictReader(filter(lambda ln: not ln.strip().startswith("#"), f))
        for row in r:
            rows.append({
                "z": float(row["z"]),
                "type": row["type"].strip(),
                "value": float(row["value"]),
                "sigma": float(row["sigma"]),
            })
    return rows


def load_sn_with_covariance(csv_path: str) -> Dict[str, Any]:
    """
    Load supernova data with optional covariance matrix support.
    
    Args:
        csv_path: Path to CSV file with z,mu,sigma columns
        
    Returns:
        Dictionary with:
        - 'z': redshift array
        - 'mu': distance modulus array  
        - 'sigma': diagonal uncertainty array
        - 'covariance': covariance matrix (if available) or None
        - 'has_covariance': boolean flag
    """
    # Load CSV data
    z, mu, sigma = load_sn_mu_csv(csv_path)
    z = np.array(z)
    mu = np.array(mu) 
    sigma = np.array(sigma)
    
    # Look for covariance matrix file
    csv_path = pathlib.Path(csv_path)
    covariance_file = csv_path.parent / (csv_path.stem + "_covariance.txt")
    
    covariance_matrix = None
    if covariance_file.exists():
        try:
            # Load covariance matrix in Pantheon+ format
            with open(covariance_file, 'r') as f:
                n_matrix = int(f.readline().strip())
                
            if n_matrix == len(z):
                # Load the matrix (skip first line)
                cov_data = np.loadtxt(covariance_file, skiprows=1)
                
                if len(cov_data) == n_matrix * n_matrix:
                    covariance_matrix = cov_data.reshape(n_matrix, n_matrix)
                    print(f"Loaded {n_matrix}×{n_matrix} covariance matrix from {covariance_file}")
                else:
                    print(f"WARNING: Covariance file format error in {covariance_file}")
            else:
                print(f"WARNING: Covariance matrix size ({n_matrix}) doesn't match data size ({len(z)})")
                
        except Exception as e:
            print(f"WARNING: Could not load covariance matrix from {covariance_file}: {e}")
    
    return {
        'z': z,
        'mu': mu,
        'sigma': sigma,
        'covariance': covariance_matrix,
        'has_covariance': covariance_matrix is not None
    }


def load_cc_with_covariance(csv_path: str) -> Dict[str, Any]:
    """
    Load cosmic chronometer data with optional covariance matrix support.
    
    Args:
        csv_path: Path to CSV file with z,H,sigma columns
        
    Returns:
        Dictionary with:
        - 'z': redshift array
        - 'H': Hubble parameter array
        - 'sigma': diagonal uncertainty array
        - 'covariance': covariance matrix (if available) or None
        - 'has_covariance': boolean flag
    """
    # Load CSV data
    z, H, sigma = load_cc_Hz_csv(csv_path)
    z = np.array(z)
    H = np.array(H)
    sigma = np.array(sigma)
    
    # Look for covariance matrix file
    csv_path = pathlib.Path(csv_path)
    covariance_file = csv_path.parent / (csv_path.stem + "_covariance.txt")
    
    covariance_matrix = None
    if covariance_file.exists():
        try:
            # Load covariance matrix in Pantheon+ format
            with open(covariance_file, 'r') as f:
                n_matrix = int(f.readline().strip())
                
            if n_matrix == len(z):
                # Load the matrix (skip first line)
                cov_data = np.loadtxt(covariance_file, skiprows=1)
                
                if len(cov_data) == n_matrix * n_matrix:
                    covariance_matrix = cov_data.reshape(n_matrix, n_matrix)
                    print(f"Loaded {n_matrix}×{n_matrix} covariance matrix from {covariance_file}")
                else:
                    print(f"WARNING: Covariance file format error in {covariance_file}")
            else:
                print(f"WARNING: Covariance matrix size ({n_matrix}) doesn't match data size ({len(z)})")
                
        except Exception as e:
            print(f"WARNING: Could not load covariance matrix from {covariance_file}: {e}")
    
    return {
        'z': z,
        'H': H,
        'sigma': sigma,
        'covariance': covariance_matrix,
        'has_covariance': covariance_matrix is not None
    }