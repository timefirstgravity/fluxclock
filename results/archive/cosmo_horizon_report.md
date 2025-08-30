# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.3, Ωr=8.4e-05, ΩΛ=0.7, H0=0.07 (code units)

**Mods:**
- `horizon_pressure` {'alpha': 0.05, 'power': 2.0}
- `time_form_factor` {'tau': 0.4, 'stages': 2}

## Clock Channel (phi_global)
- Slope (code units): `4.291989e-03`
- Slope (1/s): `4.291989e-03` (code_time = 1.0 s)
- R^2 of linear fit: `0.617914`

## Flux Channel (local)
- *No flux diagnostics present.*

## Config
```json
{
  "mode": "frw",
  "t_end": 2.0,
  "dt": 0.001,
  "a0": 1.0,
  "params": {
    "frw": {
      "H0": 0.07,
      "Omega_m": 0.3,
      "Omega_r": 8.4e-05,
      "Omega_L": 0.7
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
