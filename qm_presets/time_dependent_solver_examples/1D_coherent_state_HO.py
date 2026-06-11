"""
Estado Coherente en Oscilador Armónico 1D

Un estado coherente |α⟩ = e^{-|α|²/2} Σ (αⁿ/√n!) |n⟩ es una superposición
de todos los autoestados del OA que evoluciona de forma CLÁSICA:
    ⟨x(t)⟩ = A·cos(ωt + φ)  (sin ensanchamiento)

Propiedad fundamental: es el estado cuántico más "clásico" posible,
saturando la desigualdad de Heisenberg ΔxΔp = ℏ/2 para todo t.

Relevante para: láseres (campo electromagnético coherente), estados de
compresión (squeezed states), fundamento de la óptica cuántica.
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, init_visualization
from qmsolve import Å, eV, femtoseconds, m_e, hbar

k  = 100 * eV / Å**2
x0 =  5  * Å    # amplitud clásica (desplazamiento del centro)

def harmonic_oscillator(particle):
    return 0.5 * k * particle.x**2

H = Hamiltonian(particles=SingleParticle(),
                potential=harmonic_oscillator,
                spatial_ndim=1, N=512, extent=30 * Å)

def coherent_state(particle):
    # Paquete gaussiano desplazado con anchura mínima del estado base
    sigma = (hbar / np.sqrt(m_e * k))**0.5  # anchura del estado base del OA
    return np.exp(-((particle.x - x0)**2) / (4 * sigma**2)) / (2 * np.pi * sigma**2)**0.25

# Periodo clásico T = 2π/ω
omega = np.sqrt(k / m_e)
T_classical = 2 * np.pi / omega

print(f"\n═══ Estado Coherente en OA 1D ═══")
print(f"Amplitud x₀ = {x0/Å:.1f} Å")
print(f"Periodo clásico T = {T_classical/femtoseconds:.3f} fs")
print(f"Simulando 2 periodos completos…")

total_time = 2 * T_classical

sim = TimeSimulation(hamiltonian=H, method="split-step")
sim.run(coherent_state, total_time=total_time,
        dt=total_time / 8000, store_steps=400)

print("Visualizando : el paquete oscila sin dispersión durante muchos periodos.")
viz = init_visualization(sim)
viz.animate(animation_duration=8, fps=30)
