# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.07 (code units)

**Mods:**
- `time_form_factor` {'tau': 0.2, 'stages': 3}
- `clock_gaussian_noise` {'sigma': '2e-4', 'seed': 42}

## Clock Channel (phi_global)
- Slope (code units): `1.800714e-03`
- Slope (1/s): `1.800714e-03` (code_time = 1.0 s)
- R^2 of linear fit: `0.383095`
- Reference H0 (1/s): `2.268546e-18`
- Slope / H0: `793774580652294.625000`

![phi_global](runs/timeform_noise_test_phi_global.png)


## Flux Channel (local)
- *No flux diagnostics present.*

## Config
```json
{
  "mode": "frw",
  "t_end": 1.5,
  "dt": 0.001,
  "a0": 1.0,
  "params": {
    "frw": {
      "H0": 0.07,
      "Omega_m": 0.0,
      "Omega_r": 0.0,
      "Omega_L": 1.0
    }
  },
  "mods": [
    {
      "name": "time_form_factor",
      "kwargs": {
        "tau": 0.2,
        "stages": 3
      }
    },
    {
      "name": "clock_gaussian_noise",
      "kwargs": {
        "sigma": "2e-4",
        "seed": 42
      }
    }
  ]
}
```
