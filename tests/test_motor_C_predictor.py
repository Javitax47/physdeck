"""
T07 : Módulo C: Predictor de Reacciones (sistema experto de reglas)
Tier 1 prueba solo la parte rule-based (sin PySCF).
Tier 2 prueba el run() completo (necesita rdkit + pyscf en el env conda).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# Tier 1: reaction_predictor rule-based (solo requiere rdkit)
# ---------------------------------------------------------------------------

def test_import_reaction_predictor():
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    assert callable(predict_products_rule_based)
    return "import predict_products_rule_based OK"


def test_ethanol_combustion_products():
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    products = predict_products_rule_based(["CCO", "O=O"])
    assert isinstance(products, list), f"Esperado lista, obtenido {type(products)}"
    assert len(products) > 0, "Combustión etanol no produjo productos"
    return f"Combustión etanol → {products}"


def test_haber_bosch_products():
    """Haber-Bosch no tiene regla implementada; debe devolver None o lista sin excepción."""
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    products = predict_products_rule_based(["N#N", "[H][H]"])
    assert products is None or isinstance(products, list), \
        f"Esperado None o lista, obtenido {type(products)}"
    return f"Haber-Bosch N#N+H2 → {products} (regla no implementada → None OK)"


def test_diels_alder_products():
    """Diels-Alder no tiene regla implementada; debe devolver None o lista sin excepción."""
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    products = predict_products_rule_based(["C=CC=C", "C=C"])
    assert products is None or isinstance(products, list), \
        f"Esperado None o lista, obtenido {type(products)}"
    return f"Diels-Alder → {products} (regla no implementada → None OK)"


def test_aspirin_synthesis():
    """Síntesis aspirina no tiene regla implementada; debe devolver None o lista."""
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    products = predict_products_rule_based([
        "OC(=O)c1ccccc1O",
        "CC(=O)OC(C)=O"
    ])
    assert products is None or isinstance(products, list), \
        f"Esperado None o lista, obtenido {type(products)}"
    return f"Síntesis aspirina → {products} (regla no implementada → None OK)"


def test_glucose_oxidation():
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    products = predict_products_rule_based([
        "OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O",
        "O=O"
    ])
    assert products is None or isinstance(products, list), \
        f"Esperado None o lista, obtenido {type(products)}"
    return f"Oxidación glucosa → {products}"


def test_invalid_smiles_returns_list():
    """SMILES inválido no debe lanzar excepción; devuelve None o lista."""
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    try:
        result = predict_products_rule_based(["INVALIDSMILES"])
        assert result is None or isinstance(result, list), \
            f"Esperado None o lista, obtenido {type(result)}"
        return f"SMILES inválido → {result} (sin excepción OK)"
    except Exception as exc:
        raise AssertionError(f"SMILES inválido lanzó excepción: {exc}")


def test_empty_reactants():
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    try:
        result = predict_products_rule_based([])
        assert result is None or isinstance(result, list), \
            f"Esperado None o lista, obtenido {type(result)}"
        return f"Lista vacía → {result} (sin excepción OK)"
    except Exception as exc:
        raise AssertionError(f"Lista vacía lanzó excepción: {exc}")


def test_single_molecule():
    from motor_computacional.utils.reaction_predictor import predict_products_rule_based
    try:
        result = predict_products_rule_based(["CCO"])
        assert result is None or isinstance(result, list), \
            f"Esperado None o lista, obtenido {type(result)}"
        return f"Molécula única → {result}"
    except Exception as exc:
        raise AssertionError(f"Molécula única lanzó excepción: {exc}")


# ---------------------------------------------------------------------------
# Tier 1: calculate_kinetics_advanced_stub (solo numpy)
# ---------------------------------------------------------------------------

def test_kinetics_stub_exothermic():
    from motor_computacional.modules.module_C_reactions import calculate_kinetics_advanced_stub
    # delta_G muy negativo → Ea debería ser baja (exotérmica)
    Ea = calculate_kinetics_advanced_stub(-200.0)
    assert isinstance(Ea, float) and Ea > 0, f"Ea debe ser positiva: {Ea}"
    return f"Cinética Ea (ΔG=-200): {Ea:.2f} kJ/mol OK"


def test_kinetics_stub_endothermic():
    from motor_computacional.modules.module_C_reactions import calculate_kinetics_advanced_stub
    Ea = calculate_kinetics_advanced_stub(+300.0)
    assert Ea > 0
    return f"Cinética Ea (ΔG=+300): {Ea:.2f} kJ/mol OK"


def test_kinetics_stub_range():
    from motor_computacional.modules.module_C_reactions import calculate_kinetics_advanced_stub
    for delta_g in [-500, -100, 0, 100, 500]:
        Ea = calculate_kinetics_advanced_stub(delta_g)
        assert Ea > 0, f"Ea negativa para ΔG={delta_g}: {Ea}"
    return "Ea > 0 para todos los ΔG probados OK"


# ---------------------------------------------------------------------------
# Tier 2: module_C.run() completo (necesita conda env con rdkit+pyscf)
# ---------------------------------------------------------------------------

def test_module_C_run_ethanol():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["CCO", "O=O"])
        assert isinstance(result, dict), f"Esperado dict, obtenido {type(result)}"
        assert "message" in result, "Resultado sin clave 'message'"
        return f"run() etanol+O2 → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() etanol lanzó excepción: {exc}")


def test_module_C_run_haber_bosch():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["N#N", "[H][H]"])
        assert isinstance(result, dict)
        return f"run() N2+H2 (Haber-Bosch) → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() Haber-Bosch: {exc}")


def test_module_C_run_diels_alder():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["C=CC=C", "C=C"])
        assert isinstance(result, dict)
        return f"run() Diels-Alder → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() Diels-Alder: {exc}")


def test_module_C_run_aspirin():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["OC(=O)c1ccccc1O", "CC(=O)OC(C)=O"])
        assert isinstance(result, dict)
        return f"run() síntesis aspirina → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() aspirina: {exc}")


def test_module_C_run_glucose():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O", "O=O"])
        assert isinstance(result, dict)
        return f"run() glucosa+O2 → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() glucosa: {exc}")


def test_module_C_run_methane():
    from motor_computacional.modules.module_C_reactions import run
    try:
        result = run(["C", "O=O"])
        assert isinstance(result, dict)
        return f"run() CH4+O2 (custom) → {result.get('message', '')[:60]}"
    except Exception as exc:
        raise AssertionError(f"run() CH4: {exc}")


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # Tier 1 : rule-based + kinetics stub (solo rdkit)
    {"id": "T07.C00", "name": "Módulo C: import predict_products_rule_based",       "tier": 1, "timeout": 15, "func": test_import_reaction_predictor},
    {"id": "T07.C01", "name": "Módulo C: reglas : combustión etanol CCO+O=O",       "tier": 1, "timeout": 20, "func": test_ethanol_combustion_products},
    {"id": "T07.C02", "name": "Módulo C: reglas : Haber-Bosch N2+H2",               "tier": 1, "timeout": 20, "func": test_haber_bosch_products},
    {"id": "T07.C03", "name": "Módulo C: reglas : Diels-Alder butadieno+etileno",  "tier": 1, "timeout": 20, "func": test_diels_alder_products},
    {"id": "T07.C04", "name": "Módulo C: reglas : síntesis aspirina",               "tier": 1, "timeout": 20, "func": test_aspirin_synthesis},
    {"id": "T07.C05", "name": "Módulo C: reglas : oxidación glucosa",               "tier": 1, "timeout": 20, "func": test_glucose_oxidation},
    {"id": "T07.C06", "name": "Módulo C: SMILES inválido → lista sin excepción",    "tier": 1, "timeout": 15, "func": test_invalid_smiles_returns_list},
    {"id": "T07.C07", "name": "Módulo C: lista vacía → lista sin excepción",        "tier": 1, "timeout": 15, "func": test_empty_reactants},
    {"id": "T07.C08", "name": "Módulo C: molécula única → lista sin excepción",     "tier": 1, "timeout": 15, "func": test_single_molecule},
    {"id": "T07.C09", "name": "Módulo C: kinetics stub Ea > 0 para ΔG exotérmico", "tier": 1, "timeout": 10, "func": test_kinetics_stub_exothermic},
    {"id": "T07.C10", "name": "Módulo C: kinetics stub Ea > 0 para ΔG endotérmico","tier": 1, "timeout": 10, "func": test_kinetics_stub_endothermic},
    {"id": "T07.C11", "name": "Módulo C: kinetics stub rango completo ΔG",         "tier": 1, "timeout": 10, "func": test_kinetics_stub_range},
    # Tier 2 : run() completo (PySCF HF)
    {"id": "T07.C12", "name": "Módulo C: run() combustión etanol (preset)",        "tier": 2, "timeout": 120, "func": test_module_C_run_ethanol},
    {"id": "T07.C13", "name": "Módulo C: run() Haber-Bosch N2+H2 (preset)",       "tier": 2, "timeout": 120, "func": test_module_C_run_haber_bosch},
    {"id": "T07.C14", "name": "Módulo C: run() Diels-Alder (preset)",             "tier": 2, "timeout": 120, "func": test_module_C_run_diels_alder},
    {"id": "T07.C15", "name": "Módulo C: run() síntesis aspirina (preset)",       "tier": 2, "timeout": 120, "func": test_module_C_run_aspirin},
    {"id": "T07.C16", "name": "Módulo C: run() oxidación glucosa (preset)",       "tier": 2, "timeout": 120, "func": test_module_C_run_glucose},
    {"id": "T07.C17", "name": "Módulo C: run() CH4+O2 configuración custom",      "tier": 2, "timeout": 120, "func": test_module_C_run_methane},
]
