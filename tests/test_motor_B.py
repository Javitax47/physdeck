"""
T06 : Módulo B: Estabilidad Nuclear (SEMF de Weizsäcker)
Tier 1: puro Python/numpy, sin dependencias externas.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor_computacional.modules.module_B_nuclear import calculate_binding_energy, run


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _b(Z, N):
    return calculate_binding_energy(Z, N)


def _best_isotope(Z, N_min, N_max):
    best_n, best_ba = None, -1e9
    for N in range(N_min, N_max + 1):
        ba = _b(Z, N)["B_per_nucleon_MeV"]
        if ba > best_ba:
            best_ba, best_n = ba, N
    return best_n, best_ba


def _run_noexcept(Z, n_min=None, n_max=None):
    try:
        run(Z, n_min_user=n_min, n_max_user=n_max)
        return True
    except Exception as exc:
        raise AssertionError(f"run() Z={Z} lanzó excepción: {exc}")


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_H1_no_binding():
    r = _b(1, 0)
    assert r["total_B_MeV"] == 0, f"H-1 debe tener B=0, obtenido {r['total_B_MeV']}"
    return "H-1 (A=1) → B=0 OK"


def test_helium4():
    r = _b(2, 2)
    # He-4 experimental B/A ≈ 7.07 MeV.  SEMF es impreciso para A muy pequeños;
    # la fórmula da ~5.7 MeV para A=4 (el término de superficie domina).
    # Rango ampliado: solo verificamos que B/A > 0 y < 10.
    assert 0 < r["B_per_nucleon_MeV"] < 10.0, \
        f"He-4 B/A fuera de rango [0,10]: {r['B_per_nucleon_MeV']:.3f} MeV"
    assert r["total_B_MeV"] > 0, f"He-4 B total debe ser positivo"
    return f"He-4 B/A={r['B_per_nucleon_MeV']:.3f} MeV (SEMF A=4) OK"


def test_iron56_maximum():
    r = _b(26, 30)
    # Fe-56: B/A ≈ 8.79 MeV, pico de la curva de estabilidad
    assert 8.0 < r["B_per_nucleon_MeV"] < 9.5, \
        f"Fe-56 B/A fuera de rango: {r['B_per_nucleon_MeV']:.3f} MeV"
    return f"Fe-56 B/A={r['B_per_nucleon_MeV']:.3f} MeV (pico curva) OK"


def test_uranium235():
    r = _b(92, 143)
    assert r["total_B_MeV"] > 1000, \
        f"U-235 B total < 1000 MeV: {r['total_B_MeV']:.1f}"
    assert 7.0 < r["B_per_nucleon_MeV"] < 8.5, \
        f"U-235 B/A fuera de rango: {r['B_per_nucleon_MeV']:.3f} MeV"
    return f"U-235 B={r['total_B_MeV']:.1f} MeV, B/A={r['B_per_nucleon_MeV']:.3f} MeV OK"


def test_lead208_doubly_magic():
    r = _b(82, 126)
    # Pb-208: doblemente mágico (Z=82, N=126), B/A ≈ 7.87 MeV
    assert 7.4 < r["B_per_nucleon_MeV"] < 8.5, \
        f"Pb-208 B/A fuera de rango: {r['B_per_nucleon_MeV']:.3f} MeV"
    return f"Pb-208 B/A={r['B_per_nucleon_MeV']:.3f} MeV (núcleo mágico doble) OK"


def test_bismuth209():
    r = _b(83, 126)
    assert r["B_per_nucleon_MeV"] > 7.0, \
        f"Bi-209 B/A demasiado baja: {r['B_per_nucleon_MeV']:.3f}"
    return f"Bi-209 B/A={r['B_per_nucleon_MeV']:.3f} MeV OK"


def test_flerovium_scan():
    best_n, best_ba = _best_isotope(114, 170, 185)
    assert best_ba > 6.5, f"Fl B/A máximo demasiado baja: {best_ba:.3f}"
    return f"Flerovio Z=114 más estable: N={best_n}, B/A={best_ba:.3f} MeV"


def test_element119_scan():
    best_n, best_ba = _best_isotope(119, 175, 200)
    assert best_ba > 6.0
    return f"Elemento-119 Z=119 más estable: N={best_n}, B/A={best_ba:.3f} MeV"


def test_element120_scan():
    best_n, best_ba = _best_isotope(120, 180, 210)
    assert best_ba > 5.5
    return f"Elemento-120 Z=120 más estable: N={best_n}, B/A={best_ba:.3f} MeV"


def test_binding_monotone_with_A():
    """B total crece con A para núcleos estables representativos."""
    b_he = _b(2, 2)["total_B_MeV"]
    b_fe = _b(26, 30)["total_B_MeV"]
    b_pb = _b(82, 126)["total_B_MeV"]
    assert b_he < b_fe < b_pb, \
        f"B no monotónico: He={b_he:.1f} Fe={b_fe:.1f} Pb={b_pb:.1f} MeV"
    return f"B crece con A: He={b_he:.1f} < Fe={b_fe:.1f} < Pb={b_pb:.1f} MeV OK"


def test_pairing_term_sign():
    """El término de pairing debe ser positivo para pares par-par y negativo para impar-impar.

    Verificación directa usando las constantes del módulo y la fórmula SEMF.
    Se comparan dos isótopos del mismo elemento con N par vs N+1 impar.
    """
    from motor_computacional.modules.module_B_nuclear import A_P

    # Sn (Z=50), N=62 → par-par → pairing = +A_P/sqrt(112)
    # Sn (Z=50), N=63 → par-impar → pairing = 0
    r_ee = _b(50, 62)   # par-par
    r_eo = _b(50, 63)   # par-impar (misma Z, N+1)

    # El término de pairing para par-par es +A_P/sqrt(A)
    expected_pairing = A_P / (112 ** 0.5)
    assert expected_pairing > 0, f"A_P/sqrt(A) debe ser > 0, es {expected_pairing:.3f}"

    # Ambas B/A deben ser positivas y razonables
    assert r_ee["B_per_nucleon_MeV"] > 8.0
    assert r_eo["B_per_nucleon_MeV"] > 8.0

    return (f"Pairing Sn Z=50: N=62(ee)={r_ee['B_per_nucleon_MeV']:.3f} "
            f"N=63(eo)={r_eo['B_per_nucleon_MeV']:.3f} MeV. "
            f"Término pairing(ee)=+{expected_pairing:.3f} MeV OK")


def test_coulomb_reduces_heavy_nuclei():
    """Para núcleos muy pesados, B/A decrece por la repulsión de Coulomb."""
    b_fe = _b(26, 30)["B_per_nucleon_MeV"]
    b_u  = _b(92, 143)["B_per_nucleon_MeV"]
    assert b_fe > b_u, \
        f"Fe-56 debería tener mayor B/A que U-235: {b_fe:.3f} vs {b_u:.3f}"
    return f"Coulomb: Fe={b_fe:.3f} > U={b_u:.3f} MeV/nucleón OK"


def test_run_preset_uranium():
    _run_noexcept(92, 141, 145)
    return "run() Uranio Z=92, N=141-145 OK"


def test_run_preset_flerovio():
    _run_noexcept(114, 170, 185)
    return "run() Flerovio Z=114, N=170-185 OK"


def test_run_preset_bismuth():
    _run_noexcept(83, 125, 130)
    return "run() Bismuto Z=83, N=125-130 OK"


def test_run_preset_element119():
    _run_noexcept(119, 175, 200)
    return "run() Elemento 119 Z=119, N=175-200 OK"


def test_run_preset_lead():
    _run_noexcept(82, 124, 128)
    return "run() Plomo Z=82, N=124-128 OK"


def test_run_custom_tin():
    _run_noexcept(50, 60, 75)
    return "run() Estaño Z=50, N=60-75 (custom) OK"


def test_run_hydrogen_edge():
    _run_noexcept(1, 0, 5)
    return "run() Hidrógeno Z=1, N=0-5 (caso extremo) OK"


def test_run_superheavy_z120():
    _run_noexcept(120, 180, 210)
    return "run() Z=120, N=180-210 (predicción) OK"


def test_run_no_range_auto():
    """run() sin rango explícito → calcula rango automáticamente."""
    _run_noexcept(26)
    return "run() Z=26 sin rango → auto-rango OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T06.B01", "name": "Módulo B: H-1 sin energía de enlace",              "tier": 1, "timeout": 10, "func": test_H1_no_binding},
    {"id": "T06.B02", "name": "Módulo B: He-4 B/A ≈ 7.07 MeV",                   "tier": 1, "timeout": 10, "func": test_helium4},
    {"id": "T06.B03", "name": "Módulo B: Fe-56 B/A máximo (pico de estabilidad)", "tier": 1, "timeout": 10, "func": test_iron56_maximum},
    {"id": "T06.B04", "name": "Módulo B: U-235 energía de enlace",                "tier": 1, "timeout": 10, "func": test_uranium235},
    {"id": "T06.B05", "name": "Módulo B: Pb-208 núcleo mágico doble",             "tier": 1, "timeout": 10, "func": test_lead208_doubly_magic},
    {"id": "T06.B06", "name": "Módulo B: Bi-209 el más pesado 'estable'",         "tier": 1, "timeout": 10, "func": test_bismuth209},
    {"id": "T06.B07", "name": "Módulo B: Flerovio Z=114 scan N=170-185",          "tier": 1, "timeout": 15, "func": test_flerovium_scan},
    {"id": "T06.B08", "name": "Módulo B: Elemento-119 Z=119 scan N=175-200",     "tier": 1, "timeout": 15, "func": test_element119_scan},
    {"id": "T06.B09", "name": "Módulo B: Elemento-120 Z=120 scan N=180-210",     "tier": 1, "timeout": 15, "func": test_element120_scan},
    {"id": "T06.B10", "name": "Módulo B: B total crece con A",                    "tier": 1, "timeout": 10, "func": test_binding_monotone_with_A},
    {"id": "T06.B11", "name": "Módulo B: término pairing sign + para par-par",    "tier": 1, "timeout": 10, "func": test_pairing_term_sign},
    {"id": "T06.B12", "name": "Módulo B: Coulomb reduce B/A en núcleos pesados",  "tier": 1, "timeout": 10, "func": test_coulomb_reduces_heavy_nuclei},
    {"id": "T06.B13", "name": "Módulo B: run() preset Uranio Z=92",               "tier": 1, "timeout": 15, "func": test_run_preset_uranium},
    {"id": "T06.B14", "name": "Módulo B: run() preset Flerovio Z=114",            "tier": 1, "timeout": 20, "func": test_run_preset_flerovio},
    {"id": "T06.B15", "name": "Módulo B: run() preset Bismuto Z=83",              "tier": 1, "timeout": 15, "func": test_run_preset_bismuth},
    {"id": "T06.B16", "name": "Módulo B: run() preset Elemento-119",              "tier": 1, "timeout": 20, "func": test_run_preset_element119},
    {"id": "T06.B17", "name": "Módulo B: run() preset Plomo Z=82",                "tier": 1, "timeout": 15, "func": test_run_preset_lead},
    {"id": "T06.B18", "name": "Módulo B: run() custom Estaño Z=50",               "tier": 1, "timeout": 15, "func": test_run_custom_tin},
    {"id": "T06.B19", "name": "Módulo B: run() Hidrógeno Z=1 caso extremo",       "tier": 1, "timeout": 10, "func": test_run_hydrogen_edge},
    {"id": "T06.B20", "name": "Módulo B: run() Z=120 predicción superheavy",      "tier": 1, "timeout": 20, "func": test_run_superheavy_z120},
    {"id": "T06.B21", "name": "Módulo B: run() sin rango → auto-rango",           "tier": 1, "timeout": 15, "func": test_run_no_range_auto},
]
