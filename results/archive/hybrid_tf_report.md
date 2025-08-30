# FluxClock Report

**Mode:** `hybrid`  
**FRW:** Ωm=0.0, Ωr=0.0, ΩΛ=1.0, H0=0.07 (code units)

**Mods:**
- `time_form_factor` {'tau': 0.2, 'stages': 3}

## Clock Channel (phi_global)
- Slope (code units): `1.805717e-03`
- Slope (1/s): `1.805717e-03` (code_time = 1.0 s)
- R^2 of linear fit: `0.384337`

![phi_global](runs/hybrid_tf_phi_global.png)


## Flux Channel (local)
- flux_moment_signed: `1.579137e-01`
- flux_moment_abs_area: `1.579137e-01`
- flux_moment_max: `1.259969e+00`
- phi_center_max: `0.000000e+00`
- phi_center_std: `3.790910e-01`

![phi_center](runs/hybrid_tf_phi_center.png)


![flux_moment](runs/hybrid_tf_flux_moment.png)


## Config
```json
{
  "mode": "hybrid",
  "t_end": 1.5,
  "dt": 0.001,
  "nr": 256,
  "r_min": 0.0,
  "r_max": 1.0,
  "a0": 1.0,
  "params": {
    "frw": {
      "H0": 0.07,
      "Omega_m": 0.0,
      "Omega_r": 0.0,
      "Omega_L": 1.0
    },
    "local_source": {
      "A": 1.0,
      "t0": 0.8,
      "sigma_t": 0.05,
      "r0": 0.5,
      "sigma_r": 0.08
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
