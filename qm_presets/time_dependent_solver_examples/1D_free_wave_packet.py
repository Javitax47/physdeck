"""
Paquete de Onda Libre 1D : Ensanchamiento por Dispersión

Una partícula libre (V=0) con paquete gaussiano inicial:
    ψ(x,0) = (2πσ²)^{-1/4} · exp(-(x-x₀)²/4σ²) · exp(ip₀x/ℏ)

tiene la relación de dispersión:  E(k) = ℏ²k²/2m  (parabólica)

El paquete se desplaza con velocidad de grupo v_g = p₀/m, pero TAMBIÉN
se ensancha según:
    σ(t) = σ₀ · √(1 + (ℏt/2mσ₀²)²)

Esto ilustra la no-linealidad de la relación de dispersión y la
imposibilidad de un paquete de onda libre estacionario (Principio de Heisenberg).
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, init_visualization
from qmsolve import Å, eV, femtoseconds, m_e, hbar

def zero_potential(particle):
    return 0.0 * particle.x  # V = 0

H = Hamiltonian(particles=SingleParticle(),
                potential=zero_potential,
                spatial_ndim=1, N=600, extent=80 * Å)

sigma0 = 2.0 * Å     # anchura inicial
x0     = -20 * Å     # posición inicial
v0     = 30  * Å / femtoseconds  # velocidad inicial

def free_gaussian(particle):
    p0 = m_e * v0
    return (np.exp(-((particle.x - x0)**2) / (4 * sigma0**2))
            * np.exp(1j * p0 * particle.x / hbar)
            / (2 * np.pi * sigma0**2)**0.25)

total_time = 1.5 * femtoseconds
t_spread = 2 * m_e * sigma0**2 / hbar   # tiempo de Heisenberg

print(f"\n═══ Paquete de Onda Libre 1D ═══")
print(f"σ₀ = {sigma0/Å:.1f} Å   v₀ = {v0/(Å/femtoseconds):.0f} Å/fs")
print(f"Tiempo de Heisenberg t_H = ℏ/ΔE ≈ {t_spread/femtoseconds:.3f} fs")
print(f"σ(t_final) ≈ {sigma0/Å * np.sqrt(1 + (total_time/t_spread)**2):.2f} Å (predicción analítica)")

sim = TimeSimulation(hamiltonian=H, method="split-step")
sim.run(free_gaussian, total_time=total_time,
        dt=total_time / 6000, store_steps=600)

print("Visualizando : observa el ensanchamiento del paquete…")
viz = init_visualization(sim)
viz.animate(animation_duration=10, fps=30)
