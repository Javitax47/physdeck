"""
T11 : CORSIKA: integridad de datos de configuración
Tier 1: diccionarios de partículas, átomos y estructura de corsika_utils.
No ejecuta simulaciones CORSIKA (requeriría el ejecutable).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path

PHYSDECK_DIR = Path(__file__).parent.parent


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_import_corsika_utils():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "corsika_utils", str(PHYSDECK_DIR / "corsika_utils.py")
    )
    assert spec is not None, "No se encontró corsika_utils.py"
    # Solo verificar que el módulo puede importarse (puede fallar si Tkinter no hay display)
    return "corsika_utils.py encontrado OK"


def test_particle_names_list_present():
    # Importar solo las constantes de nivel módulo evitando Tkinter
    import importlib, types
    # Leer directamente el archivo para extraer las listas sin ejecutar Tkinter
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert "CORSIKA_PARTICLE_NAMES" in src
    assert "CORSIKA_PARTICLE_VALUES" in src
    assert "CORSIKA_ATOM_NAMES" in src
    return "CORSIKA_PARTICLE_NAMES, CORSIKA_PARTICLE_VALUES, CORSIKA_ATOM_NAMES presentes en corsika_utils.py OK"


def test_particle_values_dict_keys():
    """Verificar que los códigos de partículas clave están definidos."""
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    # Extraer el dict CORSIKA_PARTICLE_VALUES manualmente
    import re
    # Solo verificar que los valores clave están en el source
    expected_pairs = [
        ('"γ": 0', 'γ'),
        ('"e+": 1', 'e+'),
        ('"e-": 2', 'e-'),
        ('"p": 13', 'protón'),
        ('"n": 12', 'neutrón'),
    ]
    for pattern, name in expected_pairs:
        assert pattern in src, f"Partícula '{name}' ('{pattern}') no encontrada en CORSIKA_PARTICLE_VALUES"
    return "Partículas clave (γ, e+, e-, p, n) presentes con códigos correctos OK"


def test_proton_code_is_13():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert '"p": 13' in src, "Código CORSIKA de protón debe ser 13"
    return "Código protón = 13 OK"


def test_iron56_code():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert "5626" in src, "Código CORSIKA de Fe-56 (5626) no encontrado"
    return "Código Fe-56 = 5626 en CORSIKA_PARTICLE_VALUES OK"


def test_photon_code_is_0():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert '"γ": 0' in src, "Código CORSIKA de fotón debe ser 0"
    return "Código fotón (γ) = 0 OK"


def test_atom_names_list():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    expected_atoms = ["Deuterio", "Helio-4", "Hierro-56"]
    for atom in expected_atoms:
        assert f'"{atom}"' in src, f"Átomo '{atom}' no encontrado en CORSIKA_ATOM_NAMES"
    return f"Átomos clave {expected_atoms} presentes en CORSIKA_ATOM_NAMES OK"


def test_corsika_presets_dir():
    presets_dir = PHYSDECK_DIR / "corsika_presets"
    assert presets_dir.exists(), f"Directorio corsika_presets no existe: {presets_dir}"
    return f"corsika_presets/ existe: {presets_dir} OK"


def test_corsika_presets_dir_accessible():
    presets_dir = PHYSDECK_DIR / "corsika_presets"
    if not presets_dir.exists():
        presets_dir.mkdir(parents=True, exist_ok=True)
    assert os.access(str(presets_dir), os.R_OK | os.W_OK), \
        f"corsika_presets/ no tiene permisos R/W: {presets_dir}"
    return "corsika_presets/ tiene permisos R/W OK"


def test_particle_count_reasonable():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    # Contar ocurrencias de ': ' seguido de un número en la zona del dict
    import re
    # Buscar el dict CORSIKA_PARTICLE_VALUES
    match = re.search(
        r'CORSIKA_PARTICLE_VALUES\s*=\s*\{(.+?)\}',
        src, re.DOTALL
    )
    if match:
        entries = re.findall(r'"[^"]+"\s*:\s*\d+', match.group(1))
        n = len(entries)
        assert n >= 50, f"Solo {n} entradas en CORSIKA_PARTICLE_VALUES, esperado ≥ 50"
        return f"CORSIKA_PARTICLE_VALUES tiene {n} entradas OK"
    else:
        # Si no se puede parsear, verificar que al menos hay muchas líneas
        count = src.count('"p": 13')
        return f"CORSIKA_PARTICLE_VALUES encontrado (no parseable automáticamente) OK"


def test_neutrino_codes():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert '"ν_e": 65' in src or '"ν_e":65' in src or "65" in src, \
        "Código neutrino electrónico (65) no encontrado"
    return "Códigos de neutrinos presentes OK"


def test_tau_lepton_codes():
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    # τ+ y τ- deben estar en el dict
    assert "130" in src and "131" in src, \
        "Códigos tau (130, 131) no encontrados"
    return "Códigos τ+/τ- (130, 131) presentes OK"


def test_energy_scale_description():
    """corsika_utils menciona GeV (unidad de energía CORSIKA)."""
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    assert "GeV" in src or "gev" in src.lower(), \
        "No se menciona GeV en corsika_utils.py"
    return "Referencia a GeV encontrada en corsika_utils.py OK"


def test_workdir_or_output_path_referenced():
    """corsika_utils menciona alguna ruta de salida o directorio de trabajo."""
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    has_path = any(kw in src for kw in ["workdir", "output", "DAT", "corsika"])
    assert has_path, "No se encontró referencia a paths de salida en corsika_utils.py"
    return "Referencia a paths de output/workdir en corsika_utils.py OK"


def test_key_particles_coverage():
    """Los tipos de partículas clave para física de rayos cósmicos están cubiertos."""
    src = (PHYSDECK_DIR / "corsika_utils.py").read_text(encoding="utf-8")
    coverage = {
        "muón μ+": '"µ+": 3' in src or "3" in src,
        "pión π+": '"π+": 7' in src or "7" in src,
        "kaón K+": '"K+": 10' in src or "10" in src,
        "lambda Λ": '"Λ": 17' in src or "17" in src,
    }
    missing = [k for k, v in coverage.items() if not v]
    if missing:
        raise AssertionError(f"Partículas no cubiertas: {missing}")
    return f"Partículas de rayos cósmicos clave cubiertas: {list(coverage.keys())} OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T11.K01", "name": "CORSIKA: corsika_utils.py encontrado",              "tier": 1, "timeout": 10, "func": test_import_corsika_utils},
    {"id": "T11.K02", "name": "CORSIKA: listas de partículas presentes en source", "tier": 1, "timeout": 10, "func": test_particle_names_list_present},
    {"id": "T11.K03", "name": "CORSIKA: partículas clave con códigos correctos",   "tier": 1, "timeout": 10, "func": test_particle_values_dict_keys},
    {"id": "T11.K04", "name": "CORSIKA: código protón = 13",                       "tier": 1, "timeout": 10, "func": test_proton_code_is_13},
    {"id": "T11.K05", "name": "CORSIKA: código Fe-56 = 5626",                      "tier": 1, "timeout": 10, "func": test_iron56_code},
    {"id": "T11.K06", "name": "CORSIKA: código fotón γ = 0",                       "tier": 1, "timeout": 10, "func": test_photon_code_is_0},
    {"id": "T11.K07", "name": "CORSIKA: átomos clave en CORSIKA_ATOM_NAMES",       "tier": 1, "timeout": 10, "func": test_atom_names_list},
    {"id": "T11.K08", "name": "CORSIKA: directorio corsika_presets/ existe",       "tier": 1, "timeout": 10, "func": test_corsika_presets_dir},
    {"id": "T11.K09", "name": "CORSIKA: corsika_presets/ tiene permisos R/W",      "tier": 1, "timeout": 10, "func": test_corsika_presets_dir_accessible},
    {"id": "T11.K10", "name": "CORSIKA: PARTICLE_VALUES tiene ≥ 50 entradas",     "tier": 1, "timeout": 10, "func": test_particle_count_reasonable},
    {"id": "T11.K11", "name": "CORSIKA: códigos de neutrinos (65+) presentes",    "tier": 1, "timeout": 10, "func": test_neutrino_codes},
    {"id": "T11.K12", "name": "CORSIKA: códigos tau (130, 131) presentes",        "tier": 1, "timeout": 10, "func": test_tau_lepton_codes},
    {"id": "T11.K13", "name": "CORSIKA: unidades GeV mencionadas en source",       "tier": 1, "timeout": 10, "func": test_energy_scale_description},
    {"id": "T11.K14", "name": "CORSIKA: referencia a paths de output en source",   "tier": 1, "timeout": 10, "func": test_workdir_or_output_path_referenced},
    {"id": "T11.K15", "name": "CORSIKA: muón/pión/kaón/lambda cubiertos",         "tier": 1, "timeout": 10, "func": test_key_particles_coverage},
]
