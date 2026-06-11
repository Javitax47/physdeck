"""
nuke_sim_physics.py
Funciones fisicas puras para el simulador de efectos catastróficos.
Sin dependencias de GUI; todas las funciones aceptan escalares y devuelven escalares/dicts.

Referencias:
  Glasstone & Dolan (1977). The Effects of Nuclear Weapons. 3rd ed.
  Brode (1968). Review of nuclear weapons effects. Ann. Rev. Nucl. Sci.
  Martin (1976). Pasquill-Turner dispersion scheme. Atmos. Environ.
"""
import math

# ---------------------------------------------------------------------------
# Blast / Fireball
# ---------------------------------------------------------------------------

def fireball_radius_m(yield_kt, hob_m=0.0):
    """
    Fireball radius (metres).  R = 48 * Y^(1/3) * factor
    Surface burst (hob_m=0): factor = 1.25 (reflection enhancement).
    Near-surface: factor interpolates between 1.0 and 1.25.
    """
    if yield_kt <= 0:
        return 0.0
    R_fb = 48.0 * (yield_kt ** (1.0 / 3.0))
    if hob_m == 0:
        factor = 1.25
    elif R_fb > 1e-6 and hob_m < R_fb:
        factor = 1.0 + 0.25 * (1.0 - hob_m / R_fb) ** 2
    else:
        factor = 1.0
    return R_fb * factor


def blast_pressure_radii_m(yield_kt, partition_blast=0.5, hob_m=0.0):
    """
    Overpressure effect radii (metres) keyed by level.
    Coefficients from Glasstone & Dolan (Hopkinson-Cranz scaling).
    Returns dict with keys: '20psi', '10psi', '5psi', '2psi', '1psi'.
    """
    if yield_kt <= 0:
        return {k: 0.0 for k in ("20psi", "10psi", "5psi", "2psi", "1psi")}
    Y_eff = yield_kt * (partition_blast / 0.5)
    ground = 1.1 if hob_m == 0 else 1.0
    cbrt = Y_eff ** (1.0 / 3.0)
    return {
        "20psi": 180.0  * cbrt * ground,
        "10psi": 280.0  * cbrt * ground,
        "5psi":  450.0  * cbrt * ground,
        "2psi":  700.0  * cbrt * ground,
        "1psi":  1000.0 * cbrt * ground,
    }


# ---------------------------------------------------------------------------
# Thermal radiation
# ---------------------------------------------------------------------------

def thermal_radius_m(yield_kt, threshold_cal_cm2,
                     partition_thermal=0.35, vis_km=40.0, hob_m=0.0):
    """
    Thermal injury radius (metres) for a given fluence threshold (cal/cm²).
    Uses inverse-square law with Pasquill atmospheric visibility attenuation.
    Typical thresholds: 5 cal/cm² (3rd-degree), 2.5 (2nd-degree), 1.2 (1st-degree).
    """
    if yield_kt <= 0 or threshold_cal_cm2 <= 0:
        return 0.0
    Y_eff = yield_kt * (partition_thermal / 0.35)
    if   vis_km >= 40: T_factor = 0.85
    elif vis_km >= 15: T_factor = 0.70
    elif vis_km >= 8:  T_factor = 0.55
    elif vis_km >= 3:  T_factor = 0.40
    else:              T_factor = 0.25
    surface = 1.4 if hob_m == 0 else 1.0
    numerator   = Y_eff * surface * 1e12 * T_factor
    denominator = 4.0 * math.pi * threshold_cal_cm2
    R2 = numerator / denominator
    return math.sqrt(R2) / 100.0 if R2 > 0 else 0.0


# ---------------------------------------------------------------------------
# Prompt (immediate) ionising radiation
# ---------------------------------------------------------------------------

def prompt_radiation_radii_m(yield_kt, partition_prompt=0.05,
                              fission_fraction=1.0, neutron_bomb=False):
    """
    Prompt ionising radiation radii (metres).
    Uses Brode (1968) Y^0.22 empirical scaling.
    Returns (r_500rem, r_150rem): LD50 radius and radiation-sickness radius.
    """
    Y_eff = yield_kt * (partition_prompt / 0.05) * fission_fraction
    if neutron_bomb:
        Y_eff *= 5.0
    if Y_eff < 1e-6:
        return 0.0, 0.0
    r500 = 750.0 * (Y_eff ** 0.22)
    return r500, r500 * 1.30


# ---------------------------------------------------------------------------
# Dispersion atmosferica - Pasquill-Gifford / Martin 1976
# ---------------------------------------------------------------------------

_SY_COEFFS = {
    'A': (0.22, 0.894), 'B': (0.16, 0.894), 'C': (0.11, 0.894),
    'D': (0.08, 0.894), 'E': (0.06, 0.894), 'F': (0.04, 0.894),
}

# C-F: (a1, b1, a2, b2) para x<1 km y x>=1 km; A-B: (c,) lineal
_SZ_COEFFS = {
    'A': (0.20,),
    'B': (0.12,),
    'C': (0.08,  0.947, 0.15,  0.35),
    'D': (0.06,  0.895, 0.465, 0.177),
    'E': (0.03,  0.895, 0.518, 0.13),
    'F': (0.016, 0.895, 0.612, 0.09),
}


def pasquill_gifford_sigmas(x_m, stability_class):
    """
    Horizontal (sigma_y) and vertical (sigma_z) dispersion coefficients
    in metres using Martin (1976) parameterisation of Pasquill-Gifford.
    stability_class: 'A' (very unstable) … 'F' (very stable).
    Returns (sigma_y, sigma_z), both >= 0.01 m.
    """
    if x_m <= 0:
        return 0.0, 0.0
    s = stability_class.upper()
    if s not in _SY_COEFFS:
        s = 'D'
    x_km = x_m / 1000.0
    a_y, b_y = _SY_COEFFS[s]
    sigma_y = max(0.01, a_y * (x_km ** b_y) * 1000.0)
    c = _SZ_COEFFS[s]
    if len(c) == 1:
        sigma_z = max(0.01, c[0] * x_m)
    else:
        a1, b1, a2, b2 = c
        if x_km < 1.0:
            sigma_z = max(0.01, a1 * (x_km ** b1) * 1000.0)
        else:
            sigma_z = max(0.01, a2 * (x_km ** b2) * 1000.0)
    return sigma_y, sigma_z
