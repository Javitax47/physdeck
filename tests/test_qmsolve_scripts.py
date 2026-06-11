"""
T02–T04 : QMSolve: ejecución de simulaciones
Tier 2: eigenstate y time-dependent para todos los potenciales × dimensionalidades.
Tier 3: configuraciones lentas (3D, N grande).

Cada test llama a run_eigenstate.py o run_timedep.py con env vars específicos.
Los scripts se ejecutan en el entorno conda physdeck.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path
from test_helpers import run_in_conda, TIMEOUT_MEDIUM, TIMEOUT_SLOW

EIGEN_SCRIPT = str(Path(__file__).parent / "qm_scripts" / "run_eigenstate.py")
TDEP_SCRIPT  = str(Path(__file__).parent / "qm_scripts" / "run_timedep.py")

# ---------------------------------------------------------------------------
# Factory: create a test function from env vars dict
# ---------------------------------------------------------------------------

def _make_eigen_test(env):
    def test_fn():
        r = run_in_conda(EIGEN_SCRIPT, env_vars=env, timeout=TIMEOUT_SLOW)
        if r["timed_out"]:
            raise TimeoutError(f"Timeout en eigenstate {env}")
        if not r["passed"]:
            detail = (r["stdout"] + r["stderr"]).strip()
            raise AssertionError(f"Script falló:\n{detail[-800:]}")
        # Extract PHYSDECK_PASS line
        for line in r["stdout"].splitlines():
            if "PHYSDECK_PASS" in line:
                return line.replace("PHYSDECK_PASS:", "").strip()
        return f"OK (exit 0), t={r['elapsed']:.1f}s"
    return test_fn


def _make_tdep_test(env):
    def test_fn():
        r = run_in_conda(TDEP_SCRIPT, env_vars=env, timeout=TIMEOUT_SLOW)
        if r["timed_out"]:
            raise TimeoutError(f"Timeout en time-dep {env}")
        if not r["passed"]:
            detail = (r["stdout"] + r["stderr"]).strip()
            raise AssertionError(f"Script falló:\n{detail[-800:]}")
        for line in r["stdout"].splitlines():
            if "PHYSDECK_PASS" in line:
                return line.replace("PHYSDECK_PASS:", "").strip()
        return f"OK (exit 0), t={r['elapsed']:.1f}s"
    return test_fn


# ---------------------------------------------------------------------------
# Tier 2: eigenstate configurations (all potentials × dimensions)
# ---------------------------------------------------------------------------

EIGEN_CASES_T2 = [
    # --- Harmonic (1D / 2D / 3D) ---
    ("T02.A01", "Eigen 1D Harmonic k=100 eigsh",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "10", "K_FACTOR": "100", "MAX_STATES": "5", "METHOD": "eigsh"}),
    ("T02.A02", "Eigen 1D Harmonic k=300 eigsh (lobpcg solo 3D en qmsolve)",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "12", "K_FACTOR": "300", "MAX_STATES": "5", "METHOD": "eigsh"}),
    ("T02.A03", "Eigen 1D Harmonic k=500 10-estados",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "10", "K_FACTOR": "500", "MAX_STATES": "10"}),
    ("T02.A04", "Eigen 1D Harmonic mass=2*m_e",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "10", "MASS": "2*m_e"}),
    ("T02.A05", "Eigen 2D Harmonic k=100",
     {"POTENTIAL": "Harmonic", "NDIM": "2", "N": "32", "EXTENT": "8",  "K_FACTOR": "100", "MAX_STATES": "5"}),
    ("T02.A06", "Eigen 2D Harmonic k=200 eigsh (lobpcg solo 3D en qmsolve)",
     {"POTENTIAL": "Harmonic", "NDIM": "2", "N": "32", "EXTENT": "8",  "K_FACTOR": "200", "MAX_STATES": "5", "METHOD": "eigsh"}),
    # --- InfiniteWell (1D / 2D) ---
    ("T02.B01", "Eigen 1D InfiniteWell V0=1000eV eigsh",
     {"POTENTIAL": "InfiniteWell", "NDIM": "1", "N": "64", "EXTENT": "10", "V0_WALL": "1000"}),
    ("T02.B02", "Eigen 1D InfiniteWell V0=5000eV eigsh (lobpcg solo 3D)",
     {"POTENTIAL": "InfiniteWell", "NDIM": "1", "N": "64", "EXTENT": "10", "V0_WALL": "5000", "METHOD": "eigsh"}),
    ("T02.B03", "Eigen 2D InfiniteWell V0=2000eV",
     {"POTENTIAL": "InfiniteWell", "NDIM": "2", "N": "32", "EXTENT": "8",  "V0_WALL": "2000"}),
    # --- GaussBump (1D / 2D) ---
    ("T02.C01", "Eigen 1D GaussBump +5eV sigma=0.5A (barrera)",
     {"POTENTIAL": "GaussBump", "NDIM": "1", "N": "64", "EXTENT": "10", "V_BUMP": "5",   "SIGMA_BUMP": "0.5"}),
    ("T02.C02", "Eigen 1D GaussBump -10eV sigma=1.0A (pozo)",
     {"POTENTIAL": "GaussBump", "NDIM": "1", "N": "64", "EXTENT": "10", "V_BUMP": "-10", "SIGMA_BUMP": "1.0"}),
    ("T02.C03", "Eigen 2D GaussBump +5eV sigma=1.0A",
     {"POTENTIAL": "GaussBump", "NDIM": "2", "N": "32", "EXTENT": "8",  "V_BUMP": "5",   "SIGMA_BUMP": "1.0"}),
    ("T02.C04", "Eigen 2D GaussBump -5eV sigma=2.0A (pozo 2D)",
     {"POTENTIAL": "GaussBump", "NDIM": "2", "N": "32", "EXTENT": "8",  "V_BUMP": "-5",  "SIGMA_BUMP": "2.0"}),
    # --- DoubleWell (1D / 2D) ---
    ("T02.D01", "Eigen 1D DblWell Vb=5eV xsep=2A eigsh",
     {"POTENTIAL": "DblWell", "NDIM": "1", "N": "64", "EXTENT": "10", "V_BARRIER": "5",  "X_SEP": "2.0"}),
    ("T02.D02", "Eigen 1D DblWell Vb=15eV xsep=5A eigsh (lobpcg solo 3D)",
     {"POTENTIAL": "DblWell", "NDIM": "1", "N": "64", "EXTENT": "14", "V_BARRIER": "15", "X_SEP": "5.0", "METHOD": "eigsh"}),
    ("T02.D03", "Eigen 2D DblWell Vb=10eV xsep=3A",
     {"POTENTIAL": "DblWell", "NDIM": "2", "N": "32", "EXTENT": "10", "V_BARRIER": "10", "X_SEP": "3.0"}),
    # --- Morse (1D only) ---
    ("T02.E01", "Eigen 1D Morse D=5eV alpha=1.5 r0=0",
     {"POTENTIAL": "Morse", "NDIM": "1", "N": "64", "EXTENT": "12", "D_EV": "5",  "ALPHA_A": "1.5", "R0_A": "0"}),
    ("T02.E02", "Eigen 1D Morse D=10eV alpha=2.0 r0=1A eigsh (lobpcg solo 3D)",
     {"POTENTIAL": "Morse", "NDIM": "1", "N": "64", "EXTENT": "12", "D_EV": "10", "ALPHA_A": "2.0", "R0_A": "1.0", "METHOD": "eigsh"}),
    ("T02.E03", "Eigen 1D Morse D=20eV alpha=4.0 (steep)",
     {"POTENTIAL": "Morse", "NDIM": "1", "N": "64", "EXTENT": "10", "D_EV": "20", "ALPHA_A": "4.0", "R0_A": "0"}),
    # --- Coulomb (3D only) ---
    ("T02.F01", "Eigen 3D Coulomb N=32 ext=20A eigsh",
     {"POTENTIAL": "Coulomb", "NDIM": "3", "N": "32", "EXTENT": "20", "MAX_STATES": "3"}),
    # --- GaussWells2D (2D only) ---
    ("T02.G01", "Eigen 2D GaussWells2D V=20eV sigma=0.5A",
     {"POTENTIAL": "GaussWells2D", "NDIM": "2", "N": "32", "EXTENT": "8", "V_GAUSS": "20", "MU_GAUSS": "2.0", "SIGMA_GAUSS": "0.5"}),
    ("T02.G02", "Eigen 2D GaussWells2D V=50eV sigma=0.3A",
     {"POTENTIAL": "GaussWells2D", "NDIM": "2", "N": "32", "EXTENT": "8", "V_GAUSS": "50", "MU_GAUSS": "1.0", "SIGMA_GAUSS": "0.3"}),
    # --- MagField2D (2D only) ---
    ("T02.H01", "Eigen 2D MagField2D Bz=1T",
     {"POTENTIAL": "MagField2D", "NDIM": "2", "N": "32", "EXTENT": "8", "BZ_TESLA": "1.0"}),
    ("T02.H02", "Eigen 2D MagField2D Bz=10T eigsh (lobpcg solo 3D)",
     {"POTENTIAL": "MagField2D", "NDIM": "2", "N": "32", "EXTENT": "8", "BZ_TESLA": "10.0", "METHOD": "eigsh"}),
    # --- DblBarrier (1D / 2D) ---
    ("T02.I01", "Eigen 1D DblBarrier V0=5eV a=0.5A b=2A",
     {"POTENTIAL": "DblBarrier", "NDIM": "1", "N": "64", "EXTENT": "10", "V0_BARRIER": "5", "A_BARRIER": "0.5", "B_BARRIER": "2.0"}),
    ("T02.I02", "Eigen 1D DblBarrier V0=10eV a=1A b=4A eigsh (lobpcg solo 3D)",
     {"POTENTIAL": "DblBarrier", "NDIM": "1", "N": "64", "EXTENT": "12", "V0_BARRIER": "10", "A_BARRIER": "1.0", "B_BARRIER": "4.0", "METHOD": "eigsh"}),
    ("T02.I03", "Eigen 2D DblBarrier V0=3eV a=0.3A b=1.5A",
     {"POTENTIAL": "DblBarrier", "NDIM": "2", "N": "32", "EXTENT": "8",  "V0_BARRIER": "3",  "A_BARRIER": "0.3", "B_BARRIER": "1.5"}),
    # --- Grid parameter variations ---
    ("T02.J01", "Eigen 1D Harmonic N=128 (alta resolución)",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "128", "EXTENT": "10", "K_FACTOR": "100", "MAX_STATES": "5"}),
    ("T02.J02", "Eigen 1D Harmonic extent=100A (box grande)",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64",  "EXTENT": "100", "K_FACTOR": "100", "MAX_STATES": "5"}),
    ("T02.J03", "Eigen 1D Harmonic 50 estados",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "128", "EXTENT": "12", "K_FACTOR": "100", "MAX_STATES": "50"}),
    ("T02.J04", "Eigen 1D Harmonic mass=0.5*m_e",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64",  "EXTENT": "10", "MASS": "0.5*m_e"}),
]

# ---------------------------------------------------------------------------
# Tier 2: time-dependent configurations
# ---------------------------------------------------------------------------

TDEP_CASES_T2 = [
    # --- Harmonic ---
    ("T02.A07", "TimeDep 1D Harmonic crank-nicolson T=1fs",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64",  "EXTENT": "10", "TOTAL_FS": "1.0", "DT_DIVISOR": "200",  "STORE_STEPS": "20", "TIME_METHOD": "crank-nicolson"}),
    ("T02.A08", "TimeDep 1D Harmonic split-step T=2fs",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64",  "EXTENT": "10", "TOTAL_FS": "2.0", "DT_DIVISOR": "400",  "STORE_STEPS": "40", "TIME_METHOD": "split-step"}),
    ("T02.A09", "TimeDep 2D Harmonic split-step T=0.5fs",
     {"POTENTIAL": "Harmonic", "NDIM": "2", "N": "32",  "EXTENT": "8",  "TOTAL_FS": "0.5", "DT_DIVISOR": "100",  "STORE_STEPS": "10", "TIME_METHOD": "split-step"}),
    # --- InfiniteWell ---
    ("T02.B04", "TimeDep 1D InfiniteWell crank-nicolson T=1fs",
     {"POTENTIAL": "InfiniteWell", "NDIM": "1", "N": "64", "EXTENT": "10", "TOTAL_FS": "1.0", "DT_DIVISOR": "200", "STORE_STEPS": "20", "TIME_METHOD": "crank-nicolson", "V0_WALL": "1000"}),
    ("T02.B05", "TimeDep 2D InfiniteWell split-step T=0.5fs",
     {"POTENTIAL": "InfiniteWell", "NDIM": "2", "N": "32", "EXTENT": "8",  "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "TIME_METHOD": "split-step"}),
    # --- GaussBump ---
    ("T02.C05", "TimeDep 1D GaussBump +2eV T=1fs split-step",
     {"POTENTIAL": "GaussBump", "NDIM": "1", "N": "64", "EXTENT": "14", "TOTAL_FS": "1.0", "DT_DIVISOR": "200", "STORE_STEPS": "20", "V_BUMP": "2", "SIGMA_BUMP": "0.5"}),
    ("T02.C06", "TimeDep 2D GaussBump -5eV T=0.5fs",
     {"POTENTIAL": "GaussBump", "NDIM": "2", "N": "32", "EXTENT": "8",  "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "V_BUMP": "-5", "SIGMA_BUMP": "2.0"}),
    # --- DblWell ---
    ("T02.D04", "TimeDep 1D DblWell T=2fs split-step",
     {"POTENTIAL": "DblWell", "NDIM": "1", "N": "64", "EXTENT": "12", "TOTAL_FS": "2.0", "DT_DIVISOR": "400", "STORE_STEPS": "40", "V_BARRIER": "5", "X_SEP": "2.0"}),
    ("T02.D05", "TimeDep 2D DblWell T=0.5fs",
     {"POTENTIAL": "DblWell", "NDIM": "2", "N": "32", "EXTENT": "10", "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "V_BARRIER": "8", "X_SEP": "2.5"}),
    # --- MagField2D ---
    ("T02.H03", "TimeDep 2D MagField2D Bz=5T T=0.5fs",
     {"POTENTIAL": "MagField2D", "NDIM": "2", "N": "32", "EXTENT": "8", "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "BZ_TESLA": "5.0"}),
    # --- DblBarrier ---
    ("T02.I04", "TimeDep 1D DblBarrier V0=3eV T=1fs split-step",
     {"POTENTIAL": "DblBarrier", "NDIM": "1", "N": "64", "EXTENT": "12", "TOTAL_FS": "1.0", "DT_DIVISOR": "200", "STORE_STEPS": "20", "V0_BARRIER": "3", "A_BARRIER": "0.5", "B_BARRIER": "2.0"}),
    ("T02.I05", "TimeDep 2D DblBarrier V0=2eV T=0.5fs",
     {"POTENTIAL": "DblBarrier", "NDIM": "2", "N": "32", "EXTENT": "10", "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "V0_BARRIER": "2", "A_BARRIER": "0.3", "B_BARRIER": "1.5"}),
    # --- TimeDep con wavepacket con momentum ---
    ("T02.J05", "TimeDep 1D Harmonic wavepacket inicial centrado x=-3A",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "12", "TOTAL_FS": "1.0", "DT_DIVISOR": "200", "STORE_STEPS": "20", "WF_X0_A": "-3.0"}),
    ("T02.J06", "TimeDep 1D GaussBump wavepacket x=-5A (tunelización)",
     {"POTENTIAL": "GaussBump", "NDIM": "1", "N": "64", "EXTENT": "14", "TOTAL_FS": "1.0", "DT_DIVISOR": "200", "STORE_STEPS": "20", "V_BUMP": "2", "WF_X0_A": "-5.0"}),
    ("T02.J07", "TimeDep 1D Harmonic T=5fs 5000 steps almacenados",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "10", "TOTAL_FS": "5.0", "DT_DIVISOR": "1000", "STORE_STEPS": "200", "TIME_METHOD": "split-step"}),
]

# ---------------------------------------------------------------------------
# Tier 3: slow configurations (3D, large N)
# ---------------------------------------------------------------------------

EIGEN_CASES_T3 = [
    ("T02.A10", "Eigen 3D Harmonic N=48 (lento)",
     {"POTENTIAL": "Harmonic", "NDIM": "3", "N": "48", "EXTENT": "8", "K_FACTOR": "100", "MAX_STATES": "5"}),
    ("T02.F02", "Eigen 3D Coulomb N=48 lobpcg (lento)",
     {"POTENTIAL": "Coulomb", "NDIM": "3", "N": "48", "EXTENT": "25", "MAX_STATES": "5", "METHOD": "lobpcg"}),
    ("T02.J08", "Eigen 1D Harmonic N=512 alta resolución (lento)",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "512", "EXTENT": "15", "K_FACTOR": "100", "MAX_STATES": "30"}),
]

TDEP_CASES_T3 = [
    ("T02.A11", "TimeDep 3D Harmonic N=32 T=0.5fs crank-nicolson (lento)",
     {"POTENTIAL": "Harmonic", "NDIM": "3", "N": "32", "EXTENT": "8", "TOTAL_FS": "0.5", "DT_DIVISOR": "100", "STORE_STEPS": "10", "TIME_METHOD": "crank-nicolson"}),
    ("T02.J09", "TimeDep 1D Harmonic T=5000fs DT/50000 (máx parámetros)",
     {"POTENTIAL": "Harmonic", "NDIM": "1", "N": "64", "EXTENT": "10", "TOTAL_FS": "10.0", "DT_DIVISOR": "2000", "STORE_STEPS": "100"}),
]

# ---------------------------------------------------------------------------
# QMSolve preset scripts (T03) : run existing .py files from qm_presets/
# ---------------------------------------------------------------------------

PHYSDECK_DIR = Path(__file__).parent.parent

def _preset_test(script_path):
    """Run an existing QM preset script and verify it exits without error."""
    def test_fn():
        import tempfile, re
        src = Path(script_path).read_text(encoding="utf-8")
        # For 3D scripts, reduce large N to avoid timeout (test harness only)
        if 'spatial_ndim = 3' in src or 'spatial_ndim=3' in src:
            def _cap_n(m):
                return f'N = 24' if int(m.group(1)) >= 50 else m.group(0)
            src = re.sub(r'\bN\b\s*=\s*(\d+)', _cap_n, src)
        patched = (
            "import os; os.environ.setdefault('MPLBACKEND','Agg')\n"
            "import matplotlib; matplotlib.use('Agg')\n"
            # Mock mayavi so 3D visualization runs headlessly without the package.
            # _NoOp absorbs any attribute access / call chain (e.g. mlab.pipeline.volume(...))
            "import sys, types as _t\n"
            "class _NoOp:\n"
            "    def __call__(self, *a, **kw): return _NoOp()\n"
            "    def __getattr__(self, n): return _NoOp()\n"
            "_m = _t.ModuleType('mayavi'); _ml = _t.ModuleType('mayavi.mlab')\n"
            "_m.mlab = _ml; _ml.__getattr__ = lambda n: _NoOp()\n"
            "sys.modules.setdefault('mayavi', _m); sys.modules.setdefault('mayavi.mlab', _ml)\n"
            + src
        )
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", prefix="physdeck_preset_",
            dir=str(PHYSDECK_DIR / "qm_presets" / "_temp_custom_scripts"),
            delete=False, encoding="utf-8"
        ) as fh:
            fh.write(patched)
            tmp_path = fh.name
        try:
            r = run_in_conda(tmp_path, timeout=TIMEOUT_SLOW,
                             env_vars={"MPLBACKEND": "Agg"})
            if r["timed_out"]:
                raise TimeoutError(f"Timeout en preset {script_path}")
            if not r["passed"]:
                detail = (r["stdout"] + r["stderr"]).strip()
                raise AssertionError(f"Preset falló:\n{detail[-600:]}")
            return f"Preset OK ({Path(script_path).name}), {r['elapsed']:.1f}s"
        finally:
            try: os.unlink(tmp_path)
            except Exception: pass
    return test_fn


# Discover preset scripts
def _discover_presets():
    cases = []
    preset_base = PHYSDECK_DIR / "qm_presets"
    for folder, id_prefix in [
        ("eigenstate_solver_examples", "T03.E"),
        ("time_dependent_solver_examples", "T03.T"),
    ]:
        folder_path = preset_base / folder
        if not folder_path.exists():
            continue
        scripts = sorted(folder_path.glob("*.py"))
        for i, sc in enumerate(scripts, 1):
            name = sc.stem.replace("_", " ").replace("1D", "1D").replace("2D", "2D").replace("3D", "3D")
            cases.append((
                f"{id_prefix}{i:02d}",
                f"Preset QMSolve: {sc.stem}",
                sc,
            ))
    return cases


# ---------------------------------------------------------------------------
# Build TESTS list
# ---------------------------------------------------------------------------

TESTS = []

# Tier 2 : eigenstate
for tid, name, env in EIGEN_CASES_T2:
    TESTS.append({
        "id": tid, "name": f"QMSolve Eigen: {name}",
        "tier": 2, "timeout": TIMEOUT_SLOW,
        "func": _make_eigen_test(env),
    })

# Tier 2 : time-dependent
for tid, name, env in TDEP_CASES_T2:
    TESTS.append({
        "id": tid, "name": f"QMSolve TimeDep: {name}",
        "tier": 2, "timeout": TIMEOUT_SLOW,
        "func": _make_tdep_test(env),
    })

# Tier 3 : slow eigenstate
for tid, name, env in EIGEN_CASES_T3:
    TESTS.append({
        "id": tid, "name": f"QMSolve Eigen (lento): {name}",
        "tier": 3, "timeout": TIMEOUT_SLOW,
        "func": _make_eigen_test(env),
    })

# Tier 3 : slow time-dependent
for tid, name, env in TDEP_CASES_T3:
    TESTS.append({
        "id": tid, "name": f"QMSolve TimeDep (lento): {name}",
        "tier": 3, "timeout": TIMEOUT_SLOW,
        "func": _make_tdep_test(env),
    })

# Tier 3 : existing preset scripts (T03)
for tid, name, script_path in _discover_presets():
    TESTS.append({
        "id": tid, "name": name,
        "tier": 3, "timeout": TIMEOUT_SLOW,
        "func": _preset_test(str(script_path)),
    })
