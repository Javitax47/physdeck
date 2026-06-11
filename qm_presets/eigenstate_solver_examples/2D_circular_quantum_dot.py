"""
Punto Cuántico Circular 2D : Confinamiento radial

Potencial: V(r) = 0 si r < R,  V_wall si r ≥ R

Los estados son soluciones de la ecuación de Bessel:
    ψ_{m,n}(r,θ) = J_m(k_{m,n} r/R) · e^{imθ}
    E_{m,n} = (ℏ² k_{m,n}²) / (2m R²)

donde k_{m,n} es el n-ésimo cero de J_m.

Degeneración: los estados (m, +n) y (m, -n) tienen la misma energía
para m ≠ 0, equivalentes al momento angular L_z = ±mℏ.

Relevante para: puntos cuánticos semiconductores, nanotubos de carbono,
confinamiento lateral en heteroestructuras.
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, init_visualization, Å, eV

R_dot = 8 * Å   # Radio del punto cuántico

def circular_well(particle):
    r = np.sqrt(particle.x**2 + particle.y**2)
    V_wall = 500 * eV
    return np.where(r > R_dot, V_wall, 0.0 * eV)

H = Hamiltonian(particles=SingleParticle(),
                potential=circular_well,
                spatial_ndim=2, N=200, extent=24 * Å)

eigenstates = H.solve(max_states=20)

print("\n═══ Punto Cuántico Circular 2D ═══")
print(f"Radio R = {R_dot/Å:.1f} Å")
print("\n  n │  E (eV)   │  Estado (m,n aprox.)")
print("  ──┼───────────┼───────────────────────")
labels = ["(0,1)", "(1,1)=(-1,1)", "(1,1)=(-1,1)", "(2,1)=(-2,1)", "(2,1)=(-2,1)",
          "(0,2)", "(3,1)=(-3,1)", "(3,1)=(-3,1)", "(1,2)=(-1,2)", "(1,2)=(-1,2)"]
for i, E in enumerate(eigenstates.energies[:10]):
    lbl = labels[i] if i < len(labels) else "..."
    print(f"  {i:2d} │ {E:9.4f} │  {lbl}")

print("\nVisualizando estados del punto cuántico…")
viz = init_visualization(eigenstates)
viz.slider_plot()
