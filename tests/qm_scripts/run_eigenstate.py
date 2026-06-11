"""
Generic QMSolve eigenstate test script.
Driven by environment variables. Prints PHYSDECK_PASS or PHYSDECK_FAIL.

Environment variables:
  POTENTIAL   Harmonic | InfiniteWell | GaussBump | DblWell | Morse |
              Coulomb | GaussWells2D | MagField2D | DblBarrier
  NDIM        1 | 2 | 3
  N           grid points per dimension (int, default 32)
  EXTENT      box half-size in Å (float, default 8.0)
  MAX_STATES  number of eigenstates (int, default 5)
  METHOD      eigsh | lobpcg (default eigsh)
  MASS        m_e | 2*m_e | 0.5*m_e (default m_e)
  K_FACTOR    eV/Å² for Harmonic (default 100)
  V0_WALL     eV for InfiniteWell (default 1000)
  V_BUMP      eV for GaussBump, negative = well (default 5)
  SIGMA_BUMP  Å for GaussBump sigma (default 0.5)
  V_BARRIER   eV for DblWell barrier (default 5)
  X_SEP       Å for DblWell separation (default 2.0)
  D_EV        eV for Morse well depth (default 5)
  ALPHA_A     Å^-1 for Morse width (default 1.5)
  R0_A        Å for Morse equilibrium position (default 0)
  V_GAUSS     eV for GaussWells2D depth (default 20)
  MU_GAUSS    Å for GaussWells2D center (default 2.0)
  SIGMA_GAUSS Å for GaussWells2D sigma (default 0.5)
  BZ_TESLA    T for MagField2D (default 5.0)
  V0_BARRIER  eV for DblBarrier height (default 5)
  A_BARRIER   Å for DblBarrier half-width (default 0.5)
  B_BARRIER   Å for DblBarrier separation (default 2.0)
"""
import os
import sys

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib
matplotlib.use("Agg")

# Parse configuration
POTENTIAL   = os.environ.get("POTENTIAL",   "Harmonic")
NDIM        = int(os.environ.get("NDIM",        "1"))
N           = int(os.environ.get("N",            "32"))
EXTENT      = float(os.environ.get("EXTENT",     "8.0"))
MAX_STATES  = int(os.environ.get("MAX_STATES",   "5"))
METHOD      = os.environ.get("METHOD",      "eigsh")
MASS_STR    = os.environ.get("MASS",        "m_e")

# Potential-specific params
K_FACTOR    = float(os.environ.get("K_FACTOR",   "100"))
V0_WALL     = float(os.environ.get("V0_WALL",    "1000"))
V_BUMP      = float(os.environ.get("V_BUMP",     "5"))
SIGMA_BUMP  = float(os.environ.get("SIGMA_BUMP", "0.5"))
V_BARRIER   = float(os.environ.get("V_BARRIER",  "5"))
X_SEP       = float(os.environ.get("X_SEP",      "2.0"))
D_EV        = float(os.environ.get("D_EV",       "5"))
ALPHA_A     = float(os.environ.get("ALPHA_A",    "1.5"))
R0_A        = float(os.environ.get("R0_A",       "0"))
V_GAUSS     = float(os.environ.get("V_GAUSS",    "20"))
MU_GAUSS    = float(os.environ.get("MU_GAUSS",   "2.0"))
SIGMA_GAUSS = float(os.environ.get("SIGMA_GAUSS","0.5"))
BZ_TESLA    = float(os.environ.get("BZ_TESLA",   "5.0"))
V0_BARRIER  = float(os.environ.get("V0_BARRIER", "5"))
A_BARRIER   = float(os.environ.get("A_BARRIER",  "0.5"))
B_BARRIER   = float(os.environ.get("B_BARRIER",  "2.0"))

try:
    import numpy as np
    from qmsolve import Hamiltonian, SingleParticle, Å, eV, m_e, T

    # Resolve mass
    mass_map = {"m_e": m_e, "2*m_e": 2 * m_e, "0.5*m_e": 0.5 * m_e, "1.0": m_e}
    mass = mass_map.get(MASS_STR, m_e)

    # Build potential function
    if POTENTIAL == "Harmonic":
        k = K_FACTOR * eV / Å**2
        def potential(p):
            r2 = p.x**2
            if NDIM >= 2: r2 = r2 + p.y**2
            if NDIM >= 3: r2 = r2 + p.z**2
            return 0.5 * k * r2

    elif POTENTIAL == "InfiniteWell":
        V0 = V0_WALL * eV
        _half = EXTENT * Å / 2  # extent is set at Hamiltonian level; close over it here
        def potential(p):
            cond = np.abs(p.x) > _half * 0.92
            if NDIM >= 2: cond = cond | (np.abs(p.y) > _half * 0.92)
            if NDIM >= 3: cond = cond | (np.abs(p.z) > _half * 0.92)
            return np.where(cond, V0, 0.0 * eV)

    elif POTENTIAL == "GaussBump":
        V_b = V_BUMP * eV
        sig = SIGMA_BUMP * Å
        def potential(p):
            r2 = p.x**2
            if NDIM >= 2: r2 = r2 + p.y**2
            return V_b * np.exp(-r2 / (2 * sig**2))

    elif POTENTIAL == "DblWell":
        Vb  = V_BARRIER * eV
        xs  = X_SEP * Å
        def potential(p):
            return Vb * (1 - (p.x / xs)**2)**2 if NDIM == 1 else \
                   Vb * ((1 - (p.x / xs)**2)**2 + (1 - (p.y / xs)**2)**2)

    elif POTENTIAL == "Morse":
        De  = D_EV * eV
        al  = ALPHA_A / Å
        r0  = R0_A * Å
        def potential(p):
            return De * (1 - np.exp(-al * (p.x - r0)))**2 - De

    elif POTENTIAL == "Coulomb":
        kc = 14.3996  # eV·Å
        def potential(p):
            r2 = p.x**2 + p.y**2 + p.z**2
            r  = np.sqrt(np.where(r2 < (1e-9 * Å)**2, (1e-9 * Å)**2, r2))
            return -kc / (r / Å) * eV

    elif POTENTIAL == "GaussWells2D":
        Vg  = V_GAUSS * eV
        mu  = MU_GAUSS * Å
        sig = SIGMA_GAUSS * Å
        def potential(p):
            centers = [(mu, mu), (-mu, mu), (mu, -mu), (-mu, -mu)]
            V = np.zeros_like(p.x)
            for cx, cy in centers:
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
            barrier1 = np.where(np.abs(p.x - b / 2) < a, V0b, 0.0 * eV)
            barrier2 = np.where(np.abs(p.x + b / 2) < a, V0b, 0.0 * eV)
            if NDIM >= 2:
                barrier1 = barrier1 + np.where(np.abs(p.y - b / 2) < a, V0b, 0.0 * eV)
            return barrier1 + barrier2

    else:
        raise ValueError(f"Potencial desconocido: {POTENTIAL}")

    # Build Hamiltonian and solve
    H = Hamiltonian(
        particles    = SingleParticle(m=mass),
        potential    = potential,
        spatial_ndim = NDIM,
        N            = N,
        extent       = EXTENT * Å,
    )

    eigenstates = H.solve(max_states=MAX_STATES, method=METHOD)
    energies    = list(eigenstates.energies)

    # Validation
    assert len(energies) > 0, "No se calcularon autoestados"
    assert all(np.isfinite(e) for e in energies), \
        f"Energías no finitas: {energies}"
    for i in range(len(energies) - 1):
        assert energies[i] <= energies[i + 1] + 1e-6, \
            f"Energías no ordenadas: E{i}={energies[i]:.4f} > E{i+1}={energies[i+1]:.4f}"

    tag = (f"POTENTIAL={POTENTIAL} NDIM={NDIM} N={N} METHOD={METHOD} "
           f"E0={energies[0]:.4f}eV E_n-1={energies[-1]:.4f}eV")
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
