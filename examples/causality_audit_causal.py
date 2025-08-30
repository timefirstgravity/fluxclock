# FILE: examples/causality_audit_causal.py
import argparse, numpy as np
import matplotlib.pyplot as plt
from fluxclock.mods.time_form_factor_causal import TimeFormFactorCausal
from fluxclock.core import State

def run_impulse(mod, dt=1e-3, t_impulse=0.4, T=1.0):
    st = State(t=0.0, dt=dt, a=1.0)
    mod.setup(st)
    N = int(T/dt)
    n0 = int(t_impulse/dt + 0.5)
    out = []
    for n in range(N):
        x = 1.0 if n == n0 else 0.0
        y = mod.modify_dphidt_global(x, st)
        out.append(y); st.t += dt
    t = np.arange(N)*dt
    return t, np.array(out), n0

def run_step(mod, dt=1e-3, t_step=0.4, T=1.5):
    st = State(t=0.0, dt=dt, a=1.0)
    mod.setup(st)
    N = int(T/dt)
    n0 = int(t_step/dt + 0.5)
    out = []
    for n in range(N):
        x = 1.0 if n >= n0 else 0.0
        y = mod.modify_dphidt_global(x, st)
        out.append(y); st.t += dt
    t = np.arange(N)*dt
    return t, np.array(out), n0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tau", type=float, default=0.2)
    ap.add_argument("--stages", type=int, default=3)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--clamp", type=float, default=1.0)
    args = ap.parse_args()

    mod = TimeFormFactorCausal(tau=args.tau, stages=args.stages, gain=args.gain, clamp=args.clamp)

    # impulse
    t, y_imp, n0 = run_impulse(mod)
    assert np.max(np.abs(y_imp[:n0])) < 1e-12, "Pre-echo detected"
    # step
    t2, y_step, n1 = run_step(mod)

    # plots
    plt.figure(); plt.plot(t, y_imp); plt.axvline(t[n0], linestyle="--"); plt.title("Impulse response (causal)"); plt.xlabel("t"); plt.ylabel("output"); plt.tight_layout(); plt.savefig("runs/audit_impulse.png")
    plt.figure(); plt.plot(t2, y_step); plt.axvline(t2[n1], linestyle="--"); plt.title("Step response (stable decay)"); plt.xlabel("t"); plt.ylabel("output"); plt.tight_layout(); plt.savefig("runs/audit_step.png")
    print("[audit] impulse pre-echo max before t0:", np.max(np.abs(y_imp[:n0])))

if __name__ == "__main__":
    main()