"""
Generic QMSolve time-dependent test script.
Driven by environment variables. Prints PHYSDECK_PASS or PHYSDECK_FAIL.

Environment variables:
  POTENTIAL    Harmonic | InfiniteWell | GaussBump | DblWell |
               GaussWells2D | MagField2D | DblBarrier
               (Morse/Coulomb are eigenstates-only in this script)
  NDIM         1 | 2 | 3
  N            grid points per dimension (int, default 32)
  EXTENT       box size in Å (float, default 8.0)
  TOTAL_FS     simulation time in fs (float, default 0.5)
  DT_DIVISOR   dt = total_time / DT_DIVISOR (int, default 200)
  STORE_STEPS  number of stored time steps (int, default 20)
  TIME_METHOD  crank-nicolson | split-step (default split-step)
  WF_SIGMA_A   initial Gaussian width in Å (float, default 0.7)
  WF_X0_A      initial x offset in Å (float, default -2.0)
  K_FACTOR     eV/Å² for Harmonic (default 100)
  V0_WALL      eV for InfiniteWell (default 1000)
  V_BUMP       eV for GaussBump (default 2)
  SIGMA_BUMP   Å for GaussBump (default 0.5)
  V_BARRIER    eV for DblWell (default 5)
  X_SEP        Å for DblWell (default 2.0)
  BZ_TESLA     T for MagField2D (default 5.0)
  V0_BARRIER   eV for DblBarrier (default 3)
  A_BARRIER    Å for DblBarrier half-width (default 0.5)
  B_BARRIER    Å for DblBarrier separation (default 2.0)
"""
import os
import sys

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib
matplotlib.use("Agg")

POTENTIAL   = os.environ.get("POTENTIAL",    "Harmonic")
NDIM        = int(os.environ.get("NDIM",         "1"))
N           = int(os.environ.get("N",             "32"))
EXTENT      = float(os.environ.get("EXTENT",      "8.0"))
TOTAL_FS    = float(os.environ.get("TOTAL_FS",    "0.5"))
DT_DIVISOR  = int(os.environ.get("DT_DIVISOR",   "200"))
STORE_STEPS = int(os.environ.get("STORE_STEPS",  "20"))
TIME_METHOD = os.environ.get("TIME_METHOD",   "split-step")
WF_SIGMA_A  = float(os.environ.get("WF_SIGMA_A", "0.7"))
WF_X0_A     = float(os.environ.get("WF_X0_A",   "-2.0"))

K_FACTOR    = float(os.environ.get("K_FACTOR",    "100"))
V0_WALL     = float(os.environ.get("V0_WALL",     "1000"))
V_BUMP      = float(os.environ.get("V_BUMP",      "2"))
SIGMA_BUMP  = float(os.environ.get("SIGMA_BUMP",  "0.5"))
V_BARRIER   = float(os.environ.get("V_BARRIER",   "5"))
X_SEP       = float(os.environ.get("X_SEP",       "2.0"))
BZ_TESLA    = float(os.environ.get("BZ_TESLA",    "5.0"))
V0_BARRIER  = float(os.environ.get("V0_BARRIER",  "3"))
A_BARRIER   = float(os.environ.get("A_BARRIER",   "0.5"))
B_BARRIER   = float(os.environ.get("B_BARRIER",   "2.0"))

try:
    import numpy as np
    from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, Å, eV, m_e, femtoseconds, T

    # Build potential
    if POTENTIAL == "Harmonic":
        k = K_FACTOR * eV / Å**2
        def potential(p):
            r2 = p.x**2
            if NDIM >= 2: r2 = r2 + p.y**2
            if NDIM >= 3: r2 = r2 + p.z**2
            return 0.5 * k * r2

    elif POTENTIAL == "InfiniteWell":
        V0 = V0_WALL * eV
        _half = EXTENT * Å / 2
        def potential(p):
            cond = np.abs(p.x) > _half * 0.92
            if NDIM >= 2: cond = cond | (np.abs(p.y) > _half * 0.92)
            return np.where(cond, V0, 0.0 * eV)

    elif POTENTIAL == "GaussBump":
        Vb  = V_BUMP * eV
        sig = SIGMA_BUMP * Å
        def potential(p):
            r2 = p.x**2
            if NDIM >= 2: r2 = r2 + p.y**2
            return Vb * np.exp(-r2 / (2 * sig**2))

    elif POTENTIAL == "DblWell":
        Vb = V_BARRIER * eV
        xs = X_SEP * Å
        def potential(p):
            return Vb * (1 - (p.x / xs)**2)**2 if NDIM == 1 else \
                   Vb * ((1 - (p.x / xs)**2)**2 + (1 - (p.y / xs)**2)**2)

    elif POTENTIAL == "GaussWells2D":
        Vg  = 20.0 * eV
        mu  = 2.0  * Å
        sig = 0.5  * Å
        def potential(p):
            V = np.zeros_like(p.x)
            for cx, cy in [(mu, mu), (-mu, mu), (mu, -mu), (-mu, -mu)]:
                V = V - Vg * np.exp(-((p.x - cx)**2 + (p.y - cy)**2) / (2 * sig**2))
            return V

    elif POTENTIAL == "MagField2D":
        Bz = BZ_TESLA * T
        def potential(p):
            return 0.5 * (eV / Å**2) * Bz**2 * (p.x**2 + p.y**2)

    elif POTENTIAL == "DblBarrier":
        V0b = V0_BARRIER * eV
        a   = A_BARRIER * Å
        b   = B_BARRIER * Å
        def potential(p):
            b1 = np.where(np.abs(p.x - b / 2) < a, V0b, 0.0 * eV)
            b2 = np.where(np.abs(p.x + b / 2) < a, V0b, 0.0 * eV)
            return b1 + b2

    else:
        raise ValueError(f"Potencial no soportado en time-dep: {POTENTIAL}")

    # Build Hamiltonian
    H = Hamiltonian(
        particles    = SingleParticle(m=m_e),
        potential    = potential,
        spatial_ndim = NDIM,
        N            = N,
        extent       = EXTENT * Å,
    )

    # Initial wavefunction: Gaussian centered at WF_X0_A
    sigma = WF_SIGMA_A * Å
    x0    = WF_X0_A * Å

    def initial_wavefunction(p):
        if NDIM == 1:
            r2 = (p.x - x0)**2
        elif NDIM == 2:
            r2 = (p.x - x0)**2 + p.y**2
        else:
            r2 = (p.x - x0)**2 + p.y**2 + p.z**2
        norm = 1.0 / (2 * np.pi * sigma**2) ** (NDIM / 4)
        return norm * np.exp(-r2 / (4 * sigma**2))

    # Run time simulation
    total_time = TOTAL_FS * femtoseconds
    dt         = total_time / DT_DIVISOR

    sim = TimeSimulation(hamiltonian=H, method=TIME_METHOD)
    sim.run(
        initial_wavefunction = initial_wavefunction,
        total_time           = total_time,
        dt                   = dt,
        store_steps          = STORE_STEPS,
    )

    # Basic validation: qmsolve stores results in sim.Ψ (wavefunction array)
    assert hasattr(sim, "Ψ") or hasattr(sim, "store_steps"), \
        "Simulación no tiene atributo Ψ ni store_steps"

    tag = (f"POTENTIAL={POTENTIAL} NDIM={NDIM} N={N} "
           f"METHOD={TIME_METHOD} T={TOTAL_FS}fs STEPS={STORE_STEPS}")
    print(f"PHYSDECK_PASS: {tag}")
    sys.exit(0)

except AssertionError as exc:
    print(f"PHYSDECK_FAIL: assertion : {exc}")
    sys.exit(1)
except Exception as exc:
    import traceback
    print(f"PHYSDECK_FAIL: {type(exc).__name__}: {exc}")
    traceback.print_exc()
    sys.exit(1)
