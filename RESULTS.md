# FluxClock Results: Data v1 Production
## Horizon Pressure as Statistically Equivalent Alternative to ΛCDM

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![Data](https://img.shields.io/badge/Data-v1-green.svg)](DATA_V1_LOCK.yaml)
[![Status](https://img.shields.io/badge/Status-Production-brightgreen.svg)](runs/DATA_V1_PRODUCTION_SUMMARY.md)

---

## One-Line Result

**Horizon Pressure (α=0.015) is statistically equivalent to ΛCDM** on current SN+BAO+CC data (ΔAIC = -0.050) while predicting **measurable redshift-drift differences** detectable by 2040-2050.

---

## 📊 Key Results

### Statistical Comparison
| Model | AIC | BIC | χ²/dof | Interpretation |
|-------|-----|-----|--------|----------------|
| **ΛCDM** | 327.607 | 336.115 | 2.615 | Baseline |
| **HP α=0.015** | 327.557 | 336.065 | 2.614 | **Statistically equivalent** |
| **Difference** | -0.050 | -0.050 | -0.000 | No preference (|ΔAIC| < 2) |

### Physical Parameters (All in Valid Ranges)
- **CC scale**: α ≈ 0.997 ✅
- **SN offset**: β ≈ 0.051 mag ✅  
- **BAO horizon**: r_d ≈ 144 Mpc ✅

---

## 📁 Production Files

### Core Results
- [`DATA_V1_LOCK.yaml`](DATA_V1_LOCK.yaml) - Frozen configuration
- [`runs/DATA_V1_PRODUCTION_SUMMARY.md`](runs/DATA_V1_PRODUCTION_SUMMARY.md) - Complete statistics
- [`runs/production_prediction_cards.png`](runs/production_prediction_cards.png) - Visual comparison
- [`runs/drift_forecast.png`](runs/drift_forecast.png) - Redshift drift detectability

### Model Fits
- **ΛCDM**: [`runs/production_lcdm_fit.json`](runs/production_lcdm_fit.json)
- **HP α=0.015**: [`runs/production_real_fit.json`](runs/production_real_fit.json)

### Analysis Products
- [`runs/profile_alpha/profile.png`](runs/profile_alpha/profile.png) - Parameter likelihood
- [`runs/LEADERBOARD.md`](runs/LEADERBOARD.md) - All models ranked
- [`runs/drift_forecast.json`](runs/drift_forecast.json) - Numerical predictions

---

## 🔬 Observational Data

### Datasets Used (Real Data)
- **Supernovae**: Pantheon+ (100 binned, with covariance)
- **BAO**: SDSS DR16 BAO-only (11 points, corrected)
- **Cosmic Chronometers**: Moresco+LEGA-C (15 points)

### Data Quality
- **Fixed BAO issue**: MGS z=0.15 DV/rd only (not DM/DH)
- **Calibration**: `--code-time-sec 3.085678e16` (critical!)
- **All fits converged** with physical parameters

---

## Reproduction Commands

### Run ΛCDM Baseline
```bash
python -m fluxclock.cli_fit \
  --model examples/baseline_lcdm.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
  --cc examples/data/cc_Hz_real_curated.csv \
  --bao examples/data/bao_sdss_corrected.csv \
  --code-time-sec 3.085678e16 \
  --report-aicbic \
  --outbase runs/reproduce_lcdm
```

### Run Horizon Pressure α=0.015
```bash
python -m fluxclock.cli_fit \
  --model profiles/production_hp015.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
  --cc examples/data/cc_Hz_real_curated.csv \
  --bao examples/data/bao_sdss_corrected.csv \
  --code-time-sec 3.085678e16 \
  --report-aicbic \
  --outbase runs/reproduce_hp015
```

---

## Falsifiable Predictions

### Observable Differences (Maximum)
- **H(z)**: 1.5 km/s/Mpc at z~3
- **μ(z)**: 0.005 mag at z~2
- **dz/dt**: 0.0065 × 10⁻¹⁰/yr at z~3

### Detection Timeline
- **2030-2040**: SNR ~ 2 (marginal detection)
- **2040-2050**: SNR ~ 20 (5σ discrimination)
- **Required**: 0.01 cm/s/yr precision over 20 years

---

## Key Plots

### 1. Model Comparison
![Prediction Cards](runs/production_prediction_cards.png)

### 2. Redshift Drift Forecast
![Drift Forecast](runs/drift_forecast.png)

### 3. Parameter Profile
![Alpha Profile](runs/profile_alpha/profile.png)

---

## Citations

### Data Sources
- **Pantheon+**: Scolnic et al. (2022) [arXiv:2112.03863](https://arxiv.org/abs/2112.03863)
- **SDSS DR16 BAO**: eBOSS Collaboration (2021) [arXiv:2007.08991](https://arxiv.org/abs/2007.08991)
- **Cosmic Chronometers**: Moresco et al. (2012-2016) [arXiv:1201.3609](https://arxiv.org/abs/1201.3609)

### Software
- **FluxClock**: This work
- **NumPy/SciPy**: Harris et al. (2020)
- **Matplotlib**: Hunter (2007)

---

## Main Conclusions

1. **Horizon Pressure provides a viable alternative to ΛCDM** with current observational constraints
2. **Statistical equivalence** demonstrates the degeneracy in current data (ΔAIC = -0.05)
3. **Falsifiable predictions** enable discrimination with next-generation surveys
4. **Framework validated** with real data, proper calibration, and physical parameters

---

## License

MIT License - See [LICENSE](LICENSE) for details

---

**For questions or collaboration**: contact@timefirstgravity.com