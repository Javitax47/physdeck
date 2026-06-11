# motor_computacional/utils/structure_utils.py

import numpy as np
import json
import os
from collections import Counter
from rdkit import Chem

# --- Carga de Datos Atómicos ---
_ATOMIC_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'atomic_data.json')
ATOMIC_DATA = {}
try:
    with open(_ATOMIC_DATA_PATH, 'r') as f: ATOMIC_DATA = json.load(f)
except Exception: ATOMIC_DATA = {} # Fallback
def get_atomic_mass(symbol): return ATOMIC_DATA.get(symbol, {}).get("mass", 0.0)
def get_atomic_number(symbol): return ATOMIC_DATA.get(symbol, {}).get("atomic_number", 0)

class Molecule:
    def __init__(self, label="unknown_molecule", smiles=None, rdkit_mol=None):
        self.label = label
        self.smiles_string = smiles
        self.rdkit_mol_obj = rdkit_mol
        self._rdkit_error = None
        
        if rdkit_mol:
            self._from_rdkit_mol(rdkit_mol)
        elif smiles:
            self._from_smiles(smiles)

    def __str__(self):
        return f"Molecule(label='{self.label}', SMILES='{self.smiles_string}')"

    def _lazy_load_rdkit(self):
        """Carga RDKit solo cuando es necesario."""
        try:
            from rdkit import Chem
            from rdkit.Chem import AllChem
            return Chem, AllChem
        except ImportError:
            self._rdkit_error = "RDKit no está instalado en el entorno."
            return None, None

    def _from_smiles(self, smiles_str):
        """Crea y procesa una molécula a partir de un string SMILES."""
        Chem, AllChem = self._lazy_load_rdkit()
        if not Chem: return
        
        try:
            mol = Chem.MolFromSmiles(smiles_str)
            if mol is None:
                raise ValueError("SMILES inválido.")
            
            self.smiles_string = smiles_str
            # Añadir hidrógenos explícitos, crucial para la geometría 3D
            mol_with_h = Chem.AddHs(mol)
            # Generar una conformación 3D inicial
            AllChem.EmbedMolecule(mol_with_h, AllChem.ETKDG())
            # Optimizar la geometría con un campo de fuerza simple (UFF)
            AllChem.UFFOptimizeMolecule(mol_with_h)
            
            self.rdkit_mol_obj = mol_with_h
        except Exception as e:
            self._rdkit_error = f"Error al procesar SMILES '{smiles_str}': {e}"
            self.rdkit_mol_obj = None

    def _from_rdkit_mol(self, rdkit_mol_input):
        """Usa un objeto RDKit Mol ya existente."""
        self.rdkit_mol_obj = rdkit_mol_input
        Chem, _ = self._lazy_load_rdkit()
        if Chem and self.rdkit_mol_obj:
            self.smiles_string = Chem.MolToSmiles(self.rdkit_mol_obj)

    def get_rdkit_mol(self):
        return self.rdkit_mol_obj

    def get_xyz(self):
        """Devuelve las coordenadas XYZ de la molécula como un string multilinea."""
        if not self.rdkit_mol_obj: return None
        Chem, _ = self._lazy_load_rdkit()
        if not Chem: return None
        
        try:
            # Obtener la conformación 3D
            conformer = self.rdkit_mol_obj.GetConformer()
            xyz_lines = []
            for atom in self.rdkit_mol_obj.GetAtoms():
                pos = conformer.GetAtomPosition(atom.GetIdx())
                xyz_lines.append(f"{atom.GetSymbol()} {pos.x:.6f} {pos.y:.6f} {pos.z:.6f}")
            return "\n".join(xyz_lines)
        except Exception as e:
            self._rdkit_error = f"Error al extraer coordenadas XYZ: {e}"
            return None
    
    def to_xyz_string(self) -> str or None:
        """Genera formato de archivo XYZ con coordenadas 3D."""
        mol = self.get_rdkit_mol()
        if not mol:
            return None

        try:
            from rdkit.Chem import AllChem
            mol_with_hs = Chem.AddHs(mol)
            AllChem.EmbedMolecule(mol_with_hs, AllChem.ETKDG())
            AllChem.MMFFOptimizeMolecule(mol_with_hs)

            conformer = mol_with_hs.GetConformer()
            xyz_lines = [str(mol_with_hs.GetNumAtoms()), self.label]

            for i in range(mol_with_hs.GetNumAtoms()):
                pos = conformer.GetAtomPosition(i)
                atom = mol_with_hs.GetAtomWithIdx(i)
                xyz_lines.append(f"{atom.GetSymbol()} {pos.x:.4f} {pos.y:.4f} {pos.z:.4f}")

            return "\n".join(xyz_lines)

        except Exception:
            return None

    def get_formal_charge(self):
        if not self.rdkit_mol_obj: return 0
        Chem, _ = self._lazy_load_rdkit()
        if not Chem: return 0
        return Chem.GetFormalCharge(self.rdkit_mol_obj)

    def get_spin_multiplicity(self):
        if not self.rdkit_mol_obj: return 1
        from rdkit.Chem import Descriptors
        num_radical_electrons = Descriptors.NumRadicalElectrons(self.rdkit_mol_obj)
        return num_radical_electrons + 1

class Crystal:
    def __init__(self, label="unknown_crystal", pmg_structure=None):
        self.label = label
        self._pmg_structure_obj = pmg_structure

        if pmg_structure is None:
            try:
                from pymatgen.core import Structure, Lattice
                dummy_lattice = Lattice.cubic(10.0)
                self._pmg_structure_obj = Structure(dummy_lattice, [], [])
            except ImportError:
                self._pmg_structure_obj = None

    @property
    def pmg_structure(self):
        return self._pmg_structure_obj

    @property
    def is_valid(self):
        return self._pmg_structure_obj is not None and self._pmg_structure_obj.num_sites > 0

    @property
    def elements(self):
        return [site.species_string for site in self._pmg_structure_obj.sites] if self.is_valid else []

    @property
    def volume(self):
        return self._pmg_structure_obj.volume if self.is_valid else 0.0

    @property
    def density_g_cm3(self):
        return self._pmg_structure_obj.density if self.is_valid else 0.0

    def get_chemical_formula(self):
        if not self.is_valid: return "Empty"
        return self._pmg_structure_obj.formula.replace(" ", "")

    def to_cif_string(self, comment=None):
        if not self.is_valid: return "# Estructura inválida o vacía"
        from pymatgen.io.cif import CifWriter
        comment = comment or self.label
        cif_writer = CifWriter(self._pmg_structure_obj)
        return f"# GENERADO POR PHYSDECK - {comment}\n{str(cif_writer)}"

    def to_poscar_string(self, comment=None):
        if not self.is_valid: return "# Estructura inválida o vacía"
        from pymatgen.io.vasp import Poscar
        poscar = Poscar(self.pmg_structure)
        poscar.comment = comment or self.label
        return poscar.get_string(direct=True)

    def to_qe_input_cards(self, pseudo_dir: str = "") -> dict:
        """
        Genera las tarjetas de entrada para pw.x de Quantum ESPRESSO.
        Devuelve dict con: nat, ntyp, atomic_species, atomic_positions, cell_parameters.
        """
        if not self.is_valid:
            raise ValueError(f"Crystal '{self.label}' no es válido para generar input QE.")

        pmg = self._pmg_structure_obj

        def _find_pseudo(symbol, pdir):
            if pdir and os.path.isdir(pdir):
                import glob
                for pattern in (f"{symbol}.*", f"{symbol.lower()}.*", f"{symbol.upper()}.*"):
                    matches = sorted(glob.glob(os.path.join(pdir, pattern)))
                    if matches:
                        return os.path.basename(matches[0])
            return f"{symbol}.upf"

        unique_elements = sorted({site.specie.symbol for site in pmg})

        from pymatgen.core import Element
        atomic_species_lines = ["ATOMIC_SPECIES"]
        for sym in unique_elements:
            mass = float(Element(sym).atomic_mass)
            pseudo = _find_pseudo(sym, pseudo_dir)
            atomic_species_lines.append(f"  {sym}  {mass:.4f}  {pseudo}")

        atomic_positions_lines = ["ATOMIC_POSITIONS {crystal}"]
        for site in pmg:
            fc = site.frac_coords
            atomic_positions_lines.append(
                f"  {site.specie.symbol}  {fc[0]:.10f}  {fc[1]:.10f}  {fc[2]:.10f}"
            )

        cell_parameters_lines = ["CELL_PARAMETERS {angstrom}"]
        for vec in pmg.lattice.matrix:
            cell_parameters_lines.append(f"  {vec[0]:.10f}  {vec[1]:.10f}  {vec[2]:.10f}")

        return {
            "nat":               pmg.num_sites,
            "ntyp":              len(unique_elements),
            "atomic_species":    "\n".join(atomic_species_lines),
            "atomic_positions":  "\n".join(atomic_positions_lines),
            "cell_parameters":   "\n".join(cell_parameters_lines),
        }

    def __str__(self):
        if not self.is_valid: return f"Crystal(label='{self.label}', Empty/Invalid)"
        formula = self.get_chemical_formula()
        return f"Crystal(label='{self.label}', formula='{formula}', atoms={self._pmg_structure_obj.num_sites}, vol={self.volume:.2f} Å³)"