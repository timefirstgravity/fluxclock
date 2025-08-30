#!/usr/bin/env python3
"""
Advanced numerical integrators for FluxClock simulations.
Provides RK4 and other high-order methods for numerical insurance.
"""
import numpy as np
from typing import Callable, Optional, Dict, Any
from abc import ABC, abstractmethod

class Integrator(ABC):
    """Base class for numerical integrators"""
    
    @abstractmethod
    def step_field(self, phi_field: np.ndarray, dphi_dt_fn: Callable, dt: float, t: float, **kwargs) -> np.ndarray:
        """Integrate field equation one step"""
        pass
    
    @abstractmethod
    def step_scalar(self, y: float, dydt_fn: Callable, dt: float, t: float, **kwargs) -> float:
        """Integrate scalar equation one step"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Integrator name"""
        pass
    
    @property
    @abstractmethod
    def order(self) -> int:
        """Order of accuracy"""
        pass

class EulerIntegrator(Integrator):
    """Forward Euler integrator (1st order) - current default"""
    
    def step_field(self, phi_field: np.ndarray, dphi_dt_fn: Callable, dt: float, t: float, **kwargs) -> np.ndarray:
        """Forward Euler: φ(t+dt) = φ(t) + dt * φ'(t)"""
        dphi_dt = dphi_dt_fn(phi_field, t, **kwargs)
        return phi_field + dt * dphi_dt
    
    def step_scalar(self, y: float, dydt_fn: Callable, dt: float, t: float, **kwargs) -> float:
        """Forward Euler for scalar: y(t+dt) = y(t) + dt * y'(t)"""
        dydt = dydt_fn(y, t, **kwargs)
        return y + dt * dydt
    
    @property
    def name(self) -> str:
        return "euler"
    
    @property
    def order(self) -> int:
        return 1

class RK4Integrator(Integrator):
    """
    4th-order Runge-Kutta integrator for numerical insurance.
    
    Provides significantly better accuracy for smooth solutions
    and improved stability for stiff systems.
    """
    
    def step_field(self, phi_field: np.ndarray, dphi_dt_fn: Callable, dt: float, t: float, **kwargs) -> np.ndarray:
        """
        RK4 integration for field equation:
        φ(t+dt) = φ(t) + (dt/6) * (k1 + 2*k2 + 2*k3 + k4)
        """
        # Stage 1: k1 = f(t, φ)
        k1 = dphi_dt_fn(phi_field, t, **kwargs)
        
        # Stage 2: k2 = f(t + dt/2, φ + dt*k1/2)
        k2 = dphi_dt_fn(phi_field + 0.5 * dt * k1, t + 0.5 * dt, **kwargs)
        
        # Stage 3: k3 = f(t + dt/2, φ + dt*k2/2)
        k3 = dphi_dt_fn(phi_field + 0.5 * dt * k2, t + 0.5 * dt, **kwargs)
        
        # Stage 4: k4 = f(t + dt, φ + dt*k3)
        k4 = dphi_dt_fn(phi_field + dt * k3, t + dt, **kwargs)
        
        # RK4 combination
        return phi_field + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    
    def step_scalar(self, y: float, dydt_fn: Callable, dt: float, t: float, **kwargs) -> float:
        """
        RK4 integration for scalar equation:
        y(t+dt) = y(t) + (dt/6) * (k1 + 2*k2 + 2*k3 + k4)
        """
        # Stage 1
        k1 = dydt_fn(y, t, **kwargs)
        
        # Stage 2
        k2 = dydt_fn(y + 0.5 * dt * k1, t + 0.5 * dt, **kwargs)
        
        # Stage 3
        k3 = dydt_fn(y + 0.5 * dt * k2, t + 0.5 * dt, **kwargs)
        
        # Stage 4
        k4 = dydt_fn(y + dt * k3, t + dt, **kwargs)
        
        # RK4 combination
        return y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    
    @property
    def name(self) -> str:
        return "rk4"
    
    @property
    def order(self) -> int:
        return 4

class RK2Integrator(Integrator):
    """
    2nd-order Runge-Kutta (midpoint method).
    Compromise between Euler and RK4.
    """
    
    def step_field(self, phi_field: np.ndarray, dphi_dt_fn: Callable, dt: float, t: float, **kwargs) -> np.ndarray:
        """RK2 midpoint method"""
        # Stage 1: k1 = f(t, φ)
        k1 = dphi_dt_fn(phi_field, t, **kwargs)
        
        # Stage 2: k2 = f(t + dt/2, φ + dt*k1/2)
        k2 = dphi_dt_fn(phi_field + 0.5 * dt * k1, t + 0.5 * dt, **kwargs)
        
        return phi_field + dt * k2
    
    def step_scalar(self, y: float, dydt_fn: Callable, dt: float, t: float, **kwargs) -> float:
        """RK2 midpoint method for scalar"""
        # Stage 1
        k1 = dydt_fn(y, t, **kwargs)
        
        # Stage 2
        k2 = dydt_fn(y + 0.5 * dt * k1, t + 0.5 * dt, **kwargs)
        
        return y + dt * k2
    
    @property
    def name(self) -> str:
        return "rk2"
    
    @property
    def order(self) -> int:
        return 2

# Registry of available integrators
INTEGRATOR_REGISTRY = {
    "euler": EulerIntegrator,
    "rk2": RK2Integrator,
    "rk4": RK4Integrator,
}

def get_integrator(name: str = "euler") -> Integrator:
    """Get integrator by name"""
    if name not in INTEGRATOR_REGISTRY:
        available = list(INTEGRATOR_REGISTRY.keys())
        raise ValueError(f"Unknown integrator '{name}'. Available: {available}")
    
    return INTEGRATOR_REGISTRY[name]()

def compare_integrators(test_fn: Callable, y0: float, dt: float, t_end: float, 
                       integrators: Optional[list] = None) -> Dict[str, Dict[str, Any]]:
    """
    Compare different integrators on a test problem.
    
    Args:
        test_fn: Function dy/dt = test_fn(y, t) 
        y0: Initial condition
        dt: Time step
        t_end: End time
        integrators: List of integrator names to test
    
    Returns:
        Dictionary with results for each integrator
    """
    if integrators is None:
        integrators = ["euler", "rk2", "rk4"]
    
    results = {}
    
    for integrator_name in integrators:
        integrator = get_integrator(integrator_name)
        
        # Integrate
        t = 0.0
        y = y0
        t_history = [t]
        y_history = [y]
        
        while t < t_end:
            y = integrator.step_scalar(y, test_fn, dt, t)
            t += dt
            t_history.append(t)
            y_history.append(y)
        
        results[integrator_name] = {
            "t": np.array(t_history),
            "y": np.array(y_history),
            "final_value": y,
            "order": integrator.order
        }
    
    return results

def main():
    """Test integrators on exponential decay: dy/dt = -λy"""
    
    # Test problem: exponential decay
    lambda_val = 0.5
    def decay_fn(y, t):
        return -lambda_val * y
    
    # Exact solution: y(t) = y0 * exp(-λt)
    def exact_solution(t):
        return np.exp(-lambda_val * t)
    
    # Test parameters
    y0 = 1.0
    dt = 0.1
    t_end = 2.0
    
    print("=== INTEGRATOR COMPARISON ===")
    print(f"Test problem: dy/dt = -{lambda_val}*y, y(0) = {y0}")
    print(f"Exact solution: y(t) = exp(-{lambda_val}*t)")
    print(f"Time step: dt = {dt}")
    print(f"Integration time: t = 0 to {t_end}")
    
    results = compare_integrators(decay_fn, y0, dt, t_end)
    
    # Analyze accuracy
    t_final = t_end
    y_exact = exact_solution(t_final)
    
    print(f"\nExact solution at t = {t_final}: {y_exact:.6f}")
    print("\nIntegrator comparison:")
    print("Method   | Order | Final Value | Absolute Error | Relative Error")
    print("-" * 65)
    
    for name, result in results.items():
        final_val = result["final_value"]
        abs_error = abs(final_val - y_exact)
        rel_error = abs_error / abs(y_exact) * 100
        
        print(f"{name:8s} | {result['order']:5d} | {final_val:11.6f} | {abs_error:14.2e} | {rel_error:11.2f}%")
    
    print(f"\n📈 Integrator test complete!")

if __name__ == "__main__":
    main()