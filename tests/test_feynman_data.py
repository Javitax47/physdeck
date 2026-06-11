"""
T12 : Feynman Diagram Viewer: integridad de datos
Tier 1: CONCEPT_DATA, DIAGRAM_DATA y archivos de imagen.
No requiere display.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path

PHYSDECK_DIR    = Path(__file__).parent.parent
# Las imágenes PNG están en feynman_presets/feynman_png/ según DIAGRAM_IMAGE_BASE_DIR en feynman_data.py
DIAGRAM_IMG_DIR = PHYSDECK_DIR / "feynman_presets" / "feynman_png"

EXPECTED_CONCEPTS = [
    "Quarks", "Leptones", "Fotón", "Gluón", "Bosones W", "Bosón Z",
    "Bosón de Higgs", "Interacción Electromagnética", "Interacción Fuerte",
    "Interacción Débil", "Diagramas de Feynman", "Líneas", "Vértices",
    "Partículas Virtuales", "Tiempo y Espacio", "Canales de Scattering",
    "Hadrones", "Bariones", "Mesones", "Aniquilación", "Producción de Pares",
    "FSR", "ISR", "Desintegración", "Mezcla de Partículas",
    "Diagramas de Bucle", "Pingüinos", "Violación de CP",
    "Proceso Drell-Yan", "Fusión de Gluones", "Jets", "Partones",
    "SM", "BSM", "SUSY", "EDM", "CKM", "Vαβ",
]


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_import_feynman_data():
    import feynman_data
    assert hasattr(feynman_data, "CONCEPT_DATA"), "Falta CONCEPT_DATA"
    assert hasattr(feynman_data, "DIAGRAM_DATA_PLACEHOLDER"), "Falta DIAGRAM_DATA_PLACEHOLDER"
    return "import feynman_data OK (CONCEPT_DATA, DIAGRAM_DATA_PLACEHOLDER presentes)"


def test_concept_data_is_dict():
    from feynman_data import CONCEPT_DATA
    assert isinstance(CONCEPT_DATA, dict), f"CONCEPT_DATA debe ser dict, es {type(CONCEPT_DATA)}"
    return f"CONCEPT_DATA es dict con {len(CONCEPT_DATA)} entradas OK"


def test_concept_count():
    from feynman_data import CONCEPT_DATA
    n = len(CONCEPT_DATA)
    assert n >= 38, f"CONCEPT_DATA tiene {n} conceptos, esperado ≥ 38"
    return f"CONCEPT_DATA tiene {n} conceptos OK"


def test_all_expected_concepts_present():
    from feynman_data import CONCEPT_DATA
    missing = [c for c in EXPECTED_CONCEPTS if c not in CONCEPT_DATA]
    assert not missing, f"Conceptos faltantes en CONCEPT_DATA: {missing}"
    return f"Todos los {len(EXPECTED_CONCEPTS)} conceptos esperados presentes OK"


def test_concept_values_are_strings():
    from feynman_data import CONCEPT_DATA
    bad = [k for k, v in CONCEPT_DATA.items() if not isinstance(v, str)]
    assert not bad, f"Conceptos con valor no-string: {bad}"
    return "Todos los valores de CONCEPT_DATA son strings OK"


def test_concept_descriptions_not_empty():
    from feynman_data import CONCEPT_DATA
    empty = [k for k, v in CONCEPT_DATA.items() if not v.strip()]
    assert not empty, f"Conceptos con descripción vacía: {empty}"
    return "Todas las descripciones de conceptos no están vacías OK"


def test_concept_descriptions_minimum_length():
    from feynman_data import CONCEPT_DATA
    short = {k: len(v) for k, v in CONCEPT_DATA.items() if len(v) < 30}
    assert not short, f"Descripciones demasiado cortas (< 30 chars): {short}"
    return "Todas las descripciones tienen ≥ 30 caracteres OK"


def test_diagram_data_is_list():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    assert isinstance(DIAGRAM_DATA_PLACEHOLDER, list), \
        f"DIAGRAM_DATA_PLACEHOLDER debe ser list, es {type(DIAGRAM_DATA_PLACEHOLDER)}"
    return f"DIAGRAM_DATA_PLACEHOLDER es lista con {len(DIAGRAM_DATA_PLACEHOLDER)} diagramas OK"


def test_diagram_data_not_empty():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    assert len(DIAGRAM_DATA_PLACEHOLDER) > 0, "DIAGRAM_DATA_PLACEHOLDER está vacía"
    return f"{len(DIAGRAM_DATA_PLACEHOLDER)} diagramas en DIAGRAM_DATA_PLACEHOLDER OK"


def test_diagram_required_fields():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    required = {"code", "description", "explanation", "filename"}
    bad = []
    for i, d in enumerate(DIAGRAM_DATA_PLACEHOLDER):
        missing = required - set(d.keys())
        if missing:
            bad.append(f"[{i}] code={d.get('code','?')} falta: {missing}")
    assert not bad, f"Diagramas con campos faltantes:\n" + "\n".join(bad)
    return f"Todos los {len(DIAGRAM_DATA_PLACEHOLDER)} diagramas tienen los campos requeridos OK"


def test_diagram_codes_are_strings():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    bad = [d.get("code") for d in DIAGRAM_DATA_PLACEHOLDER
           if not isinstance(d.get("code"), str)]
    assert not bad, f"Diagramas con 'code' no-string: {bad}"
    return "Todos los 'code' de diagramas son strings OK"


def test_diagram_codes_unique():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    codes = [d.get("code", "") for d in DIAGRAM_DATA_PLACEHOLDER]
    seen, dupes = set(), []
    for c in codes:
        if c in seen:
            dupes.append(c)
        seen.add(c)
    assert not dupes, f"Códigos de diagrama duplicados: {dupes}"
    return f"Todos los {len(codes)} códigos de diagrama son únicos OK"


def test_diagram_filenames_not_empty():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    empty = [d.get("code", "?") for d in DIAGRAM_DATA_PLACEHOLDER
             if not d.get("filename", "").strip()]
    assert not empty, f"Diagramas con filename vacío: {empty}"
    return "Todos los diagramas tienen filename no vacío OK"


def test_diagram_explanations_not_empty():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    empty = [d.get("code", "?") for d in DIAGRAM_DATA_PLACEHOLDER
             if not d.get("explanation", "").strip()]
    assert not empty, f"Diagramas con explanation vacío: {empty}"
    return "Todos los diagramas tienen explanation no vacío OK"


def test_diagram_images_directory_exists():
    assert DIAGRAM_IMG_DIR.exists(), \
        f"Directorio diagram_images no existe: {DIAGRAM_IMG_DIR}"
    return f"diagram_images/ existe: {DIAGRAM_IMG_DIR} OK"


def test_diagram_images_present():
    """Al menos algunos archivos PNG existen en diagram_images/."""
    if not DIAGRAM_IMG_DIR.exists():
        raise AssertionError("Directorio diagram_images no existe")
    pngs = list(DIAGRAM_IMG_DIR.glob("*.png"))
    assert len(pngs) > 0, "No hay archivos PNG en diagram_images/"
    return f"{len(pngs)} archivos PNG en diagram_images/ OK"


def test_diagram_data_filenames_match_existing_images():
    """Los filenames de DIAGRAM_DATA_PLACEHOLDER corresponden a archivos que existen."""
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    if not DIAGRAM_IMG_DIR.exists():
        raise AssertionError("Directorio diagram_images no existe")
    missing = []
    for d in DIAGRAM_DATA_PLACEHOLDER:
        fn = d.get("filename", "")
        if fn and not (DIAGRAM_IMG_DIR / fn).exists():
            missing.append(fn)
    if missing:
        raise AssertionError(
            f"{len(missing)} imágenes referenciadas pero no encontradas: "
            f"{missing[:5]}{'...' if len(missing) > 5 else ''}"
        )
    return (f"Todos los {len(DIAGRAM_DATA_PLACEHOLDER)} filenames de diagramas "
            f"corresponden a archivos existentes OK")


def test_specific_concepts_quarks():
    from feynman_data import CONCEPT_DATA
    assert "Quarks" in CONCEPT_DATA
    text = CONCEPT_DATA["Quarks"]
    keywords = ["quark", "sabor", "color"]
    found = [kw for kw in keywords if kw.lower() in text.lower()]
    assert len(found) >= 2, \
        f"Descripción de Quarks no contiene palabras clave esperadas: {keywords}"
    return f"Quarks: descripción contiene {found} OK"


def test_specific_concepts_higgs():
    from feynman_data import CONCEPT_DATA
    assert "Bosón de Higgs" in CONCEPT_DATA
    text = CONCEPT_DATA["Bosón de Higgs"]
    assert "Higgs" in text or "masa" in text.lower()
    return "Bosón de Higgs: descripción coherente OK"


def test_specific_concepts_cp_violation():
    from feynman_data import CONCEPT_DATA
    assert "Violación de CP" in CONCEPT_DATA
    text = CONCEPT_DATA["Violación de CP"]
    assert len(text) > 50
    return "Violación de CP: descripción presente OK"


def test_diagram_descriptions_filterable_by_substring():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    term = "quark"
    matches = [d for d in DIAGRAM_DATA_PLACEHOLDER
               if term.lower() in d.get("description", "").lower()
               or term.lower() in d.get("explanation", "").lower()]
    assert len(matches) > 0, \
        f"No hay diagramas con '{term}' en description o explanation"
    return f"Filtro '{term}' encuentra {len(matches)} diagramas OK"


def test_diagram_search_by_process_notation():
    from feynman_data import DIAGRAM_DATA_PLACEHOLDER
    term = "qq"
    matches = [d for d in DIAGRAM_DATA_PLACEHOLDER
               if term.lower() in d.get("description", "").lower()]
    assert len(matches) > 0, \
        f"No hay diagramas con '{term}' en description - la busqueda por notacion de proceso no funcionaria"
    return f"Filtro '{term}' (notacion proceso) encuentra {len(matches)} diagramas OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T12.F01", "name": "Feynman: import feynman_data",                         "tier": 1, "timeout": 10, "func": test_import_feynman_data},
    {"id": "T12.F02", "name": "Feynman: CONCEPT_DATA es dict",                        "tier": 1, "timeout": 10, "func": test_concept_data_is_dict},
    {"id": "T12.F03", "name": "Feynman: CONCEPT_DATA tiene >= 38 conceptos",          "tier": 1, "timeout": 10, "func": test_concept_count},
    {"id": "T12.F04", "name": "Feynman: todos los conceptos esperados presentes",     "tier": 1, "timeout": 10, "func": test_all_expected_concepts_present},
    {"id": "T12.F05", "name": "Feynman: valores de CONCEPT_DATA son strings",         "tier": 1, "timeout": 10, "func": test_concept_values_are_strings},
    {"id": "T12.F06", "name": "Feynman: descripciones de conceptos no vacias",        "tier": 1, "timeout": 10, "func": test_concept_descriptions_not_empty},
    {"id": "T12.F07", "name": "Feynman: descripciones tienen >= 30 caracteres",       "tier": 1, "timeout": 10, "func": test_concept_descriptions_minimum_length},
    {"id": "T12.F08", "name": "Feynman: DIAGRAM_DATA es lista",                       "tier": 1, "timeout": 10, "func": test_diagram_data_is_list},
    {"id": "T12.F09", "name": "Feynman: DIAGRAM_DATA no esta vacia",                  "tier": 1, "timeout": 10, "func": test_diagram_data_not_empty},
    {"id": "T12.F10", "name": "Feynman: diagramas tienen campos requeridos",          "tier": 1, "timeout": 10, "func": test_diagram_required_fields},
    {"id": "T12.F11", "name": "Feynman: codigos de diagrama son strings",             "tier": 1, "timeout": 10, "func": test_diagram_codes_are_strings},
    {"id": "T12.F12", "name": "Feynman: codigos de diagrama son unicos",              "tier": 1, "timeout": 10, "func": test_diagram_codes_unique},
    {"id": "T12.F13", "name": "Feynman: filenames de diagramas no vacios",            "tier": 1, "timeout": 10, "func": test_diagram_filenames_not_empty},
    {"id": "T12.F14", "name": "Feynman: explanations de diagramas no vacias",        "tier": 1, "timeout": 10, "func": test_diagram_explanations_not_empty},
    {"id": "T12.F15", "name": "Feynman: directorio diagram_images/ existe",           "tier": 1, "timeout": 10, "func": test_diagram_images_directory_exists},
    {"id": "T12.F16", "name": "Feynman: hay archivos PNG en diagram_images/",         "tier": 1, "timeout": 10, "func": test_diagram_images_present},
    {"id": "T12.F17", "name": "Feynman: filenames en DIAGRAM_DATA existen en disco",  "tier": 1, "timeout": 15, "func": test_diagram_data_filenames_match_existing_images},
    {"id": "T12.F18", "name": "Feynman: descripcion Quarks coherente",                "tier": 1, "timeout": 10, "func": test_specific_concepts_quarks},
    {"id": "T12.F19", "name": "Feynman: descripcion Boson de Higgs coherente",        "tier": 1, "timeout": 10, "func": test_specific_concepts_higgs},
    {"id": "T12.F20", "name": "Feynman: descripcion Violacion de CP coherente",       "tier": 1, "timeout": 10, "func": test_specific_concepts_cp_violation},
    {"id": "T12.F21", "name": "Feynman: filtro 'quark' en description/explanation",   "tier": 1, "timeout": 10, "func": test_diagram_descriptions_filterable_by_substring},
    {"id": "T12.F22", "name": "Feynman: filtro por notacion de proceso (qq)",         "tier": 1, "timeout": 10, "func": test_diagram_search_by_process_notation},
]
