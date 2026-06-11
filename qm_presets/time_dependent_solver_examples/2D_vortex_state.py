"""
Estado Vorticoso 2D : Momento Angular Cuantizado

Un estado de momento angular L_z = ℏ en potencial radial (OA 2D):
    ψ_{l=1}(r,θ,t) = R(r) · e^{iθ} · e^{-iEt/ℏ}

La densidad de probabilidad |ψ|² tiene simetría anular (donut) y la
corriente de probabilidad j = (ℏ/2mi)(ψ*∇ψ - ψ∇ψ*) circula en anillo.

Se construye como superposición de los estados propios del OA 2D:
    |l=+1⟩ = (1/√2)(|1,0⟩_x - i|0,1⟩_x)   donde |n,m⟩_x son los de HO cartesiano

La función de onda GIRA uniformemente : el vórtice cuántico más simple.
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, init_visualization
from qmsolve import Å, eV, femtoseconds, m_e, hbar

k = 100 * eV / Å**2

def harmonic_2d(particle):
    return 0.5 * k * (particle.x**2 + particle.y**2)

H = Hamiltonian(particles=SingleParticle(),
                potential=harmonic_2d,
                spatial_ndim=2, N=128, extent=20 * Å)

sigma = (hbar / np.sqrt(m_e * k))**0.5

def vortex_l1(particle):
    # Superposición: ψ ∝ (x + iy) · exp(-r²/4σ²)
    # Esto corresponde al estado (n_x=1,n_y=0) + i*(n_x=0,n_y=1) = estado l=+1
    r2 = particle.x**2 + particle.y**2
    gauss = np.exp(-r2 / (4 * sigma**2))
    return (particle.x + 1j * particle.y) * gauss / sigma

omega = np.sqrt(k / m_e)
T = 2 * np.pi / omega   # un periodo orbital

print(f"\n═══ Estado Vorticoso l=1 en OA 2D ═══")
print(f"Frecuencia ω = {omega:.4e} rad/s")
print(f"Periodo T = {T/femtoseconds:.3f} fs")
print(f"Simulando 1.5 periodos…")

sim = TimeSimulation(hamiltonian=H, method="split-step")
sim.run(vortex_l1, total_time=1.5 * T,
        dt=T / 3000, store_steps=300)

print("Visualizando : observa la rotación del patrón anular…")
viz = init_visualization(sim)
viz.animate(animation_duration=8, fps=30)
