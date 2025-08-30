# FILE: fluxclock/cli_fit.py
import argparse, json, os, yaml, numpy as np
import matplotlib.pyplot as plt
import pathlib
from .background import run_background_from_cfg
from .data import load_cc_Hz_csv, load_sn_mu_csv, load_bao_csv, load_sn_with_covariance, load_cc_with_covariance
from .likelihoods import (chi2_cc_with_scale, chi2_sn_with_offset, chi2_with_scale,
                         chi2_cc_with_scale_cov, chi2_sn_with_offset_cov, chi2_bao_with_scale_cov)
from .units import C_KM_S

def load_pantheon_plus_direct(dat_file, cov_file=None, subset=None):
    """
    Load Pantheon+ data directly from .dat and .cov files.
    
    Args:
        dat_file: Path to Pantheon+SH0ES.dat
        cov_file: Path to covariance file (optional)
        subset: Use only first N data points (optional)
        
    Returns:
        Dictionary with z, mu, sigma, covariance, has_covariance
    """
    dat_file = pathlib.Path(dat_file)
    if not dat_file.exists():
        raise FileNotFoundError(f"Pantheon+ data file not found: {dat_file}")
    
    print(f"Loading Pantheon+ data from: {dat_file}")
    
    # Load data (skip header row)
    data = np.loadtxt(dat_file, skiprows=1, dtype=str)
    print(f"Loaded {len(data)} supernovae from {dat_file.name}")
    
    # Extract columns by position (from README)
    # Column indices (0-based):
    # zHD (col 2), MU_SH0ES (col 10), MU_SH0ES_ERR_DIAG (col 11)
    z = data[:, 2].astype(float)          # zHD - Hubble Diagram Redshift
    mu = data[:, 10].astype(float)        # MU_SH0ES - distance modulus
    sigma_diag = data[:, 11].astype(float)  # MU_SH0ES_ERR_DIAG - diagonal uncertainties
    
    # Apply subset if requested
    if subset is not None:
        print(f"Using subset of first {subset} data points")
        z = z[:subset]
        mu = mu[:subset]
        sigma_diag = sigma_diag[:subset]
    
    print(f"Redshift range: {z.min():.4f} - {z.max():.4f}")
    print(f"Distance modulus range: {mu.min():.3f} - {mu.max():.3f}")
    print(f"Diagonal uncertainty range: {sigma_diag.min():.4f} - {sigma_diag.max():.4f}")
    
    # Load covariance matrix if provided
    covariance_matrix = None
    if cov_file is not None:
        cov_file = pathlib.Path(cov_file)
        if cov_file.exists():
            try:
                print(f"Loading covariance matrix from: {cov_file}")
                
                # First line contains matrix size
                with open(cov_file, 'r') as f:
                    n_matrix = int(f.readline().strip())
                    
                # Load the matrix (skip first line)
                cov_data = np.loadtxt(cov_file, skiprows=1)
                
                if len(cov_data) == n_matrix * n_matrix:
                    # Reshape to matrix form
                    full_cov_matrix = cov_data.reshape(n_matrix, n_matrix)
                    
                    # Extract subset if needed
                    if subset is not None:
                        covariance_matrix = full_cov_matrix[:subset, :subset]
                        print(f"Extracted {subset}×{subset} covariance submatrix")
                    else:
                        if n_matrix == len(z):
                            covariance_matrix = full_cov_matrix
                            print(f"Loaded {n_matrix}×{n_matrix} covariance matrix")
                        else:
                            print(f"WARNING: Full covariance size ({n_matrix}) != data size ({len(z)})")
                            covariance_matrix = None
                else:
                    print(f"ERROR: Expected {n_matrix*n_matrix} elements, got {len(cov_data)}")
                    
            except Exception as e:
                print(f"WARNING: Could not load covariance matrix: {e}")
        else:
            print(f"WARNING: Covariance file not found: {cov_file}")
    
    return {
        'z': z,
        'mu': mu,
        'sigma': sigma_diag,
        'covariance': covariance_matrix,
        'has_covariance': covariance_matrix is not None
    }

def main():
    ap = argparse.ArgumentParser(description="FluxClock: background fit to CC/SN/BAO")
    ap.add_argument("--model", required=True, help="YAML model config (same style as fluxclock.cli)")
    ap.add_argument("--cc", default=None, help="CSV for H(z): columns z,H,sigma")
    ap.add_argument("--sn", default=None, help="CSV for SN: columns z,mu,sigma")
    ap.add_argument("--sn-pplus-dat", default=None, help="Pantheon+ raw data file (Pantheon+SH0ES.dat)")
    ap.add_argument("--sn-pplus-cov", default=None, help="Pantheon+ covariance file (Pantheon+SH0ES_STAT+SYS.cov)")
    ap.add_argument("--bao", default=None, help="CSV for BAO: columns z,type,value,sigma; type in {DM_over_rd,DH_over_rd,DV_over_rd}")
    ap.add_argument("--code-time-sec", type=float, default=1.0)
    ap.add_argument("--report-aicbic", action="store_true", help="Compute AIC/BIC with nuisance counts")
    ap.add_argument("--use-covariance", action="store_true", help="Use covariance matrices if available")
    ap.add_argument("--outbase", default="runs/fit")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.model, "r"))
    
    # Ensure sufficient evolution time for data confrontation
    if "t_end" not in cfg or cfg["t_end"] < 10.0:
        cfg["t_end"] = 10.0
        print(f"⚠️  Extended t_end to {cfg['t_end']} for proper z coverage")
    
    # Collect all redshifts we need predictions for
    z_need = []
    cc_data, sn_data = {}, {}
    
    if args.cc:
        if args.use_covariance:
            cc_data = load_cc_with_covariance(args.cc)
        else:
            zc, Hc, sc = load_cc_Hz_csv(args.cc)
            cc_data = {'z': np.array(zc), 'H': np.array(Hc), 'sigma': np.array(sc), 'has_covariance': False}
        z_need.extend(cc_data['z'])
    
    # Handle supernova data (CSV or direct Pantheon+ files)
    if args.sn:
        if args.use_covariance:
            sn_data = load_sn_with_covariance(args.sn)
        else:
            zs, mus, ss = load_sn_mu_csv(args.sn)
            sn_data = {'z': np.array(zs), 'mu': np.array(mus), 'sigma': np.array(ss), 'has_covariance': False}
        z_need.extend(sn_data['z'])
    elif args.sn_pplus_dat:
        # Load Pantheon+ data directly
        subset = 200 if args.sn_pplus_cov else None  # Use subset when covariance provided for performance
        sn_data = load_pantheon_plus_direct(args.sn_pplus_dat, args.sn_pplus_cov, subset=subset)
        z_need.extend(sn_data['z'])
    else:
        sn_data = {}
    
    if args.bao:
        bao_rows = load_bao_csv(args.bao)
        z_need += [row["z"] for row in bao_rows]
    else:
        bao_rows = []
    
    z_eval = np.unique(np.array(z_need, float)) if z_need else np.linspace(0,1.2,40)

    pred = run_background_from_cfg(cfg, z_eval=z_eval, code_time_sec=args.code_time_sec)

    results = {"cc": None, "sn": None, "bao": None, "combined": None}
    
    # --- CC fit ---
    if cc_data:
        H_model = np.interp(cc_data['z'], pred["z"], pred["H"])
        
        if cc_data['has_covariance']:
            chi2_cc, alpha = chi2_cc_with_scale_cov(H_model, cc_data['H'], cc_data['covariance'])
            cov_info = f" (with {len(cc_data['z'])}×{len(cc_data['z'])} covariance)"
        else:
            chi2_cc, alpha = chi2_cc_with_scale(H_model, cc_data['H'], cc_data['sigma'])
            cov_info = " (diagonal only)"
            
        results["cc"] = {"chi2": chi2_cc, "ndof": len(cc_data['z'])-1, "alpha": alpha, "covariance_used": cc_data['has_covariance']}
        
        # Plot
        plt.figure()
        plt.errorbar(cc_data['z'], cc_data['H'], yerr=cc_data['sigma'], fmt="o", label="CC data")
        plt.plot(pred["z"], pred["H"], label="model (raw)")
        plt.plot(pred["z"], alpha*pred["H"], label=f"model × alpha={alpha:.3f}")
        plt.xlabel("z"); plt.ylabel("H [km/s/Mpc]"); plt.title(f"Cosmic chronometers{cov_info}")
        plt.legend(); plt.tight_layout()
        plt.savefig(args.outbase + "_cc.png")
        plt.close()

    # --- SN fit ---
    if sn_data:
        mu_model = np.interp(sn_data['z'], pred["z"], pred["mu"])
        
        if sn_data['has_covariance']:
            chi2_sn, beta = chi2_sn_with_offset_cov(mu_model, sn_data['mu'], sn_data['covariance'])
            cov_info = f" (with {len(sn_data['z'])}×{len(sn_data['z'])} covariance)"
        else:
            chi2_sn, beta = chi2_sn_with_offset(mu_model, sn_data['mu'], sn_data['sigma'])
            cov_info = " (diagonal only)"
            
        results["sn"] = {"chi2": chi2_sn, "ndof": len(sn_data['z'])-1, "beta": beta, "covariance_used": sn_data['has_covariance']}
        
        # Plot
        plt.figure()
        plt.errorbar(sn_data['z'], sn_data['mu'], yerr=sn_data['sigma'], fmt="o", label="SN data")
        plt.plot(pred["z"], pred["mu"], label="model (raw)")
        plt.plot(pred["z"], pred["mu"] + beta, label=f"model + beta={beta:.3f}")
        plt.xlabel("z"); plt.ylabel("mu [mag]"); plt.title(f"Supernovae{cov_info}")
        plt.legend(); plt.tight_layout()
        plt.savefig(args.outbase + "_sn.png")
        plt.close()

    # --- BAO fit ---
    bao_res = None
    if bao_rows:
        # Build model vector and data vector in matching order
        z_list, typ_list, data_vals, sigmas, model_vals = [], [], [], [], []
        # We have pred["D_M"], pred["D_H"]; DV = ( z * D_M^2 * D_H )^(1/3)
        # Interpolate at each BAO z:
        for row in bao_rows:
            z = row["z"]; typ = row["type"]; val = row["value"]; sig = row["sigma"]
            # Gather model pieces
            DM = np.interp(z, pred["z"], pred["D_M"])
            DH = np.interp(z, pred["z"], pred["D_H"])
            if typ == "DM_over_rd":
                m = DM  # to be scaled by s = 1/rd
            elif typ == "DH_over_rd":
                m = DH
            elif typ == "DV_over_rd":
                DV = (z * DM * DM * DH) ** (1.0 / 3.0)
                m = DV
            else:
                raise SystemExit(f"Unknown BAO type '{typ}' at z={z}")
            z_list.append(z); typ_list.append(typ); data_vals.append(val); sigmas.append(sig); model_vals.append(m)

        chi2_bao, s_hat = chi2_with_scale(model_vals, data_vals, sigmas)
        rd_eff = 1.0 / max(s_hat, 1e-30)  # since s = 1/rd
        ndof_bao = len(model_vals) - 1  # one fitted scale
        bao_res = {"chi2": chi2_bao, "ndof": ndof_bao, "s": s_hat, "r_d_Mpc": rd_eff}
        results["bao"] = bao_res

        # Plot
        plt.figure()
        # Split by type for clarity
        for tname, marker in [("DM_over_rd","o"), ("DH_over_rd","s"), ("DV_over_rd","^")]:
            xs, ys, es, ms = [], [], [], []
            for z, typ, d, e, m in zip(z_list, typ_list, data_vals, sigmas, model_vals):
                if typ != tname: continue
                xs.append(z); ys.append(d); es.append(e); ms.append(m)
            if xs:
                xs = np.array(xs); ys = np.array(ys); es = np.array(es); ms = np.array(ms)
                plt.errorbar(xs, ys, yerr=es, fmt=marker, linestyle="None", label=f"{tname} data")
                # model × s_hat
                plt.plot(xs, s_hat*ms, marker, label=f"{tname} model×s")
        plt.xlabel("z"); plt.ylabel("BAO observable (over r_d)")
        plt.title(f"BAO fit (r_d ≈ {rd_eff:.1f} Mpc)")
        plt.legend(); plt.tight_layout()
        plt.savefig(args.outbase + "_bao.png")
        plt.close()

    # --- Combined stats ---
    chi2_tot, N_tot, k_tot = 0.0, 0, 0
    for key in ("cc","sn","bao"):
        r = results.get(key)
        if r:
            chi2_tot += r["chi2"]
            N_tot    += r["ndof"] + 1   # each ndof = N_i - k_i; add back 1 for each analytic nuisance
            k_tot    += 1               # one analytic nuisance per dataset
    
    comb = {"chi2": chi2_tot, "N": N_tot, "k_nuisance": k_tot}
    if args.report_aicbic and N_tot > 0:
        comb["AIC"] = chi2_tot + 2*k_tot
        comb["BIC"] = chi2_tot + k_tot*np.log(N_tot)
        comb["chi2_per_dof"] = chi2_tot / max(N_tot - k_tot, 1)
    results["combined"] = comb

    # Save JSON + print
    os.makedirs(os.path.dirname(args.outbase) or ".", exist_ok=True)
    with open(args.outbase + "_fit.json","w") as f:
        json.dump({"model": cfg, "results": results}, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()