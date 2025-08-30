# FluxClock Environment Specification

This document specifies the exact computing environment used to generate the results in `RESULTS.md` for 100% reproducibility.

## System Information

### Operating System
- **OS**: macOS 15.6.1 (Build 24G90)
- **Kernel**: Darwin 24.6.0
- **Architecture**: ARM64 (Apple Silicon M4)

### Python Environment
- **Python Version**: 3.13.7 (exact)
- **pip Version**: 25.2
- **Virtual Environment**: Required (see installation below)

## Hardware Specifications

### Processor
- **Architecture**: ARM64 (Apple Silicon)
- **Type**: Apple M4 (confirmed by system info)

### Memory Requirements
- **Minimum RAM**: 4GB (recommended: 8GB+)
- **Disk Space**: ~500MB for dependencies + data

## Installation for Exact Reproduction

### Step 1: Python Version
```bash
# Ensure Python 3.13.7 is installed
python --version  # Must show: Python 3.13.7
```

### Step 2: Virtual Environment Setup
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install --upgrade pip==25.2
```

### Step 3: Install Exact Dependencies
```bash
# Install with locked versions
pip install -r requirements-lock.txt
pip install -e .
```

### Step 4: Verify Data Integrity
```bash
# Verify all data files are identical
sha256sum -c data-checksums.txt
# All files should show "OK"
```

### Step 5: Critical Calibration
```bash
# ALWAYS use this exact time calibration constant
export FLUXCLOCK_TIME_SEC=3.085678e16
```

## Environment Variables

### Required
- `FLUXCLOCK_TIME_SEC=3.085678e16` - Critical for physical unit calibration

### Optional
- `PYTHONHASHSEED=0` - For deterministic hash-based operations
- `OMP_NUM_THREADS=1` - Single-threaded for reproducible numerical operations

## Numerical Precision Notes

### Platform Dependencies
- **Floating-point**: IEEE 754 double precision required
- **Linear algebra**: NumPy 2.3.2 with default BLAS/LAPACK
- **Random seed**: Set explicitly in code where applicable

### Known Variations
- Results may vary slightly (~1e-10 relative) across different:
  - CPU architectures (Intel vs ARM)
  - BLAS implementations
  - Compiler optimizations

For **exact bit-for-bit reproduction**, use identical:
- Hardware architecture (ARM64 Apple Silicon)
- Operating system (macOS 15.6.1)
- Python version (3.13.7)
- Dependencies (requirements-lock.txt)

## Verification Commands

### Quick System Check
```bash
# Verify environment matches
python -c "import sys; print(f'Python: {sys.version}')"
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"
python -c "import platform; print(f'Platform: {platform.platform()}')"
```

### Full Reproduction Test
```bash
# Run baseline ΛCDM (should match RESULTS.md exactly)
python -m fluxclock.cli_fit \
  --model examples/baseline_lcdm.yaml \
  --sn examples/data/sn_mu_pantheon_full.csv --use-covariance \
  --cc examples/data/cc_Hz_real_curated.csv \
  --bao examples/data/bao_sdss_corrected.csv \
  --code-time-sec 3.085678e16 \
  --report-aicbic \
  --outbase runs/verify_reproduction

# Expected output:
# AIC = 327.607, BIC = 336.115, χ²/dof = 2.615
```

## Troubleshooting

### Common Issues

1. **Wrong Python version**
   ```bash
   # Error: Results don't match exactly
   # Solution: Ensure Python 3.13.7 exactly
   ```

2. **Missing time calibration**
   ```bash
   # Error: Physical parameters out of range
   # Solution: Always use --code-time-sec 3.085678e16
   ```

3. **Data file corruption**
   ```bash
   # Error: Checksums don't match
   # Solution: Re-download or regenerate data files
   ```

4. **Dependency version mismatch**
   ```bash
   # Error: Slightly different numerical results
   # Solution: Use requirements-lock.txt exactly
   ```

## Contact

For environment-specific reproduction issues:
- **Email**: contact@timefirstgravity.com
- **Issues**: GitHub Issues with environment details

---

**Generated**: 2025-08-30  
**Platform**: macOS 15.6.1 ARM64 (Apple M4)  
**Python**: 3.13.7  
**Validation**: Production results verified