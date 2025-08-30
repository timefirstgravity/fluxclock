# FILE: fluxclock/likelihoods.py
from __future__ import annotations
import numpy as np
from scipy.linalg import solve, LinAlgError
from typing import Tuple, Optional
import pathlib

def chi2_cc_with_scale(H_model, H_data, sigma) -> Tuple[float, float]:
    """
    Analytic best-fit multiplicative scale alpha for H:
    minimize sum(((alpha Hm - Hd)/sig)^2). Returns (chi2_min, alpha*).
    """
    Hm = np.asarray(H_model, float); Hd = np.asarray(H_data, float); s = np.asarray(sigma, float)
    w = 1.0/np.maximum(s, 1e-30)**2
    num = np.sum(w * Hd * Hm)
    den = np.sum(w * Hm * Hm)
    alpha = num/den if den>0 else 1.0
    chi2 = np.sum(w * (alpha*Hm - Hd)**2)
    return float(chi2), float(alpha)

def chi2_sn_with_offset(mu_model, mu_data, sigma) -> Tuple[float, float]:
    """
    Analytic best-fit additive offset beta for SN distance moduli:
    minimize sum(((mu_m + beta - mu_d)/sig)^2). Returns (chi2_min, beta*).
    """
    mm = np.asarray(mu_model, float); md = np.asarray(mu_data, float); s = np.asarray(sigma, float)
    w = 1.0/np.maximum(s, 1e-30)**2
    beta = np.sum(w * (md - mm)) / np.sum(w)
    chi2 = np.sum(w * (mm + beta - md)**2)
    return float(chi2), float(beta)

def chi2_with_scale(model, data, sigma):
    """
    Analytic best-fit multiplicative scale 's' for y = s * model to match 'data':
      minimize Σ((s*m_i - d_i)/σ_i)^2.
    Returns (chi2_min, s*).
    """
    m = np.asarray(model, float); d = np.asarray(data, float); s = np.asarray(sigma, float)
    w = 1.0 / np.maximum(s, 1e-30)**2
    num = np.sum(w * d * m)
    den = np.sum(w * m * m)
    s_hat = num / den if den > 0 else 1.0
    chi2 = np.sum(w * (s_hat*m - d)**2)
    return float(chi2), float(s_hat)


def load_covariance_matrix(covariance_file: str) -> Optional[np.ndarray]:
    """
    Load covariance matrix from file in Pantheon+ format.
    
    Args:
        covariance_file: Path to covariance file
        
    Returns:
        Covariance matrix or None if file doesn't exist
    """
    covariance_file = pathlib.Path(covariance_file)
    
    if not covariance_file.exists():
        return None
    
    try:
        # First line contains matrix size
        with open(covariance_file, 'r') as f:
            n_matrix = int(f.readline().strip())
            
        # Load the matrix (skip first line)
        cov_data = np.loadtxt(covariance_file, skiprows=1)
        
        if len(cov_data) == n_matrix * n_matrix:
            # Reshape to matrix form
            cov_matrix = cov_data.reshape(n_matrix, n_matrix)
            return cov_matrix
        else:
            print(f"WARNING: Covariance file format error in {covariance_file}")
            return None
            
    except Exception as e:
        print(f"WARNING: Could not load covariance matrix from {covariance_file}: {e}")
        return None


def chi2_sn_with_offset_cov(mu_model, mu_data, covariance_matrix) -> Tuple[float, float]:
    """
    Covariance-aware analytic best-fit additive offset beta for SN distance moduli.
    
    Minimizes: (μ_model + β - μ_data)ᵀ C⁻¹ (μ_model + β - μ_data)
    
    Args:
        mu_model: Model distance moduli  
        mu_data: Observed distance moduli
        covariance_matrix: N×N covariance matrix
        
    Returns:
        Tuple of (chi2_min, beta_optimal)
    """
    mu_m = np.asarray(mu_model, float)
    mu_d = np.asarray(mu_data, float)
    C = np.asarray(covariance_matrix, float)
    
    try:
        # Compute inverse covariance matrix
        C_inv = np.linalg.inv(C)
        
        # Vector of ones for marginalization
        ones = np.ones_like(mu_d)
        
        # Analytic solution for best-fit offset:
        # β* = (1ᵀ C⁻¹ 1)⁻¹ 1ᵀ C⁻¹ (μ_data - μ_model)
        ones_C_inv_ones = ones.T @ C_inv @ ones
        beta_optimal = (ones.T @ C_inv @ (mu_d - mu_m)) / ones_C_inv_ones
        
        # Residual with optimal offset
        residual = mu_m + beta_optimal - mu_d
        
        # χ² = residualᵀ C⁻¹ residual
        chi2 = residual.T @ C_inv @ residual
        
        return float(chi2), float(beta_optimal)
        
    except LinAlgError as e:
        print(f"WARNING: Covariance matrix inversion failed: {e}")
        # Fall back to diagonal approximation
        sigma_diag = np.sqrt(np.diag(C))
        return chi2_sn_with_offset(mu_model, mu_data, sigma_diag)


def chi2_cc_with_scale_cov(H_model, H_data, covariance_matrix) -> Tuple[float, float]:
    """
    Covariance-aware analytic best-fit multiplicative scale alpha for cosmic chronometer H(z).
    
    Minimizes: (α H_model - H_data)ᵀ C⁻¹ (α H_model - H_data)
    
    Args:
        H_model: Model Hubble parameters
        H_data: Observed Hubble parameters  
        covariance_matrix: N×N covariance matrix
        
    Returns:
        Tuple of (chi2_min, alpha_optimal)
    """
    H_m = np.asarray(H_model, float)
    H_d = np.asarray(H_data, float)
    C = np.asarray(covariance_matrix, float)
    
    try:
        # Compute inverse covariance matrix
        C_inv = np.linalg.inv(C)
        
        # Analytic solution for best-fit scale:
        # α* = (H_mᵀ C⁻¹ H_m)⁻¹ H_mᵀ C⁻¹ H_data
        H_m_C_inv_H_m = H_m.T @ C_inv @ H_m
        alpha_optimal = (H_m.T @ C_inv @ H_d) / H_m_C_inv_H_m
        
        # Residual with optimal scale
        residual = alpha_optimal * H_m - H_d
        
        # χ² = residualᵀ C⁻¹ residual  
        chi2 = residual.T @ C_inv @ residual
        
        return float(chi2), float(alpha_optimal)
        
    except LinAlgError as e:
        print(f"WARNING: Covariance matrix inversion failed: {e}")
        # Fall back to diagonal approximation
        sigma_diag = np.sqrt(np.diag(C))
        return chi2_cc_with_scale(H_model, H_data, sigma_diag)


def chi2_bao_with_scale_cov(bao_model, bao_data, covariance_matrix) -> Tuple[float, float]:
    """
    Covariance-aware analytic best-fit scale s=1/rd for BAO measurements.
    
    Minimizes: (s * bao_model - bao_data)ᵀ C⁻¹ (s * bao_model - bao_data)
    
    Args:
        bao_model: Model BAO ratios (DM/rd, DH/rd, DV/rd)
        bao_data: Observed BAO ratios
        covariance_matrix: N×N covariance matrix
        
    Returns:
        Tuple of (chi2_min, s_optimal)  
    """
    bao_m = np.asarray(bao_model, float)
    bao_d = np.asarray(bao_data, float)
    C = np.asarray(covariance_matrix, float)
    
    try:
        # Compute inverse covariance matrix
        C_inv = np.linalg.inv(C)
        
        # Analytic solution for best-fit scale:
        # s* = (bao_mᵀ C⁻¹ bao_m)⁻¹ bao_mᵀ C⁻¹ bao_data
        bao_m_C_inv_bao_m = bao_m.T @ C_inv @ bao_m
        s_optimal = (bao_m.T @ C_inv @ bao_d) / bao_m_C_inv_bao_m
        
        # Residual with optimal scale
        residual = s_optimal * bao_m - bao_d
        
        # χ² = residualᵀ C⁻¹ residual
        chi2 = residual.T @ C_inv @ residual
        
        return float(chi2), float(s_optimal)
        
    except LinAlgError as e:
        print(f"WARNING: Covariance matrix inversion failed: {e}")
        # Fall back to diagonal approximation
        sigma_diag = np.sqrt(np.diag(C))
        return chi2_with_scale(bao_model, bao_data, sigma_diag)