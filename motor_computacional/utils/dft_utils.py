# motor_computacional/utils/dft_utils.py

import os
import subprocess
import shutil

# Importaciones de configuración y utilidades del motor
from ..config_motor import PATHS, DEFAULT_SETTINGS, PSEUDO_DIR_ACTUAL, WORK_DIR_BASE
from .structure_utils import Crystal

# --- IMPORTACIÓN CORREGIDA ---
# Importamos las funciones con los nombres correctos desde parsers.py
from .parsers import parse_qe_vc_relax_output, parse_qe_bands_output

def _generate_pw_input(structure_obj: Crystal, control_params: dict, k_points_grid: list = None, k_path: list = None) -> str:
    """
    Función de ayuda para generar el contenido de un archivo de entrada de pw.x (Quantum ESPRESSO).
    """
    if not PSEUDO_DIR_ACTUAL or not os.path.isdir(PSEUDO_DIR_ACTUAL):
        raise FileNotFoundError(f"Directorio de pseudopotenciales '{PSEUDO_DIR_ACTUAL}' no encontrado o no es un directorio.")

    # Convertir la estructura a formato de tarjeta QE
    qe_cards = structure_obj.to_qe_input_cards(pseudo_dir=PSEUDO_DIR_ACTUAL)
    
    # Namelist &CONTROL
    control_lines = ["&CONTROL"]
    for key, value in control_params.items():
        if isinstance(value, bool):
            control_lines.append(f"  {key} = {'.true.' if value else '.false.'}")
        elif isinstance(value, str):
            control_lines.append(f"  {key} = '{value}'")
        else:
            control_lines.append(f"  {key} = {value}")
    control_lines.append("/")

    # Namelist &SYSTEM
    system_lines = ["&SYSTEM"]
    system_lines.append(f"  ibrav = 0") # Usar siempre la celda proporcionada explícitamente
    system_lines.append(f"  nat = {qe_cards['nat']}")
    system_lines.append(f"  ntyp = {qe_cards['ntyp']}")
    system_lines.append(f"  ecutwfc = {DEFAULT_SETTINGS['DFT_ECUTWFC_RY']}")
    system_lines.append(f"  ecutrho = {DEFAULT_SETTINGS['DFT_ECUTRHO_RY']}")
    system_lines.append(f"  occupations = 'smearing'")
    system_lines.append(f"  smearing = '{DEFAULT_SETTINGS['DFT_SMEARING_TYPE']}'")
    system_lines.append(f"  degauss = {DEFAULT_SETTINGS['DFT_SMEARING_DEGAUSS_RY']}")
    system_lines.append("/")

    # Namelist &ELECTRONS
    electrons_lines = ["&ELECTRONS"]
    electrons_lines.append(f"  mixing_beta = 0.7")
    electrons_lines.append(f"  conv_thr = {DEFAULT_SETTINGS['DFT_CONVERGENCE_THR_RY']}")
    electrons_lines.append("/")
    
    # Namelist &IONS (solo para relajación)
    ions_lines = []
    if control_params.get('calculation') in ['relax', 'vc-relax']:
        ions_lines.append("&IONS")
        ions_lines.append("  ion_dynamics = 'bfgs'")
        ions_lines.append("/")

    # Namelist &CELL (solo para vc-relax)
    cell_lines = []
    if control_params.get('calculation') == 'vc-relax':
        cell_lines.append("&CELL")
        cell_lines.append("  cell_dofree = 'all'")
        cell_lines.append("/")

    # Tarjetas (ATOMIC_SPECIES, ATOMIC_POSITIONS, CELL_PARAMETERS, K_POINTS)
    if k_path:
        # Formato: K_POINTS crystal_b \n num_points \n kx ky kz weight
        k_points_card = f"K_POINTS {{crystal_b}}\n{len(k_path)}"
        for kp in k_path:
            k_points_card += f"\n{kp[0]} {kp[1]} {kp[2]} {kp[3]}"
    else:
        k_grid = k_points_grid if k_points_grid is not None else DEFAULT_SETTINGS['DFT_KPOINTS_GRID']
        k_points_card = f"K_POINTS {{automatic}}\n{k_grid[0]} {k_grid[1]} {k_grid[2]} 0 0 0"

    # Ensamblar todas las partes
    input_parts = [
        "\n".join(control_lines),
        "\n".join(system_lines),
        "\n".join(electrons_lines),
        "\n".join(ions_lines) if ions_lines else "",
        "\n".join(cell_lines) if cell_lines else "",
        qe_cards['atomic_species'],
        qe_cards['atomic_positions'],
        qe_cards['cell_parameters'],
        k_points_card
    ]
    
    return "\n".join(filter(None, input_parts)) # filter(None, ...) elimina strings vacíos


def _run_qe_tool(executable_key: str, input_path: str, output_path: str, timeout_s: int = 1800, abort_event=None):
    """
    Función genérica para ejecutar herramientas de QE (pw.x, bands.x, etc.)
    """
    executable = PATHS.get(executable_key)
    if not executable or not shutil.which(executable):
        raise FileNotFoundError(f"Ejecutable QE '{executable}' no encontrado.")

    cmd = [executable, "-in", input_path]
    
    with open(output_path, 'w') as outfile:
        proc = subprocess.Popen(cmd, stdout=outfile, stderr=outfile, text=True)
        elapsed = 0.0
        while True:
            try:
                proc.wait(timeout=0.5)
                break
            except subprocess.TimeoutExpired:
                elapsed += 0.5
                if abort_event is not None and abort_event.is_set():
                    proc.terminate()
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                    return "aborted"
                if elapsed >= timeout_s:
                    proc.terminate()
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                    raise subprocess.TimeoutExpired(cmd, timeout_s)
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, cmd[0])
    return None


def run_qe_full_band_structure(structure_obj: Crystal, label: str, abort_event=None) -> dict:
    """
    Ejecuta el flujo completo para obtener la estructura de bandas:
    1. SCF (densidad de carga)
    2. BANDS (NSCF en el path de alta simetría)
    3. BANDS.X (recolectar datos para plot)
    """
    workdir = os.path.join(WORK_DIR_BASE, label)
    os.makedirs(workdir, exist_ok=True)
    prefix = "crystal_bands"

    # 1. SCF
    scf_params = {
        'calculation': 'scf', 'prefix': prefix, 'outdir': workdir,
        'pseudo_dir': PSEUDO_DIR_ACTUAL, 'verbosity': 'low'
    }
    scf_in = os.path.join(workdir, "scf.in")
    scf_out = os.path.join(workdir, "scf.out")
    with open(scf_in, 'w') as f: f.write(_generate_pw_input(structure_obj, scf_params))
    
    print(f"  DFT (Bands): Ejecutando SCF...")
    _run_qe_tool("QUANTUM_ESPRESSO_PWSCF", scf_in, scf_out, abort_event=abort_event)

    # 2. BANDS (NSCF on path)
    # Generar un path genérico (p.ej. G-X-M-G para cúbicos, simplificado aquí)
    # En producción se usaría HighSymmKpath de Pymatgen
    generic_path = [
        [0.0, 0.0, 0.0, 10], # Gamma
        [0.5, 0.0, 0.0, 10], # X
        [0.5, 0.5, 0.0, 10], # M
        [0.0, 0.0, 0.0, 1]   # Gamma
    ]
    
    bands_params = scf_params.copy()
    bands_params.update({'calculation': 'bands', 'verbosity': 'high'})
    bands_in = os.path.join(workdir, "bands.in")
    bands_out = os.path.join(workdir, "bands.out")
    with open(bands_in, 'w') as f: 
        f.write(_generate_pw_input(structure_obj, bands_params, k_path=generic_path))
    
    print(f"  DFT (Bands): Ejecutando BANDS (NSCF)...")
    _run_qe_tool("QUANTUM_ESPRESSO_PWSCF", bands_in, bands_out, abort_event=abort_event)

    # 3. BANDS.X
    bands_x_in = os.path.join(workdir, "bands_x.in")
    bands_x_out = os.path.join(workdir, "bands_x.out")
    with open(bands_x_in, 'w') as f:
        f.write(f"&BANDS\n  prefix='{prefix}'\n  outdir='{workdir}'\n  filband='bands.dat'\n/\n")
    
    print(f"  DFT (Bands): Ejecutando BANDS.X...")
    _run_qe_tool("QUANTUM_ESPRESSO_BANDS", bands_x_in, bands_x_out, abort_event=abort_event)

    return {
        "status": "success",
        "bands_data_path": os.path.join(workdir, "bands.dat.gnu"),
        "scf_out": scf_out,
        "nscf_out": bands_out
    }


def _run_pw_x(cmd: list, output_path: str, timeout_s: int = 1800, abort_event=None):
    """
    Runs pw.x writing stdout+stderr to output_path.
    Polls every 0.5 s so abort_event is checked promptly.
    Returns "aborted" if the event is set, None on success.
    Raises subprocess.CalledProcessError on non-zero exit,
    subprocess.TimeoutExpired if timeout_s is exceeded.
    """
    with open(output_path, 'w') as outfile:
        proc = subprocess.Popen(cmd, stdout=outfile, stderr=outfile, text=True)
        elapsed = 0.0
        while True:
            try:
                proc.wait(timeout=0.5)
                break
            except subprocess.TimeoutExpired:
                elapsed += 0.5
                if abort_event is not None and abort_event.is_set():
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                    return "aborted"
                if elapsed >= timeout_s:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                    raise subprocess.TimeoutExpired(cmd, timeout_s)
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, cmd[0])
    return None


def run_qe_relaxation(structure_obj: Crystal, label: str, abort_event=None) -> dict:
    """
    Ejecuta un cálculo de relajación (vc-relax) con Quantum ESPRESSO.
    """
    pw_executable = PATHS.get("QUANTUM_ESPRESSO_PWSCF", "pw.x")
    if not shutil.which(pw_executable):
        return {"status": "error", "error_message": f"Ejecutable '{pw_executable}' no encontrado en el PATH."}

    workdir = os.path.join(WORK_DIR_BASE, label)
    os.makedirs(workdir, exist_ok=True)

    input_path = os.path.join(workdir, "relax.in")
    output_path = os.path.join(workdir, "relax.out")
    final_poscar_path = os.path.join(workdir, "final_structure.vasp")

    control_params = {
        'calculation': 'vc-relax',
        'restart_mode': 'from_scratch',
        'outdir': workdir,
        'pseudo_dir': PSEUDO_DIR_ACTUAL,
        'prefix': 'crystal_relax',
        'verbosity': 'low',
        'wf_collect': True,
        'tprnfor': True,
        'tstress': True,
    }

    input_content = _generate_pw_input(structure_obj, control_params)
    with open(input_path, 'w') as f:
        f.write(input_content)

    print(f"  DFT (Relax): Iniciando cálculo de relajación para '{label}'...")
    try:
        status = _run_pw_x(
            [pw_executable, "-in", input_path], output_path,
            timeout_s=1800, abort_event=abort_event,
        )
        if status == "aborted":
            return {"status": "aborted", "error_message": "Cálculo abortado por el usuario."}
        print(f"  DFT (Relax): Cálculo de QE finalizado.")
    except subprocess.TimeoutExpired:
        return {"status": "error", "error_message": "El cálculo de relajación de QE excedió el tiempo límite."}
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        return {"status": "error", "error_message": f"Fallo en la ejecución de QE: {e}"}

    print(f"  DFT (Relax): Analizando resultados de '{output_path}'...")
    return parse_qe_vc_relax_output(output_path, final_poscar_path)


def run_qe_bands_calculation(structure_obj: Crystal, label: str, abort_event=None) -> dict:
    """
    Ejecuta una secuencia de cálculos de Quantum ESPRESSO (SCF + NSCF) para obtener el band gap.
    """
    pw_executable = PATHS.get("QUANTUM_ESPRESSO_PWSCF", "pw.x")
    if not shutil.which(pw_executable):
        return {"status": "error", "error_message": f"Ejecutable '{pw_executable}' no encontrado en el PATH."}

    workdir = os.path.join(WORK_DIR_BASE, label)
    os.makedirs(workdir, exist_ok=True)

    # --- PASO 1: CÁLCULO SCF ---
    print(f"  DFT (Band Gap): Iniciando cálculo SCF para '{label}'...")
    scf_input_path = os.path.join(workdir, "scf.in")
    scf_output_path = os.path.join(workdir, "scf.out")

    scf_params = {
        'calculation': 'scf', 'restart_mode': 'from_scratch', 'outdir': workdir,
        'pseudo_dir': PSEUDO_DIR_ACTUAL, 'prefix': 'crystal_scf', 'verbosity': 'low',
        'wf_collect': True, 'tprnfor': True, 'tstress': True,
    }

    scf_input_content = _generate_pw_input(structure_obj, scf_params)
    with open(scf_input_path, 'w') as f:
        f.write(scf_input_content)

    try:
        status = _run_pw_x(
            [pw_executable, "-in", scf_input_path], scf_output_path,
            timeout_s=900, abort_event=abort_event,
        )
        if status == "aborted":
            return {"status": "aborted", "error_message": "Cálculo SCF abortado."}
        print(f"  DFT (Band Gap): Cálculo SCF finalizado.")
    except subprocess.TimeoutExpired:
        return {"status": "error", "error_message": "El cálculo SCF para bandas excedió el tiempo límite."}
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        return {"status": "error", "error_message": f"Fallo en la ejecución del SCF de QE: {e}"}

    # --- PASO 2: CÁLCULO NSCF ---
    print(f"  DFT (Band Gap): Iniciando cálculo NSCF (bands) para '{label}'...")
    nscf_input_path = os.path.join(workdir, "nscf.in")
    nscf_output_path = os.path.join(workdir, "nscf.out")

    nscf_params = scf_params.copy()
    nscf_params.update({'calculation': 'bands', 'verbosity': 'high'})

    denser_kpoints = [k * 2 for k in DEFAULT_SETTINGS.get("DFT_KPOINTS_GRID", [2, 2, 2])]

    nscf_input_content = _generate_pw_input(structure_obj, nscf_params, k_points_grid=denser_kpoints)
    with open(nscf_input_path, 'w') as f:
        f.write(nscf_input_content)

    try:
        status = _run_pw_x(
            [pw_executable, "-in", nscf_input_path], nscf_output_path,
            timeout_s=900, abort_event=abort_event,
        )
        if status == "aborted":
            return {"status": "aborted", "error_message": "Cálculo NSCF abortado."}
        print(f"  DFT (Band Gap): Cálculo NSCF finalizado.")
    except subprocess.TimeoutExpired:
        return {"status": "error", "error_message": "El cálculo NSCF para bandas excedió el tiempo límite."}
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        return {"status": "error", "error_message": f"Fallo en la ejecución del NSCF de QE: {e}"}

    # --- PASO 3: PARSEAR LOS RESULTADOS ---
    print(f"  DFT (Band Gap): Analizando resultados...")
    return parse_qe_bands_output(nscf_output_path, scf_output_path)