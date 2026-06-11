# motor_computacional/properties/calc_ml_energy.py

from motor_computacional.utils.structure_utils import Crystal

def calculate(structure_obj: Crystal):
    if hasattr(structure_obj, 'last_ml_energy_ev_per_atom'):
        energy_ev_per_atom = structure_obj.last_ml_energy_ev_per_atom
        if energy_ev_per_atom is not None:
            return energy_ev_per_atom
    return None
