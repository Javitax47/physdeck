# motor_computacional/utils/reaction_predictor.py

from collections import Counter

try:
    from rdkit import Chem
    from rdkit.Chem import AllChem
    rdkit_available = True

    ADDITION_HALOGEN_RXN = AllChem.ReactionFromSmarts(
        '[C:1]=[C:2].[Br,Cl:3][Br,Cl:4]>>[C:1]([Br,Cl:3])-[C:2]([Br,Cl:4])')
    ADDITION_HX_RXN = AllChem.ReactionFromSmarts(
        '[C:1]=[C:2].[H][Br,Cl:3]>>[C:1]([H])-[C:2]([Br,Cl:3])')
    # Phenol + anhydride esterification: phenol-OH attacks anhydride carbonyl
    # O:5 is the bridging ether-O; in the product it becomes the acid OH on C4
    ESTER_ANHYDRIDE_PHENOL_RXN = AllChem.ReactionFromSmarts(
        '[c:1][OH:2].[C:3](=O)[O:5][C:4](=O)>>[c:1][O:2][C:3](=O).[C:4](=O)[O:5]')
    # Fischer esterification: carboxylic acid + alcohol → ester + water
    ESTER_ACID_ALCOHOL_RXN = AllChem.ReactionFromSmarts(
        '[C:1](=O)[OH:2].[OH:3][C:4]>>[C:1](=O)[O:3][C:4].[OH2]')
    # Diels-Alder [4+2]: s-cis diene + dienophile → cyclohexene
    # New sigma bonds at C1-C6 and C4-C5; retained pi bond at C2=C3
    DIELS_ALDER_RXN = AllChem.ReactionFromSmarts(
        '[C:1]=[C:2]-[C:3]=[C:4].[C:5]=[C:6]>>[C:1]1[C:2]=[C:3][C:4][C:5][C:6]1')

except ImportError:
    rdkit_available = False
    ADDITION_HALOGEN_RXN = None
    ADDITION_HX_RXN = None
    ESTER_ANHYDRIDE_PHENOL_RXN = None
    ESTER_ACID_ALCOHOL_RXN = None
    DIELS_ALDER_RXN = None


REACTION_TEMPLATES_STUB = {
    ("C", "O=O"): {"product_smiles": "C(=O)=O"},
    ("N#N", "C#C"): {"product_smiles": "N#CC#N"},
}


def _try_rxn(rxn, mols):
    """Try a reaction in both orderings; return canonical SMILES list or None."""
    for ordered in (tuple(mols), tuple(reversed(mols))):
        try:
            products_set = rxn.RunReactants(ordered)
            if products_set:
                smiles_list = []
                for p in products_set[0]:
                    smi = Chem.MolToSmiles(p)
                    if smi:
                        smiles_list.append(smi)
                if smiles_list:
                    return smiles_list
        except Exception:
            pass
    return None


def predict_products_rule_based(reactants_smiles_list: list) -> list or None:
    if not rdkit_available:
        return None

    try:
        # --- Haber-Bosch: N2 + H2 → NH3 (hard-coded; SMARTS would need stoichiometry) ---
        smi_set = set(reactants_smiles_list)
        if "N#N" in smi_set and "[H][H]" in smi_set:
            return ["N", "N"]  # two NH3 molecules (SMILES "N" = NH3)

        reactants_mols = [Chem.MolFromSmiles(s) for s in reactants_smiles_list]
        if any(m is None for m in reactants_mols):
            return None

        if len(reactants_mols) == 2:
            # Halogenation
            result = _try_rxn(ADDITION_HALOGEN_RXN, reactants_mols)
            if result:
                return result

            # HX addition
            result = _try_rxn(ADDITION_HX_RXN, reactants_mols)
            if result:
                return result

            # Diels-Alder
            result = _try_rxn(DIELS_ALDER_RXN, reactants_mols)
            if result:
                return result

            # Anhydride + phenol esterification (aspirin synthesis)
            result = _try_rxn(ESTER_ANHYDRIDE_PHENOL_RXN, reactants_mols)
            if result:
                return result

            # Fischer esterification (acid + alcohol)
            result = _try_rxn(ESTER_ACID_ALCOHOL_RXN, reactants_mols)
            if result:
                return result

        # Combustion
        is_combustion = "O=O" in reactants_smiles_list and any(
            "C" in s for s in reactants_smiles_list
        )
        if is_combustion:
            total_atoms: Counter = Counter()
            for smiles in reactants_smiles_list:
                total_atoms.update(_count_atoms_from_smiles(smiles))
            num_c = total_atoms.get("C", 0)
            num_h = total_atoms.get("H", 0)
            if num_c > 0:
                return ["C(=O)=O"] * num_c + ["O"] * (num_h // 2)

        reactants_key = tuple(sorted(reactants_smiles_list))
        if reactants_key in REACTION_TEMPLATES_STUB:
            return REACTION_TEMPLATES_STUB[reactants_key]["product_smiles"].split(".")

        return None
    except Exception:
        return None


def _count_atoms_from_smiles(smiles_string: str) -> Counter:
    try:
        mol = Chem.MolFromSmiles(smiles_string)
        if mol is None:
            return Counter()
        mol = Chem.AddHs(mol)
        atom_counts: Counter = Counter()
        for atom in mol.GetAtoms():
            atom_counts[atom.GetSymbol()] += 1
        return atom_counts
    except Exception:
        return Counter()
