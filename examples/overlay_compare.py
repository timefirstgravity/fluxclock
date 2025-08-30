# FILE: examples/overlay_compare.py
import argparse, numpy as np
import matplotlib.pyplot as plt

def load_hist(npz_path):
    d = np.load(npz_path)
    # Convert to plain lists/arrays
    hist = {k: d[k] for k in d.files}
    return hist

def main():
    ap = argparse.ArgumentParser(description="Overlay multiple fluxclock runs")
    ap.add_argument("runs", nargs="+", help="paths to .npz files (from fluxclock.cli)")
    ap.add_argument("--metric", default="phi_global",
                    choices=["phi_global","phi_field_center","flux_moment","a"],
                    help="which series to overlay")
    ap.add_argument("--labels", nargs="*", default=None, help="optional legend labels")
    ap.add_argument("--out", default=None, help="PNG path to save (if omitted, just show)")
    args = ap.parse_args()

    if args.labels and len(args.labels) != len(args.runs):
        raise SystemExit("labels length must match number of runs")

    plt.figure()
    for i, path in enumerate(args.runs):
        h = load_hist(path)
        t = np.asarray(h["t"])
        y = np.asarray(h.get(args.metric, []))
        if y.size == 0:
            print(f"[WARN] {path} does not contain metric '{args.metric}', skipping")
            continue
        label = (args.labels[i] if args.labels else path)
        plt.plot(t, y, label=label)

    plt.title(f"Overlay: {args.metric}")
    plt.xlabel("t")
    plt.ylabel(args.metric)
    plt.legend()
    plt.tight_layout()

    if args.out:
        plt.savefig(args.out)
    else:
        plt.show()

if __name__ == "__main__":
    main()