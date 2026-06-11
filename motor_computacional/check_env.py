# motor_computacional/check_env.py
import sys
import os
print(f"Python Executable: {sys.executable}")
print(f"Python Version: {sys.version}")
print("sys.path:")
for p in sys.path:
    print(f"  - {p}")

print("\nIntentando importar RDKit...")
try:
    from rdkit import Chem
    print("RDKit Chem importado exitosamente!")
    print(f"RDKit instalado en: {os.path.dirname(Chem.__file__)}")
except ImportError as e:
    print(f"FALLO al importar RDKit Chem: {e}")
except Exception as e_gen:
    print(f"FALLO general al importar RDKit: {e_gen}")