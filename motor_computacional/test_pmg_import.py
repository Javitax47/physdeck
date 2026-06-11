print("Intentando importar PyMatGen...")
try:
    from pymatgen.core import Structure
    print("PyMatGen importado exitosamente!")
    print(f"Ubicación de Structure: {Structure.__file__}")
except ImportError as e:
    print(f"Error al importar PyMatGen: {e}")
except Exception as e_other:
    print(f"Otro error durante la importación: {e_other}")

import sys
print("\nRutas en sys.path:")
for p in sys.path:
    print(p)