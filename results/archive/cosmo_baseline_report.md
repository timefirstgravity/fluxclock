# FluxClock Report

**Mode:** `frw`  
**FRW:** Ωm=0.3, Ωr=8.4e-05, ΩΛ=0.7, H0=0.07 (code units)

## Clock Channel (phi_global)
- Slope (code units): `-6.804672e-02`
- Slope (1/s): `-6.804672e-02` (code_time = 1.0 s)
- R^2 of linear fit: `0.999953`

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
  "mods": []
}
```
