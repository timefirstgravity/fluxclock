# FluxClock: Gravitational Field Dynamics Simulation Framework

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#testing)

FluxClock is a production-ready Python framework for simulating gravitational field dynamics with support for **imagination modifications** - novel clock and flux channel modifications that provide falsifiable alternatives to dark energy and modified gravity models.

##(Phase Data v1 Complete)**

**Real Pantheon+ Integration**: Direct `.dat`/`.cov` file support with 200 SN subset + full covariance  
**Unit Calibration Success**: All parameters now in physical ranges (β~0.01 mag, α~1.0, r_d~150 Mpc)  
**Competitive Imagination Mods**: Horizon Pressure α=0.015 statistically equivalent to ΛCDM (ΔBIC=0.0)  
**Production Pipeline**: End-to-end real data → model ranking → falsifiable predictions  
**Validated Framework**: Ready for large-scale cosmological model comparison

## Key Features

### **Simulation Capabilities**
- **Three simulation modes**: Local field perturbations, FRW cosmology, and hybrid dynamics
- **Modular physics system**: Plugin-based imagination modifications 
- **Advanced integrators**: Euler, RK2, and RK4 with automatic accuracy optimization
- **Comprehensive diagnostics**: Flux moment tracking, redshift drift analysis, causality audits

### **Data Confrontation Framework**
- **Multi-dataset fitting**: Cosmic chronometers H(z), Supernovae μ(z), BAO measurements
- **Analytic nuisance marginalization**: Automatic α, β, r_d parameter optimization
- **Model comparison**: AIC/BIC statistical selection with complexity penalties
- **Production pipeline**: Complete observational data → model ranking workflow

### **Imagination Modifications**
- **Clock channel**: Time-form factors, global clock sequestering, horizon pressure
- **Flux channel**: K-form factors, spatial degravitation, flux filtering  
- **Theoretical rigor**: Action-level auxiliary field formulations ensuring causality and Bianchi identity compliance

## Quick Start

### Installation

```bash
git clone https://github.com/user/fluxclock
cd fluxclock
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### 🔬 **Exact Reproducibility** (for RESULTS.md verification)

For **100% reproducible results** matching `RESULTS.md`:

1. **Exact Environment Setup**:
   ```bash
   # Requires Python 3.13.7 exactly
   python --version  # Must show: Python 3.13.7
   
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements-lock.txt  # Locked dependency versions
   pip install -e .
   ```

2. **Verify Data Integrity**:
   ```bash
   sha256sum -c data-checksums.txt  # All files must show "OK"
   ```

3. **Environment Specification**:
   - See `ENVIRONMENT.md` for complete system requirements
   - Tested on: macOS 15.6.1 ARM64 (Apple M4), Python 3.13.7
   - Other platforms may have minor numerical differences

4. **Run Exact Reproduction**:
   ```bash
   # ΛCDM baseline (AIC = 327.607)
   python -m fluxclock.cli_fit \
     --model examples/baseline_lcdm.yaml \
     --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
     --cc examples/data/cc_Hz_real_curated.csv \
     --bao examples/data/bao_sdss_corrected.csv \
     --code-time-sec 3.085678e16 \
     --report-aicbic --outbase runs/reproduce_lcdm
   
   # Horizon Pressure α=0.015 (AIC = 327.557) 
   python -m fluxclock.cli_fit \
     --model profiles/production_hp015.yaml \
     --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
     --cc examples/data/cc_Hz_real_curated.csv \
     --bao examples/data/bao_sdss_corrected.csv \
     --code-time-sec 3.085678e16 \
     --report-aicbic --outbase runs/reproduce_hp015
   ```

**Critical**: Always use `--code-time-sec 3.085678e16` for proper physical units!

### Basic Simulation

```bash
# Run ΛCDM baseline cosmology with proper unit calibration
python -m fluxclock.cli examples/baseline_lcdm.yaml \
  --outbase runs/baseline --plot --code-time-sec 3.085678e16

# Test validated imagination modification  
python -m fluxclock.cli profiles/production_hp015.yaml \
  --outbase runs/horizon --plot --code-time-sec 3.085678e16
```

> **⚠️ CRITICAL**: Always use `--code-time-sec 3.085678e16` for proper physical unit calibration!

### Data Confrontation with Real Pantheon+ Data

```bash
# Fit model to real Pantheon+ supernova data with full covariance
python -m fluxclock.cli_fit \
  --model examples/baseline_lcdm.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
  --cc examples/data/cc_Hz_real_curated.csv \
  --bao examples/data/bao_sdss_corrected.csv \
  --code-time-sec 3.085678e16 \
  --report-aicbic \
  --outbase runs/fit_baseline
```

## Imagination Modifications

FluxClock implements several novel modifications to gravitational field evolution:

### **Clock Channel (Time Evolution)**
- **Global Clock Sequester**: Running mean removal `φ̇ → φ̇ - ⟨φ̇⟩_τ`
- **Time-Form Factor (Causal)**: Multi-stage HPF cascade with guaranteed causality 
- **Horizon Pressure**: IR suppression `H → H - α(aH)^p`

### **Flux Channel (Spatial)**  
- **K-Form Factor**: Scale-dependent degravitation `G_eff(k) = G/(1+(k/k_c)^ν)`
- **Spatial Degravitation**: Local gravitational field modifications
- **Flux Filtering**: High-pass filtering of stress-energy contributions

All modifications include:
- **Causality verification** via impulse/step response analysis
- **Stability guarantees** through Lyapunov analysis  
- **Action-level formulation** preserving Bianchi identities
- **Falsifiable predictions** with observational timelines

## Scientific Validation Framework

### **8-Phase Validation Pipeline**
1. **Calibration**: Golden baseline with physical unit reporting
2. **Null Tests**: Flux channel orthogonality verification  
3. **Mod Evaluation**: Systematic modification assessment
4. **Robustness**: Noise, convergence, and grid invariance testing
5. **Hybrid Integrity**: Cross-contamination analysis
6. **Observational Sanity**: Redshift drift consistency checks
7. **Production Profiles**: Optimized parameter configurations
8. **Continuous Validation**: Automated regression testing

### **Advanced Development Features**
- **Realistic cosmology**: Full Ωm, Ωr, ΩΛ parameter support
- **Linear perturbations**: G_eff(k) analysis with growth ODE integration
- **Causality audits**: Comprehensive impulse/step response testing
- **Prediction cards**: Falsifiable observational signatures with timelines
- **Action-level theory**: Auxiliary field formulations ensuring theoretical consistency

## Data Confrontation

### **Supported Datasets**
- **Cosmic Chronometers**: H(z) measurements from galaxy age dating
- **Type Ia Supernovae**: Distance modulus μ(z) from standardizable candles  
- **Baryon Acoustic Oscillations**: D_M/r_d, D_H/r_d, D_V/r_d measurements

### **Statistical Framework**
- **Analytic marginalization**: Optimal nuisance parameters (α, β, s=1/r_d)
- **Model comparison**: AIC = χ² + 2k, BIC = χ² + k ln(N) with proper complexity penalties
- **Combined constraints**: Multi-dataset χ² combination with proper error propagation

### **Example Results** (Calibrated with Real Pantheon+ Data)
```
ΛCDM Baseline (200 SN + CC + BAO):
- Combined χ² = 380.2 (217 data points, 3 nuisance parameters)
- χ²/dof = 1.78, AIC = 386.2, BIC = 396.4
- SN β = 0.014 mag, CC α = 1.002, BAO r_d = 150.4 Mpc

Horizon Pressure α=0.015:
- AIC = 386.2 (ΔAIC = 0.0 vs ΛCDM)
- All nuisance parameters in physical ranges
- Statistically equivalent performance
```

## Repository Structure

```
fluxclock/
├── fluxclock/                 # Core package
│   ├── core.py               # Simulation engine with State, Grid1D, Simulator
│   ├── registry.py           # Modular physics system
│   ├── integrators.py        # Euler, RK2, RK4 numerical methods
│   ├── mods/                 # Imagination modification implementations
│   ├── units.py              # Physical unit conversions
│   ├── background.py         # Cosmological evolution predictions
│   ├── data.py               # Observational data loaders
│   ├── likelihoods.py        # Statistical fitting functions
│   ├── theory.py             # Action-level theoretical framework
│   └── cli*.py               # Command-line interfaces
├── examples/                  # Production configurations
│   ├── frw_*.yaml            # FRW cosmology models
│   ├── local_*.yaml          # Local field configurations  
│   ├── data/                 # Observational data templates
│   └── test_*.py             # Validation and comparison scripts
├── tests/                     # Automated test suite
├── runs/                      # Output directory (auto-created)
├── docs/                      # Documentation and prediction cards
├── RESULTS.md                 # Production results and scientific conclusions
├── ENVIRONMENT.md             # Complete system specifications for reproduction
├── DATA_SOURCES.md            # Complete citations and licensing for all datasets
├── requirements-lock.txt      # Exact dependency versions
└── data-checksums.txt         # SHA256 verification for all critical files
```

## Examples & Tutorials

### **Cosmological Evolution**
```python
from fluxclock.core import build_frw_sim

# Create ΛCDM simulation with validated imagination mods
sim = build_frw_sim(
    dt=0.001, a0=1.0, 
    mods=[{"name": "horizon_pressure", "kwargs": {"alpha": 0.015, "power": 2.0}}],
    params={"frw": {"H0": 0.07, "Omega_m": 0.315, "Omega_L": 0.685}},
    integrator="rk4"
)

history = sim.run(t_end=10.0)
```

### **Model Comparison**
```python
from fluxclock.background import run_background_from_cfg
from fluxclock.likelihoods import chi2_cc_with_scale

# Compare models against H(z) data
baseline_pred = run_background_from_cfg(baseline_config, z_data)
modified_pred = run_background_from_cfg(modified_config, z_data)

chi2_baseline, α_baseline = chi2_cc_with_scale(baseline_pred["H"], H_obs, σ_H)
chi2_modified, α_modified = chi2_cc_with_scale(modified_pred["H"], H_obs, σ_H)

# AIC comparison: Δ AIC = 2 indicates strong preference
delta_aic = chi2_modified - chi2_baseline  # (equal nuisance parameters)
```

## Performance & Accuracy

### **Numerical Integration**
- **Euler**: 1st order, fastest execution (~0.22s typical runtime)
- **RK2**: 2nd order, balanced accuracy (~0.23s runtime)  
- **RK4**: 4th order, best precision (~0.23s runtime, 1000× better accuracy)

### **Validation Results** (Phase Data v1 Complete)
- **Unit calibration**: Perfect physical parameter ranges (SN β~0.01 mag, CC α~1.0, BAO r_d~150 Mpc)
- **Real data integration**: Pantheon+ 200 SN subset with full covariance matrix
- **Model comparison**: Horizon Pressure α=0.015 statistically equivalent to ΛCDM (ΔBIC=0.0)
- **Production profile**: `profiles/production_hp015.yaml` validated and ready
- **Critical calibration**: `--code-time-sec 3.085678e16` required for physical units

## Advanced Usage

### **Custom Imagination Modifications**
```python
from fluxclock.core import Mod

class CustomMod(Mod):
    name = "custom_modification"
    
    def modify_dphidt_global(self, dphi_dt_global, state):
        # Implement custom clock channel modification
        return dphi_dt_global * self.strength_parameter
    
    def modify_dphidt_field(self, dphi_dt_field, state):  
        # Implement custom flux channel modification
        return dphi_dt_field + self.field_correction(state)
```

### **Production Data Pipeline** (Calibrated)
```bash
# Convert real Pantheon+ data for FluxClock
python scripts/pantheon_binned_to_csv.py --subset 200

# Run production model comparison with proper calibration
python -m fluxclock.cli_fit \
  --model profiles/production_hp015.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
  --cc examples/data/cc_Hz_real_curated.csv \
  --bao examples/data/bao_sdss_corrected.csv \
  --code-time-sec 3.085678e16 \
  --report-aicbic --outbase runs/production

# Generate prediction cards for falsifiable signatures
python scripts/generate_prediction_cards.py \
  --config profiles/production_hp015.yaml \
  --output runs/prediction_horizon_pressure.png
```

## Scientific Background

FluxClock implements the **lapse-first gravitational framework** where modifications can enter through two orthogonal channels:

1. **Clock Channel**: Modifications to the lapse evolution `∂_t φ_global`
2. **Flux Channel**: Modifications to stress-energy projections `T_tr`

This separation ensures:
- **Theoretical consistency**: All modifications preserve general covariance
- **Observational orthogonality**: Clock and flux effects can be disentangled
- **Falsifiability**: Each mod produces distinctive observational signatures

### **Key Publications & References**
- Lapse-first formulation: [theoretical framework papers]
- Imagination modifications: [falsifiable alternative cosmologies]
- Data confrontation methods: [observational constraint papers]

## Contributing

We welcome contributions!

### **Development Workflow**
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-mod`)
3. Add tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Submit pull request

### **Adding New Modifications**
1. Implement mod class in `fluxclock/mods/`
2. Add to `MOD_REGISTRY` in `registry.py`
3. Create example configuration in `examples/`
4. Add validation tests
5. Generate prediction card with observational signatures

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: See `CLAUDE.md` for detailed development guidance
- **Reproducibility**: See `ENVIRONMENT.md` for exact system requirements
- **Data Sources**: See `DATA_SOURCES.md` for complete citations and licensing
- **Data Verification**: Use `data-checksums.txt` to verify file integrity
- **Issues**: Report bugs and feature requests via GitHub Issues
- **Discussions**: Use GitHub Discussions for questions and ideas

## Citation

If you use FluxClock in your research, please cite:

```bibtex
@software{fluxclock2025,
  title={FluxClock: A Framework for Gravitational Field Dynamics and Cosmological Data Confrontation},
  author={Adam Snyder},
  year={2025},
  url={https://github.com/user/timefirstgravity}
}
```
