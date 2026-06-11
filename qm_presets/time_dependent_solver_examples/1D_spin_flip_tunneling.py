"""
Tunelización en Doble Pozo 1D : Oscilación coherente entre pozos

Una partícula inicialmente localizada en el pozo IZQUIERDO de un
doble pozo simétrico oscila entre los dos pozos con frecuencia:
    ν = ΔE / h    donde ΔE = E₁ - E₀ (splitting túnel)

Esta oscilación es análoga a:
  - La inversión en la molécula de amoniaco NH₃ (18.8 GHz → frecuencia maser)
  - Los qubits de flujo superconductores
  - El efecto Josephson AC

La frecuencia de tunelización depende exponencialmente de la barrera:
    ΔE ∝ exp(-√(2mV_b)·d/ℏ)   (WKB)
"""

import numpy as np
from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, init_visualization
from qmsolve import Å, eV, femtoseconds, m_e, hbar

V_b = 3.0 * eV    # barrera central
a   = 4.0 * Å     # posición de los mínimos

def double_well(particle):
    return V_b * ((particle.x / a)**2 - 1)**2

H = Hamiltonian(particles=SingleParticle(),
                potential=double_well,
                spatial_ndim=1, N=512, extent=24 * Å)

# Estado inicial: paquete gaussiano en el pozo izquierdo
sigma = 1.2 * Å

def left_well_state(particle):
    return (np.exp(-((particle.x + a)**2) / (4 * sigma**2))
            / (2 * np.pi * sigma**2)**0.25)

# Calcular el splitting desde los autoestados
eigenstates = H.solve(max_states=4)
delta_E = abs(eigenstates.energies[1] - eigenstates.energies[0])
T_tunnel = hbar * 2 * np.pi / delta_E   # periodo de oscilación

print(f"\n═══ Tunelización en Doble Pozo 1D ═══")
print(f"V_b = {V_b/eV:.1f} eV   a = {a/Å:.1f} Å")
print(f"Splitting ΔE = {delta_E*1000:.3f} meV")
print(f"Periodo de tunelización T = {T_tunnel/femtoseconds:.1f} fs")
print(f"Simulando 2 periodos completos…")

sim = TimeSimulation(hamiltonian=H, method="crank-nicolson")
sim.run(left_well_state, total_time=2 * T_tunnel,
        dt=T_tunnel / 4000, store_steps=400)

print("Visualizando : el paquete oscila entre ambos pozos…")
viz = init_visualization(sim)
viz.animate(animation_duration=10, fps=30)
