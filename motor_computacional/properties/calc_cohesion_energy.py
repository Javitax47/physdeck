# motor_computacional/properties/calc_cohesion_energy.py

from motor_computacional.utils.structure_utils import Crystal
from motor_computacional.utils import qm_utils
from collections import Counter

ATOM_ENERGY_CACHE = {}

def calculate(structure_obj: Crystal):
    """
    E_cohesion = E_bulk_por_atomo - suma(n_i * E_atomo_i) / N_total
    """
    if not isinstance(structure_obj, Crystal) or not structure_obj.is_valid:
        return None

    bulk_energy_ev_per_atom = None
    if hasattr(structure_obj, 'last_ml_energy_ev_per_atom') and structure_obj.last_ml_energy_ev_per_atom is not None:
        bulk_energy_ev_per_atom = structure_obj.last_ml_energy_ev_per_atom
    elif hasattr(structure_obj, 'last_dft_energy_ry') and structure_obj.last_dft_energy_ry is not None:
        energy_ry = structure_obj.last_dft_energy_ry
        energy_ev = energy_ry * 13.6057
        bulk_energy_ev_per_atom = energy_ev / structure_obj.pmg_structure.num_sites

    if bulk_energy_ev_per_atom is None:
        return None

    try:
        composition = structure_obj.pmg_structure.composition
        total_atomic_energy_ha = 0
        reduced_comp, factor = composition.get_reduced_composition_and_factor()

        for element, amount in reduced_comp.items():
            element_symbol = element.symbol
            if element_symbol in ATOM_ENERGY_CACHE:
                atom_energy_ha = ATOM_ENERGY_CACHE[element_symbol]
            else:
                result = qm_utils.run_pyscf_single_atom_energy(element_symbol)
                if result["status"] != "success":
                    return None
                atom_energy_ha = result["energy_hartree"]
                ATOM_ENERGY_CACHE[element_symbol] = atom_energy_ha
            total_atomic_energy_ha += amount * atom_energy_ha

        total_atomic_energy_ev = total_atomic_energy_ha * 27.2114  # Hartree a eV
        atomic_energy_ev_per_atom = total_atomic_energy_ev / reduced_comp.num_atoms
        cohesion_energy_ev_per_atom = bulk_energy_ev_per_atom - atomic_energy_ev_per_atom
        return -cohesion_energy_ev_per_atom

    except Exception:
        return None
