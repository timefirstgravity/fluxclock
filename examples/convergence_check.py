# FILE: examples/convergence_check.py
import argparse, numpy as np
from fluxclock.core import build_frw_sim
from fluxclock.observables import slope_least_squares

def run_once(dt, t_end, params):
    sim = build_frw_sim(dt=dt, a0=1.0, mods=[], params=params)
    h = sim.run(t_end=t_end)
    m, b = slope_least_squares(h["t"], h["phi_global"])
    return m

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--H0", type=float, default=0.07)
    ap.add_argument("--t_end", type=float, default=1.0)
    ap.add_argument("--dts", nargs="+", type=float, default=[1e-2, 5e-3, 1e-3, 5e-4, 1e-4])
    args = ap.parse_args()

    params = {"frw": {"H0": args.H0, "Omega_m": 0.0, "Omega_r": 0.0, "Omega_L": 1.0}}
    slopes = []
    for dt in args.dts:
        m = run_once(dt, args.t_end, params)
        slopes.append((dt, m))
        print(f"dt={dt:.1e} -> slope={m:.6e}")
    # crude consistency: compare last two
    if len(slopes) >= 2:
        m1 = slopes[-1][1]; m2 = slopes[-2][1]
        rel = abs(m1 - m2) / (abs(m2) + 1e-15)
        print(f"Relative diff (last two): {rel:.3e}")

if __name__ == "__main__":
    main()