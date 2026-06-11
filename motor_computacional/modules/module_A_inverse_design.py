# motor_computacional/modules/module_A_inverse_design.py
import importlib
import random
import os
import traceback
import numpy as np
from typing import Union, List, Dict, Any

from motor_computacional.utils.structure_utils import Crystal
from motor_computacional.utils import relax_utils
from motor_computacional.config_motor import DEFAULT_SETTINGS

PMGStructure = None
PMGLattice = None
PMGSpecie = None
PmgElement = None
SpacegroupAnalyzer = None

try:
    from pymatgen.core import Structure as PmgStructure_temp
    PMGStructure = PmgStructure_temp
    from pymatgen.core import Lattice as PmgLattice_temp
    PMGLattice = PmgLattice_temp
    from pymatgen.core.periodic_table import Specie as PmgSpecie_temp, Element as PmgElement_temp
    PMGSpecie = PmgSpecie_temp
    PmgElement = PmgElement_temp
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer as SpacegroupAnalyzer_temp
    SpacegroupAnalyzer = SpacegroupAnalyzer_temp
except ImportError:
    pass
except Exception:
    pass

def normalize_score(value: float, target_spec: Any, prop_name: str) -> float:
    if value is None:
        return 0.0

    REASONABLE_RANGES = {
        "density":         (12.0, 2.0),
        "cohesion_energy": (1.0, -6.0),
        "hardness":        (0.0, 80.0),
        "ml_energy":       (0.0, -7.0),
        "band_gap":        (0.0, 10.0),   # eV: 0 = metal, 10 = aislante de banda ancha
        "total_energy":    (0.0, -10.0),  # eV/átomo
    }

    worst_val, best_val = REASONABLE_RANGES.get(prop_name, (None, None))
    if worst_val is None:
        return 0.5

    if target_spec == "max":
        if value >= best_val: return 1.0
        if value <= worst_val: return 0.0
        return (value - worst_val) / (best_val - worst_val)
    elif target_spec == "min":
        if value <= best_val: return 1.0
        if value >= worst_val: return 0.0
        return (worst_val - value) / (worst_val - best_val)
    elif isinstance(target_spec, (int, float)):
        import math
        target_value = float(target_spec)
        width = abs(target_value * 0.2) if target_value != 0 else 0.2
        return math.exp(-((value - target_value) ** 2) / (2 * width ** 2))
    return 0.5

def calculate_fitness_stub(structure: Crystal, target_properties_specs: dict):
    total_weighted_score = 0.0
    calculated_properties_dict = {}

    if not structure.is_valid:
        return -float('inf'), {"error": "Estructura sin átomos o inválida"}

    min_dist = np.min(structure.pmg_structure.distance_matrix[np.triu_indices(structure.pmg_structure.num_sites, k=1)])
    if min_dist < 0.8:
        penalty = -100 / (min_dist + 1e-6)
        return penalty, {"error": "Distancia interatómica irreal"}

    for prop_name_key, spec_dict in target_properties_specs.items():
        value = None
        try:
            module_path = f"motor_computacional.properties.calc_{prop_name_key}"
            property_module = importlib.import_module(module_path)
            value = property_module.calculate(structure)
            calculated_properties_dict[prop_name_key] = value if value is not None else "Cálculo Falló"
            score = normalize_score(value, spec_dict["target"], prop_name_key)
            weighted_score = score * spec_dict["weight"]
            total_weighted_score += weighted_score
        except ImportError:
            calculated_properties_dict[prop_name_key] = "No Implementado"
        except Exception:
            calculated_properties_dict[prop_name_key] = "Error en Cálculo"
            total_weighted_score -= 1000

    return total_weighted_score, calculated_properties_dict

def generate_initial_population(elements_list: List[str], num_structures: int = 5, min_atoms: int = 2, max_atoms: int = 12) -> List[Crystal]:
    try:
        from pyxtal import pyxtal
    except ImportError:
        return []

    num_ions = [random.randint(1, max(1, max_atoms // len(elements_list))) for _ in elements_list]
    population = []
    attempts = 0
    max_attempts = num_structures * 500

    while len(population) < num_structures and attempts < max_attempts:
        attempts += 1
        try:
            s = pyxtal()
            sg = random.randint(2, 230)
            volume_factor = random.uniform(2.5, 4.0)
            s.from_random(3, sg, elements_list, num_ions, factor=volume_factor)
            if s.valid:
                pmg_struct = s.to_pymatgen()
                label = f"gen0_xtal{len(population)+1}_{pmg_struct.formula.replace(' ','')}"
                crystal_obj = Crystal(label=label, pmg_structure=pmg_struct)
                population.append(crystal_obj)
        except Exception:
            pass

    return population

def mutate_structure_pmg(parent_crystal: Crystal, **kwargs) -> Union[Crystal, None]:
    new_label = kwargs.get("new_label", "mutated_crystal")
    if not parent_crystal.is_valid:
        return None

    pmg_mut_struct = parent_crystal.pmg_structure.copy()
    possible_mutations = ["coord_perturb", "cell_perturb"]
    if pmg_mut_struct.num_sites >= 2:
        possible_mutations.append("atom_swap")
    mutation_type = random.choice(possible_mutations)

    try:
        if mutation_type == "coord_perturb":
            pmg_mut_struct.perturb(distance=random.uniform(0.05, 0.3))
        elif mutation_type == "cell_perturb":
            current_lengths = list(pmg_mut_struct.lattice.abc)
            current_angles = list(pmg_mut_struct.lattice.angles)
            new_lengths = [l * random.uniform(0.95, 1.05) for l in current_lengths]
            new_angles = [a * random.uniform(0.97, 1.03) for a in current_angles]
            pmg_mut_struct.lattice = PMGLattice.from_parameters(*new_lengths, *new_angles)
        elif mutation_type == "atom_swap":
            if pmg_mut_struct.num_sites > 1:
                idx1, idx2 = random.sample(range(pmg_mut_struct.num_sites), 2)
                species1 = pmg_mut_struct[idx1].specie
                species2 = pmg_mut_struct[idx2].specie
                if species1 != species2:
                    pmg_mut_struct.replace(idx1, species2)
                    pmg_mut_struct.replace(idx2, species1)
                else:
                    pmg_mut_struct.perturb(distance=random.uniform(0.05, 0.2))
        return Crystal(label=new_label, pmg_structure=pmg_mut_struct)
    except Exception:
        return None

def evolve_new_population_ga(current_pop_fitness_results: List[Dict[str, Any]],
                             population_target_size: int = 5,
                             available_elements: List[str] = None,
                             elite_size_fraction: float = 0.2,
                             mutation_rate_per_individual: float = 0.8,
                             crossover_rate_per_pair: float = 0.7
                             ) -> List[Crystal]:
    if not current_pop_fitness_results:
        return []

    valid_results = [r for r in current_pop_fitness_results if r.get("score", -float('inf')) > -float('inf')]
    if not valid_results:
        return generate_initial_population(available_elements, num_structures=population_target_size)

    if available_elements is None:
        if valid_results and valid_results[0]["structure"].is_valid:
            available_elements = list(set(valid_results[0]["structure"].elements))
        else:
            available_elements = ['Si']

    sorted_pop_data = sorted(valid_results, key=lambda x: x["score"], reverse=True)
    new_population: List[Crystal] = []

    num_elites = max(1, int(elite_size_fraction * len(sorted_pop_data)))
    num_elites = min(num_elites, len(sorted_pop_data), population_target_size)
    for i in range(num_elites):
        elite_data = sorted_pop_data[i]
        parent_structure = elite_data["structure"]
        if parent_structure.is_valid:
            elite_crystal_copy = Crystal(
                label=f"gen{elite_data.get('generation', 0)+1}_elite{i+1}",
                pmg_structure=parent_structure.pmg_structure.copy()
            )
            new_population.append(elite_crystal_copy)

    def tournament_selection(population_data_list, k=3):
        if not population_data_list:
            return None
        selected_tournament = random.sample(population_data_list, min(k, len(population_data_list)))
        winner_data = max(selected_tournament, key=lambda x: x["score"])
        return winner_data["structure"]

    attempts_to_fill_pop = 0
    max_fill_attempts = (population_target_size - len(new_population)) * 10

    while len(new_population) < population_target_size and attempts_to_fill_pop < max_fill_attempts:
        attempts_to_fill_pop += 1
        parent1 = tournament_selection(sorted_pop_data)
        parent2 = tournament_selection(sorted_pop_data)
        if not parent1 or not parent2:
            continue

        child = None
        if random.random() < crossover_rate_per_pair and parent1.is_valid and parent2.is_valid:
            child = crossover_structures_stub(parent1, parent2, len(new_population) + 1)

        if child is None:
            child = Crystal(label="temp_child", pmg_structure=random.choice([parent1, parent2]).pmg_structure.copy())

        if random.random() < mutation_rate_per_individual:
            mutated_child = mutate_structure_pmg(parent_crystal=child,
                                                 elements_for_change=available_elements,
                                                 new_label=f"gen_next_mut{len(new_population)+1}")
            if mutated_child and mutated_child.is_valid:
                new_population.append(mutated_child)
        else:
            child.label = f"gen_next_nomut{len(new_population)+1}"
            if child.is_valid:
                new_population.append(child)

    while len(new_population) < population_target_size:
        new_random_structs = generate_initial_population(available_elements, num_structures=1)
        if new_random_structs:
            new_rand_struct = new_random_structs[0]
            new_rand_struct.label = f"gen_next_fill_rand{len(new_population)}"
            new_population.append(new_rand_struct)
        else:
            break

    return new_population[:population_target_size]

def crossover_structures_stub(parent1: Crystal, parent2: Crystal, offspring_idx: int) -> Union[Crystal, None]:
    if not parent1.is_valid or not parent2.is_valid:
        return None
    if parent1.pmg_structure.composition != parent2.pmg_structure.composition:
        parent_to_mutate = random.choice([parent1, parent2])
        return mutate_structure_pmg(parent_to_mutate, new_label=f"offspring_c{offspring_idx}_mutP")
    pmg_p1 = parent1.pmg_structure
    pmg_p2 = parent2.pmg_structure
    try:
        cut_point = random.randint(1, pmg_p1.num_sites - 1)
        child_frac_coords = np.vstack((pmg_p1.frac_coords[:cut_point], pmg_p2.frac_coords[cut_point:]))
        child_species = pmg_p1.species
        new_lattice_matrix = (pmg_p1.lattice.matrix + pmg_p2.lattice.matrix) / 2.0
        child_pmg = PMGStructure(new_lattice_matrix, child_species, child_frac_coords)
        return Crystal(label=f"offspring_c{offspring_idx}_pmgX", pmg_structure=child_pmg)
    except Exception:
        return None
    
def _check_full_dft_prerequisites() -> str:
    """Devuelve un mensaje de error si los requisitos de full_dft no están disponibles, o '' si todo está OK."""
    import shutil as _shutil
    from motor_computacional.config_motor import PATHS, PSEUDO_DIR_ACTUAL
    pw_exe = PATHS.get("QUANTUM_ESPRESSO_PWSCF", "pw.x")
    if not _shutil.which(pw_exe):
        return (f"Ejecutable '{pw_exe}' no encontrado en el PATH. "
                "Instale Quantum ESPRESSO o defina PW_X_COMMAND.")
    if not PSEUDO_DIR_ACTUAL or not os.path.isdir(PSEUDO_DIR_ACTUAL):
        return ("Directorio de pseudopotenciales no configurado. "
                "Defina QE_PSEUDO_DIR o cree la carpeta qe_pseudos/ con archivos .upf.")
    pseudo_files = [f for f in os.listdir(PSEUDO_DIR_ACTUAL) if f.lower().endswith(".upf")]
    if not pseudo_files:
        return (f"No se encontraron archivos .upf en '{PSEUDO_DIR_ACTUAL}'. "
                "Descargue pseudopotenciales de pseudo.dft.de o quantum-espresso.org.")
    return ""


def run(target_specs: dict, computation_mode: str, progress_callback=None, abort_event=None):
    if computation_mode == "full_dft":
        prereq_error = _check_full_dft_prerequisites()
        if prereq_error:
            return {
                "message": "Error: Prerequisitos de full_dft no disponibles.",
                "interpretation": (
                    f"El modo 'full_dft' requiere Quantum ESPRESSO instalado y "
                    f"pseudopotenciales configurados.\n\nProblema detectado: {prereq_error}"
                )
            }

    population_size = DEFAULT_SETTINGS.get("GA_POPULATION_SIZE", 20)
    num_generations = DEFAULT_SETTINGS.get("GA_NUM_GENERATIONS", 50)

    population = generate_initial_population(target_specs["elements"], num_structures=population_size)

    if not population:
        return {
            "message": "Error: Falló la generación de la población inicial.",
            "interpretation": "No se pudieron crear estructuras candidatas iniciales. Verifique que PyXtal está instalado y que los elementos solicitados son compatibles."
        }

    best_overall_result = None

    for gen in range(num_generations):
        if abort_event is not None and abort_event.is_set():
            break

        current_generation_fitness_results = []

        if not population:
            break

        for cand_idx, struct_cand in enumerate(population):
            if abort_event is not None and abort_event.is_set():
                break
            relaxed_struct = relax_utils.run_structure_relaxation(
                struct_cand, gen + 1, cand_idx + 1, mode=computation_mode, abort_event=abort_event
            )
            if relaxed_struct:
                score, calc_props = calculate_fitness_stub(relaxed_struct, target_specs["properties"])
                res_entry = {
                    "score": score,
                    "structure": relaxed_struct,
                    "properties": calc_props,
                    "generation": gen + 1,
                    "label": relaxed_struct.label
                }
                current_generation_fitness_results.append(res_entry)
                if best_overall_result is None or (score is not None and score > best_overall_result.get("score", -float('inf'))):
                    best_overall_result = res_entry

        if not current_generation_fitness_results:
            break

        best_in_gen = max(current_generation_fitness_results, key=lambda x: x.get('score', -float('inf')))
        if best_in_gen.get('score') is not None and progress_callback:
            try:
                progress_callback(gen + 1, num_generations, best_in_gen['score'])
            except Exception:
                pass

        if gen < num_generations - 1:
            population = evolve_new_population_ga(
                current_generation_fitness_results,
                population_target_size=len(population),
                available_elements=target_specs["elements"]
            )
            if not population:
                break
    
    if best_overall_result and best_overall_result.get("structure"):
        final_result = {
            "message": f"Optimización ({computation_mode}) completada.",
            "best_candidate_label": best_overall_result["structure"].label,
            "best_fitness_score": best_overall_result["score"],
            "best_properties": best_overall_result["properties"],
            "found_in_generation": best_overall_result["generation"],
            "best_structure_info": str(best_overall_result["structure"]),
            "best_structure_poscar": best_overall_result["structure"].to_poscar_string()
        }
        
        # --- LÓGICA DE INTERPRETACIÓN DETALLADA ---
        best_props = final_result.get('best_properties', {})
        target_props = target_specs.get('properties', {})
        
        prop_strings = []
        for prop_name, spec in target_props.items():
            target_str = str(spec.get('target')).upper()
            weight_str = f"(Peso: {spec.get('weight', 0):.2f})"
            
            value = best_props.get(prop_name)
            
            unit = ""
            if "density" in prop_name: unit = " g/cm³"
            elif "energy" in prop_name: unit = " eV/átomo"
            elif "hardness" in prop_name: unit = " GPa"
            elif "band_gap" in prop_name: unit = " eV"
            
            if isinstance(value, (float, np.floating)):
                value_str = f"{value:.3f}{unit}"
            else:
                value_str = str(value)

            prop_strings.append(f"  - Objetivo: {prop_name.replace('_', ' ').capitalize()} ({target_str}) {weight_str} -> Resultado: {value_str}")

        prop_text = "\n".join(prop_strings)

        interp = (
            f"**Análisis de la Optimización (Modo: {computation_mode.upper()})**\n\n"
            f"Tras explorar el espacio de configuraciones atómicas durante {num_generations} generaciones, el algoritmo genético ha identificado la estructura **'{final_result['best_candidate_label']}'** como la candidata óptima.\n\n"
            f"Esta estructura, con fórmula química **{final_result['best_structure_info'].split('formula=')[1].split(',')[0]}**, fue encontrada en la generación {final_result['found_in_generation']} y alcanzó la máxima puntuación de fitness de **{final_result.get('best_fitness_score', 0):.4f}**.\n\n"
            f"**Comparación de Propiedades Objetivo vs. Resultado:**\n{prop_text}\n\n"
            f"**Conclusión:**\n"
            f"La estructura propuesta representa el mejor compromiso encontrado por el algoritmo para satisfacer simultáneamente los objetivos definidos. Un fitness score cercano al peso total indica un excelente cumplimiento de las metas. El siguiente paso recomendado sería validar esta estructura teórica mediante cálculos de mayor precisión o, en última instancia, intentar su síntesis experimental."
        )
        final_result["interpretation"] = interp
        
        return final_result
        
    else:
        final_result = {"message": f"Optimización ({computation_mode}) completada, no se encontró candidato viable."}
        final_result["interpretation"] = (
            "La optimización finalizó sin encontrar ninguna estructura candidata que cumpliera los criterios básicos de viabilidad.\n\n"
            "Esto puede ocurrir si los objetivos son demasiado restrictivos o si el espacio de búsqueda es muy complejo.\n\n"
            "Sugerencias:\n"
            "- Intente con una combinación de elementos diferente.\n"
            "- Aumente el número de generaciones o el tamaño de la población.\n"
            "- Revise los objetivos de optimización."
        )
        return final_result