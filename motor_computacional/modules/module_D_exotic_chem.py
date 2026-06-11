# motor_computacional/modules/module_D_exotic_chem.py

import random
from motor_computacional.modules import module_B_nuclear
from motor_computacional.modules.module_B_nuclear import (
    ELEMENT_DATA, MAGIC_NUMBERS_Z, MAGIC_NUMBERS_N,
    calculate_binding_energy, predict_decay_mode,
)


def predict_electron_config_and_chem(Z: int) -> dict:
    if Z > 118:    period = 8
    elif Z > 86:   period = 7
    elif Z > 54:   period = 6
    else:          period = 5

    group = 0
    block = ""

    if Z in (119, 120):
        group = Z - 118
        block = "s"
    elif 121 <= Z <= 138:
        group = 3
        block = "g"

    config_str = "[Og] "
    if Z >= 119:
        config_str += "8s² " if Z >= 120 else "8s¹ "
    if Z >= 121:
        config_str += f"5g¹⁸ " if Z >= 138 else f"5g{Z - 120} "
        config_str += "..."

    if Z == 119:
        chem_desc = (
            "Metal alcalino del 8º periodo. Extremadamente reactivo, probablemente "
            "más que el Francio. Estado de oxidación esperado: +1. "
            "Los efectos relativistas contraen el orbital 8s¹, aumentando la energía "
            "de ionización respecto a lo esperado por la tendencia periódica."
        )
    elif Z == 120:
        chem_desc = (
            "Metal alcalinotérreo del 8º periodo. Muy reactivo. "
            "Estado de oxidación esperado: +2. "
            "Contracción relativista del 8s² eleva el potencial de ionización. "
            "Esperado que forme óxidos del tipo UbnO similares al BaO."
        )
    elif 121 <= Z <= 138:
        chem_desc = (
            f"Elemento del bloque 'g' (superactínido, posición {Z - 120} en el llenado 5g). "
            f"Química extremadamente compleja con múltiples estados de oxidación posibles "
            f"debido a la cercanía de los orbitales 8s, 5g, 6f y 7d. "
            f"Podría exhibir estados de oxidación de +3 a +8 inusualmente altos. "
            f"Análogo más cercano: los actínidos 5f (Th–Lr)."
        )
    else:
        chem_desc = (
            "Comportamiento altamente especulativo. "
            "Las correcciones relativistas de Dirac-Fock modifican sustancialmente "
            "las energías orbitales respecto a la escala no relativista de Hartree-Fock."
        )

    # Relativistic correction descriptors
    rel_contraction = 1 - 0.003 * (Z - 118)  # rough fraction (dimensionless)
    ip1_ev = max(1.5, 4.5 + (Z - 118) * 0.3 + random.uniform(-0.3, 0.3))

    return {
        "predicted_period":                   period,
        "predicted_group":                    group if group > 0 else "N/A (bloque g/f)",
        "predicted_block":                    block,
        "simulated_electron_config":          config_str,
        "simulated_ionization_potential_1st_eV": round(ip1_ev, 2),
        "relativistic_radial_contraction_est": f"{(1 - rel_contraction)*100:.1f}%",
        "predicted_chemical_behavior":        chem_desc,
    }


def run(protons_exotic_z: int, other_reactants_smiles_list: list):
    nuclear_stability_info = module_B_nuclear.run(protons_exotic_z)

    if ("error" in nuclear_stability_info
            or "most_stable_isotope_prediction" not in nuclear_stability_info):
        return {
            "message": "Error en la predicción nuclear para el elemento exótico.",
            "nuclear_module_output": nuclear_stability_info,
            "interpretation": (
                "No se pudo determinar el isótopo más estable del elemento exótico, "
                "por lo que no se pueden continuar las predicciones químicas."
            ),
        }

    # Extract nuclear chart data before it gets buried
    b_vis           = nuclear_stability_info.get("visualizable_data", {})
    chart_neutrons  = b_vis.get("neutrons", [])
    chart_b_per_a   = b_vis.get("b_per_a", [])

    stable_iso      = nuclear_stability_info["most_stable_isotope_prediction"]
    stable_n        = stable_iso["neutrons_N"]
    stable_a        = stable_iso["mass_number_A"]
    stable_bpa      = stable_iso["binding_energy_per_nucleon_MeV"]

    sym, elem_name = ELEMENT_DATA.get(protons_exotic_z, ("?", f"Z={protons_exotic_z}"))
    Z = protons_exotic_z

    # Full SEMF breakdown for the most stable isotope
    energy_detail   = calculate_binding_energy(Z, stable_n)
    terms           = energy_detail["terms"]
    B_total         = energy_detail["total_B_MeV"]

    # Magic number analysis
    z_magic = Z in MAGIC_NUMBERS_Z
    n_magic = stable_n in MAGIC_NUMBERS_N
    if z_magic and n_magic:
        magic_str = f"DOBLEMENTE MÁGICO (Z={Z} y N={stable_n})"
    elif z_magic:
        magic_str = f"Z={Z} es número mágico"
    elif n_magic:
        magic_str = f"N={stable_n} es número mágico"
    else:
        z_near = min(MAGIC_NUMBERS_Z, key=lambda m: abs(m - Z))
        n_near = min(MAGIC_NUMBERS_N, key=lambda m: abs(m - stable_n))
        magic_str = (f"Sin cierre completo de capa. "
                     f"Z más próximo: {z_near} ({abs(Z-z_near):+d}), "
                     f"N más próximo: {n_near} ({abs(stable_n-n_near):+d})")

    decay_modes = predict_decay_mode(Z, stable_n)

    # Nuclear size
    import math
    R_fm    = 1.2 * (stable_a ** (1/3))
    R_m     = R_fm * 1e-15
    rho     = (stable_a * 1.6605e-27) / (4/3 * math.pi * R_m**3)

    # Electron config and chemistry
    atom_char = predict_electron_config_and_chem(Z)

    # Reaction prediction stub
    exotic_symbol = "[Ubn]"
    full_reactants = [exotic_symbol] + other_reactants_smiles_list

    def _predict_stub(z, reactants):
        if "O" in reactants or "O=O" in reactants:
            return ["[Ubn+2]", "[O-2]"] if z == 120 else ["[Ubn+4]", "[O-2]", "[O-2]"]
        return ["Reacción desconocida"]

    predicted_products = _predict_stub(Z, other_reactants_smiles_list)
    reactants_str = " + ".join(full_reactants)
    products_str  = " + ".join(predicted_products)

    interp = (
        f"ANÁLISIS INTEGRAL DEL ELEMENTO EXÓTICO  {sym} (Z={Z})\n"
        f"{'='*56}\n"
        f"Nombre hipotético: {elem_name}\n"
        f"Isótopo más estable predicho: {sym}-{stable_a}  (N = {stable_n})\n\n"

        f"SECCIÓN I : NÚCLEO ATÓMICO (FÍSICA NUCLEAR)\n"
        f"{'='*56}\n"
        f"Números mágicos:   {magic_str}\n\n"
        f"Desglose Weizsäcker para {sym}-{stable_a}:\n"
        f"  Término de volumen:      {terms['volume']:+10.2f} MeV\n"
        f"  Término de superficie:   {terms['surface']:+10.2f} MeV\n"
        f"  Término de Coulomb:      {terms['coulomb']:+10.2f} MeV\n"
        f"  Término de asimetría:    {terms['asymmetry']:+10.2f} MeV\n"
        f"  Término de apareamiento: {terms['pairing']:+10.2f} MeV\n"
        f"  {'─'*40}\n"
        f"  B({sym}-{stable_a}) total: {B_total:+.2f} MeV\n"
        f"  B/A:               {stable_bpa:.4f} MeV/nucleón\n\n"
        f"Propiedades nucleares:\n"
        f"  Radio nuclear:    R ≈ {R_fm:.2f} fm\n"
        f"  Densidad nuclear: ρ ≈ {rho:.2e} kg/m³\n"
        f"  Razón N/Z:        {stable_n/Z:.3f}\n"
        f"  Z²/A (fissility): {Z*Z/stable_a:.2f}  (umbral Bohr-Wheeler ≈ 47)\n\n"
        f"Modos de desintegración predichos:\n"
        + "".join(f"  • {m}\n" for m in decay_modes)
        + "\n"

        f"SECCIÓN II : NUBE ELECTRÓNICA (QUÍMICA CUÁNTICA)\n"
        f"{'='*56}\n"
        f"Ubicación teórica:     Periodo {atom_char['predicted_period']}, "
        f"Bloque '{atom_char['predicted_block']}'\n"
        f"Config. electrónica:   {atom_char['simulated_electron_config']}\n"
        f"IP₁ simulado:          {atom_char['simulated_ionization_potential_1st_eV']:.2f} eV\n"
        f"Contracción relativ.:  {atom_char['relativistic_radial_contraction_est']} del radio no-relativista\n\n"
        f"Comportamiento químico predicho:\n"
        f"  {atom_char['predicted_chemical_behavior']}\n\n"

        f"SECCIÓN III : REACTIVIDAD SIMULADA\n"
        f"{'='*56}\n"
        f"  {reactants_str}  →  {products_str}\n"
        f"  Los cálculos de energía exactos no son posibles para elementos sin\n"
        f"  pseudopotenciales DFT disponibles. La predicción se basa en analogías\n"
        f"  periódicas con los elementos del mismo grupo/bloque.\n"
    )

    final_result = {
        "message":      f"Análisis de química exótica completado : {sym} (Z={Z})",
        "element_Z":    Z,
        "element_symbol": sym,
        "element_name": elem_name,
        "nuclear_stability_prediction":  nuclear_stability_info,
        "atomic_chemical_characterization": atom_char,
        "predicted_reaction": {
            "reactants":          full_reactants,
            "predicted_products": predicted_products,
        },
        "interpretation": interp,
        "visualizable_data": {
            "type": "exotic_chemistry_result",
            "nuclear_chart_data": {
                "Z":       Z,
                "N":       stable_n,
                "symbol":  sym,
                "neutrons": chart_neutrons,
                "b_per_a":  chart_b_per_a,
            },
            "atom_schematic": {"Z": Z, "N": stable_n},
            "reaction_molecules": {
                "reactants_smiles": full_reactants,
                "products_smiles":  predicted_products,
            },
        },
    }
    return final_result
