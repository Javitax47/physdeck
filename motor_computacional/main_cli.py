# motor_computacional/main_cli.py
import sys
import os

# Añadir el directorio que contiene 'motor_computacional' (debería ser 'PhysDeck') a sys.path
# Esto permite importaciones como 'from motor_computacional.modules import ...'
# y 'from motor_computacional.utils import ...' desde cualquier parte del motor.
current_script_path = os.path.abspath(__file__) # Ruta a main_cli.py
motor_computacional_dir = os.path.dirname(current_script_path) # Ruta a motor_computacional/
project_base_dir = os.path.dirname(motor_computacional_dir) # Ruta a PhysDeck/

if project_base_dir not in sys.path:
    sys.path.insert(0, project_base_dir)
# Si motor_computacional mismo necesita ser explícitamente un punto de inicio para
# importaciones relativas desde scripts ejecutados directamente dentro de él (menos común para importlib)
# if motor_computacional_dir not in sys.path:
#     sys.path.insert(0, motor_computacional_dir)

# Importar los módulos principales del motor usando la ruta absoluta desde project_base_dir
from motor_computacional.modules import module_A_inverse_design, module_B_nuclear, module_C_reactions, module_D_exotic_chem
from motor_computacional.utils.structure_utils import Crystal, Molecule

def display_main_menu():
    print("\n--- MOTOR COMPUTACIONAL DE DESCUBRIMIENTO CIENTÍFICO ---")
    print(" Módulos Disponibles:")
    print("  A. Diseño Inverso de Materiales ('El Arquitecto de Materiales')")
    print("  B. Predicción Nuclear ('El Físico de Partículas Virtual')")
    print("  C. Predicción de Reacciones ('El Oráculo Químico')")
    print("  D. Química Exótica ('El Explorador de lo Desconocido')")
    print("---------------------------------------------------------")
    print("  0. Salir del Motor Computacional")

def get_module_A_specs_cli():
    print("\n--- MÓDULO A: DISEÑO INVERSO DE MATERIALES ---")
    print("Diseñe un material especificando elementos y propiedades objetivo.")
    specs = {"elements": [], "properties": {}}
    
    while True:
        element_str = input(" > Elementos base (ej. C,N,Si separados por comas, o 'list' para ver sugerencias): ").strip()
        if element_str.lower() == 'list':
            print("   Sugerencias: Ti,Al,V (aleación), C,N,B (superduro), Si,O (semiconductor)")
            continue
        if not element_str:
            print("   Debe introducir al menos un elemento.")
            continue
        specs["elements"] = [e.strip().capitalize() for e in element_str.split(',')]
        if all(e for e in specs["elements"]): # Comprobar que no haya strings vacíos
            break
        else:
            print("   Entrada de elementos inválida. Intente de nuevo.")

    print("\nPropiedades Objetivo (nombre de la propiedad, objetivo [max, min, valor numérico], peso [0.0-1.0]):")
    # Propiedades disponibles para Módulo A (inicialmente stubs, luego reales)
    # Estos nombres deben coincidir con los archivos calc_<prop_name>.py en /properties/
    available_props_A = ["density", "hardness", "cohesion_energy", "band_gap", "logp"] 
    print(f"   Propiedades disponibles para optimizar: {', '.join(available_props_A)}")

    while True:
        prop_name = input(f" > Nombre propiedad (de la lista anterior, o 'fin' para terminar): ").strip().lower().replace(" ", "_")
        if prop_name == 'fin':
            if not specs["properties"]:
                print("   Debe añadir al menos una propiedad objetivo.")
                continue
            break
        if prop_name not in available_props_A:
            print(f"   Propiedad '{prop_name}' no reconocida o no implementada aún. Pruebe con: {', '.join(available_props_A)}")
            continue
        
        target_str = input(f"   - Objetivo para '{prop_name}' (max, min, o valor numérico ej. 3.5): ").strip().lower()
        if target_str not in ["max", "min"]:
            try:
                target_val = float(target_str)
                target_spec = target_val
            except ValueError:
                print("     Objetivo inválido. Use 'max', 'min', o un número.")
                continue
        else:
            target_spec = target_str
        
        while True:
            try:
                weight_val = float(input(f"   - Peso para '{prop_name}' (0.0 a 1.0): ").strip())
                if not (0.0 <= weight_val <= 1.0):
                    print("     El peso debe estar entre 0.0 y 1.0.")
                    continue
                break
            except ValueError:
                print("     Peso inválido. Introduzca un número.")
        
        specs["properties"][prop_name] = {"target": target_spec, "weight": weight_val}
        print(f"   Propiedad '{prop_name}' añadida.")
        
    return specs

def get_module_B_specs_cli():
    print("\n--- MÓDULO B: PREDICCIÓN NUCLEAR ---")
    print("Calcule la estabilidad y vida media de isótopos.")
    while True:
        try:
            protons_z = int(input(" > Número de Protones (Z) del elemento: ").strip())
            if protons_z <= 0:
                print("   Z debe ser un entero positivo.")
                continue
            break
        except ValueError:
            print("   Entrada inválida. Introduzca un número entero para Z.")

    range_input = input(" > Rango de Neutrones (N_min,N_max - opcional, ej. 180,190): ").strip()
    neutron_min, neutron_max = None, None
    if range_input:
        try:
            n_min_str, n_max_str = range_input.split(',')
            neutron_min = int(n_min_str.strip())
            neutron_max = int(n_max_str.strip())
            if neutron_min < 0 or neutron_max < neutron_min:
                print("   Rango de neutrones inválido. N_min >= 0 y N_max >= N_min.")
                neutron_min, neutron_max = None, None # Reset
        except ValueError:
            print("   Formato de rango de neutrones inválido. Se usará el rango por defecto.")
            neutron_min, neutron_max = None, None

    return {"protons": protons_z, "neutron_min": neutron_min, "neutron_max": neutron_max}

def get_module_C_specs_cli():
    print("\n--- MÓDULO C: PREDICCIÓN DE REACCIONES ---")
    print("Prediga productos, viabilidad y cinética de reacciones químicas.")
    specs = {"reactants": []}

    while True:
        reactants_str = input(" > Reactivos (SMILES, separados por '.', ej. CC.O=O): ").strip()
        if not reactants_str:
            print("   Debe introducir al menos un reactivo.")
            continue
        specs["reactants"] = [r.strip() for r in reactants_str.split('.')]
        if all(r for r in specs["reactants"]): # Comprobar que no haya strings vacíos
            break
        else:
            print("   Entrada de reactivos inválida. Intente de nuevo.")

    # Opcional: Propiedades objetivo del producto (simplificado por ahora)
    if input(" > ¿Desea especificar propiedades objetivo para el producto? (s/n): ").strip().lower() == 's':
        print("   (Funcionalidad de propiedades objetivo del producto aún en desarrollo para CLI.)")
        # specs["product_properties"] = get_module_A_specs_cli()["properties"] # Reutilizar lógica
        specs["product_properties"] = None # Placeholder
    else:
        specs["product_properties"] = None
        
    return specs

def get_module_D_specs_cli():
    print("\n--- MÓDULO D: QUÍMICA EXÓTICA ---")
    print("Explore la química de elementos superpesados no descubiertos.")
    while True:
        try:
            protons_z = int(input(" > Número dfavaile Protones (Z) del elemento exótico: ").strip())
            if protons_z < 104: # Elementos superpesados suelen empezar después del Lawrencio (103)
                print("   Para química exótica, Z debería ser considerablemente alto (ej. > 110).")
                if input("   ¿Continuar de todas formas? (s/n): ").lower() != 's':
                    return None # El usuario decidió no continuar
            break
        except ValueError:
            print("   Entrada inválida. Introduzca un número entero para Z.")

    other_reactants_list = []
    while True:
        other_reactant_str = input(" > Otro(s) reactivo(s) para reaccionar con el elemento exótico (SMILES, ej. O, F[F], o 'fin'): ").strip()
        if other_reactant_str.lower() == 'fin':
            if not other_reactants_list:
                print("   Debe introducir al menos un reactivo para la química exótica.")
                continue
            break
        if not other_reactant_str:
            print("   Entrada de reactivo inválida.")
            continue
        other_reactants_list.append(other_reactant_str)

    return {"protons_exotic": protons_z, "other_reactants_smiles": other_reactants_list}


def run_motor_cli():
    # Inicializar módulos (cargar modelos, etc. - por ahora vacío)
    print("Inicializando módulos del motor computacional...")
    # module_A_inverse_design.initialize() # Ejemplo si se necesitara
    # module_B_nuclear.initialize()
    # ...

    while True:
        display_main_menu()
        choice = input(" > Seleccione un módulo (A, B, C, D) o 0 para salir: ").strip().upper()
        
        result = None
        if choice == 'A':
            specs_a = get_module_A_specs_cli()
            print(f"\nEjecutando Módulo A con especificaciones: {specs_a}")
            result = module_A_inverse_design.run_stub(specs_a) # Usamos run_stub inicialmente
        elif choice == 'B':
            specs_b = get_module_B_specs_cli()
            print(f"\nEjecutando Módulo B con especificaciones: {specs_b}")
            result = module_B_nuclear.run_stub(specs_b["protons"], specs_b["neutron_min"], specs_b["neutron_max"])
        elif choice == 'C':
            specs_c = get_module_C_specs_cli()
            print(f"\nEjecutando Módulo C con especificaciones: {specs_c}")
            result = module_C_reactions.run_stub(specs_c["reactants"], specs_c.get("product_properties"))
        elif choice == 'D':
            specs_d = get_module_D_specs_cli()
            if specs_d: # Puede ser None si el usuario cancela
                print(f"\nEjecutando Módulo D con especificaciones: {specs_d}")
                result = module_D_exotic_chem.run_stub(specs_d["protons_exotic"], specs_d["other_reactants_smiles"])
        elif choice == '0':
            print("Saliendo del motor computacional.")
            break
        else:
            print("Opción no válida. Por favor, intente de nuevo.")
            continue

        if result is not None:
            print("\n--- RESULTADO DEL MÓDULO ---")
            if isinstance(result, dict):
                for key, value in result.items():
                    if isinstance(value, (Crystal, Molecule)):
                        print(f"  {key.replace('_', ' ').capitalize()}: {str(value)}")
                    elif isinstance(value, float):
                        print(f"  {key.replace('_', ' ').capitalize()}: {value:.4g}")
                    else:
                        print(f"  {key.replace('_', ' ').capitalize()}: {value}")
            else:
                print(result)
            print("----------------------------")

if __name__ == "__main__":
    # Este bloque se ejecutará si main_cli.py es el script principal.
    # Si se importa desde PhysDeck, run_motor_cli() se llamaría desde la GUI de PhysDeck.
    run_motor_cli()