"""
Partícula en caja 1D : Pozo de potencial infinito

La solución analítica exacta predice:
    E_n = (n² π² ℏ²) / (2 m L²)   n = 1, 2, 3 …
    ψ_n(x) = sqrt(2/L) · sin(n π x / L)

Este es el sistema cuántico más simple con niveles de energía discretos.
Observa cómo la separación entre niveles crece como n² (no equiespaciados,
a diferencia del oscilador armónico).
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, init_visualization, Å, eV

L = 20 * Å  # Anchura de la caja

def infinite_square_well(particle):
    # Paredes muy altas en |x| > L/2
    V_wall = 1e4 * eV
    return np.where(np.abs(particle.x) > L / 2 * 0.95, V_wall, 0.0 * eV)

H = Hamiltonian(particles=SingleParticle(),
                potential=infinite_square_well,
                spatial_ndim=1, N=512, extent=L)

eigenstates = H.solve(max_states=15)

# Energías analíticas para comparar (unidades: eV)
from qmsolve import m_e, hbar
L_SI = L
print("\n═══ Pozo de Potencial Infinito 1D ═══")
print(f"Anchura de caja L = {L/Å:.1f} Å")
print("\n  n │  E_numérica (eV) │  E_analítica (eV) │  Error")
print("  ──┼───────────────────┼────────────────────┼────────")
for n in range(1, min(11, len(eigenstates.energies) + 1)):
    E_num = eigenstates.energies[n - 1]
    E_ana = (n**2 * np.pi**2 * hbar**2) / (2 * m_e * L**2) / eV
    err = abs(E_num - E_ana) / E_ana * 100
    print(f"  {n:2d} │  {E_num:16.4f} │  {E_ana:17.4f} │ {err:.2f}%")

print("\nVisualizando con slider interactivo…")
viz = init_visualization(eigenstates)
viz.slider_plot()
