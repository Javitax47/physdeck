"""
T10 : NukeSim: física de efectos catastróficos
Tier 1: nuke_sim_physics.py : funciones puras sin dependencias GUI.
Verifica escalado físico, relaciones de orden y fórmulas de Glasstone & Dolan.
"""
import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# Test functions
# ---------------------------------------------------------------------------

def test_import_nuke_sim_physics():
    import nuke_sim_physics as nsp
    required = [
        "fireball_radius_m", "blast_pressure_radii_m",
        "thermal_radius_m", "prompt_radiation_radii_m",
        "pasquill_gifford_sigmas",
    ]
    missing = [f for f in required if not hasattr(nsp, f)]
    assert not missing, f"Funciones faltantes en nuke_sim_physics: {missing}"
    return f"nuke_sim_physics importado OK ({len(required)} funciones presentes)"


def test_fireball_radius_1kt_airburst():
    from nuke_sim_physics import fireball_radius_m
    # Air burst: HOB >> fireball radius → factor = 1.0, R = 48 * 1^(1/3) = 48 m
    r = fireball_radius_m(1.0, hob_m=500.0)
    assert math.isclose(r, 48.0, rel_tol=1e-6), \
        f"fireball_radius_m(1 kt, air burst HOB=500m) debe ser 48.0 m, es {r}"
    return f"fireball_radius_m(1 kt, air burst) = {r:.1f} m OK"


def test_fireball_radius_surface_burst_enhanced():
    from nuke_sim_physics import fireball_radius_m
    r_air   = fireball_radius_m(1.0, hob_m=1000.0)
    r_surf  = fireball_radius_m(1.0, hob_m=0.0)
    assert math.isclose(r_surf, 48.0 * 1.25, rel_tol=1e-6), \
        f"Surface burst debe ser 48*1.25=60 m, es {r_surf}"
    assert r_surf > r_air, "Surface burst debe dar radio > air burst"
    return f"fireball surface={r_surf:.1f} m > air={r_air:.1f} m OK"


def test_fireball_cubic_root_scaling():
    from nuke_sim_physics import fireball_radius_m
    r1 = fireball_radius_m(1.0)
    r8 = fireball_radius_m(8.0)
    assert math.isclose(r8 / r1, 2.0, rel_tol=1e-5), \
        f"Escala cúbica: 8 kt debe dar 2x radio que 1 kt, ratio={r8/r1:.4f}"
    return f"Escalado cúbico verificado: r(8kt)/r(1kt) = {r8/r1:.3f} ≈ 2.0 OK"


def test_fireball_radius_zero_yield():
    from nuke_sim_physics import fireball_radius_m
    assert fireball_radius_m(0.0) == 0.0, "yield=0 debe devolver radio 0"
    assert fireball_radius_m(-1.0) == 0.0, "yield<0 debe devolver radio 0"
    return "fireball_radius_m(0) = 0 y yield<0 = 0 OK"


def test_blast_radii_keys():
    from nuke_sim_physics import blast_pressure_radii_m
    radii = blast_pressure_radii_m(1.0)
    expected_keys = {"20psi", "10psi", "5psi", "2psi", "1psi"}
    assert set(radii.keys()) == expected_keys, \
        f"blast_pressure_radii_m debe tener claves {expected_keys}, tiene {set(radii.keys())}"
    return f"blast_pressure_radii_m devuelve las 5 claves correctas OK"


def test_blast_radii_pressure_order():
    from nuke_sim_physics import blast_pressure_radii_m
    r = blast_pressure_radii_m(15.0)
    assert r["1psi"] > r["2psi"] > r["5psi"] > r["10psi"] > r["20psi"] > 0, \
        "Radio de sobrepresión debe crecer al bajar la presión"
    return "Orden correcto: r(1psi) > r(2psi) > r(5psi) > r(10psi) > r(20psi) > 0 OK"


def test_blast_ground_burst_enhancement():
    from nuke_sim_physics import blast_pressure_radii_m
    r_air   = blast_pressure_radii_m(15.0, hob_m=5000.0)
    r_surf  = blast_pressure_radii_m(15.0, hob_m=0.0)
    for key in r_air:
        assert r_surf[key] > r_air[key], \
            f"Surface burst debe tener mayor radio que air burst para '{key}'"
    return "Ground burst enhancement > air burst para todos los niveles de presión OK"


def test_blast_20psi_radius_1kt():
    from nuke_sim_physics import blast_pressure_radii_m
    # Air burst (HOB >> fireball): no ground enhancement, baseline coefficient = 180
    r = blast_pressure_radii_m(1.0, hob_m=500.0)
    assert math.isclose(r["20psi"], 180.0, rel_tol=1e-6), \
        f"Radio 20 psi para 1 kt air burst debe ser 180 m, es {r['20psi']}"
    return f"blast 20psi(1kt, air burst) = {r['20psi']:.1f} m OK"


def test_thermal_radius_positive():
    from nuke_sim_physics import thermal_radius_m
    r3rd = thermal_radius_m(1.0, 5.0)
    assert r3rd > 0, f"Radio quemaduras 3º grado debe ser > 0, es {r3rd}"
    return f"thermal_radius_m(1kt, 5 cal/cm²) = {r3rd:.1f} m > 0 OK"


def test_thermal_radius_order_by_threshold():
    from nuke_sim_physics import thermal_radius_m
    r3rd = thermal_radius_m(15.0, 5.0)
    r2nd = thermal_radius_m(15.0, 2.5)
    r1st = thermal_radius_m(15.0, 1.2)
    assert r1st > r2nd > r3rd > 0, \
        "Radio debe crecer al bajar el umbral de fluencia: 1º > 2º > 3º grado"
    return f"Orden correcto: r(1º)={r1st:.0f} > r(2º)={r2nd:.0f} > r(3º)={r3rd:.0f} m OK"


def test_thermal_radius_visibility_effect():
    from nuke_sim_physics import thermal_radius_m
    r_clear = thermal_radius_m(15.0, 2.5, vis_km=50.0)
    r_foggy = thermal_radius_m(15.0, 2.5, vis_km=1.0)
    assert r_clear > r_foggy, \
        "Mayor visibilidad debe dar mayor radio térmico"
    return f"thermal: cielo claro={r_clear:.0f} m > niebla={r_foggy:.0f} m OK"


def test_prompt_radiation_r150_gt_r500():
    from nuke_sim_physics import prompt_radiation_radii_m
    r500, r150 = prompt_radiation_radii_m(15.0)
    assert r150 > r500 > 0, \
        f"r(150 rem) debe ser > r(500 rem): {r150:.0f} vs {r500:.0f}"
    return f"prompt: r(150rem)={r150:.0f} > r(500rem)={r500:.0f} m OK"


def test_prompt_radiation_neutron_bomb_enhanced():
    from nuke_sim_physics import prompt_radiation_radii_m
    r500_std, _ = prompt_radiation_radii_m(15.0, neutron_bomb=False)
    r500_nb,  _ = prompt_radiation_radii_m(15.0, neutron_bomb=True)
    assert r500_nb > r500_std, \
        "Bomba de neutrones debe tener mayor radio de radiación que bomba fisión estándar"
    return f"Bomba neutrones: {r500_nb:.0f} m > estándar: {r500_std:.0f} m OK"


def test_prompt_radiation_zero_yield():
    from nuke_sim_physics import prompt_radiation_radii_m
    r500, r150 = prompt_radiation_radii_m(0.0)
    assert r500 == 0.0 and r150 == 0.0, \
        "yield=0 debe devolver (0, 0)"
    return "prompt_radiation_radii_m(0) = (0, 0) OK"


def test_pasquill_gifford_returns_positive():
    from nuke_sim_physics import pasquill_gifford_sigmas
    sy, sz = pasquill_gifford_sigmas(1000.0, 'D')
    assert sy > 0 and sz > 0, \
        f"sigmas deben ser > 0, son sigma_y={sy}, sigma_z={sz}"
    return f"pasquill_gifford_sigmas(1000m, D): sigma_y={sy:.1f}, sigma_z={sz:.1f} m OK"


def test_pasquill_gifford_unstable_gt_stable():
    from nuke_sim_physics import pasquill_gifford_sigmas
    sy_A, _ = pasquill_gifford_sigmas(2000.0, 'A')
    sy_F, _ = pasquill_gifford_sigmas(2000.0, 'F')
    assert sy_A > sy_F, \
        f"Clase A (inestable) debe dispersar más que F (estable): {sy_A:.1f} vs {sy_F:.1f}"
    return f"sigma_y(A={sy_A:.1f}) > sigma_y(F={sy_F:.1f}) a 2 km OK"


def test_pasquill_gifford_grows_with_distance():
    from nuke_sim_physics import pasquill_gifford_sigmas
    sy_1km, _ = pasquill_gifford_sigmas(1000.0, 'D')
    sy_5km, _ = pasquill_gifford_sigmas(5000.0, 'D')
    assert sy_5km > sy_1km, \
        f"sigma_y debe crecer con la distancia: {sy_5km:.1f} vs {sy_1km:.1f}"
    return f"sigma_y(5km={sy_5km:.1f}) > sigma_y(1km={sy_1km:.1f}) OK"


def test_pasquill_gifford_invalid_class_defaults_D():
    from nuke_sim_physics import pasquill_gifford_sigmas
    sy_invalid, _ = pasquill_gifford_sigmas(1000.0, 'X')
    sy_D, _       = pasquill_gifford_sigmas(1000.0, 'D')
    assert math.isclose(sy_invalid, sy_D, rel_tol=1e-9), \
        "Clase de estabilidad inválida debe usar D por defecto"
    return "Clase inválida → defecto D OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T10.N01", "name": "NukeSim: import nuke_sim_physics",                         "tier": 1, "timeout": 10, "func": test_import_nuke_sim_physics},
    {"id": "T10.N02", "name": "NukeSim: fireball 1 kt air burst = 48 m",                  "tier": 1, "timeout": 10, "func": test_fireball_radius_1kt_airburst},
    {"id": "T10.N03", "name": "NukeSim: fireball surface burst = 60 m (×1.25)",           "tier": 1, "timeout": 10, "func": test_fireball_radius_surface_burst_enhanced},
    {"id": "T10.N04", "name": "NukeSim: fireball escala cúbica (8kt → 2× radio)",         "tier": 1, "timeout": 10, "func": test_fireball_cubic_root_scaling},
    {"id": "T10.N05", "name": "NukeSim: fireball yield=0 → radio=0",                      "tier": 1, "timeout": 10, "func": test_fireball_radius_zero_yield},
    {"id": "T10.N06", "name": "NukeSim: blast_pressure_radii tiene 5 claves correctas",   "tier": 1, "timeout": 10, "func": test_blast_radii_keys},
    {"id": "T10.N07", "name": "NukeSim: radios de presión en orden correcto",              "tier": 1, "timeout": 10, "func": test_blast_radii_pressure_order},
    {"id": "T10.N08", "name": "NukeSim: ground burst > air burst en todos los niveles",   "tier": 1, "timeout": 10, "func": test_blast_ground_burst_enhancement},
    {"id": "T10.N09", "name": "NukeSim: blast 20 psi para 1 kt = 180 m",                  "tier": 1, "timeout": 10, "func": test_blast_20psi_radius_1kt},
    {"id": "T10.N10", "name": "NukeSim: radio térmico 1 kt 3er grado > 0",                "tier": 1, "timeout": 10, "func": test_thermal_radius_positive},
    {"id": "T10.N11", "name": "NukeSim: radios térmicos en orden por umbral de fluencia",  "tier": 1, "timeout": 10, "func": test_thermal_radius_order_by_threshold},
    {"id": "T10.N12", "name": "NukeSim: mayor visibilidad → mayor radio térmico",         "tier": 1, "timeout": 10, "func": test_thermal_radius_visibility_effect},
    {"id": "T10.N13", "name": "NukeSim: r(150 rem) > r(500 rem) en radiación prompt",     "tier": 1, "timeout": 10, "func": test_prompt_radiation_r150_gt_r500},
    {"id": "T10.N14", "name": "NukeSim: bomba de neutrones > bomba de fisión en rad.",     "tier": 1, "timeout": 10, "func": test_prompt_radiation_neutron_bomb_enhanced},
    {"id": "T10.N15", "name": "NukeSim: prompt yield=0 → (0, 0)",                         "tier": 1, "timeout": 10, "func": test_prompt_radiation_zero_yield},
    {"id": "T10.N16", "name": "NukeSim: Pasquill-Gifford devuelve sigmas > 0",            "tier": 1, "timeout": 10, "func": test_pasquill_gifford_returns_positive},
    {"id": "T10.N17", "name": "NukeSim: clase A (inestable) dispersa más que F (estable)","tier": 1, "timeout": 10, "func": test_pasquill_gifford_unstable_gt_stable},
    {"id": "T10.N18", "name": "NukeSim: sigma_y crece con la distancia",                  "tier": 1, "timeout": 10, "func": test_pasquill_gifford_grows_with_distance},
    {"id": "T10.N19", "name": "NukeSim: clase de estabilidad inválida → defecto D",       "tier": 1, "timeout": 10, "func": test_pasquill_gifford_invalid_class_defaults_D},
]
