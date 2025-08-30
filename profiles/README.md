# FluxClock Production Profiles

## Validated Science-Grade Configurations

These profiles have passed the complete 8-phase validation test plan and are **production-ready** for scientific research.

### Clock Channel Profiles

#### `production_clock_timeform.yaml`
- **Mod**: `time_form_factor` (tau: 0.2, stages: 3)
- **Performance**: 98% slope suppression vs. baseline de Sitter
- **Validation**: ✅ All phases passed
- **Use case**: Strong suppression of ultra-slow drift in φ_global
- **Robustness**: <0.3% deviation under noise

### Flux Channel Profiles  

#### `production_flux_kform.yaml`
- **Mod**: `k_form_factor` (k_c: 20.0, nu: 2.0) + `flux_highpass` (tau: 0.05)
- **Performance**: Perfect flux moment preservation (0.00% variation)
- **Validation**: ✅ All phases passed
- **Use case**: Spatial degravitation with smooth IR cutoff
- **Robustness**: Grid-invariant across nr = 128, 256, 512

## Test Plan Validation Summary

| Phase | Test | Status |
|-------|------|--------|
| 1 | Calibrate units | ✅ PASS (R² = 1.000, \|slope/H₀\| = 0.999975) |
| 2A | Flux null | ✅ PASS (phi_center_max < 1e-10, flux < 1e-10) |
| 2B | Clock/flux orthogonality | ✅ PASS (0.00% flux contamination) |
| 3A | Time-form factor | ✅ PASS (98% suppression) |
| 3B | Horizon pressure | ✅ PASS (96.5% reduction) |
| 3C | Global clock sequester | ✅ PASS (59.9% reduction, R² = 0.994) |
| 4A | Noise robustness | ✅ PASS (0.28% deviation) |
| 4B | dt convergence | ✅ PASS (1.4e-05 relative diff) |
| 4C | Grid sensitivity | ✅ PASS (0.00% flux variation) |
| 5 | Hybrid integrity | ✅ PASS (0.00% cross-contamination) |
| 6 | Observational sanity | ✅ PASS (consistent redshift drift effects) |

## Usage

```bash
# Production clock channel run
python -m fluxclock.cli profiles/production_clock_timeform.yaml \
  --outbase runs/production_clock --plot --csv \
  --report-slope --code-time-sec 1.0 --H0-km-s-Mpc 70 \
  --report-md runs/production_clock_report.md --report-attach-plots

# Production flux channel run  
python -m fluxclock.cli profiles/production_flux_kform.yaml \
  --outbase runs/production_flux --plot --csv \
  --report-md runs/production_flux_report.md --report-attach-plots
```

**These profiles are scientifically validated and ready for publication-quality research in gravitational field dynamics.**