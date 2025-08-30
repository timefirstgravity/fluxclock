# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.07 (code units)

**Mods:**
- `horizon_pressure` {'alpha': 0.05, 'power': 2.0}
- `time_form_factor` {'tau': 0.4, 'stages': 2}

## Clock Channel (phi_global)
- Slope (code units): `3.475797e-03`
- Slope (1/s): `3.475797e-03` (code_time = 1.0 s)
- R^2 of linear fit: `0.317647`
- Reference H0 (1/s): `2.268546e-18`
- Slope / H0: `1532169782289642.250000`

![phi_global](runs/horizon_units_phi_global.png)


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
      "name": "horizon_pressure",
      "kwargs": {
        "alpha": 0.05,
        "power": 2.0
      }
    },
    {
      "name": "time_form_factor",
      "kwargs": {
        "tau": 0.4,
        "stages": 2
      }
    }
  ]
}
```
