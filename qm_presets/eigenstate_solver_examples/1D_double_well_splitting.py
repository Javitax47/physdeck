"""
Doble Pozo Simétrico 1D : Splitting túnel

V(x) = V_b · (x²/a² - 1)²

donde a es la posición de los mínimos y V_b la altura de la barrera central.

El estado base y el primer excitado son superposiciones simétricas y
antisimétricas de los estados de los pozos individuales:
    ψ_+ ∝ ψ_L + ψ_R   (bonding,  E₀ más bajo)
    ψ_- ∝ ψ_L - ψ_R   (antibonding, E₁ más alto)

El splitting ΔE = E₁ - E₀ decrece exponencialmente con la altura
de la barrera: ΔE ∝ e^{-√(2mV_b)·d/ℏ}  (aproximación WKB).

Aplicaciones: inversión en NH₃, qubits de flujo superconductores,
dinámica protónica en puentes de hidrógeno.
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, init_visualization, Å, eV

V_b = 5.0 * eV    # altura de la barrera central
a   = 4.0 * Å     # posición de los mínimos (±a)

def double_well(particle):
    return V_b * ((particle.x / a)**2 - 1)**2

H = Hamiltonian(particles=SingleParticle(),
                potential=double_well,
                spatial_ndim=1, N=512, extent=24 * Å)

eigenstates = H.solve(max_states=12)

print("\n═══ Doble Pozo Simétrico 1D ═══")
print(f"V_b = {V_b/eV:.1f} eV   a = {a/Å:.1f} Å")
print(f"\nSplitting túnel ΔE = E₁ - E₀ = {(eigenstates.energies[1]-eigenstates.energies[0])*1000:.2f} meV")
print(f"(Oscilación coherente entre pozos con T = h/ΔE)\n")
print("  n │  E (eV)   │  Carácter")
print("  ──┼───────────┼───────────────────")
chars = ["bonding (simétrico)", "antibonding (antisim.)", "2° bonding", "2° antibonding"]
for n, E in enumerate(eigenstates.energies[:8]):
    c = chars[n] if n < len(chars) else ""
    print(f"  {n:2d} │ {E:9.4f} │  {c}")

print("\nVisualizando con slider interactivo…")
viz = init_visualization(eigenstates)
viz.slider_plot()
