"""
Potencial de Morse 1D : Modelo de molécula diatómica

V(x) = D_e · (1 - e^{-α(x-x₀)})² - D_e

Parámetros para HCl (aproximados en unidades atómicas del sistema):
    D_e  ≈ 4.6 eV    (energía de disociación)
    α    ≈ 1.87 Å⁻¹  (anchura del pozo, relacionada con la frecuencia ω)
    μ    = masa reducida H-Cl ≈ 1.626 u ≈ 1626 m_e

El espectro del potencial de Morse es EXACTAMENTE soluble:
    E_n = -D_e + ℏω(n+½) - [ℏω(n+½)]² / (4D_e)   n = 0,1,…,n_max

donde n_max = floor(2D_e/(ℏω) - ½) es el último estado ligado.
Los estados por encima de E=0 son continuos (disociación).
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, init_visualization, Å, eV, m_e

# Parámetros del modelo HCl
D_e   = 4.6  * eV
alpha = 1.87 / Å
x0    = 0.0  * Å
mu    = 1626.0 * m_e  # masa reducida H-Cl

def morse_potential(particle):
    return D_e * (1 - np.exp(-alpha * (particle.x - x0)))**2 - D_e

H = Hamiltonian(particles=SingleParticle(m=mu),
                potential=morse_potential,
                spatial_ndim=1, N=512, extent=20 * Å)

eigenstates = H.solve(max_states=25)

from qmsolve import hbar
omega = alpha * np.sqrt(2 * D_e / mu)

print("\n═══ Potencial de Morse 1D (modelo HCl) ═══")
print(f"D_e = {D_e/eV:.1f} eV   α = {alpha*Å:.2f} Å⁻¹   ω = {omega:.4e} rad/s")
print(f"n_max (analítico) ≈ {int(2*D_e/(hbar*omega) - 0.5)}")
print("\n  n │  E_num (eV) │  E_ana (eV) │  ΔE (meV)")
print("  ──┼─────────────┼─────────────┼──────────")

bound = [e for e in eigenstates.energies if e < 0]
for n, E_num in enumerate(bound):
    hwo = hbar * omega
    E_ana = -D_e/eV + hwo/eV*(n+0.5) - (hwo/eV*(n+0.5))**2 / (4*D_e/eV)
    delta = (E_num - E_ana) * 1000
    print(f"  {n:2d} │ {E_num:11.4f} │ {E_ana:11.4f} │ {delta:8.2f}")

print(f"\nEstados ligados encontrados: {len(bound)}")
print("Visualizando con slider interactivo…")
viz = init_visualization(eigenstates)
viz.slider_plot()
