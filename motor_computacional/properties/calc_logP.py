# motor_computacional/properties/calc_logP.py

from motor_computacional.utils.structure_utils import Molecule

def calculate(structure_obj):
    if not isinstance(structure_obj, Molecule):
        return None

    rdkit_mol = structure_obj.get_rdkit_mol()
    if not rdkit_mol:
        return None

    try:
        from rdkit.Chem import Crippen
        return Crippen.MolLogP(rdkit_mol)
    except Exception:
        return None

if __name__ == '__main__':
    print("Ejecutando prueba directa de calc_logP.py:")
    mol_etanol = Molecule(label="Etanol", smiles="CCO")
    logp_etanol = calculate(mol_etanol)
    if logp_etanol is not None: print(f"-> Resultado para Etanol (CCO): {logp_etanol:.3f}\n")

    mol_aspirina = Molecule(label="Aspirina", smiles="CC(=O)OC1=CC=CC=C1C(=O)O")
    logp_aspirina = calculate(mol_aspirina)
    if logp_aspirina is not None: print(f"-> Resultado para Aspirina: {logp_aspirina:.3f}\n")
