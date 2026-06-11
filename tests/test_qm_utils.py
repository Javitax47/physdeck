"""
T16 : QM Utils: PySCF wrappers (run_pyscf_single_atom_energy, run_pyscf_energy)
Tier 2: necesita PySCF + rdkit en el env conda.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _make_molecule(smiles, label=None):
    from motor_computacional.utils.structure_utils import Molecule
    return Molecule(label=label or smiles, smiles=smiles)


# ---------------------------------------------------------------------------
# run_pyscf_single_atom_energy
# ---------------------------------------------------------------------------

def test_pyscf_import():
    from motor_computacional.utils import qm_utils
    assert hasattr(qm_utils, "run_pyscf_single_atom_energy")
    assert hasattr(qm_utils, "run_pyscf_energy")
    return "import qm_utils con PySCF OK"


def test_single_atom_hydrogen():
    from motor_computacional.utils.qm_utils import run_pyscf_single_atom_energy
    r = run_pyscf_single_atom_energy("H")
    assert r["status"] == "success", f"H: {r.get('error_message', r)}"
    assert "energy_hartree" in r
    e = r["energy_hartree"]
    assert isinstance(e, float) and e < 0, f"Energía H debe ser negativa: {e}"
    assert -1.0 < e < -0.3, f"Energía H fuera de rango [-1, -0.3] Ha: {e:.6f}"
    return f"run_pyscf_single_atom_energy('H') = {e:.6f} Ha OK"


def test_single_atom_carbon():
    from motor_computacional.utils.qm_utils import run_pyscf_single_atom_energy
    r = run_pyscf_single_atom_energy("C")
    assert r["status"] == "success", f"C: {r.get('error_message', r)}"
    e = r["energy_hartree"]
    assert e < -30.0, f"Energía C debe ser < -30 Ha: {e:.4f}"
    return f"run_pyscf_single_atom_energy('C') = {e:.4f} Ha OK"


def test_single_atom_oxygen():
    from motor_computacional.utils.qm_utils import run_pyscf_single_atom_energy
    r = run_pyscf_single_atom_energy("O")
    assert r["status"] == "success", f"O: {r.get('error_message', r)}"
    e = r["energy_hartree"]
    assert e < -70.0, f"Energía O debe ser < -70 Ha: {e:.4f}"
    return f"run_pyscf_single_atom_energy('O') = {e:.4f} Ha OK"


def test_single_atom_result_has_element():
    from motor_computacional.utils.qm_utils import run_pyscf_single_atom_energy
    r = run_pyscf_single_atom_energy("N")
    assert r.get("element") == "N", f"Campo 'element' debe ser 'N': {r.get('element')}"
    return f"run_pyscf_single_atom_energy result['element']='N' OK"


# ---------------------------------------------------------------------------
# run_pyscf_energy (molécula completa)
# ---------------------------------------------------------------------------

def test_pyscf_energy_no_xyz_returns_failed():
    from motor_computacional.utils.structure_utils import Molecule
    from motor_computacional.utils.qm_utils import run_pyscf_energy
    mol = Molecule(label="no_xyz")  # sin SMILES ni rdkit_mol → xyz = None
    r = run_pyscf_energy(mol, "no_xyz")
    assert r["status"] == "failed", f"Sin xyz debe devolver failed: {r}"
    return "run_pyscf_energy sin xyz → status='failed' OK"


def test_pyscf_energy_water():
    from motor_computacional.utils.qm_utils import run_pyscf_energy
    mol = _make_molecule("O", "water")
    r = run_pyscf_energy(mol, "water_test")
    assert r["status"] == "success", f"Agua: {r.get('error_message', r)}"
    e = r["final_energy_hartree"]
    assert e < -70.0, f"Energía agua debe ser < -70 Ha: {e:.4f}"
    return f"run_pyscf_energy agua = {e:.4f} Ha OK"


def test_pyscf_energy_methane():
    from motor_computacional.utils.qm_utils import run_pyscf_energy
    mol = _make_molecule("C", "methane")
    r = run_pyscf_energy(mol, "methane_test")
    assert r["status"] == "success", f"Metano: {r.get('error_message', r)}"
    e = r["final_energy_hartree"]
    assert e < -30.0, f"Energía metano debe ser < -30 Ha: {e:.4f}"
    return f"run_pyscf_energy metano = {e:.4f} Ha OK"


def test_pyscf_energy_result_structure():
    from motor_computacional.utils.qm_utils import run_pyscf_energy
    mol = _make_molecule("O", "water2")
    r = run_pyscf_energy(mol, "water_struct_test")
    assert "status" in r, "Resultado debe tener 'status'"
    if r["status"] == "success":
        assert "final_energy_hartree" in r
    else:
        assert "error_message" in r
    return f"run_pyscf_energy estructura del resultado OK (status={r['status']})"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T16.Q01", "name": "QM Utils: import qm_utils con PySCF",                        "tier": 2, "timeout": 20, "func": test_pyscf_import},
    {"id": "T16.Q02", "name": "QM Utils: H átomo aislado energía en [-1,-0.3] Ha",           "tier": 2, "timeout": 60, "func": test_single_atom_hydrogen},
    {"id": "T16.Q03", "name": "QM Utils: C átomo aislado energía < -30 Ha",                  "tier": 2, "timeout": 60, "func": test_single_atom_carbon},
    {"id": "T16.Q04", "name": "QM Utils: O átomo aislado energía < -70 Ha",                  "tier": 2, "timeout": 60, "func": test_single_atom_oxygen},
    {"id": "T16.Q05", "name": "QM Utils: resultado single_atom tiene campo 'element'",       "tier": 2, "timeout": 60, "func": test_single_atom_result_has_element},
    {"id": "T16.Q06", "name": "QM Utils: run_pyscf_energy sin xyz → failed",                 "tier": 2, "timeout": 20, "func": test_pyscf_energy_no_xyz_returns_failed},
    {"id": "T16.Q07", "name": "QM Utils: run_pyscf_energy agua < -70 Ha",                    "tier": 2, "timeout": 120, "func": test_pyscf_energy_water},
    {"id": "T16.Q08", "name": "QM Utils: run_pyscf_energy metano < -30 Ha",                  "tier": 2, "timeout": 120, "func": test_pyscf_energy_methane},
    {"id": "T16.Q09", "name": "QM Utils: run_pyscf_energy estructura resultado correcta",    "tier": 2, "timeout": 120, "func": test_pyscf_energy_result_structure},
]
