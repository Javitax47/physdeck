# motor_computacional/utils/parsers.py

import os
import re

def parse_qe_vc_relax_output(output_file_path: str, final_poscar_path: str) -> dict:
    """
    Analiza el archivo de salida de un cálculo 'vc-relax' de Quantum ESPRESSO.
    Extrae la energía final y la estructura relajada (guardándola como un archivo POSCAR).

    Args:
        output_file_path (str): Ruta al archivo de salida de QE.
        final_poscar_path (str): Ruta donde se guardará la estructura final en formato POSCAR/VASP.

    Returns:
        dict: Un diccionario con el estado, la energía final y la ruta al archivo POSCAR.
    """
    results = {
        "status": "error",
        "final_energy_ry": None,
        "final_structure_poscar_path": None,
        "error_message": "Análisis del archivo de salida no completado."
    }
    
    try:
        with open(output_file_path, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        results["error_message"] = f"Archivo de salida no encontrado: {output_file_path}"
        return results

    if "JOB DONE" not in content:
        results["error_message"] = "El cálculo de QE no finalizó correctamente (JOB DONE no encontrado)."
        return results

    # 1. Extraer la energía final
    energy_matches = re.findall(r"!\s+total energy\s+=\s+([-\d.]+)\s+Ry", content)
    if not energy_matches:
        results["error_message"] = "No se pudo encontrar la energía total final en el archivo de salida."
        return results
    results["final_energy_ry"] = float(energy_matches[-1])

    # 2. Extraer la estructura final (parámetros de celda y posiciones atómicas)
    cell_match = re.search(r"CELL_PARAMETERS \(angstrom\):\s*\n((?:\s*[-.\d]+\s+[-.\d]+\s+[-.\d]+\s*\n){3})", content)
    # Buscamos la última ocurrencia de ATOMIC_POSITIONS
    pos_matches = list(re.finditer(r"ATOMIC_POSITIONS \(crystal\)\s*\n([\s\S]*?)(?=\n\n|\Z|END)", content))

    if not cell_match or not pos_matches:
        results["error_message"] = "No se pudo encontrar la estructura final (celda o posiciones) en el archivo de salida."
        return results

    final_cell_str = cell_match.group(1)
    final_positions_block = pos_matches[-1].group(1)

    # 3. Extraer la información de las especies atómicas para reconstruir el POSCAR
    species_info = {}
    species_matches = re.findall(r"atomic species\s+valence\s+mass\s+pseudo\s*\n((?:\s*\w+\s+[\d.]+\s+[\d.]+\s+[\w.-]+\s*\n)+)", content)
    if species_matches:
        # Contar cuántos átomos de cada especie hay en la estructura final
        atom_lines = [line.strip() for line in final_positions_block.strip().split('\n')]
        species_order = [line.split()[0] for line in atom_lines]
        species_counts = {spec: species_order.count(spec) for spec in sorted(set(species_order), key=species_order.index)}
        
        # 4. Escribir el archivo POSCAR final
        try:
            with open(final_poscar_path, 'w') as f:
                f.write(f"Final structure from QE relax: {os.path.basename(output_file_path)}\n")
                f.write("1.0\n") # Factor de escala universal
                f.write(final_cell_str) # Parámetros de la celda
                f.write(" ".join(species_counts.keys()) + "\n") # Nombres de las especies
                f.write(" ".join(map(str, species_counts.values())) + "\n") # Conteos de las especies
                f.write("Direct\n") # Coordenadas directas (fraccionales)
                f.write(final_positions_block) # Posiciones atómicas
            
            results["final_structure_poscar_path"] = final_poscar_path
            results["status"] = "success"
            results["error_message"] = "" # Limpiar mensaje de error
            
        except Exception as e:
            results["error_message"] = f"Error al escribir el archivo POSCAR final: {e}"
    
    else:
        results["error_message"] = "No se pudo encontrar la información de las especies atómicas en la salida."
        
    return results


def parse_qe_bands_output(nscf_outfile_path: str, scf_outfile_path: str) -> dict:
    """
    Extrae el band gap y la energía total de los archivos de salida de un cálculo SCF + NSCF.
    """
    results = {
        "status": "error", "band_gap_ev": None, "total_energy_ry": None,
        "error_message": "El análisis del archivo de salida no se completó."
    }

    try:
        with open(nscf_outfile_path, 'r') as f: nscf_content = f.read()
        if "JOB DONE" not in nscf_content:
            results["error_message"] = "El cálculo NSCF (bands) no finalizó correctamente."
            return results
    except FileNotFoundError:
        results["error_message"] = f"Archivo de salida NSCF no encontrado: {nscf_outfile_path}"
        return results

    vbm_match = re.search(r"highest occupied level \(ev\):\s+([-\d.]+)", nscf_content)
    cbm_match = re.search(r"lowest unoccupied level \(ev\):\s+([-\d.]+)", nscf_content)
    fermi_match = re.search(r"the Fermi energy is\s+([-\d.]+)\s+eV", nscf_content)

    if vbm_match and cbm_match:
        vbm_ev, cbm_ev = float(vbm_match.group(1)), float(cbm_match.group(1))
        results["band_gap_ev"] = max(0.0, cbm_ev - vbm_ev)
    elif fermi_match:
        results["band_gap_ev"] = 0.0
    else:
        results["error_message"] = "No se pudo determinar el band gap en la salida NSCF."

    try:
        with open(scf_outfile_path, 'r') as f: scf_content = f.read()
        energy_match = re.findall(r"!\s+total energy\s+=\s+([-\d.]+)\s+Ry", scf_content)
        if energy_match:
            results["total_energy_ry"] = float(energy_match[-1])
            results["status"] = "success"
            if results["band_gap_ev"] is not None:
                results["error_message"] = ""
        else:
            results["error_message"] += " Y la energía total no se encontró en la salida SCF."
    except FileNotFoundError:
        results["error_message"] = f"Archivo de salida SCF no encontrado: {scf_outfile_path}"

    return results