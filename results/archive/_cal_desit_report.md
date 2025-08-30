# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.1 (code units)

## Clock Channel (phi_global)
- Slope (code units): `-9.999750e-02`
- Slope (1/s): `-9.999750e-02` (code_time = 1.0 s)
- R^2 of linear fit: `1.000000`
- Reference H0 (1/s): `2.268546e-18`
- Slope / H0: `-44080006316027440.000000`

![phi_global](runs/_cal_desit_phi_global.png)


## Flux Channel (local)
- *No flux diagnostics present.*

## Config
```json
{
  "mode": "frw",
  "t_end": 1.0,
  "dt": 0.0005,
  "a0": 1.0,
  "params": {
    "frw": {
      "H0": 0.1,
      "Omega_m": 0.0,
      "Omega_r": 0.0,
      "Omega_L": 1.0
    }
  },
  "mods": []
}
```
