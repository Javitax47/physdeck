"""
T09 : Motor Computacional: Guardar / Cargar presets (JSON)
Tier 1: operaciones de archivo JSON puro (sin GUI).

Los presets se guardan en motor_computacional/motor_workdir/user_presets/<name>.json
La misma ruta que usa MotorComputacionalGUI._config_dir().
"""
import sys
import os
import json
import tempfile
import shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path

PHYSDECK_DIR = Path(__file__).parent.parent
PRESETS_DIR  = PHYSDECK_DIR / "motor_computacional" / "motor_workdir" / "user_presets"


# ---------------------------------------------------------------------------
# Helpers : mirrors MotorComputacionalGUI save/load logic
# ---------------------------------------------------------------------------

def _save_preset(name: str, config: dict) -> Path:
    PRESETS_DIR.mkdir(parents=True, exist_ok=True)
    path = PRESETS_DIR / f"{name}.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(config, fh, indent=2, ensure_ascii=False)
    return path


def _load_preset(name: str) -> dict:
    path = PRESETS_DIR / f"{name}.json"
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _delete_preset(name: str):
    path = PRESETS_DIR / f"{name}.json"
    if path.exists():
        path.unlink()


def _list_presets() -> list:
    if not PRESETS_DIR.exists():
        return []
    return [p.stem for p in sorted(PRESETS_DIR.glob("*.json"))]


# ---------------------------------------------------------------------------
# Test configs for each module
# ---------------------------------------------------------------------------

CONFIG_A = {
    "module": "A",
    "elements": "Si, O",
    "props": [{"prop": "band_gap", "target": "max", "weight": 1.0}],
    "mode": "full_dft",
}

CONFIG_B = {
    "module": "B",
    "Z": 92,
    "N_min": 141,
    "N_max": 145,
}

CONFIG_C = {
    "module": "C",
    "smiles": "CCO.O=O",
}

CONFIG_D = {
    "module": "D",
    "Z": 54,
    "smiles": "F",
}

TEST_PREFIX = "_test_physdeck_"


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_presets_dir_created():
    PRESETS_DIR.mkdir(parents=True, exist_ok=True)
    assert PRESETS_DIR.exists(), f"No se pudo crear directorio: {PRESETS_DIR}"
    return f"Directorio presets: {PRESETS_DIR} OK"


def test_save_module_A():
    name = TEST_PREFIX + "A_semiconductor"
    try:
        path = _save_preset(name, CONFIG_A)
        assert path.exists(), f"Archivo no creado: {path}"
        return f"Preset A guardado: {path.name} OK"
    finally:
        _delete_preset(name)


def test_save_module_B():
    name = TEST_PREFIX + "B_uranio235"
    try:
        path = _save_preset(name, CONFIG_B)
        assert path.exists()
        return f"Preset B guardado: {path.name} OK"
    finally:
        _delete_preset(name)


def test_save_module_C():
    name = TEST_PREFIX + "C_etanol"
    try:
        path = _save_preset(name, CONFIG_C)
        assert path.exists()
        return f"Preset C guardado: {path.name} OK"
    finally:
        _delete_preset(name)


def test_save_module_D():
    name = TEST_PREFIX + "D_xenon"
    try:
        path = _save_preset(name, CONFIG_D)
        assert path.exists()
        return f"Preset D guardado: {path.name} OK"
    finally:
        _delete_preset(name)


def test_load_module_A():
    name = TEST_PREFIX + "A_load_test"
    _save_preset(name, CONFIG_A)
    try:
        loaded = _load_preset(name)
        assert loaded["module"] == "A"
        assert loaded["elements"] == CONFIG_A["elements"]
        assert loaded["mode"] == CONFIG_A["mode"]
        return f"Preset A cargado correctamente: module={loaded['module']}"
    finally:
        _delete_preset(name)


def test_load_module_B():
    name = TEST_PREFIX + "B_load_test"
    _save_preset(name, CONFIG_B)
    try:
        loaded = _load_preset(name)
        assert loaded["Z"] == 92
        assert loaded["N_min"] == 141
        assert loaded["N_max"] == 145
        return f"Preset B cargado: Z={loaded['Z']}, N={loaded['N_min']}-{loaded['N_max']} OK"
    finally:
        _delete_preset(name)


def test_load_module_C():
    name = TEST_PREFIX + "C_load_test"
    _save_preset(name, CONFIG_C)
    try:
        loaded = _load_preset(name)
        assert loaded["smiles"] == CONFIG_C["smiles"]
        return f"Preset C cargado: smiles={loaded['smiles']} OK"
    finally:
        _delete_preset(name)


def test_load_module_D():
    name = TEST_PREFIX + "D_load_test"
    _save_preset(name, CONFIG_D)
    try:
        loaded = _load_preset(name)
        assert loaded["Z"] == 54
        return f"Preset D cargado: Z={loaded['Z']} OK"
    finally:
        _delete_preset(name)


def test_roundtrip_all_fields_preserved():
    """Guardar y recargar conserva todos los campos exactamente."""
    name = TEST_PREFIX + "roundtrip"
    complex_config = {
        "module": "A",
        "elements": "Fe, C, Mn",
        "props": [
            {"prop": "hardness",        "target": "max", "weight": 1.5},
            {"prop": "cohesion_energy", "target": "min", "weight": 1.0},
        ],
        "mode": "lightweight_pi",
        "extra_float": 3.14159,
        "extra_list": [1, 2, 3],
        "extra_nested": {"key": "value"},
    }
    _save_preset(name, complex_config)
    try:
        loaded = _load_preset(name)
        assert loaded == complex_config, \
            f"Round-trip falla: {complex_config} != {loaded}"
        return "Round-trip completo: todos los campos preservados OK"
    finally:
        _delete_preset(name)


def test_list_presets():
    """_list_presets() devuelve los presets guardados."""
    names = [TEST_PREFIX + x for x in ["list_a", "list_b", "list_c"]]
    for n in names:
        _save_preset(n, {"test": True})
    try:
        listed = _list_presets()
        for n in names:
            assert n in listed, f"Preset '{n}' no aparece en la lista: {listed}"
        return f"_list_presets() devuelve {len(listed)} presets (incluye los 3 de test) OK"
    finally:
        for n in names:
            _delete_preset(n)


def test_overwrite_preset():
    """Guardar con el mismo nombre sobrescribe el preset anterior."""
    name = TEST_PREFIX + "overwrite"
    _save_preset(name, {"version": 1, "module": "B"})
    _save_preset(name, {"version": 2, "module": "A"})
    try:
        loaded = _load_preset(name)
        assert loaded["version"] == 2, \
            f"Sobrescritura fallida: version={loaded['version']}"
        assert loaded["module"] == "A"
        return "Sobrescritura de preset OK (version=2)"
    finally:
        _delete_preset(name)


def test_delete_preset():
    """Un preset eliminado no aparece en la lista."""
    name = TEST_PREFIX + "delete"
    _save_preset(name, {"module": "C"})
    _delete_preset(name)
    path = PRESETS_DIR / f"{name}.json"
    assert not path.exists(), f"Archivo debería haberse eliminado: {path}"
    return "Eliminación de preset OK"


def test_name_with_spaces_and_accents():
    """Nombres con espacios y caracteres especiales."""
    name = TEST_PREFIX + "semiconductor_solar_test"  # filesystem-safe version
    config = {**CONFIG_A, "display_name": "Semiconductor Solar (Señal Ñoña)"}
    _save_preset(name, config)
    try:
        loaded = _load_preset(name)
        assert loaded["display_name"] == config["display_name"]
        return f"Nombre con caracteres especiales en JSON: OK"
    finally:
        _delete_preset(name)


def test_json_is_readable_without_library():
    """El archivo JSON debe ser legible manualmente."""
    name = TEST_PREFIX + "readable"
    _save_preset(name, CONFIG_B)
    try:
        path = PRESETS_DIR / f"{name}.json"
        raw = path.read_text(encoding="utf-8")
        assert '"Z": 92' in raw or '"Z":92' in raw, \
            f"JSON no contiene 'Z: 92': {raw[:100]}"
        return "JSON humanamente legible OK"
    finally:
        _delete_preset(name)


def test_multiple_presets_coexist():
    """Varios presets de diferentes módulos coexisten sin interferencia."""
    configs = {
        TEST_PREFIX + "coexist_A": CONFIG_A,
        TEST_PREFIX + "coexist_B": CONFIG_B,
        TEST_PREFIX + "coexist_C": CONFIG_C,
        TEST_PREFIX + "coexist_D": CONFIG_D,
    }
    for n, c in configs.items():
        _save_preset(n, c)
    try:
        for n, c in configs.items():
            loaded = _load_preset(n)
            assert loaded["module"] == c["module"], \
                f"Módulo incorrecto para '{n}': {loaded['module']} != {c['module']}"
        return f"{len(configs)} presets coexisten sin interferencia OK"
    finally:
        for n in configs:
            _delete_preset(n)


def test_builtin_presets_A_props_match_mode():
    """
    Verifica que cada preset built-in de Módulo A declare solo propiedades
    compatibles con su modo de cómputo, según VALID_PROPS_PER_MODE.
    Usa ast para leer PRESETS_A sin importar tkinter.
    """
    import ast
    import re

    VALID_PROPS_PER_MODE = {
        "lightweight_pi": {"density", "hardness", "cohesion_energy"},
        "ml_potential":   {"ml_energy", "density", "hardness", "logp"},
        "full_dft":       {"total_energy", "density", "hardness", "band_gap"},
    }

    gui_path = PHYSDECK_DIR / "motor_computacional" / "motor_computacional_gui.py"
    source = gui_path.read_text(encoding="utf-8")

    # Extraer el bloque PRESETS_A = [ ... ] del fuente
    match = re.search(r"^PRESETS_A\s*=\s*(\[.*?\n\])", source, re.MULTILINE | re.DOTALL)
    assert match, "No se encontró PRESETS_A en motor_computacional_gui.py"

    presets_a = ast.literal_eval(match.group(1))

    errors = []
    for preset in presets_a:
        mode = preset.get("mode", "")
        valid = VALID_PROPS_PER_MODE.get(mode, set())
        for p in preset.get("props", []):
            prop = p.get("prop", "")
            if prop not in valid:
                errors.append(
                    f"Preset '{preset['name']}': prop '{prop}' no es valida para modo '{mode}'. "
                    f"Validas: {sorted(valid)}"
                )

    assert not errors, "Presets con combinacion prop/modo invalida:\n" + "\n".join(errors)
    return f"{len(presets_a)} presets A validados: todos tienen props compatibles con su modo OK"


def test_dft_utils_symbols_used_by_relax_utils():
    """
    Verifica que los símbolos de dft_utils referenciados en relax_utils existen,
    usando ast para no importar ningún módulo pesado.
    """
    import ast
    import re

    base = PHYSDECK_DIR / "motor_computacional" / "utils"

    dft_source   = (base / "dft_utils.py").read_text(encoding="utf-8")
    relax_source = (base / "relax_utils.py").read_text(encoding="utf-8")

    # Funciones definidas en dft_utils
    dft_funcs = {node.name for node in ast.walk(ast.parse(dft_source))
                 if isinstance(node, ast.FunctionDef)}

    # Llamadas dft_utils.<nombre> en relax_utils
    calls = re.findall(r"dft_utils\.(\w+)", relax_source)

    missing = [c for c in calls if c not in dft_funcs]
    assert not missing, (
        f"relax_utils llama a dft_utils.{missing} pero no existe en dft_utils. "
        f"Funciones disponibles: {sorted(dft_funcs)}"
    )
    return f"Todos los simbolos dft_utils usados en relax_utils existen: {sorted(set(calls))} OK"


def test_crystal_methods_used_by_dft_utils():
    """
    Verifica que los métodos que dft_utils llama sobre structure_obj (Crystal)
    existen realmente en la clase Crystal, usando ast sin importar pymatgen.
    """
    import ast
    import re

    base = PHYSDECK_DIR / "motor_computacional" / "utils"

    dft_source     = (base / "dft_utils.py").read_text(encoding="utf-8")
    struct_source  = (base / "structure_utils.py").read_text(encoding="utf-8")

    # Métodos definidos en Crystal (busca la clase y extrae sus def)
    tree = ast.parse(struct_source)
    crystal_methods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Crystal":
            for item in ast.walk(node):
                if isinstance(item, ast.FunctionDef):
                    crystal_methods.add(item.name)

    # Llamadas structure_obj.<método> en dft_utils
    calls = re.findall(r"structure_obj\.(\w+)\(", dft_source)

    missing = [c for c in calls if c not in crystal_methods]
    assert not missing, (
        f"dft_utils llama a Crystal.{missing} pero no existe. "
        f"Métodos Crystal disponibles: {sorted(crystal_methods)}"
    )
    return f"Todos los métodos Crystal usados en dft_utils existen: {sorted(set(calls))} OK"


def test_qe_boolean_format_no_double_dot():
    """
    Verifica que _generate_pw_input formatea booleanos QE como '.true.' / '.false.'
    y NO como '..true.' (doble punto).

    El bug exacto: f"  {key} = .{'.true.' if value else '.false.'}"
    produce "  tprnfor = ..true." porque el '.' literal precede al '.true.'.
    La corrección elimina ese '.' literal delante del '{'.
    """
    import re

    dft_path = PHYSDECK_DIR / "motor_computacional" / "utils" / "dft_utils.py"
    source = dft_path.read_text(encoding="utf-8")

    # El patrón buggy es: = .{ (punto literal antes de la llave de interpolación)
    # Ejemplo: f"  {key} = .{'.true.' if value else '.false.'}"
    #                           ^ este punto es el problema
    bad_lines = [
        (i + 1, line.rstrip())
        for i, line in enumerate(source.splitlines())
        if re.search(r"= \.\{['\"]\.true\.", line)
    ]

    assert not bad_lines, (
        "dft_utils._generate_pw_input tiene el bug '= .{...' que produce '..true.' en QE:\n"
        + "\n".join(f"  línea {ln}: {txt}" for ln, txt in bad_lines)
    )
    return "Formato booleano QE sin doble punto OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T09.01", "name": "Presets motor: directorio creado si no existe",        "tier": 1, "timeout": 10, "func": test_presets_dir_created},
    {"id": "T09.02", "name": "Presets motor: guardar preset módulo A",               "tier": 1, "timeout": 10, "func": test_save_module_A},
    {"id": "T09.03", "name": "Presets motor: guardar preset módulo B",               "tier": 1, "timeout": 10, "func": test_save_module_B},
    {"id": "T09.04", "name": "Presets motor: guardar preset módulo C",               "tier": 1, "timeout": 10, "func": test_save_module_C},
    {"id": "T09.05", "name": "Presets motor: guardar preset módulo D",               "tier": 1, "timeout": 10, "func": test_save_module_D},
    {"id": "T09.06", "name": "Presets motor: cargar preset módulo A",                "tier": 1, "timeout": 10, "func": test_load_module_A},
    {"id": "T09.07", "name": "Presets motor: cargar preset módulo B",                "tier": 1, "timeout": 10, "func": test_load_module_B},
    {"id": "T09.08", "name": "Presets motor: cargar preset módulo C",                "tier": 1, "timeout": 10, "func": test_load_module_C},
    {"id": "T09.09", "name": "Presets motor: cargar preset módulo D",                "tier": 1, "timeout": 10, "func": test_load_module_D},
    {"id": "T09.10", "name": "Presets motor: round-trip todos los campos preservados","tier": 1, "timeout": 10, "func": test_roundtrip_all_fields_preserved},
    {"id": "T09.11", "name": "Presets motor: _list_presets() incluye guardados",     "tier": 1, "timeout": 10, "func": test_list_presets},
    {"id": "T09.12", "name": "Presets motor: sobrescribir preset existente",          "tier": 1, "timeout": 10, "func": test_overwrite_preset},
    {"id": "T09.13", "name": "Presets motor: eliminar preset",                       "tier": 1, "timeout": 10, "func": test_delete_preset},
    {"id": "T09.14", "name": "Presets motor: nombre con caracteres especiales",      "tier": 1, "timeout": 10, "func": test_name_with_spaces_and_accents},
    {"id": "T09.15", "name": "Presets motor: JSON legible sin librería",             "tier": 1, "timeout": 10, "func": test_json_is_readable_without_library},
    {"id": "T09.16", "name": "Presets motor: 4 módulos coexisten sin interferencia", "tier": 1, "timeout": 10, "func": test_multiple_presets_coexist},
    {"id": "T09.17", "name": "Presets motor: props de PRESETS_A compatibles con su modo", "tier": 1, "timeout": 10, "func": test_builtin_presets_A_props_match_mode},
    {"id": "T09.18", "name": "Presets motor: simbolos dft_utils usados en relax_utils existen", "tier": 1, "timeout": 10, "func": test_dft_utils_symbols_used_by_relax_utils},
    {"id": "T09.19", "name": "Presets motor: metodos Crystal usados en dft_utils existen",     "tier": 1, "timeout": 10, "func": test_crystal_methods_used_by_dft_utils},
    {"id": "T09.20", "name": "Presets motor: booleanos QE sin doble punto en dft_utils",      "tier": 1, "timeout": 10, "func": test_qe_boolean_format_no_double_dot},
]
