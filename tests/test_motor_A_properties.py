"""
T14 : Motor A: Calculadores de propiedades
Tier 1: guards de tipo (no necesita conda; solo comprobaciones de None/tipo)
Tier 2: cálculos reales (necesita rdkit + PyMatGen + PySCF en conda)
Tier 3: calc_cohesion_energy completo (PyMatGen + PySCF para átomos aislados, lento)
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_crystal(label="Al_test", n_atoms=1):
    from motor_computacional.utils.structure_utils import Crystal
    from pymatgen.core import Structure, Lattice
    if n_atoms == 1:
        struct = Structure(Lattice.cubic(4.065), ["Al"], [[0, 0, 0]])
    else:
        struct = Structure(
            Lattice.cubic(4.065),
            ["Al"] * 4,
            [[0,0,0],[0.5,0.5,0],[0.5,0,0.5],[0,0.5,0.5]]
        )
    return Crystal(label, struct)


def _make_molecule(smiles, label=None):
    from motor_computacional.utils.structure_utils import Molecule
    return Molecule(label=label or smiles, smiles=smiles)


# ---------------------------------------------------------------------------
# Tier 2: calc_density
# ---------------------------------------------------------------------------

def test_density_invalid_crystal_returns_none():
    from motor_computacional.utils.structure_utils import Crystal
    from motor_computacional.properties.calc_density import calculate
    c = Crystal("empty")
    assert calculate(c) is None
    return "calc_density Crystal inválido → None OK"


def test_density_non_crystal_returns_none():
    from motor_computacional.properties.calc_density import calculate
    assert calculate("not_a_crystal") is None
    return "calc_density no-Crystal → None OK"


def test_density_al_crystal():
    from motor_computacional.properties.calc_density import calculate
    c = _make_crystal(n_atoms=4)
    d = calculate(c)
    assert d is not None and isinstance(d, float)
    assert 2.0 < d < 4.0, f"Densidad Al FCC esperada ~2.7 g/cm³: {d:.3f}"
    return f"calc_density Al FCC = {d:.3f} g/cm³ OK"


# ---------------------------------------------------------------------------
# Tier 2: calc_hardness
# ---------------------------------------------------------------------------

def test_hardness_invalid_crystal_returns_none():
    from motor_computacional.utils.structure_utils import Crystal
    from motor_computacional.properties.calc_hardness import calculate
    assert calculate(Crystal("empty")) is None
    return "calc_hardness Crystal inválido → None OK"


def test_hardness_non_crystal_returns_none():
    from motor_computacional.properties.calc_hardness import calculate
    assert calculate("not_a_crystal") is None
    return "calc_hardness no-Crystal → None OK"


def test_hardness_al_in_range():
    from motor_computacional.properties.calc_hardness import calculate
    c = _make_crystal(n_atoms=4)
    h = calculate(c)
    assert h is not None and isinstance(h, float)
    assert 0.1 <= h <= 100.0, f"Dureza Al fuera de [0.1,100] GPa: {h:.3f}"
    return f"calc_hardness Al = {h:.2f} GPa OK"


def test_hardness_positive():
    from motor_computacional.properties.calc_hardness import calculate
    c = _make_crystal()
    h = calculate(c)
    assert h is not None and h > 0
    return f"calc_hardness > 0: {h:.2f} GPa OK"


# ---------------------------------------------------------------------------
# Tier 2: calc_logP
# ---------------------------------------------------------------------------

def test_logp_non_molecule_returns_none():
    from motor_computacional.properties.calc_logP import calculate
    assert calculate("not_a_molecule") is None
    return "calc_logP no-Molecule → None OK"


def test_logp_invalid_molecule_returns_none():
    from motor_computacional.properties.calc_logP import calculate
    mol = _make_molecule("INVALIDSMILESXYZ")
    assert calculate(mol) is None
    return "calc_logP Molecule inválida → None OK"


def test_logp_ethanol():
    from motor_computacional.properties.calc_logP import calculate
    mol = _make_molecule("CCO", "ethanol")
    logp = calculate(mol)
    assert logp is not None and isinstance(logp, float)
    # Etanol LogP experimental ≈ -0.31; RDKit da ≈ -0.0014 (Crippen)
    assert -2.0 < logp < 1.0, f"LogP etanol fuera de rango esperado: {logp:.3f}"
    return f"calc_logP etanol = {logp:.3f} OK"


def test_logp_aspirin():
    from motor_computacional.properties.calc_logP import calculate
    mol = _make_molecule("CC(=O)OC1=CC=CC=C1C(=O)O", "aspirin")
    logp = calculate(mol)
    assert logp is not None and isinstance(logp, float)
    # Aspirina LogP experimental ≈ 1.19
    assert 0.0 < logp < 4.0, f"LogP aspirina fuera de rango: {logp:.3f}"
    return f"calc_logP aspirina = {logp:.3f} OK"


def test_logp_benzene():
    from motor_computacional.properties.calc_logP import calculate
    mol = _make_molecule("c1ccccc1", "benzene")
    logp = calculate(mol)
    assert logp is not None and logp > 0, f"Benceno LogP debe ser > 0 (hidrofóbico): {logp}"
    return f"calc_logP benceno = {logp:.3f} (hidrofóbico) OK"


# ---------------------------------------------------------------------------
# Tier 2: calc_ml_energy (solo lee atributo del objeto Crystal)
# ---------------------------------------------------------------------------

def test_ml_energy_with_attribute():
    from motor_computacional.properties.calc_ml_energy import calculate
    c = _make_crystal()
    c.last_ml_energy_ev_per_atom = -3.36
    result = calculate(c)
    assert result == -3.36, f"Energía ML esperada -3.36, obtenida {result}"
    return f"calc_ml_energy con atributo = {result} eV/átomo OK"


def test_ml_energy_without_attribute():
    from motor_computacional.properties.calc_ml_energy import calculate
    c = _make_crystal()
    result = calculate(c)
    assert result is None, f"Sin atributo → None, obtenido {result}"
    return "calc_ml_energy sin atributo → None OK"


def test_ml_energy_attribute_none():
    from motor_computacional.properties.calc_ml_energy import calculate
    c = _make_crystal()
    c.last_ml_energy_ev_per_atom = None
    result = calculate(c)
    assert result is None
    return "calc_ml_energy atributo=None → None OK"


def test_ml_energy_negative_value():
    from motor_computacional.properties.calc_ml_energy import calculate
    c = _make_crystal()
    c.last_ml_energy_ev_per_atom = -5.0
    result = calculate(c)
    assert result == -5.0
    return "calc_ml_energy valor negativo conservado OK"


# ---------------------------------------------------------------------------
# Tier 3: calc_cohesion_energy (PySCF para átomos aislados : lento)
# ---------------------------------------------------------------------------

def test_cohesion_energy_no_bulk_energy_returns_none():
    from motor_computacional.properties.calc_cohesion_energy import calculate
    c = _make_crystal()
    result = calculate(c)
    assert result is None, f"Sin energía bulk → None, obtenido {result}"
    return "calc_cohesion_energy sin bulk energy → None OK"


def test_cohesion_energy_invalid_crystal_returns_none():
    from motor_computacional.utils.structure_utils import Crystal
    from motor_computacional.properties.calc_cohesion_energy import calculate
    assert calculate(Crystal("empty")) is None
    return "calc_cohesion_energy Crystal inválido → None OK"


def test_cohesion_energy_with_ml_energy():
    """Calcula energía de cohesión real llamando a PySCF para el átomo aislado."""
    from motor_computacional.properties.calc_cohesion_energy import calculate
    c = _make_crystal(n_atoms=4)
    c.last_ml_energy_ev_per_atom = -3.36  # Valor típico CHGNet para Al
    result = calculate(c)
    # La cohesión del Al experimental es ~3.4 eV/átomo
    assert result is not None and isinstance(result, float), \
        f"Resultado inesperado: {result}"
    return f"calc_cohesion_energy Al = {result:.4f} eV/átomo OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # calc_density
    {"id": "T14.PR01", "name": "Properties: calc_density Crystal inválido → None",       "tier": 2, "timeout": 15, "func": test_density_invalid_crystal_returns_none},
    {"id": "T14.PR02", "name": "Properties: calc_density no-Crystal → None",             "tier": 2, "timeout": 15, "func": test_density_non_crystal_returns_none},
    {"id": "T14.PR03", "name": "Properties: calc_density Al FCC ~2.7 g/cm³",             "tier": 2, "timeout": 20, "func": test_density_al_crystal},
    # calc_hardness
    {"id": "T14.PR04", "name": "Properties: calc_hardness Crystal inválido → None",      "tier": 2, "timeout": 15, "func": test_hardness_invalid_crystal_returns_none},
    {"id": "T14.PR05", "name": "Properties: calc_hardness no-Crystal → None",            "tier": 2, "timeout": 15, "func": test_hardness_non_crystal_returns_none},
    {"id": "T14.PR06", "name": "Properties: calc_hardness Al en rango [0.1,100] GPa",    "tier": 2, "timeout": 20, "func": test_hardness_al_in_range},
    {"id": "T14.PR07", "name": "Properties: calc_hardness > 0",                          "tier": 2, "timeout": 20, "func": test_hardness_positive},
    # calc_logP
    {"id": "T14.PR08", "name": "Properties: calc_logP no-Molecule → None",               "tier": 2, "timeout": 15, "func": test_logp_non_molecule_returns_none},
    {"id": "T14.PR09", "name": "Properties: calc_logP Molecule inválida → None",         "tier": 2, "timeout": 15, "func": test_logp_invalid_molecule_returns_none},
    {"id": "T14.PR10", "name": "Properties: calc_logP etanol en rango [-2, 1]",          "tier": 2, "timeout": 20, "func": test_logp_ethanol},
    {"id": "T14.PR11", "name": "Properties: calc_logP aspirina en rango [0, 4]",         "tier": 2, "timeout": 20, "func": test_logp_aspirin},
    {"id": "T14.PR12", "name": "Properties: calc_logP benceno > 0 (hidrofóbico)",        "tier": 2, "timeout": 20, "func": test_logp_benzene},
    # calc_ml_energy
    {"id": "T14.PR13", "name": "Properties: calc_ml_energy con atributo → -3.36",        "tier": 2, "timeout": 15, "func": test_ml_energy_with_attribute},
    {"id": "T14.PR14", "name": "Properties: calc_ml_energy sin atributo → None",         "tier": 2, "timeout": 15, "func": test_ml_energy_without_attribute},
    {"id": "T14.PR15", "name": "Properties: calc_ml_energy atributo=None → None",        "tier": 2, "timeout": 15, "func": test_ml_energy_attribute_none},
    {"id": "T14.PR16", "name": "Properties: calc_ml_energy valor negativo conservado",   "tier": 2, "timeout": 15, "func": test_ml_energy_negative_value},
    # calc_cohesion_energy
    {"id": "T14.PR17", "name": "Properties: calc_cohesion_energy sin bulk energy → None","tier": 2, "timeout": 20, "func": test_cohesion_energy_no_bulk_energy_returns_none},
    {"id": "T14.PR18", "name": "Properties: calc_cohesion_energy Crystal inválido → None","tier": 2, "timeout": 15, "func": test_cohesion_energy_invalid_crystal_returns_none},
    {"id": "T14.PR19", "name": "Properties: calc_cohesion_energy Al con ML energy (PySCF)","tier": 3, "timeout": 120, "func": test_cohesion_energy_with_ml_energy},
]
