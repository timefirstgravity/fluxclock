# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.07 (code units)

**Mods:**
- `time_form_factor` {'tau': 0.2, 'stages': 3}

## Clock Channel (phi_global)
- Slope (code units): `1.805717e-03`
- Slope (1/s): `1.805717e-03` (code_time = 1.0 s)
- R^2 of linear fit: `0.384337`
- Reference H0 (1/s): `2.268546e-18`
- Slope / H0: `795979860367889.000000`

![phi_global](runs/production_clock_phi_global.png)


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
    }
  ]
}
```
