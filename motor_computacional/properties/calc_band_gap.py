# motor_computacional/properties/calc_band_gap.py

from motor_computacional.utils.structure_utils import Crystal
from motor_computacional.utils import dft_utils

def calculate(structure_obj: Crystal):
    if not isinstance(structure_obj, Crystal) or not structure_obj.is_valid:
        return None

    label = f"bandgap_{structure_obj.label}"
    results = dft_utils.run_qe_bands_calculation(structure_obj, label=label)

    if results.get("status") == "success":
        return results.get("band_gap_ev")
    return None
