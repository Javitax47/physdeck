"""
T13 : Structure Utils: Molecule, Crystal y datos atómicos
Tier 1: get_atomic_mass/number (JSON lookup puro)
Tier 2: Molecule (rdkit) y Crystal (PyMatGen)
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# Tier 1: datos atómicos (no requiere conda)
# ---------------------------------------------------------------------------

def test_atomic_data_file_exists():
    from pathlib import Path
    p = Path(__file__).parent.parent / "motor_computacional" / "data" / "atomic_data.json"
    assert p.exists(), f"atomic_data.json no encontrado: {p}"
    import json
    data = json.loads(p.read_text())
    # atomic_data.json actualmente cubre 20 elementos (H-Ar + Ti, V)
    assert len(data) >= 10, f"atomic_data.json tiene muy pocas entradas: {len(data)}"
    assert "H" in data and "Al" in data, "Deben estar H y Al en el archivo"
    return f"atomic_data.json OK: {len(data)} elementos (H, Al presentes)"


def test_get_atomic_mass_hydrogen():
    from motor_computacional.utils.structure_utils import get_atomic_mass
    m = get_atomic_mass("H")
    assert 1.0 < m < 1.1, f"Masa H esperada ~1.008, obtenida {m}"
    return f"get_atomic_mass('H') = {m:.4f} OK"


def test_get_atomic_mass_aluminium():
    from motor_computacional.utils.structure_utils import get_atomic_mass
    m = get_atomic_mass("Al")
    assert 26.5 < m < 27.5, f"Masa Al esperada ~26.982, obtenida {m}"
    return f"get_atomic_mass('Al') = {m:.4f} OK"


def test_get_atomic_number_hydrogen():
    from motor_computacional.utils.structure_utils import get_atomic_number
    z = get_atomic_number("H")
    assert z == 1, f"Z(H) debe ser 1, obtenido {z}"
    return "get_atomic_number('H') = 1 OK"


def test_get_atomic_number_silicon():
    from motor_computacional.utils.structure_utils import get_atomic_number
    z = get_atomic_number("Si")
    assert z == 14, f"Z(Si) debe ser 14, obtenido {z}"
    return "get_atomic_number('Si') = 14 OK"


def test_get_atomic_mass_unknown():
    from motor_computacional.utils.structure_utils import get_atomic_mass
    m = get_atomic_mass("Xx")
    assert m == 0.0, f"Símbolo desconocido debe devolver 0.0, obtenido {m}"
    return "get_atomic_mass('Xx') = 0.0 (unknown) OK"


# ---------------------------------------------------------------------------
# Tier 2: Molecule (rdkit)
# ---------------------------------------------------------------------------

def test_molecule_import():
    from motor_computacional.utils.structure_utils import Molecule
    assert callable(Molecule)
    return "import Molecule OK"


def test_molecule_from_smiles_water():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="water", smiles="O")
    assert mol.rdkit_mol_obj is not None, f"Agua: rdkit_mol debe existir"
    assert mol.smiles_string is not None
    return f"Molecule('water', 'O') creada OK"


def test_molecule_from_smiles_ethanol():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="ethanol", smiles="CCO")
    assert mol.rdkit_mol_obj is not None
    return "Molecule('ethanol', 'CCO') OK"


def test_molecule_from_smiles_aspirin():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="aspirin", smiles="CC(=O)OC1=CC=CC=C1C(=O)O")
    assert mol.rdkit_mol_obj is not None
    return "Molecule('aspirin') OK"


def test_molecule_invalid_smiles_no_exception():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="bad", smiles="INVALIDSMILES999")
    assert mol.rdkit_mol_obj is None, "SMILES inválido: rdkit_mol debe ser None"
    assert mol._rdkit_error is not None, "SMILES inválido: debe registrar error"
    return f"Molecule SMILES inválido → error registrado sin excepción OK"


def test_molecule_empty_no_exception():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="empty")
    assert mol.rdkit_mol_obj is None
    return "Molecule sin SMILES ni rdkit_mol → sin excepción OK"


def test_molecule_get_xyz_water():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="water", smiles="O")
    xyz = mol.get_xyz()
    assert isinstance(xyz, str) and len(xyz) > 0, "get_xyz() debe devolver string no vacío"
    assert "O" in xyz or "H" in xyz, "XYZ debe contener símbolos de átomo"
    return f"Molecule.get_xyz() water: {len(xyz.splitlines())} líneas OK"


def test_molecule_get_xyz_invalid_returns_none():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="bad", smiles="INVALID")
    assert mol.get_xyz() is None
    return "get_xyz() SMILES inválido → None OK"


def test_molecule_formal_charge_water():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="water", smiles="O")
    charge = mol.get_formal_charge()
    assert charge == 0, f"Agua carga formal debe ser 0, obtenida {charge}"
    return f"Molecule.get_formal_charge() agua = {charge} OK"


def test_molecule_spin_multiplicity_water():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="water", smiles="O")
    spin = mol.get_spin_multiplicity()
    assert spin >= 1, f"Spin multiplicity debe ser >= 1: {spin}"
    return f"Molecule.get_spin_multiplicity() agua = {spin} OK"


def test_molecule_to_xyz_string():
    from motor_computacional.utils.structure_utils import Molecule
    mol = Molecule(label="methane", smiles="C")
    xyz_str = mol.to_xyz_string()
    assert xyz_str is not None, "to_xyz_string() methane debe devolver string"
    lines = xyz_str.splitlines()
    assert len(lines) >= 3, f"XYZ string debe tener ≥3 líneas: {len(lines)}"
    return f"Molecule.to_xyz_string() metano: {len(lines)} líneas OK"


# ---------------------------------------------------------------------------
# Tier 2: Crystal (PyMatGen)
# ---------------------------------------------------------------------------

def _make_al_crystal():
    from motor_computacional.utils.structure_utils import Crystal
    from pymatgen.core import Structure, Lattice
    lattice = Lattice.cubic(4.065)
    struct = Structure(lattice, ["Al"], [[0, 0, 0]])
    return Crystal("Al_test", struct)


def _make_fcc_al_crystal():
    from motor_computacional.utils.structure_utils import Crystal
    from pymatgen.core import Structure, Lattice
    lattice = Lattice.cubic(4.065)
    struct = Structure(
        lattice,
        ["Al", "Al", "Al", "Al"],
        [[0,0,0], [0.5,0.5,0], [0.5,0,0.5], [0,0.5,0.5]]
    )
    return Crystal("Al_FCC", struct)


def test_crystal_import():
    from motor_computacional.utils.structure_utils import Crystal
    assert callable(Crystal)
    return "import Crystal OK"


def test_crystal_empty_not_valid():
    from motor_computacional.utils.structure_utils import Crystal
    c = Crystal("empty")
    assert not c.is_valid, "Crystal sin estructura debe ser inválido"
    return "Crystal() vacío: is_valid=False OK"


def test_crystal_empty_str():
    from motor_computacional.utils.structure_utils import Crystal
    c = Crystal("empty")
    s = str(c)
    assert "empty" in s or "Invalid" in s
    return f"str(Crystal vacío) = {s!r} OK"


def test_crystal_with_structure_valid():
    c = _make_al_crystal()
    assert c.is_valid, "Crystal con estructura debe ser válido"
    return f"Crystal Al: is_valid=True OK"


def test_crystal_formula():
    c = _make_al_crystal()
    formula = c.get_chemical_formula()
    assert "Al" in formula, f"Fórmula debe contener Al: {formula}"
    return f"Crystal Al: formula='{formula}' OK"


def test_crystal_fcc_formula():
    c = _make_fcc_al_crystal()
    formula = c.get_chemical_formula()
    assert "Al" in formula
    return f"Crystal Al FCC: formula='{formula}' OK"


def test_crystal_volume_positive():
    c = _make_al_crystal()
    vol = c.volume
    assert vol > 0, f"Volumen debe ser > 0: {vol}"
    return f"Crystal Al: volume={vol:.2f} Å³ OK"


def test_crystal_density_positive():
    c = _make_fcc_al_crystal()
    d = c.density_g_cm3
    assert d > 0, f"Densidad debe ser > 0: {d}"
    assert 2.0 < d < 4.0, f"Densidad Al esperada ~2.7 g/cm³: {d:.3f}"
    return f"Crystal Al FCC: density={d:.3f} g/cm³ OK"


def test_crystal_elements_list():
    c = _make_al_crystal()
    elems = c.elements
    assert len(elems) == 1 and elems[0] == "Al", f"Elementos: {elems}"
    return f"Crystal Al: elements={elems} OK"


def test_crystal_str_repr():
    c = _make_fcc_al_crystal()
    s = str(c)
    assert "Al" in s and "Al_FCC" in s
    return f"str(Crystal Al FCC) OK: {s[:60]}"


def test_crystal_to_cif_string():
    c = _make_al_crystal()
    cif = c.to_cif_string()
    assert isinstance(cif, str) and "Al" in cif
    return f"Crystal.to_cif_string(): {len(cif)} chars OK"


def test_crystal_to_poscar_string():
    c = _make_fcc_al_crystal()
    poscar = c.to_poscar_string()
    assert isinstance(poscar, str) and "Al" in poscar
    return f"Crystal.to_poscar_string(): {len(poscar)} chars OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # Tier 1 : datos atómicos (puro Python)
    {"id": "T13.S01", "name": "StructureUtils: atomic_data.json existe con H y Al",             "tier": 1, "timeout": 10, "func": test_atomic_data_file_exists},
    {"id": "T13.S02", "name": "StructureUtils: get_atomic_mass('H') ≈ 1.008",                  "tier": 1, "timeout": 10, "func": test_get_atomic_mass_hydrogen},
    {"id": "T13.S03", "name": "StructureUtils: get_atomic_mass('Al') ≈ 26.982",                "tier": 1, "timeout": 10, "func": test_get_atomic_mass_aluminium},
    {"id": "T13.S04", "name": "StructureUtils: get_atomic_number('H') = 1",                    "tier": 1, "timeout": 10, "func": test_get_atomic_number_hydrogen},
    {"id": "T13.S05", "name": "StructureUtils: get_atomic_number('Si') = 14",                  "tier": 1, "timeout": 10, "func": test_get_atomic_number_silicon},
    {"id": "T13.S06", "name": "StructureUtils: símbolo desconocido → masa = 0.0",              "tier": 1, "timeout": 10, "func": test_get_atomic_mass_unknown},
    # Tier 2 : Molecule (rdkit)
    {"id": "T13.S07", "name": "StructureUtils: import Molecule",                                "tier": 2, "timeout": 15, "func": test_molecule_import},
    {"id": "T13.S08", "name": "StructureUtils: Molecule('O') agua desde SMILES",               "tier": 2, "timeout": 20, "func": test_molecule_from_smiles_water},
    {"id": "T13.S09", "name": "StructureUtils: Molecule('CCO') etanol desde SMILES",           "tier": 2, "timeout": 20, "func": test_molecule_from_smiles_ethanol},
    {"id": "T13.S10", "name": "StructureUtils: Molecule aspirina desde SMILES",                 "tier": 2, "timeout": 20, "func": test_molecule_from_smiles_aspirin},
    {"id": "T13.S11", "name": "StructureUtils: SMILES inválido → no excepción, error registrado","tier": 2, "timeout": 15, "func": test_molecule_invalid_smiles_no_exception},
    {"id": "T13.S12", "name": "StructureUtils: Molecule vacía → no excepción",                 "tier": 2, "timeout": 10, "func": test_molecule_empty_no_exception},
    {"id": "T13.S13", "name": "StructureUtils: Molecule.get_xyz() agua → string XYZ",          "tier": 2, "timeout": 20, "func": test_molecule_get_xyz_water},
    {"id": "T13.S14", "name": "StructureUtils: Molecule.get_xyz() inválido → None",            "tier": 2, "timeout": 15, "func": test_molecule_get_xyz_invalid_returns_none},
    {"id": "T13.S15", "name": "StructureUtils: Molecule.get_formal_charge() agua = 0",         "tier": 2, "timeout": 20, "func": test_molecule_formal_charge_water},
    {"id": "T13.S16", "name": "StructureUtils: Molecule.get_spin_multiplicity() ≥ 1",          "tier": 2, "timeout": 20, "func": test_molecule_spin_multiplicity_water},
    {"id": "T13.S17", "name": "StructureUtils: Molecule.to_xyz_string() metano",               "tier": 2, "timeout": 20, "func": test_molecule_to_xyz_string},
    # Tier 2 : Crystal (PyMatGen)
    {"id": "T13.S18", "name": "StructureUtils: import Crystal",                                  "tier": 2, "timeout": 10, "func": test_crystal_import},
    {"id": "T13.S19", "name": "StructureUtils: Crystal vacío → is_valid=False",                 "tier": 2, "timeout": 10, "func": test_crystal_empty_not_valid},
    {"id": "T13.S20", "name": "StructureUtils: str(Crystal vacío) OK",                          "tier": 2, "timeout": 10, "func": test_crystal_empty_str},
    {"id": "T13.S21", "name": "StructureUtils: Crystal Al con estructura → is_valid=True",      "tier": 2, "timeout": 15, "func": test_crystal_with_structure_valid},
    {"id": "T13.S22", "name": "StructureUtils: Crystal.get_chemical_formula() contiene Al",     "tier": 2, "timeout": 15, "func": test_crystal_formula},
    {"id": "T13.S23", "name": "StructureUtils: Crystal FCC Al formula correcta",                "tier": 2, "timeout": 15, "func": test_crystal_fcc_formula},
    {"id": "T13.S24", "name": "StructureUtils: Crystal.volume > 0",                             "tier": 2, "timeout": 15, "func": test_crystal_volume_positive},
    {"id": "T13.S25", "name": "StructureUtils: Crystal FCC Al densidad ~2.7 g/cm³",             "tier": 2, "timeout": 15, "func": test_crystal_density_positive},
    {"id": "T13.S26", "name": "StructureUtils: Crystal.elements = ['Al']",                      "tier": 2, "timeout": 15, "func": test_crystal_elements_list},
    {"id": "T13.S27", "name": "StructureUtils: str(Crystal) representación correcta",           "tier": 2, "timeout": 15, "func": test_crystal_str_repr},
    {"id": "T13.S28", "name": "StructureUtils: Crystal.to_cif_string() devuelve CIF",           "tier": 2, "timeout": 15, "func": test_crystal_to_cif_string},
    {"id": "T13.S29", "name": "StructureUtils: Crystal.to_poscar_string() devuelve POSCAR",     "tier": 2, "timeout": 15, "func": test_crystal_to_poscar_string},
]
