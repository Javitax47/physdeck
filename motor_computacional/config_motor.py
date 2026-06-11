# motor_computacional/config_motor.py

import os
import shutil

MOTOR_COMPUTACIONAL_DIR = os.path.dirname(os.path.abspath(__file__))
PHYSDECK_BASE_DIR = os.path.dirname(MOTOR_COMPUTACIONAL_DIR)

DEFAULT_COMPUTATION_MODE = os.getenv("MOTOR_COMP_MODE", "ml_potential")

def find_executable(name, default_path_unix=None, default_path_windows=None):
    env_var = name.upper().replace('.', '_') + "_COMMAND"
    exe_path_env = os.getenv(env_var)
    if exe_path_env and os.path.isfile(exe_path_env):
        return exe_path_env

    if os.name == 'nt' and default_path_windows and os.path.isfile(default_path_windows):
        return default_path_windows
    elif os.name != 'nt' and default_path_unix and os.path.isfile(default_path_unix):
        return default_path_unix

    exe_in_path = shutil.which(name)
    if exe_in_path:
        return exe_in_path

    return name

PATHS = {
    "QUANTUM_ESPRESSO_PWSCF": find_executable("pw.x", "/usr/bin/pw.x"),
    "QUANTUM_ESPRESSO_PHONON": find_executable("ph.x", "/usr/bin/ph.x"),
    "QUANTUM_ESPRESSO_BANDS": find_executable("bands.x", "/usr/bin/bands.x"),
    # Para ORCA (instalado manualmente; define ORCA_COMMAND o añadelo al PATH)
    "ORCA": find_executable("orca"),
    # Para HFBTHO (compilado manualmente; define HFBTHO_MAIN_COMMAND o añadelo al PATH)
    "HFBTHO": find_executable("hfbtho_main"),
}

API_KEYS = {
    "MATERIALS_PROJECT": os.getenv("MP_API_KEY", "TU_MP_API_KEY_AQUI"),
    "NOMAD": os.getenv("NOMAD_API_KEY", "TU_NOMAD_API_KEY_AQUI"),
}

DEFAULT_SETTINGS = {
    "DFT_FUNCTIONAL": "PBE",
    "DFT_ECUTWFC_RY": 60,
    "DFT_ECUTRHO_RY": 240,
    "DFT_KPOINTS_GRID": [4, 4, 4],
    "DFT_CONVERGENCE_THR_RY": 1.0e-6,
    "DFT_SMEARING_TYPE": "gaussian",
    "DFT_SMEARING_DEGAUSS_RY": 0.01,
    "QM_METHOD": "B3LYP",
    "QM_BASIS_SET": "def2-SVP",
    "QM_SOLVENT": None,
    "QM_RELATIVISTIC_METHOD": "ZORA",
    "GA_POPULATION_SIZE": 20,
    "GA_NUM_GENERATIONS": 50,
    "GA_MUTATION_RATE": 0.1,
    "GA_CROSSOVER_RATE": 0.7,
    "NUCLEAR_MODEL_MASS": "FRDM2012",
    "NUCLEAR_MODEL_DECAY": "NuShellX",
}

WORK_DIR_BASE = os.path.join(MOTOR_COMPUTACIONAL_DIR, "motor_workdir")
os.makedirs(WORK_DIR_BASE, exist_ok=True)

_physdeck_base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PSEUDO_DIR_DEFAULT = os.path.join(_physdeck_base_dir, "qe_pseudos")

PSEUDO_DIR_ACTUAL = ""
if os.path.isdir(PSEUDO_DIR_DEFAULT):
    PSEUDO_DIR_ACTUAL = PSEUDO_DIR_DEFAULT
else:
    PSEUDO_DIR_ACTUAL = os.getenv("QE_PSEUDO_DIR", "")
