# motor_computacional/properties/calc_hardness.py

import numpy as np
from motor_computacional.utils.structure_utils import Crystal, ATOMIC_DATA

def calculate(structure: Crystal):
    """
    Modelo semi-empirico basado en densidad de numero de atomos y electronegatividad.
    Rango de salida: 0.1 a 100 GPa.
    """
    if not isinstance(structure, Crystal) or not structure.is_valid:
        return None

    try:
        pmg_struct = structure.pmg_structure
        volume = pmg_struct.volume
        num_atoms = pmg_struct.num_sites

        if num_atoms == 0 or volume < 1e-6:
            return 0.1

        number_density = num_atoms / volume

        electronegativities = []
        covalent_radii = []
        for site in pmg_struct:
            symbol = site.specie.symbol
            if symbol in ATOMIC_DATA:
                electronegativities.append(ATOMIC_DATA[symbol].get("electronegativity_pauling", 1.5))
                covalent_radii.append(ATOMIC_DATA[symbol].get("covalent_radius_pm", 100) / 100.0)
            else:
                electronegativities.append(1.5)
                covalent_radii.append(1.0)

        avg_en = np.mean(electronegativities)
        avg_radius = np.mean(covalent_radii)

        hardness = (30.0 * number_density) * (1 + (avg_en - 1.5)**2) / (avg_radius**0.5)
        hardness *= np.random.uniform(0.95, 1.05)
        return float(np.clip(hardness, 0.1, 100.0))

    except Exception:
        return None
