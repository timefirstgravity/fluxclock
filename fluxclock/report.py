# FILE: fluxclock/report.py
from __future__ import annotations
import os, json, math
from typing import Dict, Any, Optional, Tuple, List
import numpy as np

from .observables import slope_least_squares
from .units import H0_km_s_Mpc_to_s, per_code_time_to_per_second

def _safe(arr) -> np.ndarray:
    a = np.asarray(arr, dtype=float)
    if a.ndim == 0: a = a.reshape(1)
    return a

def _has_nontrivial(series: List[float]) -> bool:
    return series is not None and len(series) > 2 and np.any(np.isfinite(series))

def _r2(t: np.ndarray, y: np.ndarray, m: float, b: float) -> float:
    yfit = m*t + b
    ss_res = float(np.nansum((y - yfit)**2))
    ss_tot = float(np.nansum((y - np.nanmean(y))**2)) + 1e-30
    return 1.0 - ss_res/ss_tot

def load_history(npz_path: str) -> Dict[str, Any]:
    d = np.load(npz_path)
    return {k: d[k].tolist() for k in d.files}

def load_meta(json_path: Optional[str]) -> Dict[str, Any]:
    if not json_path or not os.path.exists(json_path):
        return {}
    with open(json_path, "r") as f:
        return json.load(f)

def compute_clock_metrics(hist: Dict[str, list], code_time_sec: float, H0_km_s_Mpc: Optional[float]) -> Dict[str, Any]:
    out = {}
    if not _has_nontrivial(hist.get("phi_global", [])):
        return out
    t = _safe(hist["t"])
    y = _safe(hist["phi_global"])
    m_code, b = slope_least_squares(t, y)
    m_per_s = per_code_time_to_per_second(m_code, code_time_sec)
    r2 = _r2(t, y, m_code, b)
    out.update({
        "slope_code": float(m_code),
        "slope_per_s": float(m_per_s),
        "intercept_code": float(b),
        "r2": float(r2),
    })
    if H0_km_s_Mpc is not None:
        H0_s = H0_km_s_Mpc_to_s(H0_km_s_Mpc)
        out["H0_per_s_ref"] = float(H0_s)
        out["slope_over_H0"] = float(m_per_s / (H0_s + 1e-30))
    return out

def compute_flux_metrics(hist: Dict[str, list]) -> Dict[str, Any]:
    out = {}
    if _has_nontrivial(hist.get("flux_moment", [])):
        t = _safe(hist["t"])
        fm = np.asarray(hist["flux_moment"], dtype=float)
        # Handle length mismatch between t and flux_moment (common due to integration timing)
        min_len = min(len(t), len(fm))
        t_sync = t[:min_len]
        fm_sync = fm[:min_len]
        mask = np.isfinite(fm_sync)
        if np.any(mask):
            tt = t_sync[mask]; ff = fm_sync[mask]
            # Signed area and absolute area under flux moment curve
            signed = float(np.trapz(ff, tt))
            abs_area = float(np.trapz(np.abs(ff), tt))
            out.update({
                "flux_moment_signed": signed,
                "flux_moment_abs_area": abs_area,
                "flux_moment_max": float(np.nanmax(ff)),
            })
    if _has_nontrivial(hist.get("phi_field_center", [])):
        pc = np.asarray(hist["phi_field_center"], dtype=float)
        out.update({
            "phi_center_max": float(np.nanmax(pc)),
            "phi_center_std": float(np.nanstd(pc)),
        })
    return out

def guess_plot_paths(outbase: str) -> Dict[str, str]:
    # Try to match the plots that fluxclock.cli produces
    candidates = {
        "phi_global": f"{outbase}_phi_global.png",
        "phi_center": f"{outbase}_phi_center.png",
        "flux_moment": f"{outbase}_flux_moment.png",
    }
    return {k:v for k,v in candidates.items() if os.path.exists(v)}

def build_report_markdown(
    hist: Dict[str, list],
    meta: Dict[str, Any],
    outbase: Optional[str] = None,
    code_time_sec: float = 1.0,
    H0_km_s_Mpc: Optional[float] = None,
    attach_plots: bool = True
) -> str:
    cfg = (meta.get("config") if isinstance(meta, dict) else None) or {}
    mode = cfg.get("mode", "unknown")
    params = cfg.get("params", {})
    mods_cfg = cfg.get("mods", [])
    plots = guess_plot_paths(outbase) if (attach_plots and outbase) else {}

    clock = compute_clock_metrics(hist, code_time_sec, H0_km_s_Mpc)
    flux  = compute_flux_metrics(hist)

    lines = []
    lines.append(f"# FluxClock Report")
    lines.append("")
    lines.append(f"**Mode:** `{mode}`  ")
    if "frw" in params:
        frw = params["frw"]
        lines.append(f"**FRW:** Ωm={frw.get('Omega_m', '—')}, Ωr={frw.get('Omega_r', '—')}, ΩΛ={frw.get('Omega_L', '—')}, H0={frw.get('H0','—')} (code units)")
    lines.append("")
    if mods_cfg:
        lines.append("**Mods:**")
        for m in mods_cfg:
            nm = m.get("name", "unknown")
            kw = m.get("kwargs", {})
            lines.append(f"- `{nm}` {kw}")
        lines.append("")

    # Clock section
    if clock:
        lines.append("## Clock Channel (phi_global)")
        lines.append(f"- Slope (code units): `{clock['slope_code']:.6e}`")
        lines.append(f"- Slope (1/s): `{clock['slope_per_s']:.6e}` (code_time = {code_time_sec} s)")
        lines.append(f"- R^2 of linear fit: `{clock['r2']:.6f}`")
        if "H0_per_s_ref" in clock:
            lines.append(f"- Reference H0 (1/s): `{clock['H0_per_s_ref']:.6e}`")
            lines.append(f"- Slope / H0: `{clock['slope_over_H0']:.6f}`")
        if "phi_global" in plots:
            lines.append(f"\n![phi_global]({plots['phi_global']})\n")
        lines.append("")
    else:
        lines.append("## Clock Channel (phi_global)\n- *No clock data present.*\n")

    # Flux section
    lines.append("## Flux Channel (local)")
    if flux:
        for k,v in flux.items():
            lines.append(f"- {k}: `{v:.6e}`")
        if "phi_center" in plots:
            lines.append(f"\n![phi_center]({plots['phi_center']})\n")
        if "flux_moment" in plots:
            lines.append(f"\n![flux_moment]({plots['flux_moment']})\n")
    else:
        lines.append("- *No flux diagnostics present.*")
    lines.append("")

    # Config snippet
    if cfg:
        import json as _json
        lines.append("## Config")
        lines.append("```json")
        lines.append(_json.dumps(cfg, indent=2))
        lines.append("```")
        lines.append("")

    return "\n".join(lines)

def save_report_markdown(md_text: str, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        f.write(md_text)