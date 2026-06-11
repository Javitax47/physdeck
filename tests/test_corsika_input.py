"""
T04 : CORSIKA: generación de tarjetas de entrada
Tier 1: corsika_input_builder.py sin dependencias GUI.
Verifica estructura y contenido de las steering cards generadas.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path
PHYSDECK_DIR = Path(__file__).parent.parent


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_import_corsika_input_builder():
    from corsika_input_builder import build_corsika_input_card, REQUIRED_KEYWORDS
    assert callable(build_corsika_input_card), "build_corsika_input_card debe ser callable"
    assert isinstance(REQUIRED_KEYWORDS, list) and len(REQUIRED_KEYWORDS) > 0, \
        "REQUIRED_KEYWORDS debe ser una lista no vacía"
    return f"corsika_input_builder importado OK ({len(REQUIRED_KEYWORDS)} keywords requeridas)"


def test_build_returns_string():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05")
    assert isinstance(card, str) and len(card) > 100, \
        "build_corsika_input_card debe devolver un string largo"
    return f"build_corsika_input_card devuelve string de {len(card)} chars OK"


def test_card_has_runnr():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    assert any(line.startswith("RUNNR") for line in card.splitlines()), \
        "Card debe tener línea RUNNR"
    return "RUNNR presente en input card OK"


def test_card_has_nshow():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    assert any(line.startswith("NSHOW") for line in card.splitlines()), \
        "Card debe tener línea NSHOW"
    return "NSHOW presente en input card OK"


def test_card_prmpar_contains_particle_code():
    from corsika_input_builder import build_corsika_input_card
    for code in ["13", "1", "402"]:
        card = build_corsika_input_card(code, "5.0E+05", seed1=1, seed2=2)
        prmpar_lines = [l for l in card.splitlines() if l.startswith("PRMPAR")]
        assert prmpar_lines, f"Card sin línea PRMPAR para código {code}"
        assert code in prmpar_lines[0], \
            f"PRMPAR no contiene el código {code}: {prmpar_lines[0]}"
    return "PRMPAR contiene el código de partícula correcto OK"


def test_card_erange_contains_energy():
    from corsika_input_builder import build_corsika_input_card
    energy = "5.0E+05"
    card = build_corsika_input_card("13", energy, seed1=1, seed2=2)
    erange_lines = [l for l in card.splitlines() if l.startswith("ERANGE")]
    assert erange_lines, "Card sin línea ERANGE"
    assert energy in erange_lines[0], \
        f"ERANGE no contiene la energía '{energy}': {erange_lines[0]}"
    return f"ERANGE contiene energía '{energy}' OK"


def test_card_ends_with_exit():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    last_meaningful = [l for l in card.splitlines() if l.strip()][-1]
    assert last_meaningful.startswith("EXIT"), \
        f"La última línea debe ser EXIT, es: '{last_meaningful}'"
    return "Card termina con EXIT OK"


def test_card_has_two_seed_lines():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=111, seed2=222)
    seed_lines = [l for l in card.splitlines() if l.startswith("SEED")]
    assert len(seed_lines) == 2, \
        f"Card debe tener exactamente 2 líneas SEED, tiene {len(seed_lines)}"
    assert "111" in seed_lines[0], "SEED 1 no contiene seed1=111"
    assert "222" in seed_lines[1], "SEED 2 no contiene seed2=222"
    return "Dos líneas SEED con los valores correctos OK"


def test_card_has_magnet_europe():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    magnet_lines = [l for l in card.splitlines() if l.startswith("MAGNET")]
    assert magnet_lines, "Card sin línea MAGNET"
    assert "20.0" in magnet_lines[0] and "42.8" in magnet_lines[0], \
        f"MAGNET no tiene los valores europeos (20.0, 42.8): {magnet_lines[0]}"
    return "MAGNET con campo magnético europeo (20.0, 42.8) OK"


def test_card_has_epopar_lines():
    from corsika_input_builder import build_corsika_input_card
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    epopar_lines = [l for l in card.splitlines() if l.startswith("EPOPAR")]
    assert len(epopar_lines) >= 5, \
        f"Card debe tener al menos 5 líneas EPOPAR, tiene {len(epopar_lines)}"
    return f"Card tiene {len(epopar_lines)} líneas EPOPAR para modelo EPOS OK"


def test_card_different_particles_differ():
    from corsika_input_builder import build_corsika_input_card
    card_proton = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    card_photon = build_corsika_input_card("1", "5.0E+05", seed1=1, seed2=2)
    assert card_proton != card_photon, \
        "Cards con distintos códigos de partícula deben diferir"
    prmpar_p = next(l for l in card_proton.splitlines() if l.startswith("PRMPAR"))
    prmpar_g = next(l for l in card_photon.splitlines() if l.startswith("PRMPAR"))
    assert prmpar_p != prmpar_g, "Líneas PRMPAR deben diferir para distintas partículas"
    return "Cards con distintas partículas producen PRMPAR diferentes OK"


def test_all_required_keywords_present():
    from corsika_input_builder import build_corsika_input_card, REQUIRED_KEYWORDS
    card = build_corsika_input_card("13", "5.0E+05", seed1=1, seed2=2)
    lines_start = {l.split()[0] for l in card.splitlines() if l.strip() and not l.startswith("*")}
    missing = [kw for kw in REQUIRED_KEYWORDS if kw not in lines_start]
    assert not missing, f"Keywords faltantes en card generada: {missing}"
    return f"Todas las {len(REQUIRED_KEYWORDS)} keywords requeridas presentes OK"


def test_card_builder_file_exists():
    builder = PHYSDECK_DIR / "corsika_input_builder.py"
    assert builder.exists(), f"corsika_input_builder.py no existe: {builder}"
    return "corsika_input_builder.py existe en el proyecto OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T04.K01", "name": "CORSIKA input: import corsika_input_builder",           "tier": 1, "timeout": 10, "func": test_import_corsika_input_builder},
    {"id": "T04.K02", "name": "CORSIKA input: build_corsika_input_card devuelve string","tier": 1, "timeout": 10, "func": test_build_returns_string},
    {"id": "T04.K03", "name": "CORSIKA input: card tiene línea RUNNR",                 "tier": 1, "timeout": 10, "func": test_card_has_runnr},
    {"id": "T04.K04", "name": "CORSIKA input: card tiene línea NSHOW",                 "tier": 1, "timeout": 10, "func": test_card_has_nshow},
    {"id": "T04.K05", "name": "CORSIKA input: PRMPAR contiene código de partícula",    "tier": 1, "timeout": 10, "func": test_card_prmpar_contains_particle_code},
    {"id": "T04.K06", "name": "CORSIKA input: ERANGE contiene energía en GeV",         "tier": 1, "timeout": 10, "func": test_card_erange_contains_energy},
    {"id": "T04.K07", "name": "CORSIKA input: card termina con EXIT",                  "tier": 1, "timeout": 10, "func": test_card_ends_with_exit},
    {"id": "T04.K08", "name": "CORSIKA input: dos líneas SEED con valores correctos",  "tier": 1, "timeout": 10, "func": test_card_has_two_seed_lines},
    {"id": "T04.K09", "name": "CORSIKA input: MAGNET con campo europeo (20.0, 42.8)",  "tier": 1, "timeout": 10, "func": test_card_has_magnet_europe},
    {"id": "T04.K10", "name": "CORSIKA input: líneas EPOPAR para modelo EPOS",         "tier": 1, "timeout": 10, "func": test_card_has_epopar_lines},
    {"id": "T04.K11", "name": "CORSIKA input: partículas distintas → PRMPAR distinto", "tier": 1, "timeout": 10, "func": test_card_different_particles_differ},
    {"id": "T04.K12", "name": "CORSIKA input: todas las keywords requeridas presentes","tier": 1, "timeout": 10, "func": test_all_required_keywords_present},
    {"id": "T04.K13", "name": "CORSIKA input: corsika_input_builder.py existe",        "tier": 1, "timeout": 10, "func": test_card_builder_file_exists},
]
