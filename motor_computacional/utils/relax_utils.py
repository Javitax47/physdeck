# motor_computacional/utils/relax_utils.py

import os
import traceback
from motor_computacional.utils.structure_utils import Crystal
from motor_computacional.utils import dft_utils

ml_relaxer_available = False
CHGNetCalculator = None
ASEAtoms = None
FIRE = None

try:
    from chgnet.model.dynamics import CHGNetCalculator
    from ase import Atoms as ASEAtoms
    from ase.optimize import FIRE
    ml_relaxer_available = True
except ImportError:
    pass
except Exception:
    pass


def run_structure_relaxation(structure: Crystal, generation: int, candidate_index: int, mode: str, abort_event=None):
    if not structure.is_valid:
        return None

    if mode == "ml_potential":
        if not ml_relaxer_available:
            return None

        try:
            from pymatgen.io.ase import AseAtomsAdaptor

            if structure.pmg_structure.is_ordered:
                try:
                    neighbors = structure.pmg_structure.get_all_neighbors(r=6.0)
                    if any(not n for n in neighbors):
                        return None
                except Exception:
                    pass

            calculator = CHGNetCalculator()
            ase_atoms = AseAtomsAdaptor.get_atoms(structure.pmg_structure)
            ase_atoms.calc = calculator
            optimizer = FIRE(ase_atoms, trajectory='temp_traj.traj')
            optimizer.run(fmax=0.05, steps=200)

            final_ase_atoms = ase_atoms
            final_pmg_structure = AseAtomsAdaptor.get_structure(final_ase_atoms)
            new_label = f"gen{generation}_cand{candidate_index}_{final_pmg_structure.formula.replace(' ','')}_relaxedML"
            relaxed_crystal = Crystal(label=new_label, pmg_structure=final_pmg_structure)
            final_energy_ml = final_ase_atoms.get_potential_energy()
            relaxed_crystal.last_ml_energy_ev_per_atom = final_energy_ml / len(final_ase_atoms)

            if os.path.exists('temp_traj.traj'):
                os.remove('temp_traj.traj')
            return relaxed_crystal

        except Exception:
            if os.path.exists('temp_traj.traj'):
                os.remove('temp_traj.traj')
            return None

    elif mode == "full_dft":
        dft_label = f"gen{generation}_cand{candidate_index}"
        dft_results = dft_utils.run_qe_relaxation(structure, label=dft_label, abort_event=abort_event)
        if dft_results.get("status") in ("aborted",):
            return None
        if dft_results.get("status") == "success" and dft_results.get("final_structure"):
            final_pmg_struct = dft_results["final_structure"]
            relaxed_crystal = Crystal(
                label=f"gen{generation}_cand{candidate_index}_{final_pmg_struct.formula.replace(' ','')}_relaxedDFT",
                pmg_structure=final_pmg_struct
            )
            relaxed_crystal.last_dft_energy_ry = dft_results.get("final_energy_ry")
            return relaxed_crystal
        return None

    else:  # lightweight_pi
        pmg_struct_copy = structure.pmg_structure.copy()
        num_atoms = pmg_struct_copy.num_sites
        if num_atoms == 0:
            return None
        pmg_struct_copy.scale_lattice(num_atoms * 15.0)
        new_label = f"gen{generation}_cand{candidate_index}_{pmg_struct_copy.formula.replace(' ','')}_relaxed"
        return Crystal(label=new_label, pmg_structure=pmg_struct_copy)
