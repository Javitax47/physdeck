# motor_computacional/utils/qm_utils.py

from motor_computacional.config_motor import DEFAULT_SETTINGS
from motor_computacional.utils.structure_utils import Molecule

try:
    from pyscf import gto, scf, dft
    pyscf_available = True
except ImportError:
    pyscf_available = False

try:
    import psi4
    psi4_available = True
except ImportError:
    psi4_available = False

def run_psi4_energy(molecule: Molecule, label: str):
    if not psi4_available:
        return {"status": "failed", "error_message": "Psi4 no está instalado en el entorno."}

    xyz_string = f"{molecule.get_formal_charge()} {molecule.get_spin_multiplicity()}\n"
    xyz_string += molecule.get_xyz()

    method = DEFAULT_SETTINGS.get("QM_METHOD", "B3LYP")
    basis = DEFAULT_SETTINGS.get("QM_BASIS_SET", "def2-SVP")

    try:
        psi4.core.clean()
        # Redirigir output a un archivo en el workdir si es necesario
        # psi4.set_output_file(f"{label}.psi4.out")
        
        psi4_mol = psi4.geometry(xyz_string)
        psi4.set_options({'basis': basis})
        
        energy = psi4.energy(method)
        return {"status": "success", "final_energy_hartree": energy}
    except Exception as e:
        return {"status": "failed", "error_message": str(e)}


def run_pyscf_single_atom_energy(element_symbol: str) -> dict:
    label = f"single_atom_{element_symbol}"
    try:
        mol = gto.Mole()
        mol.atom = f'{element_symbol} 0 0 0'
        mol.basis = DEFAULT_SETTINGS.get("QM_BASIS_SET", "def2-SVP")
        z = gto.charge(element_symbol)
        mol.spin = z % 2
        mol.build()

        mf = scf.UHF(mol)
        mf.kernel()

        final_energy_ha = mf.e_tot
        return {"status": "success", "element": element_symbol, "energy_hartree": final_energy_ha}

    except Exception as e:
        error_msg = f"Fallo en el cálculo para átomo aislado '{element_symbol}': {e}"
        return {"status": "error", "element": element_symbol, "error_message": error_msg}


def run_pyscf_energy(molecule: Molecule, label: str):
    if not pyscf_available:
        return {"status": "failed", "error_message": "PySCF no está instalado en el entorno."}

    xyz_string = molecule.get_xyz()
    charge = molecule.get_formal_charge()
    spin = molecule.get_spin_multiplicity() - 1

    if xyz_string is None:
        return {"status": "failed", "error_message": f"No se pudo generar la geometría 3D para {molecule.smiles_string}."}

    method = DEFAULT_SETTINGS.get("QM_METHOD", "B3LYP").lower()
    basis = DEFAULT_SETTINGS.get("QM_BASIS_SET", "def2-SVP")

    try:
        mol = gto.Mole()
        mol.atom = xyz_string
        mol.basis = basis
        mol.charge = charge
        mol.spin = spin
        mol.build()

        if 'gga' in method or 'mgga' in method or 'b3lyp' in method:
            mf = dft.RKS(mol)
            mf.xc = method
        else:
            mf = scf.RHF(mol)

        mf.kernel()
        return {"status": "success", "final_energy_hartree": mf.e_tot}

    except Exception as e:
        return {"status": "failed", "error_message": str(e)}
