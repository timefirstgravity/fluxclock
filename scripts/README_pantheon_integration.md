# Pantheon+ Integration for FluxClock

This document describes how to integrate the real Pantheon+ supernova dataset into FluxClock for rigorous data confrontation and model comparison.

## Quick Start

### Option A: Binned Pantheon+ Data (Recommended for initial testing)

```bash
# 1. Convert Pantheon+ to binned CSV format (20 redshift bins)
python scripts/pantheon_binned_to_csv.py --binned --bins 20

# 2. Test ΛCDM baseline model
python -m fluxclock.cli_fit \
  --model examples/fit_pantheon_binned.yaml \
  --sn examples/data/sn_mu_pantheon_binned.csv \
  --report-aicbic \
  --outbase runs/pantheon_binned_baseline

# 3. Test imagination modification
python -m fluxclock.cli_fit \
  --model examples/fit_pantheon_horizon_pressure.yaml \
  --sn examples/data/sn_mu_pantheon_binned.csv \
  --report-aicbic \
  --outbase runs/pantheon_horizon_pressure
```

### Option B: Full Covariance Analysis (Rigorous statistical analysis)

```bash
# 1. Convert subset of Pantheon+ with full covariance matrix
python scripts/pantheon_binned_to_csv.py --subset 200

# 2. Run covariance-aware fitting
python -m fluxclock.cli_fit \
  --model examples/fit_pantheon_full_cov.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv \
  --use-covariance \
  --report-aicbic \
  --outbase runs/pantheon_full_cov
```

## Data Files Generated

- `sn_mu_pantheon_binned.csv`: 17-20 binned redshift points (quick testing)
- `sn_mu_pantheon_full.csv`: Full unbinned dataset or subset (rigorous analysis)  
- `sn_mu_pantheon_full_covariance.txt`: Full covariance matrix (if available)

## Implementation Details

### Script Features: `scripts/pantheon_binned_to_csv.py`

- **Automatic Detection**: Finds Pantheon+ data in standard directory structure
- **Flexible Output**: Supports both binned and unbinned formats
- **Covariance Support**: Preserves full covariance matrices when available
- **Quality Control**: Validates data consistency and reports statistics

### Enhanced Likelihood Functions

- **`chi2_sn_with_offset_cov()`**: Covariance-aware SN distance modulus fitting
- **`chi2_cc_with_scale_cov()`**: Covariance-aware cosmic chronometer fitting  
- **`chi2_bao_with_scale_cov()`**: Covariance-aware BAO fitting
- **Analytic Marginalization**: All functions provide analytic best-fit nuisance parameters

### CLI Enhancements: `fluxclock.cli_fit`

- **`--use-covariance`**: Enable full covariance matrix analysis
- **Auto-detection**: Automatically finds and loads covariance files
- **Graceful Fallback**: Falls back to diagonal uncertainties if covariance fails
- **Statistical Reporting**: Enhanced AIC/BIC with covariance awareness

## Example Results

### Binned Data (17 points)
```json
{
  "sn": {
    "chi2": 16848.96,
    "ndof": 16,
    "beta": 81.794,
    "covariance_used": false
  },
  "combined": {
    "chi2": 16848.96,
    "AIC": 16850.96,
    "BIC": 16851.79,
    "chi2_per_dof": 1053.06
  }
}
```

### Full Covariance (100 points)  
```json
{
  "sn": {
    "chi2": 283.96,
    "ndof": 99,
    "beta": 82.493,
    "covariance_used": true
  },
  "combined": {
    "chi2": 283.96,
    "AIC": 285.96,
    "BIC": 288.56,
    "chi2_per_dof": 2.87
  }
}
```

## Configuration Examples

### Standard ΛCDM Baseline
```yaml
mode: frw
t_end: 12.0
dt: 0.002
params:
  frw:
    H0: 0.07        # ≈70 km/s/Mpc
    Omega_m: 0.315  # Planck+Pantheon value
    Omega_L: 0.685
mods: []
integrator: rk4
```

### Imagination Modification Testing
```yaml
mode: frw
t_end: 12.0
dt: 0.003
params:
  frw:
    H0: 0.07
    Omega_m: 0.3
    Omega_L: 0.7
mods:
  - name: horizon_pressure
    kwargs:
      alpha: 0.02   # Moderate IR suppression
      power: 2.0    # Quadratic form
integrator: rk4
```

## Statistical Framework

### Model Comparison
- **AIC**: Akaike Information Criterion with proper nuisance parameter counting
- **BIC**: Bayesian Information Criterion with sample size correction
- **Combined Constraints**: Multi-dataset χ² combination with full error propagation

### Nuisance Parameter Handling
- **SN Distance Moduli**: Additive offset β (absolute magnitude uncertainty)
- **Cosmic Chronometers**: Multiplicative scale α (H₀ uncertainty)
- **BAO**: Scale factor s=1/r_d (sound horizon uncertainty)

### Covariance Matrix Benefits
- **Realistic Uncertainties**: Proper statistical weights from systematic correlations
- **Improved Precision**: Better parameter constraints through correlation information
- **Model Discrimination**: Enhanced statistical power for model comparison

## Best Practices

### For Quick Testing (Binned Data)
1. Use 15-25 redshift bins for reasonable statistical power
2. Suitable for parameter scans and initial model development
3. Fast computation allows exploration of parameter space

### For Publication-Ready Analysis (Full Covariance)
1. Use subset (100-500 SNe) for computational efficiency
2. Include full systematic covariance for realistic uncertainties  
3. Essential for robust model comparison and parameter constraints

### Critical Parameters
- **t_end ≥ 10.0**: Ensure evolution reaches z≈0 for full redshift coverage
- **dt ≤ 0.005**: Sufficient resolution for accurate distance calculations
- **integrator: rk4**: Maximum numerical accuracy for precise fitting

## Troubleshooting

### Common Issues
- **Matrix Inversion Failures**: Automatically falls back to diagonal uncertainties
- **Evolution Time**: Script warns if t_end too short for data coverage
- **File Not Found**: Check Pantheon repository path in script arguments

### Performance Notes
- **Binned Data**: ~1-2 seconds per fit
- **Full Covariance (100 SNe)**: ~2-5 seconds per fit  
- **Full Dataset (1700 SNe)**: ~10-30 seconds per fit (matrix inversion)

This integration enables FluxClock to perform rigorous statistical analysis using the gold-standard Pantheon+ supernova dataset, providing a robust foundation for testing imagination modifications against observational data.