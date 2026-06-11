# motor_computacional/modules/module_C_reactions.py

import math
import random
from collections import Counter
from motor_computacional.utils.structure_utils import Molecule
from motor_computacional.utils import qm_utils
from motor_computacional.utils.reaction_predictor import predict_products_rule_based

R_J_MOL_K = 8.314   # J/(mol·K)
T_STD     = 298.15  # K


def calculate_kinetics_advanced(delta_G_reaction_kJ_mol: float, rxn_type: str) -> float:
    """
    Calcula la energía de activación (Ea) usando una relación de Brønsted-Evans-Polanyi (BEP)
    ajustada según el tipo de reacción.
    """
    # Parámetros BEP: Ea = Ea_0 + alpha * delta_G
    # Ea_0: Energía de activación intrínseca (barrera para delta_G = 0)
    # alpha: Sensibilidad a la termodinámica (0 < alpha < 1)
    
    settings = {
        "Combustión":                                   {"Ea_0": 40.0,  "alpha": 0.15},
        "Adición electrofílica (halogenación)":         {"Ea_0": 60.0,  "alpha": 0.25},
        "Síntesis de Haber-Bosch / Fijación de nitrógeno": {"Ea_0": 150.0, "alpha": 0.50},
        "Esterificación (anhídrido + fenol/alcohol)":    {"Ea_0": 70.0,  "alpha": 0.30},
        "Esterificación de Fischer":                    {"Ea_0": 90.0,  "alpha": 0.40},
        "Cicloadición [4+2] (Diels-Alder)":             {"Ea_0": 100.0, "alpha": 0.35},
        "Reacción orgánica (sistema experto)":          {"Ea_0": 85.0,  "alpha": 0.30},
    }

    params = settings.get(rxn_type, settings["Reacción orgánica (sistema experto)"])
    Ea_0 = params["Ea_0"]
    alpha = params["alpha"]

    # Relación BEP refinada
    activation_energy = Ea_0 + alpha * delta_G_reaction_kJ_mol
    
    # Asegurar valores físicamente razonables (Ea > 5 kJ/mol para reacciones moleculares)
    return max(5.0, activation_energy) * random.uniform(0.98, 1.02)


def _classify_reaction(reactants: list, products: list) -> tuple:
    """Returns (reaction_type_str, mechanism_description)."""
    r = " ".join(reactants)
    p = " ".join(products)

    if "O=O" in reactants and any(
        "C(=O)=O" in s or s == "O=C=O" for s in products
    ):
        return (
            "Combustión",
            "Oxidación completa: el hidrocarburo reacciona con O₂ para dar CO₂ y H₂O. "
            "Reacción radical en cadena; altamente exotérmica. "
            "Mecanismo: iniciación → propagación → terminación.",
        )

    has_alkene_reactant = any("=" in s and "C" in s for s in reactants)
    has_halide_product  = any("Cl" in s or "Br" in s for s in products)
    if has_alkene_reactant and has_halide_product:
        return (
            "Adición electrofílica (halogenación)",
            "El halógeno se adiciona a través del doble enlace C=C vía un ion halogenonium "
            "cíclico. Regioselectividad: anti-Markovnikov para radicales, Markovnikov para "
            "protones. Estereoquímica: adición anti (trans).",
        )

    if any(s in ("N#N", "[N+]#[N-]") for s in reactants) and "N" in " ".join(products):
        return (
            "Síntesis de Haber-Bosch / Fijación de nitrógeno",
            "N₂ + 3H₂ → 2NH₃. Catalizador de Fe con Al₂O₃ y K₂O. "
            "T = 400–500 °C, P = 150–300 atm. Equilibrio limitado por Le Chatelier: "
            "alta presión y temperatura moderada optimizan el rendimiento.",
        )

    # Anhydride esterification: one reactant has C(=O)OC linkage (anhydride or ester)
    # and another has an aromatic ring (phenol) or alcohol OH
    has_anhydride = any("(=O)OC" in s for s in reactants)
    has_phenol_or_alcohol = any(
        ("c" in s and s.count("O") >= 1) or
        (("CO" in s or "OC" in s) and "C(=O)" not in s)
        for s in reactants
    )
    if has_anhydride and has_phenol_or_alcohol:
        return (
            "Esterificación (anhídrido + fenol/alcohol)",
            "El grupo fenólico o alcohólico ataca nucleofílicamente al carbono carbonílico "
            "del anhídrido. Un oxígeno del enlace anhídrido parte como ácido carboxílico. "
            "Sin agua como subproducto; más eficiente que la esterificación de Fischer. "
            "Base de la síntesis de la aspirina (Bayer, 1897).",
        )

    reactant_has_acid     = any("C(=O)O" in s or "OC(=O)" in s for s in reactants)
    reactant_has_alcohol  = any(("CO" in s or "OC" in s) and "C(=O)" not in s for s in reactants)
    if reactant_has_acid and reactant_has_alcohol:
        return (
            "Esterificación de Fischer",
            "Condensación de un ácido carboxílico con un alcohol catalizada por ácido (H⁺). "
            "El mecanismo SN2 sobre el carbonilo libera H₂O como subproducto. "
            "Reversible: el equilibrio se desplaza retirando agua (destilación azeotrópica).",
        )

    # Diels-Alder: diene (conjugated C=C-C=C) or pure alkene dienophile
    # Exclude aromatic rings used as phenol marker above
    has_diene = any("C=C" in s and not ("c1" in s or "C(=O)" in s) for s in reactants)
    if has_diene:
        return (
            "Cicloadición [4+2] (Diels-Alder)",
            "El dieno conjugado (sistema 4π) reacciona con el dienófilo (2π) en un estado "
            "de transición cíclico de 6 miembros. Concertada, estereospecífica (retención de "
            "configuración relativa). Regida por FMO (HOMO dieno – LUMO dienófilo).",
        )

    return (
        "Reacción orgánica (sistema experto)",
        "Transformación predicha por las plantillas SMARTS del sistema experto. "
        "El mecanismo exacto depende de las condiciones de reacción (disolvente, T, catalizador).",
    )


def _count_atoms(smiles_list: list) -> Counter:
    """Rough atom count from SMILES without needing RDKit at this level."""
    counts: Counter = Counter()
    for smi in smiles_list:
        for ch in smi:
            if ch.isalpha() and ch.upper() in ("C", "H", "N", "O", "S", "P", "F", "B",
                                                "I", "K", "L", "R"):
                counts[ch.upper()] += 1
    return counts


def run(reactants_smiles_list, product_properties_specs_optional=None):
    candidate_products_smiles = predict_products_rule_based(reactants_smiles_list)

    if not candidate_products_smiles:
        msg = "El sistema experto no encontró una regla de reacción aplicable para estos reactivos."
        return {"message": "Reacción no encontrada.", "interpretation": msg}

    # --- Energías QM ---
    reactant_energies_ha = {}
    total_reactant_energy_ha = 0
    for i, smiles in enumerate(reactants_smiles_list):
        mol = Molecule(label=f"Reactivo {i+1}", smiles=smiles)
        result = qm_utils.run_pyscf_energy(mol, mol.label)
        if result["status"] != "success":
            return {
                "message": "Fallo en el cálculo.",
                "interpretation": f"Fallo al calcular energía para el reactivo {smiles}: {result['error_message']}",
            }
        e_ha = result["final_energy_hartree"]
        reactant_energies_ha[smiles] = e_ha
        total_reactant_energy_ha += e_ha

    product_energies_ha = {}
    total_product_energy_ha = 0
    for i, smiles in enumerate(candidate_products_smiles):
        mol = Molecule(label=f"Producto {i+1}", smiles=smiles)
        result = qm_utils.run_pyscf_energy(mol, mol.label)
        if result["status"] != "success":
            return {
                "message": "Fallo en el cálculo.",
                "interpretation": f"Fallo al calcular energía para el producto {smiles}: {result['error_message']}",
            }
        e_ha = result["final_energy_hartree"]
        product_energies_ha[smiles] = e_ha
        total_product_energy_ha += e_ha

    delta_e_ha  = total_product_energy_ha - total_reactant_energy_ha
    delta_g_val = delta_e_ha * 2625.5          # Ha → kJ/mol

    rxn_type, mechanism_desc = _classify_reaction(
        reactants_smiles_list, candidate_products_smiles
    )
    activation_e_val = calculate_kinetics_advanced(delta_g_val, rxn_type)

    # Equilibrium constant K at 298 K (clamp exponent to avoid math.exp overflow)
    _exp_arg = -delta_g_val * 1000 / (R_J_MOL_K * T_STD)
    if _exp_arg > 700:
        K_298 = float("inf")
    elif _exp_arg < -700:
        K_298 = 0.0
    else:
        K_298 = math.exp(_exp_arg)

    # Yield estimate from K (simplified: x/(1+x) for equimolar)
    if math.isinf(K_298):
        yield_pct = 99.9
    elif K_298 > 0:
        yield_pct = min(99.9, K_298 / (1 + K_298) * 100)
    else:
        yield_pct = 0.0

    # Temperature at which Ea becomes accessible (assuming pre-exponential A = 1e13 s-1, k = 0.01 s-1)
    ln_k_target = math.log(0.01 / 1e13)  # Arrhenius: ln(k/A)
    T_kinetic_K = (-activation_e_val * 1000 / R_J_MOL_K) / ln_k_target
    T_kinetic_C = T_kinetic_K - 273.15

    # Atom balance (rough, from SMILES character counting)
    r_atoms = _count_atoms(reactants_smiles_list)
    p_atoms = _count_atoms(candidate_products_smiles)
    balance_note = "aproximada (basada en SMILES sin expandir hidrógenos implícitos)"

    # Energy per molecule (kJ/mol → eV/molecule: 1 kJ/mol = 0.01036 eV/molecule)
    delta_e_ev = delta_g_val * 0.01036

    # Thermodynamic verdict
    if delta_g_val < -100:   thermo = "Reacción Muy Favorable : fuertemente exergónica"
    elif delta_g_val < -20:  thermo = "Reacción Favorable : débilmente exergónica"
    elif delta_g_val < 20:   thermo = "Reacción en Equilibrio : ΔG ≈ 0"
    elif delta_g_val < 100:  thermo = "Reacción Ligeramente Desfavorable : endergónica"
    else:                    thermo = "Reacción Muy Desfavorable : fuertemente endergónica"

    # Kinetic verdict
    if activation_e_val < 40:    kinetic = "Extremadamente Rápida (casi instantánea o explosiva)"
    elif activation_e_val < 80:  kinetic = "Rápida (procede a temperatura ambiente)"
    elif activation_e_val < 150: kinetic = "Moderada (requiere calentamiento)"
    else:                        kinetic = "Lenta (requiere catalizador o altas temperaturas)"

    rxn_arrow = f"{' + '.join(reactants_smiles_list)}  →  {' + '.join(candidate_products_smiles)}"

    interp = (
        f"REACCIÓN ANALIZADA\n"
        f"{'='*52}\n"
        f"{rxn_arrow}\n\n"

        f"TIPO DE REACCIÓN Y MECANISMO\n"
        f"{'='*52}\n"
        f"Tipo:      {rxn_type}\n"
        f"Mecanismo: {mechanism_desc}\n\n"

        f"ENERGÍAS MOLECULARES (QM : PySCF/STO-3G)\n"
        f"{'='*52}\n"
        + "".join(
            f"  {s:<25} {e*2625.5:+12.2f} kJ/mol\n"
            for s, e in reactant_energies_ha.items()
        )
        + "".join(
            f"  {s:<25} {e*2625.5:+12.2f} kJ/mol\n"
            for s, e in product_energies_ha.items()
        )
        + f"{'─'*44}\n"
        f"  ΔE (productos − reactivos):  {delta_g_val:+.2f} kJ/mol\n"
        f"  ΔE por molécula:             {delta_e_ev:+.4f} eV\n\n"

        f"TERMODINÁMICA\n"
        f"{'='*52}\n"
        f"  ΔG ≈ ΔE:          {delta_g_val:+.2f} kJ/mol\n"
        f"  Veredicto:        {thermo}\n"
        f"  K (298 K):        {'>> 10⁷⁰⁰ (overflow)' if math.isinf(K_298) else f'{K_298:.3e}'}  (K >> 1 → reacción completa)\n"
        f"  Rendimiento est.: {yield_pct:.1f}%  (modelo equimolar simplificado)\n\n"

        f"CINÉTICA\n"
        f"{'='*52}\n"
        f"  Ea estimada:      {activation_e_val:.2f} kJ/mol\n"
        f"  Velocidad:        {kinetic}\n"
        f"  T accesible:      ≈ {T_kinetic_C:.0f} °C  (para k ≈ 0.01 s⁻¹, A = 10¹³ s⁻¹)\n\n"

        f"BALANCE ATÓMICO ({balance_note})\n"
        f"{'='*52}\n"
        f"  Reactivos:  {dict(sorted(r_atoms.items()))}\n"
        f"  Productos:  {dict(sorted(p_atoms.items()))}\n"
        f"  (Nota: balance exacto requiere expansión de hidrógenos implícitos con RDKit)\n"
    )

    final_result = {
        "message": f"Predicción de reacción ({rxn_type}) completada.",
        "reactants_input":               reactants_smiles_list,
        "predicted_products_smiles":     candidate_products_smiles,
        "reaction_type":                 rxn_type,
        "delta_G_reaction_kJ_mol":       delta_g_val,
        "activation_energy_Ea_kJ_mol":   activation_e_val,
        "K_equilibrium_298K":            None if math.isinf(K_298) else K_298,
        "estimated_yield_pct":           yield_pct,
        "interpretation":                interp,
        "visualizable_data": {
            "type":             "reaction",
            "reactants_smiles": reactants_smiles_list,
            "products_smiles":  candidate_products_smiles,
        },
    }
    return final_result
