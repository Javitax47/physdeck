"""
T05 : Módulo A: Diseño Inverso (GA + ML/DFT)
Tier 1: test de importación y funciones utilitarias.
Tier 2: run() con GA mínimo (2 individuos, 2 generaciones) : necesita PyMatGen.
Tier 3: run() con parámetros completos de cada preset : puede tardar minutos.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# Tier 1 : importaciones y funciones sin GA
# ---------------------------------------------------------------------------

def test_import_module_A():
    import motor_computacional.modules.module_A_inverse_design as modA
    assert hasattr(modA, "run"), "Módulo A no tiene función run()"
    assert hasattr(modA, "normalize_score"), "Módulo A no tiene normalize_score()"
    return "import module_A_inverse_design OK"


def test_normalize_score_density_max():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    # Para 'density' con target='min': valor muy bajo → score alto
    score_low  = normalize_score(2.0, "min", "density")
    score_high = normalize_score(10.0, "min", "density")
    assert 0.0 <= score_low  <= 1.0, f"Score fuera de [0,1]: {score_low}"
    assert 0.0 <= score_high <= 1.0, f"Score fuera de [0,1]: {score_high}"
    return f"normalize_score density min: low={score_low:.3f} high={score_high:.3f} OK"


def test_normalize_score_band_gap_max():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    score_low  = normalize_score(1.0, "max", "band_gap")
    score_high = normalize_score(8.0, "max", "band_gap")
    assert 0.0 <= score_low  <= 1.0, f"score fuera de rango: {score_low}"
    assert 0.0 <= score_high <= 1.0, f"score fuera de rango: {score_high}"
    assert score_high > score_low, (
        f"band_gap=8eV debe puntuar mas alto que band_gap=1eV para target='max', "
        f"pero {score_high:.3f} <= {score_low:.3f}. "
        f"Probablemente band_gap no esta en REASONABLE_RANGES."
    )
    return f"normalize_score band_gap max: 1eV={score_low:.3f} < 8eV={score_high:.3f} OK"


def test_normalize_score_none_value():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    score = normalize_score(None, "max", "density")
    assert score == 0.0, f"None → score debe ser 0.0, obtenido {score}"
    return "normalize_score(None) → 0.0 OK"


def test_normalize_score_hardness():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    score_low  = normalize_score(5.0,  "max", "hardness")
    score_high = normalize_score(70.0, "max", "hardness")
    assert score_high > score_low, \
        f"Mayor dureza debería dar mayor score: {score_high:.3f} vs {score_low:.3f}"
    return f"normalize_score hardness: 5GPa={score_low:.3f} < 70GPa={score_high:.3f} OK"


def test_normalize_score_cohesion_energy():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    score = normalize_score(-4.0, "max", "cohesion_energy")
    assert 0.0 <= score <= 1.0
    return f"normalize_score cohesion_energy: score={score:.3f} OK"


def test_normalize_score_ml_energy():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    score = normalize_score(-3.5, "max", "ml_energy")
    assert 0.0 <= score <= 1.0
    return f"normalize_score ml_energy: score={score:.3f} OK"


def test_normalize_score_unknown_prop():
    from motor_computacional.modules.module_A_inverse_design import normalize_score
    # Propiedad desconocida no debe lanzar excepción
    try:
        score = normalize_score(1.0, "max", "unknown_prop_xyz")
        assert isinstance(score, float)
        return f"normalize_score propiedad desconocida → {score} OK"
    except Exception as exc:
        raise AssertionError(f"normalize_score lanzó excepción con prop desconocida: {exc}")


# ---------------------------------------------------------------------------
# Tier 2 : run() con GA mínimo (lightweight_pi mode)
# Overrides los parámetros GA globales para que sea rápido
# ---------------------------------------------------------------------------

def _patch_ga_params(pop=2, gen=2):
    """Temporarily reduce GA parameters for fast testing."""
    import motor_computacional.modules.module_A_inverse_design as modA
    from motor_computacional import config_motor
    orig_pop = config_motor.DEFAULT_SETTINGS.get("GA_POPULATION_SIZE", 20)
    orig_gen = config_motor.DEFAULT_SETTINGS.get("GA_NUM_GENERATIONS", 50)
    config_motor.DEFAULT_SETTINGS["GA_POPULATION_SIZE"] = pop
    config_motor.DEFAULT_SETTINGS["GA_NUM_GENERATIONS"] = gen
    return orig_pop, orig_gen


def _restore_ga_params(orig_pop, orig_gen):
    from motor_computacional import config_motor
    config_motor.DEFAULT_SETTINGS["GA_POPULATION_SIZE"] = orig_pop
    config_motor.DEFAULT_SETTINGS["GA_NUM_GENERATIONS"] = orig_gen


def _run_A_fast(elements, props_dict, mode="lightweight_pi"):
    """
    elements: list of element symbols, e.g. ["Si", "O"]
    props_dict: {prop_name: {"target": "max"/"min", "weight": float}}
    Actual run() signature: run(target_specs: dict, computation_mode: str)
    where target_specs = {"elements": [...], "properties": {...}}
    """
    from motor_computacional.modules.module_A_inverse_design import run as run_A
    orig = _patch_ga_params(pop=2, gen=2)
    target_specs = {"elements": elements, "properties": props_dict}
    label = "+".join(elements)
    try:
        result = run_A(target_specs=target_specs, computation_mode=mode)
        if result is not None:
            assert isinstance(result, (dict, list, str)), \
                f"run() devolvió tipo inesperado: {type(result)}"
        return f"run() '{label}' OK"
    except Exception as exc:
        raise AssertionError(f"run() '{label}': {exc}")
    finally:
        _restore_ga_params(*orig)


def test_run_A_semiconductor():
    return _run_A_fast(
        ["Si", "O"],
        {"band_gap": {"target": "max", "weight": 1.0}},
    )


def test_run_A_steel():
    return _run_A_fast(
        ["Fe", "C", "Mn"],
        {
            "hardness":        {"target": "max", "weight": 1.5},
            "cohesion_energy": {"target": "min", "weight": 1.0},
        },
    )


def test_run_A_polymer():
    return _run_A_fast(
        ["C", "H", "O", "N"],
        {
            "density": {"target": "min", "weight": 1.0},
        },
        mode="lightweight_pi",
    )


def test_run_A_hea():
    return _run_A_fast(
        ["Ti", "Zr", "Nb", "Mo"],
        {"cohesion_energy": {"target": "max", "weight": 1.0}},
    )


def test_run_A_tio2():
    return _run_A_fast(
        ["Ti", "O"],
        {
            "band_gap": {"target": "max", "weight": 1.0},
            "density":  {"target": "min", "weight": 0.5},
        },
    )


def test_run_A_custom_single_element():
    return _run_A_fast(
        ["Cu"],
        {"cohesion_energy": {"target": "max", "weight": 1.0}},
    )


# ---------------------------------------------------------------------------
# Tier 3 : run() completo con parámetros default (lento)
# ---------------------------------------------------------------------------

def test_run_A_semiconductor_full():
    from motor_computacional.modules.module_A_inverse_design import run as run_A
    try:
        result = run_A(
            target_specs={"elements": ["Si", "O"], "properties": {"band_gap": {"target": "max", "weight": 1.0}}},
            computation_mode="lightweight_pi",
        )
        return f"run() full Si/O preset -> {str(result)[:80]}"
    except Exception as exc:
        raise AssertionError(f"run() full Si/O: {exc}")


def test_run_A_progress_callback_signature():
    import inspect
    from motor_computacional.modules.module_A_inverse_design import run as run_A
    sig = inspect.signature(run_A)
    assert "progress_callback" in sig.parameters, \
        "run() no tiene parametro progress_callback"
    param = sig.parameters["progress_callback"]
    assert param.default is None, \
        f"progress_callback debe tener default=None, tiene {param.default}"
    return "run() tiene progress_callback=None en su firma OK"


def test_run_A_progress_callback_called():
    from motor_computacional.modules.module_A_inverse_design import run as run_A
    calls = []
    def fake_callback(gen, total, score):
        calls.append((gen, total, score))
    orig = _patch_ga_params(pop=2, gen=2)
    try:
        run_A(
            target_specs={"elements": ["Si"], "properties": {"density": {"target": "min", "weight": 1.0}}},
            computation_mode="lightweight_pi",
            progress_callback=fake_callback,
        )
        assert len(calls) > 0, \
            f"progress_callback nunca fue llamado (calls={calls})"
        gen_n, total_n, score_val = calls[0]
        assert isinstance(gen_n, int) and gen_n >= 1, f"gen debe ser int >= 1: {gen_n}"
        assert total_n == 2, f"total debe ser num_generations=2: {total_n}"
        assert isinstance(score_val, (int, float)), f"score debe ser numerico: {score_val}"
        return f"progress_callback llamado {len(calls)} veces, primer call: gen={gen_n}, total={total_n}, score={score_val:.3f} OK"
    except Exception as exc:
        raise AssertionError(f"test_run_A_progress_callback_called: {exc}")
    finally:
        _restore_ga_params(*orig)


def test_normalize_score_all_valid_props_differentiated():
    """
    Todas las propiedades que llegan al GA deben tener rangos en REASONABLE_RANGES
    y diferenciar valores dentro de su rango operativo real (no devolver 0.5 para todo).
    Cada caso usa el target fisicamente correcto para esa propiedad.
    """
    from motor_computacional.modules.module_A_inverse_design import normalize_score

    # (prop, target, val_peor, val_mejor)
    cases = [
        ("density",        "min",  11.0,  2.0),   # densidad: menor es mejor
        ("hardness",       "max",   5.0, 75.0),   # dureza: mayor es mejor
        ("ml_energy",      "min",  -0.5, -6.5),   # energia ML: mas negativa es mejor
        ("band_gap",       "max",   1.0,  8.0),   # brecha de banda: mayor es mejor
        ("total_energy",   "min",  -0.5, -9.0),   # energia DFT: mas negativa es mejor
    ]
    for prop, target, val_peor, val_mejor in cases:
        s_peor  = normalize_score(val_peor,  target, prop)
        s_mejor = normalize_score(val_mejor, target, prop)
        assert s_mejor > s_peor, (
            f"'{prop}' (target='{target}'): val_mejor={val_mejor} debe puntuar mas que "
            f"val_peor={val_peor}, pero {s_mejor:.3f} <= {s_peor:.3f}. "
            f"Comprueba REASONABLE_RANGES para esta propiedad."
        )
    return f"normalize_score diferencia correctamente {len(cases)} propiedades OK"


def test_run_A_candidate_index_uses_enumerate():
    """
    Verifica mediante AST que el GA itera candidatos con enumerate(),
    no con un indice constante literal (bug: run_structure_relaxation(..., 1, ...)).
    """
    import ast
    from pathlib import Path

    source = (Path(__file__).parent.parent / "motor_computacional" / "modules"
              / "module_A_inverse_design.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    bad_calls = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "run_structure_relaxation":
                if len(node.args) >= 3 and isinstance(node.args[2], ast.Constant):
                    bad_calls.append(ast.unparse(node))

    assert not bad_calls, (
        f"run_structure_relaxation llamada con indice de candidato como literal constante "
        f"(todos los candidatos usaran el mismo directorio de trabajo): {bad_calls}"
    )
    return "run_structure_relaxation usa indice variable por enumerate, no literal constante OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # Tier 1 : importación y normalize_score
    {"id": "T05.A00", "name": "Módulo A: import y atributos requeridos",            "tier": 1, "timeout": 15, "func": test_import_module_A},
    {"id": "T05.A01", "name": "Módulo A: normalize_score density min",              "tier": 1, "timeout": 10, "func": test_normalize_score_density_max},
    {"id": "T05.A02", "name": "Módulo A: normalize_score band_gap max",             "tier": 1, "timeout": 10, "func": test_normalize_score_band_gap_max},
    {"id": "T05.A03", "name": "Módulo A: normalize_score None → 0.0",               "tier": 1, "timeout": 10, "func": test_normalize_score_none_value},
    {"id": "T05.A04", "name": "Módulo A: normalize_score hardness max orden",       "tier": 1, "timeout": 10, "func": test_normalize_score_hardness},
    {"id": "T05.A05", "name": "Módulo A: normalize_score cohesion_energy",          "tier": 1, "timeout": 10, "func": test_normalize_score_cohesion_energy},
    {"id": "T05.A06", "name": "Módulo A: normalize_score ml_energy",                "tier": 1, "timeout": 10, "func": test_normalize_score_ml_energy},
    {"id": "T05.A07", "name": "Módulo A: normalize_score propiedad desconocida",    "tier": 1, "timeout": 10, "func": test_normalize_score_unknown_prop},
    # Tier 2 : run() con GA mínimo (2 individuos, 2 generaciones)
    {"id": "T05.A08", "name": "Módulo A: run() Semiconductor Solar (Si/O) GA=2x2", "tier": 2, "timeout": 120, "func": test_run_A_semiconductor},
    {"id": "T05.A09", "name": "Módulo A: run() Acero alta dureza (Fe/C/Mn) GA=2x2","tier": 2, "timeout": 120, "func": test_run_A_steel},
    {"id": "T05.A10", "name": "Módulo A: run() Polímero (C/H/O/N) GA=2x2",        "tier": 2, "timeout": 120, "func": test_run_A_polymer},
    {"id": "T05.A11", "name": "Módulo A: run() HEA (Ti/Zr/Nb/Mo) GA=2x2",        "tier": 2, "timeout": 120, "func": test_run_A_hea},
    {"id": "T05.A12", "name": "Módulo A: run() TiO2 fotocatálisis GA=2x2",        "tier": 2, "timeout": 120, "func": test_run_A_tio2},
    {"id": "T05.A13", "name": "Módulo A: run() Cu elemento único custom GA=2x2",  "tier": 2, "timeout": 120, "func": test_run_A_custom_single_element},
    # Tier 3 : run() completo (parámetros default, hasta 10 min)
    {"id": "T05.A14", "name": "Módulo A: run() Si/O preset COMPLETO (lento)",          "tier": 3, "timeout": 600, "func": test_run_A_semiconductor_full},
    # Tier 1 : progress_callback API
    {"id": "T05.A15", "name": "Módulo A: run() tiene firma progress_callback=None",    "tier": 1, "timeout": 10,  "func": test_run_A_progress_callback_signature},
    {"id": "T05.A16", "name": "Módulo A: progress_callback se llama con (gen,tot,sc)", "tier": 2, "timeout": 120, "func": test_run_A_progress_callback_called},
    {"id": "T05.A17", "name": "Módulo A: normalize_score diferencia todas las props validas",  "tier": 1, "timeout": 10, "func": test_normalize_score_all_valid_props_differentiated},
    {"id": "T05.A18", "name": "Módulo A: indice de candidato en GA usa enumerate, no literal", "tier": 1, "timeout": 10, "func": test_run_A_candidate_index_uses_enumerate},
]
