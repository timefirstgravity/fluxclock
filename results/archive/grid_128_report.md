# FluxClock Report

**Mode:** `local`  

**Mods:**
- `k_form_factor` {'k_c': 20.0, 'nu': 2.0}
- `flux_highpass` {'tau': 0.05}

## Clock Channel (phi_global)
- *No clock data present.*

## Flux Channel (local)
- flux_moment_signed: `1.579137e-01`
- flux_moment_abs_area: `1.579137e-01`
- flux_moment_max: `1.259969e+00`
- phi_center_max: `0.000000e+00`
- phi_center_std: `4.388769e-03`

## Config
```json
{
  "dt": 0.002,
  "mode": "local",
  "mods": [
    {
      "kwargs": {
        "k_c": 20.0,
        "nu": 2.0
      },
      "name": "k_form_factor"
    },
    {
      "kwargs": {
        "tau": 0.05
      },
      "name": "flux_highpass"
    }
  ],
  "nr": 128,
  "params": {
    "local_source": {
      "A": 1.0,
      "r0": 0.5,
      "sigma_r": 0.08,
      "sigma_t": 0.05,
      "t0": 1.0
    }
  },
  "r_max": 1.0,
  "r_min": 0.0,
  "t_end": 2.0
}
```
