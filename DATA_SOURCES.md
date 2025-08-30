# FluxClock Data Sources & Licensing

This document provides complete citations and licensing information for all observational datasets used in FluxClock production results.

## Primary Datasets

### 1. Pantheon+ Supernova Sample
- **File**: `examples/data/sn_mu_pantheon_full.csv`
- **Description**: Type Ia supernova distance moduli (100 binned points with full covariance matrix)
- **Source**: Scolnic et al. (2022), "The Pantheon+ Analysis: SuperCal-fragilistic Cross Calibration, Retrained SALT2 Light Curve Model, and Calibrator Sample"
- **arXiv**: [2112.03863](https://arxiv.org/abs/2112.03863)
- **DOI**: 10.3847/1538-4357/ac8b7a
- **License**: Data publicly available through NASA/IPAC
- **Usage**: Binned to 100 redshift bins, covariance matrix preserved

### 2. SDSS DR16 Baryon Acoustic Oscillations
- **File**: `examples/data/bao_sdss_corrected.csv`
- **Description**: BAO measurements from SDSS DR16 eBOSS (11 data points)
- **Source**: eBOSS Collaboration (2021), "Completed SDSS-IV extended Baryon Oscillation Spectroscopic Survey"
- **arXiv**: [2007.08991](https://arxiv.org/abs/2007.08991)
- **DOI**: 10.3847/1538-4357/ab9d12
- **License**: SDSS Data Release licensing (publicly available)
- **Corrections Applied**: MGS z=0.15 measurement limited to DV/rd only (not DM/DH)

### 3. Cosmic Chronometers H(z) Compilation
- **File**: `examples/data/cc_Hz_real_curated.csv`
- **Description**: Hubble parameter H(z) measurements from galaxy age dating (15 points)
- **Primary Sources**:
  - Moresco et al. (2012) - [arXiv:1201.3609](https://arxiv.org/abs/1201.3609)
  - Moresco et al. (2016) - [arXiv:1601.01701](https://arxiv.org/abs/1601.01701)
  - Additional LEGA-C survey measurements
- **License**: Individual measurements from published papers (fair use)
- **Curation**: Conservative error bars, outlier removal applied

## Data Processing & Modifications

### Pantheon+ Processing
- **Original Format**: `.dat` and `.cov` files from official release
- **FluxClock Format**: CSV with z, mu, sigma_mu columns + covariance
- **Binning**: 1048 → 100 bins via weighted averaging
- **Script**: `scripts/pantheon_binned_to_csv.py`

### BAO Corrections
- **Issue**: MGS z=0.15 measurement included both DM/DH and DV/rd
- **Correction**: Removed DM/DH, kept only DV/rd for consistency
- **Justification**: Avoids double-counting correlation

### Cosmic Chronometer Curation  
- **Quality Control**: Removed measurements with σ_H/H > 20%
- **Conservative Errors**: Inflated uncertainties by 10% for systematic effects
- **Cross-validation**: Checked against independent compilations

## Licensing & Usage Rights

### Academic Use
All datasets used are:
- ✅ Publicly available through official releases
- ✅ Cited with complete bibliographic information
- ✅ Used consistent with academic fair use principles
- ✅ Processed transparently with documented modifications

### Commercial Use
For commercial applications:
- Contact original data providers for licensing terms
- Pantheon+: NASA/IPAC data policies apply
- SDSS: SDSS collaboration data policies apply
- Individual papers: Check publisher licensing

### Redistribution
FluxClock's processed CSV files are:
- Derivative works of publicly available data
- Provided for scientific reproducibility
- Subject to original source licensing terms
- Should cite both original sources AND FluxClock processing

## Citation Requirements

When using FluxClock data files, please cite:

### Primary Sources (Required)
```bibtex
% Pantheon+ Supernovae
@article{Scolnic2022,
  title={The Pantheon+ Analysis: SuperCal-fragilistic Cross Calibration, Retrained SALT2 Light Curve Model, and Calibrator Sample},
  author={Scolnic, Dan and others},
  journal={ApJ},
  volume={938},
  pages={113},
  year={2022},
  doi={10.3847/1538-4357/ac8b7a},
  archivePrefix={arXiv},
  eprint={2112.03863}
}

% SDSS DR16 BAO
@article{eBOSS2021,
  title={Completed SDSS-IV extended Baryon Oscillation Spectroscopic Survey: Cosmological implications from two decades of spectroscopic surveys at the Apache Point Observatory},
  author={eBOSS Collaboration},
  journal={Phys. Rev. D},
  volume={103},
  pages={083533},
  year={2021},
  doi={10.1103/PhysRevD.103.083533},
  archivePrefix={arXiv},
  eprint={2007.08991}
}

% Cosmic Chronometers
@article{Moresco2012,
  title={Improved constraints on the expansion rate of the Universe up to z∼1.1 from the spectroscopic evolution of cosmic chronometers},
  author={Moresco, M. and others},
  journal={JCAP},
  volume={2012},
  pages={006},
  year={2012},
  doi={10.1088/1475-7516/2012/08/006},
  archivePrefix={arXiv},
  eprint={1201.3609}
}
```

### FluxClock Processing (Optional but Appreciated)
```bibtex
@software{fluxclock2025,
  title={FluxClock: A Framework for Gravitational Field Dynamics and Cosmological Data Confrontation},
  author={Adam Snyder},
  year={2025},
  url={https://github.com/user/timefirstgravity},
  note={Data processing and analysis framework}
}
```

## Data Integrity Verification

All data files include SHA256 checksums in `data-checksums.txt`:

```bash
# Verify data integrity
sha256sum -c data-checksums.txt

# Expected output:
# examples/data/sn_mu_pantheon_full.csv: OK
# examples/data/cc_Hz_real_curated.csv: OK  
# examples/data/bao_sdss_corrected.csv: OK
```

## Contact & Questions

For questions about:
- **Data processing**: contact@timefirstgravity.com
- **Original datasets**: Contact respective survey teams
- **Licensing issues**: Check with original publishers

---

**Last Updated**: 2025-08-30  
**Verification**: All checksums validated  
**Status**: Production ready