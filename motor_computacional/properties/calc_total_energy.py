# motor_computacional/properties/calc_total_energy.py

from motor_computacional.utils.structure_utils import Crystal

def calculate(structure_obj: Crystal):
    if hasattr(structure_obj, 'last_dft_energy_ry'):
        energy_ry = structure_obj.last_dft_energy_ry
        if energy_ry is not None:
            energy_ev = energy_ry * 13.6057
            return energy_ev / structure_obj.pmg_structure.num_sites
    return None
