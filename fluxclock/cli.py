import argparse, json, os, numpy as np
import yaml
import matplotlib.pyplot as plt

from .core import build_local_sim, build_frw_sim
from .registry import load_mods
from .io import save_csv_wide, save_csv_series
from .observables import slope_least_squares
from .units import H0_km_s_Mpc_to_s, per_second_to_per_code_time, per_code_time_to_per_second
from .report import build_report_markdown, save_report_markdown

def main():
    ap = argparse.ArgumentParser(description="fluxclock runner")
    ap.add_argument("config", help="YAML config path")
    ap.add_argument("--outbase", default="run", help="output basename (no extension)")
    ap.add_argument("--plot", action="store_true", help="save basic plots (PNG)")
    ap.add_argument("--csv", action="store_true", help="also write CSV artifacts")
    ap.add_argument("--csv-style", choices=["wide","series"], default="wide",
                   help="CSV layout: one wide file or separate series files")
    ap.add_argument("--code-time-sec", type=float, default=1.0,
                   help="Seconds per code time unit (default: 1.0 s)")
    ap.add_argument("--report-slope", action="store_true",
                   help="Compute and print slope(phi_global) in code units and 1/s")
    ap.add_argument("--H0-km-s-Mpc", type=float, default=None,
                   help="Optional: supply H0 in (km/s)/Mpc for unit-calibrated runs.")
    ap.add_argument("--report-md", default=None, help="If set, write a Markdown report to this path")
    ap.add_argument("--report-attach-plots", action="store_true", help="Include links to generated plots in the report")
    ap.add_argument("--integrator", choices=["euler", "rk2", "rk4"], default="euler",
                   help="Numerical integrator: euler (1st order), rk2 (2nd order), rk4 (4th order)")
    args = ap.parse_args()

    with open(args.config, "r") as f:
        cfg = yaml.safe_load(f)

    mode   = cfg.get("mode", "local")
    params = cfg.get("params", {})
    t_end  = float(cfg.get("t_end", 1.0))
    dt     = float(cfg.get("dt", 1e-3))
    mods   = load_mods(cfg.get("mods", []))

    if mode == "local":
        nr     = int(cfg.get("nr", 256))
        r_min  = float(cfg.get("r_min", 0.0))
        r_max  = float(cfg.get("r_max", 1.0))
        sim = build_local_sim(nr=nr, r_min=r_min, r_max=r_max, dt=dt, mods=mods, params=params, integrator=args.integrator)
    elif mode == "frw":
        a0 = float(cfg.get("a0", 1.0))
        sim = build_frw_sim(dt=dt, a0=a0, mods=mods, params=params, integrator=args.integrator)
    elif mode == "hybrid":
        # hybrid = both channels: reuse build functions to assemble state
        nr     = int(cfg.get("nr", 256))
        r_min  = float(cfg.get("r_min", 0.0))
        r_max  = float(cfg.get("r_max", 1.0))
        from .core import Grid1D, State, Simulator, T_tr_local_pulse, H_frw
        grid = Grid1D(r_min=r_min, r_max=r_max, nr=nr)
        phi0 = np.zeros(nr, dtype=float)
        state = State(t=0.0, dt=dt, grid=grid, phi_field=phi0, a=cfg.get("a0", 1.0), params=params)
        sim = Simulator(state, mods, mode="hybrid", T_tr_fn=T_tr_local_pulse, H_fn=H_frw, integrator=args.integrator)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    hist = sim.run(t_end=t_end)

    # Optional slope report for phi_global
    if args.report_slope and len(hist.get("phi_global", [])) > 2:
        t = np.asarray(hist["t"])
        y = np.asarray(hist["phi_global"])
        m_code, b = slope_least_squares(t, y)  # code units: 1/code_time
        m_per_s = per_code_time_to_per_second(m_code, args.code_time_sec)
        print(f"[report] slope(phi_global): {m_code:.6e} [1/code_time], {m_per_s:.6e} [1/s]")
        # If H0 provided in km/s/Mpc, print the implied |H0| in 1/s for comparison
        if args.H0_km_s_Mpc is not None:
            H0_s = H0_km_s_Mpc_to_s(args.H0_km_s_Mpc)
            print(f"[report] reference H0 (1/s) from {args.H0_km_s_Mpc} km/s/Mpc: {H0_s:.6e}")

    # Save artifacts
    np.savez(args.outbase + ".npz", **hist)
    meta = {"config": cfg}
    with open(args.outbase + ".json", "w") as f:
        json.dump(meta, f, indent=2)

    # CSV artifacts (optional)
    if args.csv:
        outdir = os.path.dirname(args.outbase) or "."
        if args.csv_style == "wide":
            save_csv_wide(hist, args.outbase + ".csv")
        else:
            save_csv_series(hist, outdir=os.path.join(outdir, os.path.basename(args.outbase) + "_series"),
                            prefix="")

    if args.plot:
        t = np.array(hist["t"])
        if len(hist.get("phi_global", [])) > 0:
            plt.figure(); plt.plot(t, hist["phi_global"])
            plt.title("phi_global(t)"); plt.xlabel("t"); plt.ylabel("phi_global"); plt.tight_layout()
            plt.savefig(args.outbase + "_phi_global.png")
        if len(hist.get("phi_field_center", [])) > 0:
            plt.figure(); plt.plot(t, hist["phi_field_center"])
            plt.title("Phi(r_center,t)"); plt.xlabel("t"); plt.ylabel("Phi"); plt.tight_layout()
            plt.savefig(args.outbase + "_phi_center.png")
        if len(hist.get("flux_moment", [])) > 0:
            flux_moment = np.array(hist["flux_moment"])
            # Only plot if we have non-NaN values
            if not np.all(np.isnan(flux_moment)):
                plt.figure(); plt.plot(t[:len(flux_moment)], flux_moment)
                plt.title("Flux moment ∫ 4π r T_tr dr"); plt.xlabel("t"); plt.ylabel("moment"); plt.tight_layout()
                plt.savefig(args.outbase + "_flux_moment.png")

    # Optional Markdown report
    if args.report_md:
        md = build_report_markdown(
            hist=hist,
            meta={"config": cfg},
            outbase=args.outbase,
            code_time_sec=args.code_time_sec,
            H0_km_s_Mpc=args.H0_km_s_Mpc,
            attach_plots=args.report_attach_plots,
        )
        save_report_markdown(md, args.report_md)
        print(f"[report] wrote {args.report_md}")

if __name__ == "__main__":
    main()