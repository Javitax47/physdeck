"""
T01 : Motor Computacional: configuración y utilidades de entorno
Tier 1: config_motor.py sin dependencias GUI.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "motor_computacional"))

from pathlib import Path
PHYSDECK_DIR = Path(__file__).parent.parent


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_import_config_motor():
    import config_motor
    assert hasattr(config_motor, "DEFAULT_SETTINGS"), "Falta DEFAULT_SETTINGS"
    assert hasattr(config_motor, "PATHS"), "Falta PATHS"
    assert hasattr(config_motor, "API_KEYS"), "Falta API_KEYS"
    return "config_motor importado OK (DEFAULT_SETTINGS, PATHS, API_KEYS presentes)"


def test_default_settings_required_keys():
    import config_motor
    required = [
        "DFT_FUNCTIONAL", "DFT_ECUTWFC_RY", "DFT_ECUTRHO_RY",
        "DFT_KPOINTS_GRID", "QM_METHOD", "QM_BASIS_SET",
        "GA_POPULATION_SIZE", "GA_NUM_GENERATIONS", "GA_MUTATION_RATE",
    ]
    missing = [k for k in required if k not in config_motor.DEFAULT_SETTINGS]
    assert not missing, f"Claves faltantes en DEFAULT_SETTINGS: {missing}"
    return f"DEFAULT_SETTINGS tiene todas las {len(required)} claves requeridas OK"


def test_dft_ecutwfc_positive():
    import config_motor
    val = config_motor.DEFAULT_SETTINGS["DFT_ECUTWFC_RY"]
    assert isinstance(val, (int, float)) and val > 0, \
        f"DFT_ECUTWFC_RY debe ser > 0, es {val}"
    return f"DFT_ECUTWFC_RY = {val} Ry > 0 OK"


def test_ga_population_size_positive():
    import config_motor
    n = config_motor.DEFAULT_SETTINGS["GA_POPULATION_SIZE"]
    assert isinstance(n, int) and n > 0, f"GA_POPULATION_SIZE debe ser entero > 0, es {n}"
    return f"GA_POPULATION_SIZE = {n} OK"


def test_ga_mutation_rate_range():
    import config_motor
    r = config_motor.DEFAULT_SETTINGS["GA_MUTATION_RATE"]
    assert 0 < r < 1, f"GA_MUTATION_RATE debe estar en (0,1), es {r}"
    return f"GA_MUTATION_RATE = {r} OK"


def test_paths_dict_structure():
    import config_motor
    assert isinstance(config_motor.PATHS, dict), "PATHS debe ser un dict"
    assert len(config_motor.PATHS) >= 2, "PATHS debe tener al menos 2 entradas"
    assert "QUANTUM_ESPRESSO_PWSCF" in config_motor.PATHS, \
        "Falta 'QUANTUM_ESPRESSO_PWSCF' en PATHS"
    return f"PATHS es dict con {len(config_motor.PATHS)} entradas OK"


def test_api_keys_structure():
    import config_motor
    assert isinstance(config_motor.API_KEYS, dict), "API_KEYS debe ser un dict"
    assert "MATERIALS_PROJECT" in config_motor.API_KEYS, \
        "Falta 'MATERIALS_PROJECT' en API_KEYS"
    return f"API_KEYS tiene {len(config_motor.API_KEYS)} claves OK"


def test_work_dir_exists():
    import config_motor
    work_dir = Path(config_motor.WORK_DIR_BASE)
    assert work_dir.exists() and work_dir.is_dir(), \
        f"WORK_DIR_BASE no existe o no es directorio: {work_dir}"
    return f"WORK_DIR_BASE existe: {work_dir} OK"


def test_physdeck_base_dir_resolved():
    import config_motor
    base = Path(config_motor.PHYSDECK_BASE_DIR)
    assert base.exists() and base.is_dir(), \
        f"PHYSDECK_BASE_DIR no es directorio válido: {base}"
    assert (base / "motor_computacional").is_dir(), \
        "PHYSDECK_BASE_DIR no apunta a la raíz del proyecto"
    return f"PHYSDECK_BASE_DIR = {base} OK"


def test_find_executable_finds_python():
    import config_motor
    result = config_motor.find_executable("python3")
    assert result is not None and len(result) > 0, \
        "find_executable('python3') debería devolver algo"
    return f"find_executable('python3') = '{result}' OK"


def test_find_executable_env_var(tmp_path):
    import config_motor
    fake_exe = tmp_path / "fake_tool"
    fake_exe.touch()
    fake_exe.chmod(0o755)
    env_var = "FAKE_TOOL_COMMAND"
    os.environ[env_var] = str(fake_exe)
    try:
        result = config_motor.find_executable("fake_tool")
        assert result == str(fake_exe), \
            f"find_executable debería usar la variable de entorno, devolvió '{result}'"
    finally:
        del os.environ[env_var]
    return f"find_executable usa variable de entorno correctamente OK"


def test_find_executable_fallback_name():
    import config_motor
    result = config_motor.find_executable("nonexistent_program_xyz_123")
    assert result == "nonexistent_program_xyz_123", \
        f"find_executable debe devolver el nombre si no se encuentra, devolvió '{result}'"
    return "find_executable devuelve nombre como fallback cuando no se encuentra OK"


def test_default_computation_mode_is_string():
    import config_motor
    mode = config_motor.DEFAULT_COMPUTATION_MODE
    assert isinstance(mode, str) and len(mode) > 0, \
        f"DEFAULT_COMPUTATION_MODE debe ser string no vacío, es {mode!r}"
    return f"DEFAULT_COMPUTATION_MODE = '{mode}' OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

import tempfile

def _wrap_tmp(fn):
    def wrapper():
        with tempfile.TemporaryDirectory() as td:
            return fn(Path(td))
    return wrapper

TESTS = [
    {"id": "T01.C01", "name": "Config: import config_motor",                          "tier": 1, "timeout": 15, "func": test_import_config_motor},
    {"id": "T01.C02", "name": "Config: DEFAULT_SETTINGS tiene claves requeridas",     "tier": 1, "timeout": 10, "func": test_default_settings_required_keys},
    {"id": "T01.C03", "name": "Config: DFT_ECUTWFC_RY > 0",                           "tier": 1, "timeout": 10, "func": test_dft_ecutwfc_positive},
    {"id": "T01.C04", "name": "Config: GA_POPULATION_SIZE entero > 0",                "tier": 1, "timeout": 10, "func": test_ga_population_size_positive},
    {"id": "T01.C05", "name": "Config: GA_MUTATION_RATE en (0,1)",                    "tier": 1, "timeout": 10, "func": test_ga_mutation_rate_range},
    {"id": "T01.C06", "name": "Config: PATHS es dict con claves QE",                  "tier": 1, "timeout": 10, "func": test_paths_dict_structure},
    {"id": "T01.C07", "name": "Config: API_KEYS tiene MATERIALS_PROJECT",             "tier": 1, "timeout": 10, "func": test_api_keys_structure},
    {"id": "T01.C08", "name": "Config: WORK_DIR_BASE directorio existe",              "tier": 1, "timeout": 10, "func": test_work_dir_exists},
    {"id": "T01.C09", "name": "Config: PHYSDECK_BASE_DIR apunta a raíz del proyecto", "tier": 1, "timeout": 10, "func": test_physdeck_base_dir_resolved},
    {"id": "T01.C10", "name": "Config: find_executable encuentra python3",            "tier": 1, "timeout": 10, "func": test_find_executable_finds_python},
    {"id": "T01.C11", "name": "Config: find_executable usa variable de entorno",      "tier": 1, "timeout": 10, "func": _wrap_tmp(test_find_executable_env_var)},
    {"id": "T01.C12", "name": "Config: find_executable devuelve nombre como fallback","tier": 1, "timeout": 10, "func": test_find_executable_fallback_name},
    {"id": "T01.C13", "name": "Config: DEFAULT_COMPUTATION_MODE es string",           "tier": 1, "timeout": 10, "func": test_default_computation_mode_is_string},
]
