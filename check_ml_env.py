# check_ml_env.py
import sys
import os
import traceback

print(f"--- Verificación del Entorno de ML de PhysDeck ---")
print(f"Python Executable: {sys.executable}")
print("-" * 45)

def check_import(package_name, import_str):
    print(f"Verificando {package_name}... ")
    try:
        exec(import_str)
        print(f"  [ÉXITO] {package_name} importado correctamente.")
        return True
    except ImportError as e:
        print(f"  [FALLO] No se pudo importar {package_name}.")
        print(f"    Error: {e}")
        return False
    except Exception as e_gen:
        print(f"  [FALLO] Ocurrió un error inesperado al importar {package_name}.")
        print(f"    Error: {e_gen}")
        traceback.print_exc()
        return False

# Lista de importaciones esenciales para el relajador de ML
imports_to_check = {
    "PyTorch": "import torch",
    "PyMatGen (Adaptador ASE)": "from pymatgen.io.ase import AseAtomsAdaptor",
    "MATGL (Potencial)": "from matgl.ext.ase import MGLPotential",
    "MATGL (Relajador)": "from matgl.ext.ase import Relaxer"
}

all_successful = True
for name, import_statement in imports_to_check.items():
    if not check_import(name, import_statement):
        all_successful = False

print("-" * 45)
if all_successful:
    print("\nCONCLUSIÓN: Todas las bibliotecas de ML esenciales parecen estar instaladas y son importables.")
else:
    print("\nCONCLUSIÓN: Una o más bibliotecas de ML esenciales fallaron al importar.")
    print("Esto se debe a un problema de instalación dentro del entorno Conda.")
    print("Por favor, siga los pasos de reparación manual basados en el paquete que falló.")