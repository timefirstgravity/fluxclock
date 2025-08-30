# FluxClock Report

**Mode:** `local`  

**Mods:**
- `k_form_factor` {'k_c': 20.0, 'nu': 2.0}
- `flux_gaussian_noise` {'sigma_field': '1e-5', 'seed': 7}

## Clock Channel (phi_global)
- *No clock data present.*

## Flux Channel (local)
- flux_moment_signed: `1.579137e-01`
- flux_moment_abs_area: `1.579137e-01`
- flux_moment_max: `1.259969e+00`
- phi_center_max: `3.301965e-07`
- phi_center_std: `3.190847e-02`

![phi_center](runs/local_noise_science_phi_center.png)


![flux_moment](runs/local_noise_science_flux_moment.png)


## Config
```json
{
  "mode": "local",
  "t_end": 2.0,
  "dt": 0.002,
  "nr": 256,
  "r_min": 0.0,
  "r_max": 1.0,
  "params": {
    "local_source": {
      "A": 1.0,
      "t0": 1.0,
      "sigma_t": 0.05,
      "r0": 0.5,
      "sigma_r": 0.08
    }
  },
  "mods": [
    {
      "name": "k_form_factor",
      "kwargs": {
        "k_c": 20.0,
        "nu": 2.0
      }
    },
    {
      "name": "flux_gaussian_noise",
      "kwargs": {
        "sigma_field": "1e-5",
        "seed": 7
      }
    }
  ]
}
```
