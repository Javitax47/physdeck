# motor_computacional/properties/calc_density.py

from motor_computacional.utils.structure_utils import Crystal, Molecule

def calculate(structure_obj):
    if not isinstance(structure_obj, Crystal):
        return None
    if not structure_obj.is_valid:
        return None
    return structure_obj.density_g_cm3
