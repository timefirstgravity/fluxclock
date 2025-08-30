#!/usr/bin/env python3
"""
Science-grade continuous checks for FluxClock imagination mods
Run with: python test_science_grade.py
"""
import subprocess
import sys
import os
import re
import numpy as np
from pathlib import Path

def run_cmd(cmd, description):
    """Run a command and return success status"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=120)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        print(f"ERROR: {e}")
        return False, "", str(e)

def extract_slope_from_output(stdout):
    """Extract slope from CLI output"""
    match = re.search(r'slope\(phi_global\): ([0-9e.-]+)', stdout)
    return float(match.group(1)) if match else None

def main():
    print("=== FLUXCLOCK SCIENCE-GRADE CONTINUOUS CHECKS ===\n")
    
    # Ensure we're in the right directory
    if not os.path.exists("examples/frw_desitter.yaml"):
        print("ERROR: Must run from FluxClock root directory")
        return 1
    
    os.makedirs("runs/ci", exist_ok=True)
    
    passed = 0
    failed = 0
    
    # Check 1: Unit tests
    print("1. Running pytest...")
    success, stdout, stderr = run_cmd("pytest -q", "Unit tests")
    if success:
        print("✅ PASS: All unit tests pass")
        passed += 1
    else:
        print(f"❌ FAIL: Unit tests failed\n{stderr}")
        failed += 1
    
    # Check 2: Golden baseline calibration  
    print("\n2. Testing golden baseline calibration...")
    success, stdout, stderr = run_cmd(
        "python -m fluxclock.cli examples/frw_desitter.yaml --outbase runs/ci/cal_test --report-slope --code-time-sec 1.0",
        "Golden baseline"
    )
    if success:
        slope = extract_slope_from_output(stdout)
        if slope and abs(abs(slope) - 0.1) / 0.1 < 0.02:  # Within 2% of H0=0.1
            print(f"✅ PASS: Calibration |slope/H0-1| = {abs(abs(slope)/0.1 - 1):.4f} < 0.02")
            passed += 1
        else:
            print(f"❌ FAIL: Calibration slope = {slope}, expected ≈ ±0.1")
            failed += 1
    else:
        print(f"❌ FAIL: Baseline run failed\n{stderr}")
        failed += 1
    
    # Check 3: Time-form suppression
    print("\n3. Testing time-form factor suppression...")
    success, stdout, stderr = run_cmd(
        "python -m fluxclock.cli examples/frw_timeform.yaml --outbase runs/ci/tf_test --report-slope --code-time-sec 1.0",
        "Time-form factor"
    )
    if success:
        slope = extract_slope_from_output(stdout)
        if slope and abs(slope) / 0.1 < 0.1:  # >90% suppression
            suppression = (1 - abs(slope)/0.1) * 100
            print(f"✅ PASS: Time-form suppression = {suppression:.1f}% > 90%")
            passed += 1
        else:
            print(f"❌ FAIL: Time-form suppression insufficient, slope = {slope}")
            failed += 1
    else:
        print(f"❌ FAIL: Time-form run failed\n{stderr}")
        failed += 1
    
    # Check 4: Horizon pressure reduction
    print("\n4. Testing horizon pressure reduction...")
    success, stdout, stderr = run_cmd(
        "python -m fluxclock.cli examples/frw_horizon_pressure.yaml --outbase runs/ci/hp_test --report-slope --code-time-sec 1.0",
        "Horizon pressure"
    )
    if success:
        slope = extract_slope_from_output(stdout)
        if slope:
            reduction = (0.1 - abs(slope)) / 0.1 * 100
            if reduction >= 40:
                print(f"✅ PASS: Horizon pressure reduction = {reduction:.1f}% ≥ 40%")
                passed += 1
            else:
                print(f"❌ FAIL: Horizon pressure reduction = {reduction:.1f}% < 40%")
                failed += 1
        else:
            print(f"❌ FAIL: Could not extract horizon pressure slope")
            failed += 1
    else:
        print(f"❌ FAIL: Horizon pressure run failed\n{stderr}")
        failed += 1
    
    # Check 5: K-form flux invariants
    print("\n5. Testing k-form flux invariants...")
    success, stdout, stderr = run_cmd(
        "python -m fluxclock.cli examples/local_kform.yaml --outbase runs/ci/kf_test --report-md runs/ci/kf_test_report.md",
        "K-form factor"
    )
    if success and os.path.exists("runs/ci/kf_test_report.md"):
        with open("runs/ci/kf_test_report.md", "r") as f:
            content = f.read()
        
        # Extract flux moment
        flux_match = re.search(r'flux_moment_max: `([0-9e.+-]+)`', content)
        if flux_match:
            flux_val = float(flux_match.group(1))
            expected = 1.259969  # From baseline
            diff_pct = abs(flux_val - expected) / expected * 100
            if diff_pct < 0.1:
                print(f"✅ PASS: K-form flux invariant preserved (diff = {diff_pct:.3f}% < 0.1%)")
                passed += 1
            else:
                print(f"❌ FAIL: K-form flux variation = {diff_pct:.3f}%")
                failed += 1
        else:
            print("❌ FAIL: Could not extract k-form flux metrics")
            failed += 1
    else:
        print(f"❌ FAIL: K-form run failed\n{stderr}")
        failed += 1
    
    # Summary
    total = passed + failed
    print(f"\n=== CONTINUOUS CHECKS SUMMARY ===")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {failed}/{total}")
    
    if failed == 0:
        print("✅ ALL SCIENCE-GRADE CHECKS PASS - Imagination mods validated!")
        return 0
    else:
        print("❌ SOME CHECKS FAILED - Investigation required")
        return 1

if __name__ == "__main__":
    sys.exit(main())