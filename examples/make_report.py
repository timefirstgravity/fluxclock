# FILE: examples/make_report.py
import argparse, os
from fluxclock.report import load_history, load_meta, build_report_markdown, save_report_markdown

def main():
    ap = argparse.ArgumentParser(description="Generate a Markdown report from a fluxclock run")
    ap.add_argument("--inbase", required=True, help="Base path (without extension). Expects <inbase>.npz and <inbase>.json")
    ap.add_argument("--out", required=True, help="Output Markdown file path")
    ap.add_argument("--code-time-sec", type=float, default=1.0, help="Seconds per code-time unit")
    ap.add_argument("--H0-km-s-Mpc", type=float, default=None, help="Optional H0 in (km/s)/Mpc")
    ap.add_argument("--no-plots", action="store_true", help="Do not embed links to plots")
    args = ap.parse_args()

    npz = args.inbase + ".npz"
    jsn = args.inbase + ".json"
    hist = load_history(npz)
    meta = load_meta(jsn)

    md = build_report_markdown(
        hist=hist,
        meta=meta,
        outbase=args.inbase,
        code_time_sec=args.code_time_sec,
        H0_km_s_Mpc=args.H0_km_s_Mpc,
        attach_plots=(not args.no_plots),
    )
    save_report_markdown(md, args.out)
    print(f"[report] wrote {args.out}")

if __name__ == "__main__":
    main()