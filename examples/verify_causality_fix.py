#!/usr/bin/env python3
"""
Comprehensive causality fix verification.
Tests both original (acausal) and causal time-form factors side by side.
"""
import numpy as np
import matplotlib.pyplot as plt
from fluxclock.mods.time_form_factor import TimeFormFactor
from fluxclock.mods.time_form_factor_causal import TimeFormFactorCausal
from fluxclock.core import State

def run_impulse_test(mod_class, mod_kwargs, dt=1e-3, t_impulse=0.4, T=1.0):
    """Run impulse response test for a given mod"""
    st = State(t=0.0, dt=dt, a=1.0)
    mod = mod_class(**mod_kwargs)
    mod.setup(st)
    
    N = int(T/dt)
    n0 = int(t_impulse/dt + 0.5)
    out = []
    
    for n in range(N):
        x = 1.0 if n == n0 else 0.0
        y = mod.modify_dphidt_global(x, st)
        out.append(y)
        st.t += dt
    
    t = np.arange(N) * dt
    out = np.array(out)
    
    # Check causality: pre-echo before impulse
    pre_echo_max = np.max(np.abs(out[:n0]))
    causal = pre_echo_max < 1e-12
    
    return t, out, n0, pre_echo_max, causal

def main():
    print("=== CAUSALITY FIX VERIFICATION ===\n")
    
    # Test parameters
    params = {"tau": 0.2, "stages": 3}
    
    print("Testing original TimeFormFactor...")
    try:
        t_orig, y_orig, n0_orig, pre_echo_orig, causal_orig = run_impulse_test(
            TimeFormFactor, params
        )
        print(f"✓ Original mod: pre-echo max = {pre_echo_orig:.2e}, causal = {causal_orig}")
    except Exception as e:
        print(f"✗ Original mod failed: {e}")
        y_orig = None
    
    print("Testing causal TimeFormFactorCausal...")
    try:
        t_causal, y_causal, n0_causal, pre_echo_causal, causal_causal = run_impulse_test(
            TimeFormFactorCausal, params
        )
        print(f"✓ Causal mod: pre-echo max = {pre_echo_causal:.2e}, causal = {causal_causal}")
    except Exception as e:
        print(f"✗ Causal mod failed: {e}")
        y_causal = None
    
    print("\n=== CAUSALITY STATUS ===")
    if y_orig is not None:
        print(f"Original TimeFormFactor: {'✅ PASS' if causal_orig else '❌ FAIL'}")
        print(f"  Pre-echo magnitude: {pre_echo_orig:.2e}")
    
    if y_causal is not None:
        print(f"Causal TimeFormFactorCausal: {'✅ PASS' if causal_causal else '❌ FAIL'}")  
        print(f"  Pre-echo magnitude: {pre_echo_causal:.2e}")
    
    # Create comparison plot
    if y_orig is not None and y_causal is not None:
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Original (potentially acausal)
        ax1.plot(t_orig, y_orig, 'r-', label='Original TimeFormFactor')
        ax1.axvline(t_orig[n0_orig], color='k', linestyle='--', alpha=0.7, label='Impulse time')
        ax1.set_title(f"Original: Pre-echo = {pre_echo_orig:.2e}")
        ax1.set_ylabel("Response")
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Causal version
        ax2.plot(t_causal, y_causal, 'g-', label='Causal TimeFormFactorCausal')
        ax2.axvline(t_causal[n0_causal], color='k', linestyle='--', alpha=0.7, label='Impulse time')
        ax2.set_title(f"Causal: Pre-echo = {pre_echo_causal:.2e}")
        ax2.set_xlabel("Time")
        ax2.set_ylabel("Response")
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig("runs/causality_fix_comparison.png", dpi=150)
        print(f"\n📊 Comparison plot saved: runs/causality_fix_comparison.png")
    
    # Summary
    print(f"\n=== FIX VERIFICATION SUMMARY ===")
    if y_causal is not None and causal_causal:
        print("✅ SUCCESS: Causality violation has been FIXED")
        print("   - Zero pre-echo confirmed")
        print("   - Ready for production use")
    else:
        print("❌ FAILED: Causality issue persists")
        
if __name__ == "__main__":
    main()