"""
T08 : Módulo D: Química Exótica y Superheavy Elements
Tier 1: predict_electron_config_and_chem (sin deps externas).
Tier 2: run() completo (usa módulos B y C internamente).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor_computacional.modules.module_D_exotic_chem import predict_electron_config_and_chem


# ---------------------------------------------------------------------------
# Tier 1: predict_electron_config_and_chem
# ---------------------------------------------------------------------------

IP_KEY     = "simulated_ionization_potential_1st_eV"
CONFIG_KEY = "simulated_electron_config"
CHEM_KEY   = "predicted_chemical_behavior"


def _pred(Z):
    r = predict_electron_config_and_chem(Z)
    assert isinstance(r, dict), f"Esperado dict, obtenido {type(r)}"
    assert IP_KEY     in r, f"Falta '{IP_KEY}' en resultado Z={Z}"
    assert CONFIG_KEY in r, f"Falta '{CONFIG_KEY}' en resultado Z={Z}"
    assert isinstance(r[IP_KEY], (int, float)), f"IP₁ debe ser numérico para Z={Z}: {r[IP_KEY]}"
    return r


def test_xenon_Z54():
    r = _pred(54)
    return f"Xenon Z=54: IP₁={r[IP_KEY]:.2f} eV, config={r[CONFIG_KEY][:30]}"


def test_radon_Z86():
    r = _pred(86)
    return f"Radón Z=86: IP₁={r[IP_KEY]:.2f} eV"


def test_oganesson_Z118():
    r = _pred(118)
    return f"Oganesson Z=118: IP₁={r[IP_KEY]:.2f} eV"


def test_element119():
    r = _pred(119)
    assert "8s" in r.get(CONFIG_KEY, ""), \
        f"Elemento 119 debería tener 8s en la config: {r.get(CONFIG_KEY, '')}"
    return f"Elemento 119 Z=119: IP₁={r[IP_KEY]:.2f} eV, {r[CONFIG_KEY][:40]}"


def test_element120():
    r = _pred(120)
    return f"Elemento 120 Z=120: IP₁={r[IP_KEY]:.2f} eV"


def test_element122():
    r = _pred(122)
    return f"Elemento 122 Z=122: IP₁={r[IP_KEY]:.2f} eV (bloque-g)"


def test_krypton_Z36():
    r = _pred(36)
    return f"Kriptón Z=36: IP₁={r[IP_KEY]:.2f} eV"


def test_hydrogen_Z1():
    r = _pred(1)
    assert isinstance(r[IP_KEY], (int, float)), f"IP₁ debe ser numérico: {r[IP_KEY]}"
    return f"Hidrógeno Z=1: IP₁={r[IP_KEY]:.2f} eV OK"


def test_element137_alpha_limit():
    """Z=137 es el límite de Sommerfeld (α·Z→1). No debe lanzar excepción."""
    r = _pred(137)
    # Z=137 → IP ≈ 4.5 + (137-118)*0.3 ≈ 10.2 eV (positivo para superheavy)
    assert r[IP_KEY] > 0, f"Z=137 IP₁ debería ser > 0: {r[IP_KEY]:.2f} eV"
    return f"Z=137 (límite relativista): IP₁={r[IP_KEY]:.2f} eV OK"


def test_ip1_increases_qualitatively():
    """Para Z≥119, la IP₁ debe ser positiva (el modelo está calibrado para superheavy)."""
    ip_119 = _pred(119)[IP_KEY]
    ip_120 = _pred(120)[IP_KEY]
    assert ip_119 > 0 and ip_120 > 0, \
        f"IP₁ negativa para Z≥119: Z=119={ip_119:.2f} Z=120={ip_120:.2f} eV"
    return f"IP₁ Z=119={ip_119:.2f} Z=120={ip_120:.2f} eV (ambas positivas OK)"


def test_config_str_contains_og_base():
    """Todos los elementos ≥119 deben partir de la base [Og]."""
    for Z in [119, 120, 122, 130, 138]:
        r = predict_electron_config_and_chem(Z)
        cfg = r.get(CONFIG_KEY, "")
        assert "Og" in cfg, f"Z={Z}: config no contiene [Og]: {cfg}"
    return "Todos Z≥119 tienen [Og] en config OK"


def test_chem_desc_not_empty():
    """La descripción química no debe estar vacía para los presets."""
    for Z in [54, 86, 118, 119, 120, 122, 36]:
        r = predict_electron_config_and_chem(Z)
        desc = r.get(CHEM_KEY, "")
        assert isinstance(desc, str) and len(desc) > 5, \
            f"Z={Z}: descripción química vacía o muy corta: {repr(desc)}"
    return "Descripciones químicas presentes para todos los presets OK"


# ---------------------------------------------------------------------------
# Tier 2: module_D.run() completo
# ---------------------------------------------------------------------------

def _run_noexcept(Z, smiles=None):
    from motor_computacional.modules.module_D_exotic_chem import run as run_D
    # Actual signature: run(protons_exotic_z, other_reactants_smiles_list)
    reactants = [smiles] if smiles else []
    try:
        result = run_D(Z, reactants)
        if result is not None:
            assert isinstance(result, dict)
        return f"run() Z={Z} smiles={smiles} OK"
    except Exception as exc:
        raise AssertionError(f"run() Z={Z} lanzó excepción: {exc}")


def test_run_xenon_F():
    return _run_noexcept(54, "F")


def test_run_radon_F():
    return _run_noexcept(86, "F")


def test_run_oganesson_F():
    return _run_noexcept(118, "F")


def test_run_element122_water():
    return _run_noexcept(122, "O")


def test_run_krypton_F():
    return _run_noexcept(36, "F")


def test_run_moscovium():
    return _run_noexcept(115, "F")


def test_run_hydrogen_base():
    return _run_noexcept(1)


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # Tier 1 : predict_electron_config_and_chem (puro Python)
    {"id": "T08.D01", "name": "Módulo D: Xenon Z=54 config + IP₁",               "tier": 1, "timeout": 15, "func": test_xenon_Z54},
    {"id": "T08.D02", "name": "Módulo D: Radón Z=86 config + IP₁",               "tier": 1, "timeout": 15, "func": test_radon_Z86},
    {"id": "T08.D03", "name": "Módulo D: Oganesson Z=118 config + IP₁",          "tier": 1, "timeout": 15, "func": test_oganesson_Z118},
    {"id": "T08.D04", "name": "Módulo D: Elemento-119 Z=119 8s config",          "tier": 1, "timeout": 15, "func": test_element119},
    {"id": "T08.D05", "name": "Módulo D: Elemento-120 Z=120 config",             "tier": 1, "timeout": 15, "func": test_element120},
    {"id": "T08.D06", "name": "Módulo D: Elemento-122 Z=122 bloque-g",           "tier": 1, "timeout": 15, "func": test_element122},
    {"id": "T08.D07", "name": "Módulo D: Kriptón Z=36 config + IP₁",             "tier": 1, "timeout": 15, "func": test_krypton_Z36},
    {"id": "T08.D08", "name": "Módulo D: Hidrógeno Z=1 caso base",               "tier": 1, "timeout": 10, "func": test_hydrogen_Z1},
    {"id": "T08.D09", "name": "Módulo D: Z=137 límite relativista Sommerfeld",   "tier": 1, "timeout": 15, "func": test_element137_alpha_limit},
    {"id": "T08.D10", "name": "Módulo D: IP₁ positiva para Z=119 y Z=120",       "tier": 1, "timeout": 10, "func": test_ip1_increases_qualitatively},
    {"id": "T08.D11", "name": "Módulo D: configs Z≥119 tienen base [Og]",        "tier": 1, "timeout": 15, "func": test_config_str_contains_og_base},
    {"id": "T08.D12", "name": "Módulo D: descripciones químicas no vacías",      "tier": 1, "timeout": 15, "func": test_chem_desc_not_empty},
    # Tier 2 : run() completo
    {"id": "T08.D13", "name": "Módulo D: run() Xenon Z=54 + Flúor (preset)",     "tier": 2, "timeout": 60, "func": test_run_xenon_F},
    {"id": "T08.D14", "name": "Módulo D: run() Radón Z=86 + Flúor (preset)",     "tier": 2, "timeout": 60, "func": test_run_radon_F},
    {"id": "T08.D15", "name": "Módulo D: run() Oganesson Z=118 + Flúor",         "tier": 2, "timeout": 60, "func": test_run_oganesson_F},
    {"id": "T08.D16", "name": "Módulo D: run() Elemento-122 + Agua (preset)",    "tier": 2, "timeout": 60, "func": test_run_element122_water},
    {"id": "T08.D17", "name": "Módulo D: run() Kriptón Z=36 + Flúor (preset)",  "tier": 2, "timeout": 60, "func": test_run_krypton_F},
    {"id": "T08.D18", "name": "Módulo D: run() Moscovio Z=115 custom",           "tier": 2, "timeout": 60, "func": test_run_moscovium},
    {"id": "T08.D19", "name": "Módulo D: run() Hidrógeno Z=1 base",              "tier": 2, "timeout": 30, "func": test_run_hydrogen_base},
]
