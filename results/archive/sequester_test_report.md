# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.07 (code units)

**Mods:**
- `global_clock_sequester` {'tau': 0.2, 'strength': 0.5, 'target_mean': None}

## Clock Channel (phi_global)
- Slope (code units): `-4.009287e-02`
- Slope (1/s): `-4.009287e-02` (code_time = 1.0 s)
- R^2 of linear fit: `0.994217`
- Reference H0 (1/s): `2.268546e-18`
- Slope / H0: `-17673383594782828.000000`

![phi_global](runs/sequester_test_phi_global.png)


## Flux Channel (local)
- *No flux diagnostics present.*

## Config
```json
{
  "mode": "frw",
  "t_end": 1.0,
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
      "name": "global_clock_sequester",
      "kwargs": {
        "tau": 0.2,
        "strength": 0.5,
        "target_mean": null
      }
    }
  ]
}
```
