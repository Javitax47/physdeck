# motor_computacional/modules/module_B_nuclear.py

import math

# Coeficientes de la fórmula de Weizsäcker (en MeV)
A_V = 15.75  # Término de Volumen
A_S = 17.8   # Término de Superficie
A_C = 0.711  # Término de Coulomb
A_A = 23.7   # Término de Asimetría
A_P = 11.18  # Término de Apareamiento

MAGIC_NUMBERS_Z = {2, 8, 20, 28, 50, 82, 114}
MAGIC_NUMBERS_N = {2, 8, 20, 28, 50, 82, 126, 184}

ELEMENT_DATA = {
    1: ("H", "Hidrógeno"),    2: ("He", "Helio"),        3: ("Li", "Litio"),
    4: ("Be", "Berilio"),     5: ("B", "Boro"),           6: ("C", "Carbono"),
    7: ("N", "Nitrógeno"),    8: ("O", "Oxígeno"),        9: ("F", "Flúor"),
    10: ("Ne", "Neón"),       11: ("Na", "Sodio"),        12: ("Mg", "Magnesio"),
    13: ("Al", "Aluminio"),   14: ("Si", "Silicio"),      15: ("P", "Fósforo"),
    16: ("S", "Azufre"),      17: ("Cl", "Cloro"),        18: ("Ar", "Argón"),
    19: ("K", "Potasio"),     20: ("Ca", "Calcio"),       21: ("Sc", "Escandio"),
    22: ("Ti", "Titanio"),    23: ("V", "Vanadio"),       24: ("Cr", "Cromo"),
    25: ("Mn", "Manganeso"),  26: ("Fe", "Hierro"),       27: ("Co", "Cobalto"),
    28: ("Ni", "Níquel"),     29: ("Cu", "Cobre"),        30: ("Zn", "Zinc"),
    31: ("Ga", "Galio"),      32: ("Ge", "Germanio"),     33: ("As", "Arsénico"),
    34: ("Se", "Selenio"),    35: ("Br", "Bromo"),        36: ("Kr", "Kriptón"),
    37: ("Rb", "Rubidio"),    38: ("Sr", "Estroncio"),    39: ("Y", "Itrio"),
    40: ("Zr", "Circonio"),   41: ("Nb", "Niobio"),       42: ("Mo", "Molibdeno"),
    43: ("Tc", "Tecnecio"),   44: ("Ru", "Rutenio"),      45: ("Rh", "Rodio"),
    46: ("Pd", "Paladio"),    47: ("Ag", "Plata"),        48: ("Cd", "Cadmio"),
    49: ("In", "Indio"),      50: ("Sn", "Estaño"),       51: ("Sb", "Antimonio"),
    52: ("Te", "Telurio"),    53: ("I", "Yodo"),          54: ("Xe", "Xenón"),
    55: ("Cs", "Cesio"),      56: ("Ba", "Bario"),        57: ("La", "Lantano"),
    58: ("Ce", "Cerio"),      59: ("Pr", "Praseodimio"),  60: ("Nd", "Neodimio"),
    61: ("Pm", "Prometio"),   62: ("Sm", "Samario"),      63: ("Eu", "Europio"),
    64: ("Gd", "Gadolinio"),  65: ("Tb", "Terbio"),       66: ("Dy", "Disprosio"),
    67: ("Ho", "Holmio"),     68: ("Er", "Erbio"),        69: ("Tm", "Tulio"),
    70: ("Yb", "Iterbio"),    71: ("Lu", "Lutecio"),      72: ("Hf", "Hafnio"),
    73: ("Ta", "Tantalio"),   74: ("W", "Wolframio"),     75: ("Re", "Renio"),
    76: ("Os", "Osmio"),      77: ("Ir", "Iridio"),       78: ("Pt", "Platino"),
    79: ("Au", "Oro"),        80: ("Hg", "Mercurio"),     81: ("Tl", "Talio"),
    82: ("Pb", "Plomo"),      83: ("Bi", "Bismuto"),      84: ("Po", "Polonio"),
    85: ("At", "Astato"),     86: ("Rn", "Radón"),        87: ("Fr", "Francio"),
    88: ("Ra", "Radio"),      89: ("Ac", "Actinio"),      90: ("Th", "Torio"),
    91: ("Pa", "Protactinio"),92: ("U", "Uranio"),        93: ("Np", "Neptunio"),
    94: ("Pu", "Plutonio"),   95: ("Am", "Americio"),     96: ("Cm", "Curio"),
    97: ("Bk", "Berkelio"),   98: ("Cf", "Californio"),   99: ("Es", "Einstenio"),
    100: ("Fm", "Fermio"),    101: ("Md", "Mendelevio"),  102: ("No", "Nobelio"),
    103: ("Lr", "Lawrencio"), 104: ("Rf", "Rutherfordio"),105: ("Db", "Dubnio"),
    106: ("Sg", "Seaborgio"), 107: ("Bh", "Bohrio"),      108: ("Hs", "Hasio"),
    109: ("Mt", "Meitnerio"), 110: ("Ds", "Darmstadtio"), 111: ("Rg", "Roentgenio"),
    112: ("Cn", "Copernicio"),113: ("Nh", "Nihonio"),     114: ("Fl", "Flerovio"),
    115: ("Mc", "Moscovio"),  116: ("Lv", "Livermorio"),  117: ("Ts", "Teneso"),
    118: ("Og", "Oganesón"),
}


def calculate_binding_energy(Z: int, N: int) -> dict:
    A = Z + N
    if A <= 1:
        return {"total_B_MeV": 0, "B_per_nucleon_MeV": 0,
                "terms": {"volume": 0, "surface": 0, "coulomb": 0, "asymmetry": 0, "pairing": 0}}

    volume_term    =  A_V * A
    surface_term   = -A_S * (A ** (2 / 3))
    coulomb_term   = -A_C * (Z * (Z - 1)) / (A ** (1 / 3))
    asymmetry_term = -A_A * ((N - Z) ** 2) / A

    if Z % 2 == 0 and N % 2 == 0:
        pairing_term =  A_P / (A ** 0.5)
    elif Z % 2 != 0 and N % 2 != 0:
        pairing_term = -A_P / (A ** 0.5)
    else:
        pairing_term = 0.0

    total = volume_term + surface_term + coulomb_term + asymmetry_term + pairing_term
    return {
        "total_B_MeV": total,
        "B_per_nucleon_MeV": total / A,
        "terms": {
            "volume":    volume_term,
            "surface":   surface_term,
            "coulomb":   coulomb_term,
            "asymmetry": asymmetry_term,
            "pairing":   pairing_term,
        },
    }


def predict_decay_mode(Z: int, N: int) -> list:
    A = Z + N
    modes = []

    # Alpha decay: energetically favorable for A > ~150 and Z > 82
    if Z > 82 or A > 200:
        b_parent  = calculate_binding_energy(Z, N)["total_B_MeV"]
        b_alpha   = calculate_binding_energy(2, 2)["total_B_MeV"]
        b_daughter = calculate_binding_energy(Z - 2, N - 2)["total_B_MeV"] if Z >= 2 and N >= 2 else 0
        q_alpha = b_alpha + b_daughter - b_parent
        if q_alpha > 0:
            modes.append(f"Desintegración alfa (Q_alpha = {q_alpha:.2f} MeV)")

    # Spontaneous fission criterion: Z^2/A > 47 (Bohr-Wheeler)
    if A > 0:
        fissility = Z * Z / A
        if fissility > 47:
            modes.append(f"Fisión espontánea posible (Z²/A = {fissility:.1f} > 47)")

    # Beta stability: approximate valley of stability N_eq
    if Z > 0:
        n_eq = Z * (1 + 0.006 * Z)  # rough empirical valley
        delta_n = N - n_eq
        if delta_n > 4:
            modes.append(f"Desintegración beta- (exceso de neutrones: N - N_eq ≈ {delta_n:.0f})")
        elif delta_n < -4:
            modes.append(f"Desintegración beta+ / captura electrónica (déficit de neutrones)")

    # Proton-rich: proton emission possible
    if Z > N and A > 10:
        modes.append("Posible emisión de protón (Z > N)")

    if not modes:
        modes.append("Posiblemente estable o vida media muy larga (núcleo cercano al valle de estabilidad)")

    return modes


def run(protons_z: int, n_min_user: int = None, n_max_user: int = None):
    sym, name = ELEMENT_DATA.get(protons_z, ("?", f"Elemento Z={protons_z}"))

    if n_min_user is not None and n_max_user is not None:
        neutron_range = range(n_min_user, n_max_user + 1)
    else:
        center_n = int(protons_z * 1.5) if protons_z > 50 else int(protons_z * 1.2)
        width = max(10, int(protons_z * 0.2))
        n_min_calc = max(protons_z - 5, center_n - width)
        n_max_calc = center_n + width
        neutron_range = range(n_min_calc, n_max_calc + 1)

    results = []
    for n in neutron_range:
        if n < 0:
            continue
        energy_data = calculate_binding_energy(protons_z, n)
        results.append({
            "protons_Z": protons_z,
            "neutrons_N": n,
            "mass_number_A": protons_z + n,
            "binding_energy_per_nucleon_MeV": energy_data["B_per_nucleon_MeV"],
        })

    if not results:
        return {"message": "No se generaron resultados.",
                "interpretation": "No se encontraron isótopos en el rango especificado."}

    most_stable = max(results, key=lambda x: x["binding_energy_per_nucleon_MeV"])
    Z  = protons_z
    N  = most_stable["neutrons_N"]
    A  = most_stable["mass_number_A"]
    bpa = most_stable["binding_energy_per_nucleon_MeV"]

    # Detailed SEMF breakdown for most stable isotope
    energy_detail = calculate_binding_energy(Z, N)
    terms = energy_detail["terms"]
    B_total = energy_detail["total_B_MeV"]

    # Magic number analysis
    z_magic = Z in MAGIC_NUMBERS_Z
    n_magic = N in MAGIC_NUMBERS_N
    if z_magic and n_magic:
        magic_str = f"DOBLEMENTE MÁGICO (Z={Z} y N={N} son números mágicos) : máxima estabilidad predicha"
    elif z_magic:
        magic_str = f"Z={Z} es número mágico : cierre de capa de protones"
    elif n_magic:
        magic_str = f"N={N} es número mágico : cierre de capa de neutrones"
    else:
        z_near = min(MAGIC_NUMBERS_Z, key=lambda m: abs(m - Z))
        n_near = min(MAGIC_NUMBERS_N, key=lambda m: abs(m - N))
        magic_str = f"Sin cierre de capa. Z más próximo: {z_near} ({abs(Z-z_near):+d}), N más próximo: {n_near} ({abs(N-n_near):+d})"

    # Decay modes
    decay_modes = predict_decay_mode(Z, N)

    # Nuclear size
    R_fm = 1.2 * (A ** (1 / 3))   # nuclear radius in fm
    R_m  = R_fm * 1e-15
    V_m3 = (4 / 3) * math.pi * R_m ** 3
    mass_kg = A * 1.6605e-27       # nucleon mass in kg
    rho_kg_m3 = mass_kg / V_m3 if V_m3 > 0 else 0

    # N/Z ratio
    nz_ratio = N / Z if Z > 0 else 0

    # Fissility
    fissility = Z * Z / A if A > 0 else 0

    # Iron peak reference
    iron_bpa = 8.7935  # experimental Fe-56 B/A in MeV/nucleon
    fraction_iron = (bpa / iron_bpa) * 100 if iron_bpa else 0

    # Pairing type
    if Z % 2 == 0 and N % 2 == 0:
        pairing_type = "even-even (núcleo par-par : más estable estadísticamente)"
    elif Z % 2 != 0 and N % 2 != 0:
        pairing_type = "odd-odd (núcleo impar-impar : menos estable)"
    else:
        pairing_type = "even-odd o odd-even"

    interp = (
        f"IDENTIFICACIÓN DEL ELEMENTO\n"
        f"{'='*50}\n"
        f"Símbolo:    {sym}   (Z = {Z})\n"
        f"Nombre:     {name}\n"
        f"Isótopo más estable predicho: {sym}-{A}  (N = {N})\n"
        f"Paridad:    {pairing_type}\n"
        f"Razón N/Z:  {nz_ratio:.3f}\n\n"

        f"NÚMEROS MÁGICOS\n"
        f"{'='*50}\n"
        f"{magic_str}\n\n"

        f"ENERGÍA DE ENLACE : DESGLOSE WEIZSÄCKER\n"
        f"{'='*50}\n"
        f"Término de volumen:      {terms['volume']:+10.2f} MeV\n"
        f"Término de superficie:   {terms['surface']:+10.2f} MeV\n"
        f"Término de Coulomb:      {terms['coulomb']:+10.2f} MeV\n"
        f"Término de asimetría:    {terms['asymmetry']:+10.2f} MeV\n"
        f"Término de apareamiento: {terms['pairing']:+10.2f} MeV\n"
        f"{'─'*40}\n"
        f"Energía total B({sym}-{A}): {B_total:+.2f} MeV\n"
        f"B/A:                     {bpa:.4f} MeV/nucleón\n"
        f"Pico del hierro (⁵⁶Fe):  {iron_bpa:.4f} MeV/nucleón\n"
        f"Fracción del máximo:     {fraction_iron:.1f} %\n\n"

        f"MODO DE DESINTEGRACIÓN PREDICHO\n"
        f"{'='*50}\n"
        + "\n".join(f"• {m}" for m in decay_modes) + "\n"
        f"Fisibilidad Z²/A = {fissility:.2f}  (umbral Bohr-Wheeler ≈ 47)\n\n"

        f"PROPIEDADES NUCLEARES\n"
        f"{'='*50}\n"
        f"Radio nuclear:    R ≈ {R_fm:.2f} fm  (= 1.2·A^(1/3) fm)\n"
        f"Densidad nuclear: ρ ≈ {rho_kg_m3:.2e} kg/m³\n"
        f"                    (densidad universal ~2.3 × 10¹⁷ kg/m³)\n"
        f"Número atómico:   Z = {Z}\n"
        f"Número másico:    A = {A}\n"
        f"Neutrones:        N = {N}\n"
    )

    final_result = {
        "message": f"Predicción de estabilidad nuclear (SEMF) : {sym} (Z={Z})",
        "element_Z_input": Z,
        "element_symbol": sym,
        "element_name": name,
        "most_stable_isotope_prediction": most_stable,
        "interpretation": interp,
        "visualizable_data": {
            "type": "nuclear_chart",
            "Z": Z,
            "N": N,
            "symbol": sym,
            "neutrons": [r["neutrons_N"] for r in results],
            "b_per_a":  [r["binding_energy_per_nucleon_MeV"] for r in results],
        },
    }

    return final_result
