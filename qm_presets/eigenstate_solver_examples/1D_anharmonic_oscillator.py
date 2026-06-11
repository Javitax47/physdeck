"""
Oscilador Anarmónico 1D : Perturbación cuártica λx⁴

Potencial:  V(x) = ½kx² + λx⁴

El oscilador armónico puro tiene niveles equiespaciados E_n = (n+½)ℏω.
La perturbación λx⁴ rompe esta degeneración: los niveles se separan más
a medida que n crece (anharmonicidad positiva).

Relevante para: vibraciones moleculales, transiciones de fase cuánticas,
modelos de campo φ⁴ en teoría cuántica de campos.

Compara las energías con el resultado perturbativo de primer orden:
    ΔE_n = λ ⟨n|x⁴|n⟩ = (3λ/4)(ℏ/mω)² (2n²+2n+1)
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, init_visualization, Å, eV

k     = 100  * eV / Å**2   # constante armónica
lam   = 0.5  * eV / Å**4   # perturbación cuártica

def anharmonic_oscillator(particle):
    harmonic    = 0.5 * k * particle.x**2
    anharmonic  = lam * particle.x**4
    return harmonic + anharmonic

H = Hamiltonian(particles=SingleParticle(),
                potential=anharmonic_oscillator,
                spatial_ndim=1, N=512, extent=20 * Å)

eigenstates = H.solve(max_states=20)

print("\n═══ Oscilador Anarmónico 1D (V = ½kx² + λx⁴) ═══")
print(f"k = {k/(eV/Å**2):.0f} eV/Å²   λ = {lam/(eV/Å**4):.2f} eV/Å⁴")
print("\n  n │  E (eV)   │ ΔE_n→n+1 (eV)")
print("  ──┼───────────┼──────────────")
energies = eigenstates.energies
for n in range(min(15, len(energies))):
    dE = energies[n+1] - energies[n] if n + 1 < len(energies) else float("nan")
    print(f"  {n:2d} │ {energies[n]:9.4f} │ {dE:12.4f}")

print("\nVisualizando con slider interactivo…")
viz = init_visualization(eigenstates)
viz.slider_plot()
