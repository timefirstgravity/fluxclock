from __future__ import annotations
import numpy as np
from dataclasses import dataclass, field
from typing import Callable, List, Dict, Any, Optional
from .integrators import get_integrator, EulerIntegrator

def wrap_compact(x: np.ndarray, period: float) -> np.ndarray:
    half = period / 2.0
    return ((x + half) % period) - half

@dataclass
class Grid1D:
    r_min: float
    r_max: float
    nr: int
    def r(self) -> np.ndarray:
        return np.linspace(self.r_min, self.r_max, self.nr, dtype=float)

@dataclass
class State:
    t: float
    dt: float
    params: Dict[str, Any] = field(default_factory=dict)
    grid: Optional[Grid1D] = None
    phi_field: Optional[np.ndarray] = None
    a: Optional[float] = None
    history: Dict[str, list] = field(default_factory=lambda: {
        "t": [],
        "phi_global": [],
        "a": [],
        "phi_field_center": [],
        "flux_moment": [],   # NEW: ∫ 4π r T_tr(r,t) dr (diagnostic)
    })
    def record(self):
        self.history["t"].append(self.t)
        if self.a is not None:
            self.history["a"].append(self.a)
            self.history["phi_global"].append(float(-np.log(self.a)))
        if self.phi_field is not None and self.phi_field.size>0:
            mid = int(len(self.phi_field)//2)
            self.history["phi_field_center"].append(float(self.phi_field[mid]))

class Mod:
    name: str = "base"
    def setup(self, state: State): ...
    def modify_dphidt_field(self, dphi_dt: np.ndarray, state: State) -> np.ndarray: return dphi_dt
    def modify_dphidt_global(self, dphi_dt_global: float, state: State) -> float: return dphi_dt_global
    def after_step(self, state: State): ...

def T_tr_local_pulse(t: float, r: np.ndarray, cfg: Dict[str, Any]) -> np.ndarray:
    A = float(cfg.get("A", 1.0)); t0 = float(cfg.get("t0", 1.0)); st = float(cfg.get("sigma_t", 0.1))
    r0 = float(cfg.get("r0", 0.5)); sr = float(cfg.get("sigma_r", 0.1))
    return A*np.exp(-0.5*((t-t0)/st)**2) * np.exp(-0.5*((r-r0)/sr)**2)

def H_frw(a: float, p: Dict[str, Any]) -> float:
    H0=float(p.get("H0",1.0)); Om=float(p.get("Omega_m",0.3)); Or=float(p.get("Omega_r",0.0)); Ol=float(p.get("Omega_L",0.7))
    return H0*np.sqrt(Om*a**-3 + Or*a**-4 + Ol)

class Simulator:
    def __init__(self, state: State, mods: List[Mod], mode: str,
                 T_tr_fn: Optional[Callable[[float, np.ndarray, Dict[str, Any]], np.ndarray]] = None,
                 H_fn: Optional[Callable[[float, Dict[str, Any]], float]] = None,
                 integrator: str = "euler"):
        self.state=state; self.mods=mods; self.mode=mode; self.T_tr_fn=T_tr_fn; self.H_fn=H_fn
        self.integrator = get_integrator(integrator)
        for m in self.mods: m.setup(self.state)
    def step(self):
        s=self.state; dt=s.dt; t=s.t
        
        # Local/flux channel integration
        if self.mode in ("local","hybrid") and s.grid is not None and s.phi_field is not None:
            r=s.grid.r()
            
            # Diagnostic: compute flux moment for current time
            T = self.T_tr_fn(t, r, s.params.get("local_source", {})) if self.T_tr_fn else np.zeros_like(r)
            try:
                flux_moment = float(np.trapz(4.0*np.pi*r*T, r))
            except Exception:
                flux_moment = float("nan")
            s.history["flux_moment"].append(flux_moment)
            
            # Define field derivative function for integrator
            def dphi_dt_field_fn(phi_field, t_eval):
                # Note: State is captured from outer scope, phi_field comes from integrator
                T_eval = self.T_tr_fn(t_eval, r, s.params.get("local_source", {})) if self.T_tr_fn else np.zeros_like(r)
                dphi_dt = -4.0*np.pi*r*T_eval
                # Apply mods (create temporary state with current phi_field)
                temp_state = State(t=t_eval, dt=dt, grid=s.grid, phi_field=phi_field, params=s.params, 
                                 a=s.a)
                temp_state.history = s.history  # Share history for mod context
                for m in self.mods:
                    dphi_dt = m.modify_dphidt_field(dphi_dt, temp_state)
                return dphi_dt
            
            # Integrate field with chosen integrator
            s.phi_field = self.integrator.step_field(s.phi_field, dphi_dt_field_fn, dt, t)
        
        # FRW/clock channel integration  
        if self.mode in ("frw","hybrid") and s.a is not None:
            # Keep flux_moment aligned if we're not running the local channel this step
            if self.mode == "frw" and "flux_moment" in s.history:
                s.history["flux_moment"].append(float("nan"))
            
            # Define scale factor derivative function for integrator
            def dadt_fn(a_current, t_eval):
                H = self.H_fn(a_current, s.params.get("frw", {})) if self.H_fn else 0.0
                dphi_dt_global = -H
                # Apply mods (create temporary state with current scale factor)
                temp_state = State(t=t_eval, dt=dt, grid=s.grid, phi_field=s.phi_field, params=s.params,
                                 a=a_current)
                temp_state.history = s.history  # Share history for mod context
                for m in self.mods:
                    dphi_dt_global = m.modify_dphidt_global(dphi_dt_global, temp_state)
                return (-dphi_dt_global) * a_current
            
            # Integrate scale factor with chosen integrator
            s.a = self.integrator.step_scalar(s.a, dadt_fn, dt, t)
        
        # Post-step operations and time advance
        for m in self.mods: m.after_step(s)
        s.t += dt
        s.record()
    def run(self, t_end: float):
        steps=int(np.ceil((t_end - self.state.t)/self.state.dt)); self.state.record()
        for _ in range(steps): self.step()
        return self.state.history

def build_local_sim(nr=256, r_min=0.0, r_max=1.0, dt=1e-3,
                    mods=None,
                    params=None,
                    T_tr_fn: Optional[Callable[[float, np.ndarray, Dict[str, Any]], np.ndarray]] = None,
                    integrator: str = "euler"
                    ) -> Simulator:
    grid=Grid1D(r_min=r_min, r_max=r_max, nr=nr)
    phi0=np.zeros(nr, dtype=float)
    state=State(t=0.0, dt=dt, grid=grid, phi_field=phi0, params=params or {})
    return Simulator(state, mods or [], mode="local", T_tr_fn=T_tr_fn or T_tr_local_pulse, H_fn=None, integrator=integrator)

def build_frw_sim(dt=1e-3, a0=1.0, mods=None, params=None, integrator: str = "euler") -> Simulator:
    state=State(t=0.0, dt=dt, a=a0, params=params or {})
    return Simulator(state, mods or [], mode="frw", T_tr_fn=None, H_fn=H_frw, integrator=integrator)