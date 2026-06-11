import tkinter as tk
from tkinter import ttk, messagebox
import os
import math
import json
import tkinter.font as tkFont
import traceback

from image_viewer import ImageViewer
from PIL import Image as PIL_Image, ImageDraw, ImageFilter, ImageTk
import theme


class NuclearExplosionSimulatorGUI(tk.Toplevel):
    def __init__(self, master, base_dir_path):
        super().__init__(master)
        self.master_root = master
        self.base_dir = base_dir_path
        self.title("Simulador de Efectos Catastroficos")

        # --- Estética (unificada con theme.py) ---
        self.APP_BG          = theme.BG_ROOT
        self.WIDGET_BG       = theme.BG_CARD
        self.WIDGET_FG       = theme.FG_PRIMARY
        self.WIDGET_ACTIVE_BG  = theme.BG_CARD_HOV
        self.WIDGET_ACTIVE_FG  = theme.ACCENT_NUKE
        self.DANGER_FG         = theme.FG_RED
        self.DANGER_ACTIVE_BG  = "#330000"
        self.DANGER_ACTIVE_FG  = "#fca5a5"
        self.DIM_FG            = theme.FG_DIM

        self.FONT_FAMILY_PRIMARY = "Arial"

        self.FONT_BUTTON_MAIN_SIZE = 18
        self.FONT_BUTTON_MAIN      = (self.FONT_FAMILY_PRIMARY, self.FONT_BUTTON_MAIN_SIZE, "bold")
        self.FONT_TITLE_SIZE       = 18
        self.FONT_HEADER_SIZE      = 15
        self.FONT_CONTROLS_SIZE    = 13
        self.FONT_LABEL_SIZE       = 12
        self.FONT_SMALL_LABEL_SIZE = 10
        self.FONT_LEGEND_SIZE      = 9
        self.FONT_LEGEND           = (self.FONT_FAMILY_PRIMARY, self.FONT_LEGEND_SIZE)
        self.FONT_LEGEND_TITLE     = (self.FONT_FAMILY_PRIMARY, self.FONT_LEGEND_SIZE + 2, "bold")

        self.BUTTON_PADY_MAIN         = 10
        self.BUTTON_INTERNAL_PADY_TTK = 7
        self.BUTTON_BORDERWIDTH       = 1
        self.BUTTON_RELIEF            = "flat"

        self.configure(bg=self.APP_BG)
        self.attributes("-fullscreen", True)

        _map_rel_path = os.path.join("assets", "spain_map_placeholder.jpg")
        self.map_image_path = os.path.join(self.base_dir, _map_rel_path)

        self.map_geo_bounds = {"min_lon": -13.5, "max_lon": 5.0,
                               "min_lat": 34.6, "max_lat": 43.5}
        self.map_image_width_px = None
        self.map_image_height_px = None

        if not os.path.exists(self.map_image_path):
            if self._create_dummy_map_if_missing(self.map_image_path, "Dummy Spain Map (2048x1536)"):
                print(
                    f"NOTA: Se creó un mapa dummy para España en '{self.map_image_path}'. Reemplácelo con un mapa real.")
            else:
                messagebox.showerror(
                    "Error Crítico de Mapa", f"No se encontró el archivo de mapa: '{self.map_image_path}' y no se pudo crear un dummy.", parent=self)
                self.after(100, self._on_close_nuke_sim)
                return

        self.detonation_point_orig_image_coords = None
        self.detonation_point_lat_lon = None
        self.simulation_active = False
        self.legend_frame = None
        self.legend_color_square_images = []

        self.TNT_MJ_PER_KG = 4.184
        self.DEFAULT_FUEL_HEAT_COMBUSTION_MJ_KG = 45.0
        self.DEFAULT_VCE_EFFICIENCY = 0.04
        self.NPP_THERMAL_TO_TNT_SECONDARY_EXPLOSION_FACTOR = 0.00001

        self.explosion_types = {
            "Dispositivo Nuclear (Fisión U-235/Little Boy - Hiroshima 6/8/1945)": {
                "calc_method": "nuclear_device", "energy_unit": "kt", "default_yield_input": 15,
                "energy_partition": {"blast": 0.50, "thermal": 0.35, "prompt_radiation": 0.05, "residual_radiation": 0.10},
                "fission_fraction": 1.0, "device_type": "fission_gun"
            },
            "Dispositivo Nuclear (Fisión Pu-239/Fat man - Nagasaki 9/8/1945)": {
                "calc_method": "nuclear_device", "energy_unit": "kt", "default_yield_input": 21,
                "energy_partition": {"blast": 0.50, "thermal": 0.35, "prompt_radiation": 0.05, "residual_radiation": 0.10},
                "fission_fraction": 1.0, "device_type": "fission_implosion"
            },
            "Dispositivo Nuclear (Termonuclear/Bomba H/Tsar Bomba/Bomba B83 - La bomba de caída libre más potente en el arsenal actual de EE. UU.)": {
                "calc_method": "nuclear_device", "energy_unit": "Mt", "default_yield_input": 1.2,
                "energy_partition": {"blast": 0.50, "thermal": 0.35, "prompt_radiation": 0.05, "residual_radiation": 0.10},
                "fission_fraction": 0.5, "device_type": "thermonuclear"
            },
            "Dispositivo Nuclear (Neutrones/De Radiación Aumentada)": {
                # Rendimiento total ejemplo, la clave es la partición
                "calc_method": "nuclear_device", "energy_unit": "kt", "default_yield_input": 10.0,
                # residual_radiation es fallout
                "energy_partition": {"blast": 0.30, "thermal": 0.20, "prompt_radiation": 0.40, "residual_radiation": 0.10},
                # A menudo son termonucleares con bajo rendimiento de fisión total pero alta fisión/fusión para neutrones
                "fission_fraction": 0.3, "device_type": "neutron_bomb"
            },
            "Explosivo Convencional (TNT Equivalente)": {
                "calc_method": "conventional_tnt_equivalent", "energy_unit": "kt", "default_yield_input": 0.1,
                "energy_partition": {"blast": 0.9, "thermal": 0.1}
            },
            "Accidente Industrial (Explosión VCE/Ej: Refinería de petróleo)": {
                "calc_method": "facility_vce",
                "inputs": {
                    "masa_combustible_ton": {"label": "Masa Combustible (ton)", "default": 100.0, "min": 1.0, "max": 10000.0, "step": 1.0},
                    "eficiencia_explosion_percent": {"label": "Eficiencia VCE (%)", "default": 10.0, "min": 1.0, "max": 100.0, "step": 0.5},
                },
                "energy_partition": {"blast": 0.8, "thermal": 0.2}
            },
            "Accidente Central Nuclear (Fusión Núcleo)": {
                "calc_method": "facility_npp_meltdown",
                "inputs": {
                    "potencia_termica_MWth": {"label": "Potencia Térmica (MWth)", "default": 1000.0, "min": 10.0, "max": 10000.0, "step": 10.0},
                    "fraccion_liberada_percent": {"label": "Fracción Núcleo Liberada (%)", "default": 10.0, "min": 0.1, "max": 100.0, "step": 0.1},
                    # Puede ser 0
                    "tnt_eq_explosion_secundaria_ton": {"label": "TNT Eq. Expl. Secundaria (ton)", "default": 10.0, "min": 0.0, "max": 50.0, "step": 0.5}
                },
                # Si tnt_eq > 0
                "energy_partition_secondary_explosion": {"blast": 0.7, "thermal": 0.3}
            }
        }
        self.selected_explosion_type_name = tk.StringVar(
            value=list(self.explosion_types.keys())[0])

        self.dynamic_input_vars = {}
        self.dynamic_input_widgets = {}

        self.main_magnitude_input_value = tk.DoubleVar()
        self.current_main_magnitude_unit = tk.StringVar()

        self.simulation_settings = {
            "burst_mode": tk.StringVar(value="surface"),
            "custom_burst_altitude_m": tk.DoubleVar(value=0.0),
            "atmospheric_visibility_km": tk.DoubleVar(value=20.0),
            "atmospheric_visibility_display": tk.StringVar()
        }
        self.burst_modes_map = {
            "Explosión de Superficie": "surface",
            "Explosión Aérea Baja": "airburst_low",
            "Explosión Aérea (Altitud Personalizada)": "custom_altitude"
        }
        self.simulation_settings["burst_mode"].set(
            next(iter(self.burst_modes_map)))

        self.visibility_values_map = {"Muy Clara (>50km)": 50.0, "Clara (20km)": 20.0,
                                      "Moderada (10km)": 10.0, "Neblina Ligera (5km)": 5.0, "Niebla (1km)": 1.0}
        for text, val in self.visibility_values_map.items():
            if math.isclose(val, self.simulation_settings["atmospheric_visibility_km"].get()):
                self.simulation_settings["atmospheric_visibility_display"].set(
                    text)
                break
        if not self.simulation_settings["atmospheric_visibility_display"].get():
            self.simulation_settings["atmospheric_visibility_display"].set(
                "Clara (20km)")

            # Datos para dispersión atmosférica y radiología
        self.radionuclide_data = {
            # Fuentes DCF: ICRP Publication 119 (Compendium of Dose Coefficients)
            # Fuentes Yield: Aproximaciones comunes, pueden variar.
            # Fracciones Liberadas (NPP Severo): Estimaciones basadas en informes de accidentes (ej. NUREG-1465 para EE.UU., aunque estos son específicos)
            # Estos son ejemplos generales. Los grupos son: Gases Nobles, Yodos, Cesios (Alcalinos), Telurios (Volátiles menos los anteriores), Estroncios (Alcalinotérreos), Rutenios (Menos volátiles), Lantánidos/Actínidos (Baja volatilidad).
            "I-131": {
                "half_life_seconds": 8.02 * 24 * 3600,
                "yield_per_GWth_Bq": 3.0e18,
                "yield_per_kt_fission_Bq": 1.2e17,
                # Adulto, tiroides (Dosis efectiva)
                "dcf_inhalation_Sv_per_Bq": 7.6e-9,
                "dcf_groundshine_Sv_per_s_per_Bq_m2": 2.3e-18,
                "deposition_velocity_m_s": 0.01,  # Yodo elemental
                # Grupo de Yodos: ~45-50% (ej. NUREG-1465 Gap Release + Early In-Vessel)
                "release_fraction_npp_severe": 0.45
            },
            "Cs-137": {  # Representa al grupo Cesio/Alcalinos
                "half_life_seconds": 30.17 * 365.25 * 24 * 3600,
                "yield_per_GWth_Bq": 2.2e17,
                "yield_per_kt_fission_Bq": 3.3e15,
                # Adulto, cuerpo entero (Dosis efectiva)
                "dcf_inhalation_Sv_per_Bq": 6.8e-9,
                "dcf_groundshine_Sv_per_s_per_Bq_m2": 3.1e-18,
                # Partículas finas/aerosoles (podría ser un poco más alto que 0.001 para Cs en algunos casos)
                "deposition_velocity_m_s": 0.002,
                # Grupo Cesio: ~25-30% (ej. NUREG-1465 Gap + Early In-Vessel)
                "release_fraction_npp_severe": 0.25
            },
            "Sr-90": {  # Representa al grupo Estroncio/Alcalinotérreos
                "half_life_seconds": 28.90 * 365.25 * 24 * 3600,
                "yield_per_GWth_Bq": 1.5e17,
                "yield_per_kt_fission_Bq": 2.0e15,
                # Adulto, hueso (Dosis efectiva, pero recordar que está dominada por el hueso)
                "dcf_inhalation_Sv_per_Bq": 3.6e-7,
                "dcf_groundshine_Sv_per_s_per_Bq_m2": 5.0e-22,  # Muy bajo
                "deposition_velocity_m_s": 0.002,  # Similar a Cs, como aerosoles
                # Grupo Estroncio: ~2-5% (ej. NUREG-1465 Early In-Vessel)
                "release_fraction_npp_severe": 0.02
            }
            # Ejemplo de cómo añadir Gases Nobles (si fueran relevantes para dosis externa de la pluma, no tanto para deposición/inhalación a largo plazo)
            # "Kr-85": {
            #     "half_life_seconds": 10.76 * 365.25 * 24 * 3600,
            #     "yield_per_GWth_Bq": 1.3e16, # Aprox
            #     "yield_per_kt_fission_Bq": 1.0e14, # Aprox
            #     "dcf_inhalation_Sv_per_Bq": 0, # No se retiene significativamente, la dosis es por inmersión en la pluma
            #     "dcf_cloudshine_Sv_per_s_per_Bq_m3": 1.7e-15, # Dosis por inmersión en nube (Sv/s por Bq/m3) - Necesitaría otro cálculo de dosis
            #     "deposition_velocity_m_s": 0.0, # Gas noble, no se deposita
            #     "release_fraction_npp_severe": 1.0  # Gases Nobles: ~100%
            # }
        }

        self.intervention_levels_Sv = {  # Dosis efectivas proyectadas o evitables
            # 50 mSv (ej. para evacuación temprana, puede variar, ICRP 103 sugiere 100mSv en 7d)
            "evacuation_early_Sv": 0.050,
            # 5 mSv (ej. para refugio, puede variar, ICRP 103 sugiere 10mSv en 7d)
            "sheltering_early_Sv": 0.005,
            "dose_level_100mSv_Sv": 0.100,  # 100 mSv
            "dose_level_10mSv_Sv":  0.010,  # 10 mSv (más alto que refugio)
            "dose_level_1mSv_Sv":   0.001,  # 1 mSv
            "dose_level_0.1mSv_Sv": 0.0001,  # 0.1 mSv (100 uSv)
        }

        # Parámetros atmosféricos y de exposición (fijos por ahora para minimizar inputs)
        self.atmospheric_params = {
            # Velocidad promedio del viento (m/s)
            "wind_speed_m_s": 3.0,
            "stability_class": "D",         # Neutral (Pasquill-Gifford A-F)
            # Duración de la liberación para modelo de pluma (h)
            "release_duration_hours": 1.0,
            "breathing_rate_m3_s": 2.3e-4,  # Adulto, actividad ligera (m³/s)
            # Para dosis acumulada por suelo (días)
            "exposure_duration_groundshine_days": 7.0,
            # Tiempo en la pluma para inhalación (horas)
            "exposure_duration_inhalation_hours": 2.0
        }
        self.pg_coeffs = {  # Coeficientes para sigma_y = ax^b, sigma_z = cx^d (simplificado, x en km) o Briggs
            # sz_a * x
            'A': {'sy_a': 0.22, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.20, 'sz_b': 0, 'sz_c': 0},
            # sz_a * x
            'B': {'sy_a': 0.16, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.12, 'sz_b': 0, 'sz_c': 0},
            'C': {'sy_a': 0.11, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.08, 'sz_b': 0.0002, 'sz_c': -0.5},
            'D': {'sy_a': 0.08, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.06, 'sz_b': 0.0015, 'sz_c': -0.5},
            'E': {'sy_a': 0.06, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.03, 'sz_b': 0.0003, 'sz_c': -0.5},
            'F': {'sy_a': 0.04, 'sy_b': 0.0001, 'sy_c': -0.5, 'sz_a': 0.016, 'sz_b': 0.0003, 'sz_c': -0.5},
        }

        self.controls_panel_visible = True
        self._setup_ui_styles()
        self._setup_ui()
        self._on_type_or_settings_change()

        self.protocol("WM_DELETE_WINDOW", self._on_close_nuke_sim)
        self.selected_explosion_type_name.trace_add(
            "write", self._on_type_or_settings_change)
        self.simulation_settings["burst_mode"].trace_add(
            "write", self._toggle_custom_altitude_entry)

    def _calculate_pasquill_gifford_sigmas(self, x_m, stability_class):
        """
        Calcula los coeficientes de dispersión sigma_y y sigma_z (en metros)
        usando las fórmulas de Martin (1976), una implementación estándar de Pasquill-Gifford.
        x_m: distancia en metros.
        stability_class: "A" a "F".
        """
        if x_m <= 0:
            return 0.0, 0.0

        s = stability_class.upper()
        if s not in ['A', 'B', 'C', 'D', 'E', 'F']:
            s = "D"  # Default a neutral si no se encuentra

        # Coeficientes para la fórmula sigma = a * x_km^b
        # Donde x_km es la distancia en kilómetros
        # Referencia: Martin, D. O. (1976). "The Pasquill-Turner dispersion scheme".
        # sigma_y:
        sy_coeffs = {
            'A': (0.22, 0.894), 'B': (0.16, 0.894), 'C': (0.11, 0.894),
            'D': (0.08, 0.894), 'E': (0.06, 0.894), 'F': (0.04, 0.894)
        }
        # sigma_z (dos regímenes: x < 1km y x > 1km para A, B, C, D)
        # Formato: {clase: (a_menor_1km, b_menor_1km, a_mayor_1km, b_mayor_1km)}
        sz_coeffs = {
            # Para x < 1km: sz = 0.20 * x. La forma ax^b no es ideal, pero es una aproximación lineal.
            'A': (0.20, 0.0),
            'B': (0.12, 0.0),  # Para x < 1km: sz = 0.12 * x.
            'C': (0.08, 0.947, 0.15, 0.35),
            'D': (0.06, 0.895, 0.465, 0.177),
            'E': (0.03, 0.895, 0.518, 0.13),
            'F': (0.016, 0.895, 0.612, 0.09)
        }

        x_km = x_m / 1000.0

        # Calcular sigma_y
        a_y, b_y = sy_coeffs[s]
        sigma_y = a_y * (x_km ** b_y) * 1000.0  # Convertir de nuevo a metros

        # Calcular sigma_z
        if s in ['A', 'B']:  # Para A y B, la fórmula de Martin es lineal: sz = c*x
            c_z = sz_coeffs[s][0]
            sigma_z = c_z * x_m
        else:  # Para C, D, E, F
            a1, b1, a2, b2 = sz_coeffs[s]
            if x_km < 1.0:
                sigma_z = a1 * (x_km ** b1) * 1000.0
            else:
                sigma_z = a2 * (x_km ** b2) * 1000.0

        # Evitar sigmas de valor cero o negativo para estabilidad numérica
        return max(0.01, sigma_y), max(0.01, sigma_z)

    def _calculate_dose_at_distance(self, x_m, total_Q_Bq_s_by_isotope, H_eff_m, wind_speed_m_s, stability_class):
        # Constante para la altura efectiva de la capa de mezcla para el modelo de agotamiento simplificado (metros)
        H_EFFECTIVE_FOR_DEPLETION_M = 100.0  # Metros, como lo tienes ahora

        total_dose_Sv = 0.0

        if x_m <= 0:
            return 0.0

        sigma_y, sigma_z = self._calculate_pasquill_gifford_sigmas(
            x_m, stability_class)

        if wind_speed_m_s <= 0 or sigma_y <= 0 or sigma_z <= 0:
            return float('inf')  # O un valor muy grande para indicar error

        common_factor_conc_denom = (
            math.pi * sigma_y * sigma_z * wind_speed_m_s)
        common_factor_conc = 0.0
        exp_term_conc = 0.0

        if common_factor_conc_denom > 1e-12:  # Evitar división por cero si sigmas o viento son cero
            common_factor_conc = 1.0 / common_factor_conc_denom
            try:
                # sigma_z no debería ser cero aquí debido a max(0.01, sz)
                exp_term_conc_arg = - (H_eff_m**2) / (2 * sigma_z**2)
                if exp_term_conc_arg < -700:
                    exp_term_conc = 0.0
                else:
                    exp_term_conc = math.exp(exp_term_conc_arg)
            except ZeroDivisionError:  # Doble seguro si sigma_z fuera cero
                exp_term_conc = 0.0
            # Si el argumento es demasiado grande positivamente (no debería pasar aquí)
            except OverflowError:
                exp_term_conc = float('inf')

        for isotope_name, Q_Bq_s_source in total_Q_Bq_s_by_isotope.items():
            if Q_Bq_s_source <= 0:
                continue
            props = self.radionuclide_data.get(isotope_name)
            if not props:
                continue

            v_d_iso = props["deposition_velocity_m_s"]
            depletion_factor = 1.0  # Por defecto, sin agotamiento

            if H_EFFECTIVE_FOR_DEPLETION_M > 1e-6 and wind_speed_m_s > 1e-6:
                lambda_dep_iso = v_d_iso / H_EFFECTIVE_FOR_DEPLETION_M
                time_of_travel_s = x_m / wind_speed_m_s

                depletion_factor_arg = -lambda_dep_iso * time_of_travel_s
                if depletion_factor_arg < -700:
                    depletion_factor = 0.0
                else:
                    depletion_factor = math.exp(depletion_factor_arg)

            Q_Bq_s_at_x = Q_Bq_s_source * depletion_factor

            C_x00_Bq_m3 = 0.0
            if Q_Bq_s_at_x > 1e-12 and common_factor_conc > 1e-12:  # Solo calcular si hay Q y factores válidos
                C_x00_Bq_m3 = Q_Bq_s_at_x * common_factor_conc * exp_term_conc

            # 1. Dosis por Inhalación
            breathing_rate = self.atmospheric_params["breathing_rate_m3_s"]
            exposure_inhalation_s = self.atmospheric_params["exposure_duration_inhalation_hours"] * 3600
            dcf_inhal = props["dcf_inhalation_Sv_per_Bq"]
            dose_contrib_inhal_Sv = C_x00_Bq_m3 * \
                breathing_rate * dcf_inhal * exposure_inhalation_s
            total_dose_Sv += dose_contrib_inhal_Sv

            # 2. Dosis por Groundshine
            deposition_rate_Bq_m2_s = C_x00_Bq_m3 * v_d_iso
            release_duration_s = self.atmospheric_params["release_duration_hours"] * 3600
            total_deposition_Bq_m2 = deposition_rate_Bq_m2_s * release_duration_s

            dcf_ground = props["dcf_groundshine_Sv_per_s_per_Bq_m2"]
            exposure_groundshine_s = self.atmospheric_params[
                "exposure_duration_groundshine_days"] * 24 * 3600
            DR0_Sv_per_s = total_deposition_Bq_m2 * dcf_ground

            dose_contrib_ground_Sv = 0.0
            # Estable (o vida media no definida/cero)
            if props["half_life_seconds"] <= 1e-6:
                lambda_decay = 0.0
            else:
                lambda_decay = math.log(2) / props["half_life_seconds"]

            if lambda_decay > 1e-12:
                exp_arg_decay = -lambda_decay * exposure_groundshine_s
                if exp_arg_decay < -700:
                    factor_decay_time = 1.0 / lambda_decay
                elif abs(exp_arg_decay) < 1e-6:
                    factor_decay_time = exposure_groundshine_s
                else:
                    factor_decay_time = (
                        1.0 - math.exp(exp_arg_decay)) / lambda_decay
                dose_contrib_ground_Sv = DR0_Sv_per_s * factor_decay_time
            else:
                dose_contrib_ground_Sv = DR0_Sv_per_s * exposure_groundshine_s
            total_dose_Sv += dose_contrib_ground_Sv

    
        return total_dose_Sv

    def _calculate_effects_detailed(self, yield_kt, explosion_type_info, burst_altitude_m, atmospheric_visibility_km, facility_inputs=None):
        effects_m = {}
        Y_blast_thermal = yield_kt
        if Y_blast_thermal <= 1e-9 and not explosion_type_info["calc_method"] == "facility_npp_meltdown":
            Y_blast_thermal = 1e-9

        partition = explosion_type_info.get("energy_partition", {})
        if explosion_type_info["calc_method"].startswith("facility_"):
            partition = explosion_type_info.get("energy_partition_secondary_explosion",
                                                explosion_type_info.get("energy_partition", {"blast": 0.7, "thermal": 0.3}))

        fission_fraction = explosion_type_info.get("fission_fraction", 0.0)
        hob_m = burst_altitude_m

        # --- Efectos comunes de explosión (Blast y Thermal) ---
        if Y_blast_thermal > 1e-9:
            R_fb_m_air = 48 * (Y_blast_thermal**(1.0/3.0))
            fireball_factor = 1.0
            if hob_m == 0:
                fireball_factor = 1.25
            elif hob_m > 0 and R_fb_m_air > 1e-6 and hob_m < R_fb_m_air:
                fireball_factor = 1.0 + 0.25 * (1 - (hob_m / R_fb_m_air))**2
            effects_m["fireball_radius_m"] = R_fb_m_air * fireball_factor

            Y_eff_blast = Y_blast_thermal * \
                (partition.get("blast", 0.5) / 0.50)
            ground_enhancement_blast = 1.0
            if hob_m == 0:
                ground_enhancement_blast = 1.1

            effects_m["pressure_20psi_radius_m"] = 180 * \
                (Y_eff_blast**(1.0/3.0)) * ground_enhancement_blast
            effects_m["pressure_10psi_radius_m"] = 280 * \
                (Y_eff_blast**(1.0/3.0)) * ground_enhancement_blast
            effects_m["pressure_5psi_radius_m"] = 450 * \
                (Y_eff_blast**(1.0/3.0)) * ground_enhancement_blast
            effects_m["pressure_5psi_rupture_tympanum_radius_m"] = effects_m["pressure_5psi_radius_m"]
            effects_m["pressure_2psi_radius_m"] = 700 * \
                (Y_eff_blast**(1.0/3.0)) * ground_enhancement_blast
            effects_m["pressure_1psi_radius_m"] = 1000 * \
                (Y_eff_blast**(1.0/3.0)) * ground_enhancement_blast

            Y_eff_thermal = Y_blast_thermal * \
                (partition.get("thermal", 0.35) / 0.35)
            if atmospheric_visibility_km >= 40:
                T_factor = 0.85
            elif atmospheric_visibility_km >= 15:
                T_factor = 0.70
            elif atmospheric_visibility_km >= 8:
                T_factor = 0.55
            elif atmospheric_visibility_km >= 3:
                T_factor = 0.40
            else:
                T_factor = 0.25

            def thermal_radius_m_calc(Q_thresh_cal_cm2):
                if Y_eff_thermal <= 1e-6 or Q_thresh_cal_cm2 <= 1e-6:
                    return 0.0
                surface_enhancement_thermal = 1.0
                if hob_m == 0:
                    surface_enhancement_thermal = 1.4
                numerator = (Y_eff_thermal *
                             surface_enhancement_thermal) * 1e12 * T_factor
                denominator = 4 * math.pi * Q_thresh_cal_cm2
                if abs(denominator) < 1e-9:
                    return float('inf') if numerator > 0 else 0.0
                radius_cm_sq_val = numerator / denominator
                return math.sqrt(radius_cm_sq_val) / 100.0 if radius_cm_sq_val > 0 else 0.0

            effects_m["thermal_3rd_degree_burn_radius_m"] = thermal_radius_m_calc(
                5.0)
            effects_m["thermal_2nd_degree_burn_radius_m"] = thermal_radius_m_calc(
                2.5)
            effects_m["thermal_1st_degree_burn_radius_m"] = thermal_radius_m_calc(
                1.2)

        # --- Efectos de Radiación Inmediata (para dispositivos nucleares) ---
        if explosion_type_info["calc_method"] == "nuclear_device":
            Y_rad = yield_kt
            Y_eff_prompt_rad = Y_rad * \
                (partition.get("prompt_radiation", 0.05) / 0.05) * fission_fraction
            if explosion_type_info.get("device_type") == "neutron_bomb":
                Y_eff_prompt_rad *= 5

            if Y_eff_prompt_rad > 1e-6:
                effects_m["prompt_radiation_500rem_radius_m"] = 750 * \
                    (Y_eff_prompt_rad**0.22)
                effects_m["prompt_radiation_150rem_radius_m"] = effects_m["prompt_radiation_500rem_radius_m"] * 1.30
            else:
                effects_m["prompt_radiation_500rem_radius_m"] = 0.0
                effects_m["prompt_radiation_150rem_radius_m"] = 0.0
        else:
            effects_m["prompt_radiation_500rem_radius_m"] = 0.0
            effects_m["prompt_radiation_150rem_radius_m"] = 0.0

        # --- Dispersión Atmosférica y Radiación Residual (Fallout/Pluma NPP) ---
        Q_total_Bq_s_by_isotope = {}
        H_eff_m_dispersion = 10.0

        if explosion_type_info["calc_method"] == "facility_npp_meltdown" and facility_inputs:
            potencia_MWth = facility_inputs.get("potencia_termica_MWth", 0)
            tnt_eq_secundaria_ton = facility_inputs.get(
                "tnt_eq_explosion_secundaria_ton", 0.0)
            release_duration_s = self.atmospheric_params["release_duration_hours"] * 3600

            if tnt_eq_secundaria_ton > 0:
                H_eff_m_dispersion = hob_m + 70 * \
                    (tnt_eq_secundaria_ton)**(0.25)
            else:
                H_eff_m_dispersion = hob_m + 70.0
            H_eff_m_dispersion = max(10.0, H_eff_m_dispersion)

            if potencia_MWth > 0 and release_duration_s > 0:
                for iso_name, iso_data in self.radionuclide_data.items():
                    fraccion_liberada_especifica = iso_data.get(
                        "release_fraction_npp_severe", 0.0)
                    if fraccion_liberada_especifica > 0:
                        inventario_total_Bq = iso_data.get(
                            "yield_per_GWth_Bq", 0.0) * (potencia_MWth / 1000.0)
                        Bq_liberado_total = inventario_total_Bq * fraccion_liberada_especifica
                        Q_Bq_s = Bq_liberado_total / release_duration_s
                        if Q_Bq_s > 0:
                            Q_total_Bq_s_by_isotope[iso_name] = Q_Bq_s

        elif explosion_type_info["calc_method"] == "nuclear_device":
            fission_yield_kt_for_fallout = yield_kt * fission_fraction
            release_duration_s = self.atmospheric_params["release_duration_hours"] * 3600

            if yield_kt > 1e-6:
                _fireball_r_calculated = effects_m.get(
                    "fireball_radius_m", 48 * (yield_kt**(1.0/3.0)))
                if hob_m < _fireball_r_calculated * 0.75:
                    H_eff_m_dispersion = max(
                        10.0, _fireball_r_calculated * 0.5)
                else:
                    H_eff_m_dispersion = hob_m + 300 * (yield_kt**0.33)
                H_eff_m_dispersion = max(10.0, H_eff_m_dispersion)
            else:
                H_eff_m_dispersion = max(10.0, hob_m)

            if fission_yield_kt_for_fallout > 0 and release_duration_s > 0:
                for iso_name, iso_data in self.radionuclide_data.items():
                    Bq_liberado_total = iso_data.get(
                        "yield_per_kt_fission_Bq", 0.0) * fission_yield_kt_for_fallout
                    if Bq_liberado_total > 0:
                        Q_Bq_s = Bq_liberado_total / release_duration_s
                        if Q_Bq_s > 0:
                            Q_total_Bq_s_by_isotope[iso_name] = Q_Bq_s

        # --- NUEVA LÓGICA OPTIMIZADA ---
        if Q_total_Bq_s_by_isotope:
            wind_speed = self.atmospheric_params["wind_speed_m_s"]
            stability = self.atmospheric_params["stability_class"]

            # PASO 1: Calcular la dosis en todos los puntos de distancia UNA SOLA VEZ
            min_search_dist_m = 10.0
            max_search_dist_m = 500 * 1000.0
            num_steps_log = 100

            log_min = math.log10(min_search_dist_m)
            log_max = math.log10(max_search_dist_m)
            log_step = (log_max - log_min) / (num_steps_log - 1)
            test_distances_m_log = [10**(log_min + i * log_step)
                                    for i in range(num_steps_log)]

            dose_vs_distance_data = []
            for x_test_m in test_distances_m_log:
                dose_at_x_Sv = self._calculate_dose_at_distance(
                    x_test_m, Q_total_Bq_s_by_isotope, H_eff_m_dispersion, wind_speed, stability)
                dose_vs_distance_data.append((x_test_m, dose_at_x_Sv))

            # PASO 2: Encontrar la distancia máxima para cada nivel de intervención usando los datos precalculados
            intervention_distances_m = {
                level_name: 0.0 for level_name in self.intervention_levels_Sv.keys()}

            for level_name, threshold_Sv in sorted(self.intervention_levels_Sv.items(), key=lambda item: item[1], reverse=True):
                current_max_dist_for_level = 0.0

                # Encontrar el punto de dosis máxima (pico)
                if not dose_vs_distance_data:
                    continue
                peak_dose = 0.0
                peak_dist = 0.0
                for dist, dose in dose_vs_distance_data:
                    if dose > peak_dose:
                        peak_dose = dose
                        peak_dist = dist

                # Si el pico de dosis ya está por debajo del umbral, ninguna distancia lo superará
                if peak_dose < threshold_Sv:
                    intervention_distances_m[level_name] = 0.0
                    continue

                # Buscar la última distancia que supera el umbral
                # Como la dosis sube y luego baja, necesitamos encontrar el último punto
                # en la curva que esté por encima del umbral.
                for dist, dose in reversed(dose_vs_distance_data):
                    if dose >= threshold_Sv:
                        current_max_dist_for_level = dist
                        break  # Encontramos la distancia más lejana, podemos parar para este nivel

                intervention_distances_m[level_name] = current_max_dist_for_level

            for level_name, dist_m in intervention_distances_m.items():
                effects_m[f"{level_name}_radius_m"] = dist_m
        # --- FIN DE LA NUEVA LÓGICA ---

        if Y_blast_thermal > 1e-9:
            effects_m["visibility_max_distance_m"] = min(
                10000 * (Y_blast_thermal**(1.0/3.0)), 300000)
            effects_m["audibility_max_distance_m"] = min(
                20000 * (Y_blast_thermal**(1.0/3.0)), 500000)
        else:
            effects_m["visibility_max_distance_m"] = 0.0
            effects_m["audibility_max_distance_m"] = 0.0

        return effects_m

    def _draw_effects_on_map_viewer(self, effects_data_m, yield_kt):
        self._clear_effect_rings_map_viewer()
        if not self.detonation_point_orig_image_coords or not self.map_viewer: return
        if not self.map_viewer.original_image:
            print("ERROR: ImageViewer no tiene una imagen original para dibujar efectos.")
            return

        center_x_orig_img, center_y_orig_img = self.detonation_point_orig_image_coords
        map_full_res_pixels_per_meter = self._get_map_pixels_per_meter(use_full_res=True)

        if map_full_res_pixels_per_meter <= 1e-9:
            print("Error: La escala de píxeles por metro (alta res) es inválida.")
            return

        effect_drawing_configs = {
            "fireball": {"key": "fireball_radius_m", "color": "#FFFF00", "width": 2, "stipple": "gray50", "display_name": "Bola de Fuego", "consequence": "Vaporización completa."},
            "pressure_severe_collapse": {"key": "pressure_20psi_radius_m", "color": "#FF0000", "width": 2, "stipple": "gray50", "display_name": ">20 psi", "consequence": "Colapso total de edificios de hormigón."},
            "thermal_3rd_degree": {"key": "thermal_3rd_degree_burn_radius_m", "color": "#B22222", "width": 2, "stipple": "gray50", "display_name": "Quemaduras 3er Gr.", "consequence": "Ignición de materiales combustibles."},
            "pressure_moderate_damage": {"key": "pressure_5psi_radius_m", "color": "#FFA500", "width": 2, "stipple": "gray25", "display_name": ">5 psi", "consequence": "Colapso de casas residenciales."},
            "prompt_radiation_lethal": {"key": "prompt_radiation_500rem_radius_m", "color": "#8A2BE2", "width": 2, "stipple": "gray50", "display_name": ">500rem Rad. Inm.", "consequence": "Dosis letal ~50% (LD50/30d)."},
            "evacuation_zone_plume": {"key": "evacuation_early_Sv_radius_m", "color": "#4B0082", "width": 2, "stipple": "gray25", "display_name": "Zona Evacuación", "consequence": f"Evacuación (> {self.intervention_levels_Sv['evacuation_early_Sv']*1000:.0f} mSv)."},
            "dose_contour_100mSv": {"key": "dose_level_100mSv_Sv_radius_m", "color": "#DC143C", "width": 2, "stipple": "gray25", "display_name": ">100 mSv", "consequence": "Riesgo de efectos agudos."},
            "pressure_light_damage": {"key": "pressure_2psi_radius_m", "color": "#FFD700", "width": 1, "stipple": "gray12", "display_name": ">2 psi", "consequence": "Daño moderado, ventanas rotas."},
            "thermal_1st_degree": {"key": "thermal_1st_degree_burn_radius_m", "color": "#FA8072", "width": 1, "stipple": "gray12", "display_name": "Quemaduras 1er Gr.", "consequence": "Enrojecimiento de la piel."},
            "prompt_radiation_illness": {"key": "prompt_radiation_150rem_radius_m", "color": "#9370DB", "width": 1, "stipple": "gray25", "display_name": ">150rem Rad. Inm.", "consequence": "Enfermedad por radiación severa."},
            "sheltering_zone_plume": {"key": "sheltering_early_Sv_radius_m", "color": "#800080", "width": 1, "stipple": "gray12", "display_name": "Zona Refugio", "consequence": f"Refugio (> {self.intervention_levels_Sv['sheltering_early_Sv']*1000:.0f} mSv)."},
            "dose_contour_10mSv": {"key": "dose_level_10mSv_Sv_radius_m", "color": "#FF4500", "width": 1, "stipple": "gray12", "display_name": ">10 mSv", "consequence": "Aumento notable del riesgo de cáncer."},
            "dose_contour_1mSv": {"key": "dose_level_1mSv_Sv_radius_m", "color": "#90EE90", "width": 1, "stipple": "gray12", "display_name": ">1 mSv", "consequence": "Supera límites anuales para público."},
            ### CAMBIO: AÑADIDO STIPPLE A LOS EFECTOS DE SONIDO Y FLASH ###
            "sound_audible_distance": {"key": "audibility_max_distance_m", "color": "#ADD8E6", "width": 2, "stipple": "gray12", "display_name": "Sonido Audible", "consequence": "Distancia máxima aprox. de audibilidad."},
            "flash_visible_distance": {"key": "visibility_max_distance_m", "color": "#FFFFE0", "width": 1, "stipple": "gray12", "display_name": "Flash Visible", "consequence": "Distancia máxima aprox. de visibilidad."}
        }
        
        valid_effects_to_draw = []
        for tag, conf in effect_drawing_configs.items():
            radius_m = effects_data_m.get(conf["key"])
            if radius_m is not None and radius_m > 0.01:
                is_nuclear_specific_effect = "radiation" in conf["key"] or "plume" in conf["key"] or "dose" in conf["key"]
                is_tnt_sim = "TNT Equivalente" in self.selected_explosion_type_name.get()
                if is_nuclear_specific_effect and is_tnt_sim: continue
                valid_effects_to_draw.append({"tag": tag, "config": conf, "radius_m": radius_m})

        # --- LÓGICA DE DIBUJO COMBINADA ---
        
        # 1. Crear y aplicar la máscara para la escala de grises
        # La máscara se suaviza con un desenfoque gaussiano para que el borde del
        # círculo sea una transición gradual en vez de una línea sólida.
        mask_image = PIL_Image.new('L', self.map_viewer.original_full_res_size, 0)
        draw_mask = ImageDraw.Draw(mask_image)

        max_radius_m = max(item['radius_m'] for item in valid_effects_to_draw) if valid_effects_to_draw else 0
        if max_radius_m > 0:
            radius_px = max_radius_m * map_full_res_pixels_per_meter
            # Draw a slightly larger filled ellipse so the blurred edge stays
            # inside the ring boundary and doesn't leave a dark halo outside.
            expand = max(20, int(radius_px * 0.04))
            x0 = center_x_orig_img - radius_px - expand
            y0 = center_y_orig_img - radius_px - expand
            x1 = center_x_orig_img + radius_px + expand
            y1 = center_y_orig_img + radius_px + expand
            draw_mask.ellipse([x0, y0, x1, y1], fill=255)
            # Gaussian blur feathers the hard edge → no visible solid boundary ring
            blur_r = max(15, int(radius_px * 0.025))
            mask_image = mask_image.filter(ImageFilter.GaussianBlur(radius=blur_r))

        self.map_viewer.set_effect_mask(mask_image)
        
        # 2. Dibujar los anillos rellenos de más grande a más pequeño
        sorted_effects_for_drawing = sorted(valid_effects_to_draw, key=lambda x: x["radius_m"], reverse=True)
        
        for effect_data in sorted_effects_for_drawing:
            config_tag = effect_data["tag"]
            config_details = effect_data["config"]
            radius_px_full_res = effect_data["radius_m"] * map_full_res_pixels_per_meter

            options = {
                "fill": config_details.get("color", ""),
                "outline": config_details.get("color", "white"),
                "width": config_details.get("width", 1),
                "stipple": config_details.get("stipple", "")
            }

            radius_str = self._m_to_km_str_detailed(effect_data["radius_m"])
            consequence = config_details.get("consequence", "")
            tooltip = f"{config_details['display_name']}\nRadio: {radius_str}"
            if consequence:
                tooltip += f"\n{consequence}"

            if options["fill"]:
                self.map_viewer.add_overlay_oval(
                    tag=f"effect_fill_{config_tag}",
                    x_orig=center_x_orig_img,
                    y_orig=center_y_orig_img,
                    radius_orig=radius_px_full_res,
                    tooltip_text=tooltip,
                    **options
                )
        
        # 3. La leyenda necesita una pequeña modificación para mostrar el color correcto
        legend_info_for_display = []
        for item in valid_effects_to_draw:
            conf_copy = item["config"].copy()
            # Asegurar que la leyenda use el "color" principal para el swatch
            conf_copy["outline_color"] = conf_copy.get("color", "#FFFFFF")
            legend_info_for_display.append({"config": conf_copy, "radius_m": item["radius_m"]})
            
        if legend_info_for_display:
            self._draw_effect_legend(legend_info_for_display)
            
    # También modifica _clear_effect_rings_map_viewer para que ya no use la máscara
    def _clear_effect_rings_map_viewer(self):
        # Esta función ahora solo se encarga de la leyenda.
        if self.legend_frame and self.legend_frame.winfo_exists():
            self.legend_frame.destroy()
            self.legend_frame = None
        self.legend_color_square_images = []

    def _create_dummy_map_if_missing(self, map_path, text_on_map, width=2048, height=1536):
        if not os.path.exists(map_path):
            try:
                img = PIL_Image.new('RGB', (width, height),
                                    color=(70, 100, 50))
                draw = ImageDraw.Draw(img)
                try:
                    font = PIL_Image.ImageFont.truetype("arial.ttf", 40)
                except IOError:
                    font = PIL_Image.ImageFont.load_default()
                try:
                    text_bbox = draw.textbbox((0, 0), text_on_map, font=font)
                except AttributeError:
                    text_bbox = (0, 0) + draw.textsize(text_on_map, font=font)
                text_width = text_bbox[2] - text_bbox[0]
                text_height = text_bbox[3] - text_bbox[1]
                draw.text(((width-text_width)/2, (height-text_height)/2),
                          text_on_map, fill=(255, 255, 200), font=font)
                os.makedirs(os.path.dirname(map_path), exist_ok=True)
                img.save(map_path)
                print(f"Created dummy map: {map_path}")
                return True
            except ImportError:
                print("Pillow (PIL) no está instalado, no se puede crear un mapa dummy.")
                return False
            except Exception as e:
                print(f"Error creando mapa dummy: {e}")
                return False
        return True

    def _setup_ui_styles(self):
        style = ttk.Style()
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'alt' in available_themes:
            style.theme_use('alt')
        else:
            style.theme_use('default')

        style.configure(".",
                        background=self.WIDGET_BG,
                        foreground=self.WIDGET_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_LABEL_SIZE))
        style.configure("TFrame", background=self.WIDGET_BG)

        style.configure("Map.TFrame", background=self.APP_BG)

        style.configure("TLabel", background=self.WIDGET_BG, foreground=self.WIDGET_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_LABEL_SIZE))
        style.configure("Title.TLabel", foreground=self.WIDGET_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_TITLE_SIZE, "bold"))
        style.configure("Header.TLabel", foreground=self.WIDGET_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_HEADER_SIZE, "bold"))
        style.configure("Bold.TLabel", foreground=self.WIDGET_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_LABEL_SIZE, "bold"))
        style.configure("Dim.TLabel", foreground=self.DIM_FG,
                        font=(self.FONT_FAMILY_PRIMARY, self.FONT_SMALL_LABEL_SIZE, "italic"))

        style.configure("NukeSim.TButton",
                        font=(self.FONT_FAMILY_PRIMARY,
                              self.FONT_CONTROLS_SIZE, "bold"),
                        padding=(10, self.BUTTON_INTERNAL_PADY_TTK // 2),
                        relief=self.BUTTON_RELIEF,
                        borderwidth=self.BUTTON_BORDERWIDTH)
        style.map("NukeSim.TButton",
                  background=[('active', self.WIDGET_ACTIVE_BG),
                              ('!disabled', self.WIDGET_BG)],
                  foreground=[('active', self.WIDGET_ACTIVE_FG),
                              ('!disabled', self.WIDGET_FG)],
                  relief=[('pressed', 'sunken'), ('!pressed', self.BUTTON_RELIEF)])

        style.configure("NukeSim.Accent.TButton",
                        font=self.FONT_BUTTON_MAIN,
                        padding=(10, self.BUTTON_INTERNAL_PADY_TTK),
                        relief=self.BUTTON_RELIEF,
                        borderwidth=self.BUTTON_BORDERWIDTH)
        style.map("NukeSim.Accent.TButton",
                  background=[('active', self.WIDGET_ACTIVE_BG),
                              ('!disabled', self.WIDGET_BG)],
                  foreground=[('active', self.WIDGET_ACTIVE_FG),
                              ('!disabled', self.WIDGET_FG)],
                  relief=[('pressed', 'sunken'), ('!pressed', self.BUTTON_RELIEF)])

        style.configure("NukeSim.Danger.TButton",
                        font=self.FONT_BUTTON_MAIN,
                        padding=(10, self.BUTTON_INTERNAL_PADY_TTK),
                        relief=self.BUTTON_RELIEF,
                        borderwidth=self.BUTTON_BORDERWIDTH)
        style.map("NukeSim.Danger.TButton",
                  background=[('active', self.DANGER_ACTIVE_BG),
                              ('!disabled', self.WIDGET_BG)],
                  foreground=[('active', self.DANGER_ACTIVE_FG),
                              ('!disabled', self.DANGER_FG)],
                  relief=[('pressed', 'sunken'), ('!pressed', self.BUTTON_RELIEF)])

        combo_entry_font = (self.FONT_FAMILY_PRIMARY, self.FONT_CONTROLS_SIZE)
        style.configure("TCombobox",
                        font=combo_entry_font,
                        padding=5,
                        fieldbackground=self.WIDGET_BG,
                        background=self.WIDGET_BG,
                        foreground=self.WIDGET_FG,
                        arrowcolor=self.WIDGET_FG,
                        relief=self.BUTTON_RELIEF)
        style.map("TCombobox",
                  fieldbackground=[('readonly', self.WIDGET_BG),
                                   ('disabled', self.DIM_FG)],
                  selectbackground=[('readonly', self.WIDGET_BG)],
                  selectforeground=[('readonly', self.WIDGET_FG)],
                  foreground=[('disabled', self.DIM_FG)],
                  arrowcolor=[('disabled', self.DIM_FG)])

        self.option_add('*TCombobox*Listbox.background', self.WIDGET_BG)
        self.option_add('*TCombobox*Listbox.foreground', self.WIDGET_FG)
        self.option_add('*TCombobox*Listbox.selectBackground',
                        self.WIDGET_ACTIVE_BG)
        self.option_add('*TCombobox*Listbox.selectForeground',
                        self.WIDGET_ACTIVE_FG)
        self.option_add('*TCombobox*Listbox.font', combo_entry_font)

        style.configure("TEntry",
                        font=combo_entry_font,
                        padding=5,
                        fieldbackground=self.WIDGET_BG,
                        foreground=self.WIDGET_FG,
                        relief="sunken",
                        borderwidth=self.BUTTON_BORDERWIDTH)
        style.map("TEntry",
                  foreground=[('disabled', self.DIM_FG)],
                  fieldbackground=[('disabled', self.DIM_FG)])

        style.configure("Horizontal.TScale",
                        background=self.WIDGET_BG,
                        troughcolor=self.APP_BG)
        style.map("Horizontal.TScale",
                  background=[('disabled', self.WIDGET_BG)],
                  troughcolor=[('disabled', self.DIM_FG)],
                  sliderrelief=[('disabled', 'flat')])

        style.configure("TPanedwindow", background=self.APP_BG)
        style.configure("Vertical.TScrollbar",
                        background="grey",
                        troughcolor=self.WIDGET_BG,
                        arrowcolor=self.WIDGET_FG,
                        relief=self.BUTTON_RELIEF,
                        borderwidth=0)
        style.map("Vertical.TScrollbar",
                  background=[('active', self.WIDGET_ACTIVE_FG)])
        style.configure("Horizontal.TScrollbar", background="grey",
                        troughcolor=self.WIDGET_BG, arrowcolor=self.WIDGET_FG)
        style.map("Horizontal.TScrollbar", background=[
                  ('active', self.WIDGET_ACTIVE_FG)])

    def _setup_ui(self):
        top_bar_frame = tk.Frame(self, bg=self.WIDGET_BG)
        top_bar_frame.pack(side="top", fill="x", pady=(0, 1))

        _initial_toggle_text = "▲ Ocultar Controles"
        self.toggle_controls_button = ttk.Button(top_bar_frame, text=_initial_toggle_text,
                                                 command=self._toggle_controls_panel, style="NukeSim.TButton")
        self.toggle_controls_button.pack(side="left", padx=10, pady=5)

        self.exit_button_nuke_sim = tk.Button(top_bar_frame, text="Salir del Simulador",
                                              font=self.FONT_BUTTON_MAIN,
                                              fg=self.DANGER_FG, bg=self.WIDGET_BG,
                                              activebackground=self.DANGER_ACTIVE_BG,
                                              activeforeground=self.DANGER_ACTIVE_FG,
                                              relief=self.BUTTON_RELIEF, borderwidth=self.BUTTON_BORDERWIDTH,
                                              command=self._on_close_nuke_sim,
                                              pady=0)
        self.exit_button_nuke_sim.pack(
            side="right", padx=10, pady=5, ipady=(self.BUTTON_PADY_MAIN - 10)//2)

        self.export_button_nuke_sim = ttk.Button(top_bar_frame, text="Exportar PNG",
                                                  command=self._export_simulation_png,
                                                  style="NukeSim.TButton")
        self.export_button_nuke_sim.pack(side="right", padx=4, pady=5)

        self.main_paned_window = ttk.PanedWindow(
            self, orient=tk.VERTICAL, style="TPanedwindow")
        self.main_paned_window.pack(fill=tk.BOTH, expand=True)

        self.map_frame = ttk.Frame(self.main_paned_window, style="Map.TFrame")
        self.main_paned_window.add(self.map_frame, weight=3)

        self.controls_container_frame = ttk.Frame(
            self.main_paned_window, padding=0, height=300, style="TFrame")

        controls_canvas = tk.Canvas(
            self.controls_container_frame, bg=self.WIDGET_BG, highlightthickness=0, bd=0)
        controls_scrollbar = ttk.Scrollbar(
            self.controls_container_frame, orient="vertical", command=controls_canvas.yview, style="Vertical.TScrollbar")
        controls_canvas.configure(yscrollcommand=controls_scrollbar.set)

        controls_scrollbar.pack(side="right", fill="y")
        controls_canvas.pack(side="left", fill="both", expand=True)

        self.actual_controls_frame = ttk.Frame(
            controls_canvas, padding=(15, 15, 15, 10), style="TFrame")
        controls_canvas_window_id = controls_canvas.create_window(
            (0, 0), window=self.actual_controls_frame, anchor="nw", tags="controls_canvas_frame")

        def _configure_frame_in_canvas(event):
            canvas_width = event.width
            controls_canvas.itemconfig(
                controls_canvas_window_id, width=canvas_width)
            controls_canvas.after_idle(lambda: controls_canvas.configure(
                scrollregion=controls_canvas.bbox("all")))
        controls_canvas.bind("<Configure>", _configure_frame_in_canvas)

        def _update_scrollregion_on_content_change(event=None):
            current_canvas_width = controls_canvas.winfo_width()
            if current_canvas_width > 1:
                controls_canvas.itemconfig(
                    controls_canvas_window_id, width=current_canvas_width)
            controls_canvas.after_idle(lambda: controls_canvas.configure(
                scrollregion=controls_canvas.bbox("all")))
        self.actual_controls_frame.bind(
            "<Configure>", _update_scrollregion_on_content_change)

        if self.controls_panel_visible:
            self.main_paned_window.add(self.controls_container_frame, weight=1)

        ttk.Label(self.actual_controls_frame, text="Configuración de Evento",
                  style="Title.TLabel").pack(pady=(0, 15), anchor="center")

        type_frame = ttk.Frame(self.actual_controls_frame, style="TFrame")
        type_frame.pack(fill="x", pady=(5, 3))
        ttk.Label(type_frame, text="Tipo Evento:",
                  style="TLabel").pack(side="left", padx=(0, 5))
        self.type_combo = ttk.Combobox(type_frame, textvariable=self.selected_explosion_type_name,
                                       values=list(self.explosion_types.keys()), state="readonly",
                                       width=32, style="TCombobox")
        self.type_combo.pack(side="left", fill="x", expand=True)

        self.main_magnitude_frame = ttk.Frame(
            self.actual_controls_frame, style="TFrame")
        self.main_magnitude_frame.pack(fill="x", pady=(5, 0))
        self.main_magnitude_label = ttk.Label(
            self.main_magnitude_frame, text="Magnitud:", style="TLabel")
        self.main_magnitude_label.pack(anchor="w")
        self.main_magnitude_scale = ttk.Scale(self.main_magnitude_frame, orient=tk.HORIZONTAL,
                                              variable=self.main_magnitude_input_value,
                                              command=self._update_yield_display_from_scale, style="Horizontal.TScale")
        self.main_magnitude_scale.pack(fill="x", pady=(2, 3))
        self.main_magnitude_display_label = ttk.Label(
            self.main_magnitude_frame, text="", style="Bold.TLabel")
        self.main_magnitude_display_label.pack(anchor="e", pady=(0, 8))

        self.dynamic_inputs_frame = ttk.Frame(
            self.actual_controls_frame, style="TFrame")
        self.dynamic_inputs_frame.pack(fill="x", pady=(5, 0))

        burst_mode_frame = ttk.Frame(
            self.actual_controls_frame, style="TFrame")
        burst_mode_frame.pack(fill="x", pady=(5, 3))
        ttk.Label(burst_mode_frame, text="Modo Det.:",
                  style="TLabel").pack(side="left", padx=(0, 5))
        self.burst_mode_combo = ttk.Combobox(burst_mode_frame, textvariable=self.simulation_settings["burst_mode"],
                                             values=list(self.burst_modes_map.keys()), state="readonly",
                                             width=28, style="TCombobox")
        self.burst_mode_combo.pack(side="left", fill="x", expand=True)

        self.custom_alt_frame = ttk.Frame(
            self.actual_controls_frame, style="TFrame")
        ttk.Label(self.custom_alt_frame, text="Altitud (m):",
                  style="TLabel").pack(side="left", padx=(0, 5))
        self.custom_alt_entry = ttk.Entry(self.custom_alt_frame, textvariable=self.simulation_settings["custom_burst_altitude_m"],
                                          width=7, style="TEntry")
        self.custom_alt_entry.pack(side="left")

        vis_frame = ttk.Frame(self.actual_controls_frame, style="TFrame")
        vis_frame.pack(fill="x", pady=(5, 3))
        ttk.Label(vis_frame, text="Visibilidad:", style="TLabel").pack(
            side="left", padx=(0, 5))
        self.visibility_combo = ttk.Combobox(vis_frame,
                                             textvariable=self.simulation_settings[
                                                 "atmospheric_visibility_display"],
                                             values=list(
                                                 self.visibility_values_map.keys()),
                                             state="readonly", width=23, style="TCombobox")
        self.visibility_combo.bind(
            "<<ComboboxSelected>>", self._on_visibility_change)
        self.visibility_combo.pack(side="left", fill="x", expand=True)

        self.location_label = ttk.Label(
            self.actual_controls_frame, text="Ubicación: No seleccionada", style="Dim.TLabel", wraplength=350)
        self.location_label.pack(anchor="w", pady=(8, 10), fill="x")

        self.action_button = ttk.Button(self.actual_controls_frame, text="SIMULAR EFECTOS",
                                        command=self._action_button_click, style="NukeSim.Accent.TButton", state=tk.DISABLED)
        self.action_button.pack(fill="x", pady=10)

        _pb_style = ttk.Style()
        _pb_style.configure("Nuke.Horizontal.TProgressbar",
                            troughcolor=self.APP_BG, background=self.DANGER_FG,
                            borderwidth=0, thickness=4)
        self._calc_progress = ttk.Progressbar(
            self.actual_controls_frame,
            style="Nuke.Horizontal.TProgressbar",
            orient="horizontal", mode="indeterminate", length=300)
        self._calc_progress.pack(fill="x", pady=(0, 4))

        try:
            initial_zoom = 0.1
            self.map_viewer = ImageViewer(self.map_frame, self.map_image_path,
                                          initial_zoom_factor=initial_zoom, enable_zoom_slider=True)
            if hasattr(self.map_viewer, 'canvas'):
                self.map_viewer.canvas.config(bg=self.APP_BG)
            if self.map_viewer.zoom_slider_widget and isinstance(self.map_viewer.zoom_slider_widget, tk.Scale):
                self.map_viewer.zoom_slider_widget.config(
                    bg=self.WIDGET_BG, fg=self.WIDGET_FG, troughcolor=self.APP_BG,
                    activebackground=self.WIDGET_ACTIVE_BG, highlightbackground=self.WIDGET_BG,
                    font=(self.FONT_FAMILY_PRIMARY, self.FONT_SMALL_LABEL_SIZE)
                )
            self.map_viewer.set_external_click_handler(
                self._on_map_click_image_coords)
            if self.map_viewer.original_image:
                self.map_image_width_px = self.map_viewer.original_image.width
                self.map_image_height_px = self.map_viewer.original_image.height
                self.map_viewer.canvas.after(
                    100, self._auto_zoom_and_center_spain_map)
            else:
                self.map_image_width_px = 2048
                self.map_image_height_px = 1536
                print(
                    "NukeSimGUI: ImageViewer did not load an image or original_image is None.")
        except Exception as e:
            messagebox.showerror(
                "Error MapViewer", f"No se pudo inicializar el visor de mapa: {e}", parent=self)
            print(f"NukeSimGUI: Critical error initializing ImageViewer: {e}")
            traceback.print_exc()
            self.map_viewer = None

    def _on_type_or_settings_change(self, *args):
        selected_type_name = self.selected_explosion_type_name.get()
        if not selected_type_name:
            return
        type_info = self.explosion_types[selected_type_name]

        for widget in self.dynamic_inputs_frame.winfo_children():
            widget.destroy()
        self.dynamic_input_vars.clear()
        self.dynamic_input_widgets.clear()

        if "inputs" in type_info:
            if self.main_magnitude_frame.winfo_ismapped():
                self.main_magnitude_frame.pack_forget()
            if not self.dynamic_inputs_frame.winfo_ismapped():
                self.dynamic_inputs_frame.pack(fill="x", pady=(
                    5, 0), before=self.burst_mode_combo.master)

            for key, params in type_info["inputs"].items():
                var = tk.DoubleVar(value=params["default"])
                self.dynamic_input_vars[key] = var

                row_frame = ttk.Frame(
                    self.dynamic_inputs_frame, style="TFrame")
                row_frame.pack(fill="x", pady=2)

                ttk.Label(row_frame, text=params["label"] + ":", style="TLabel",
                          width=30, anchor="w").pack(side="left", padx=(0, 5))

                current_val_label = ttk.Label(
                    row_frame, text=f"{var.get():.1f}", style="Bold.TLabel", width=8, anchor="e")

                scale = ttk.Scale(row_frame, from_=params["min"], to=params["max"],
                                  orient=tk.HORIZONTAL, variable=var,
                                  command=lambda v, k_cb=key, p_cb=params, lbl_cb=current_val_label: self._update_dynamic_input_display(
                                      v, k_cb, p_cb, lbl_cb),
                                  style="Horizontal.TScale")
                scale.pack(side="left", fill="x", expand=True, padx=5)
                current_val_label.pack(side="left")

                self.dynamic_input_widgets[key] = scale
                self.dynamic_input_widgets[key +
                                           "_display"] = current_val_label
                self._update_dynamic_input_display(
                    str(var.get()), key, params, current_val_label)

            if type_info.get("calc_method") == "facility_npp_meltdown" or type_info.get("calc_method") == "facility_vce":
                self.simulation_settings["burst_mode"].set(
                    "Explosión de Superficie")
                self.burst_mode_combo.config(state="disabled")
            else:
                self.burst_mode_combo.config(state="readonly")

        else:
            if self.dynamic_inputs_frame.winfo_ismapped():
                self.dynamic_inputs_frame.pack_forget()
            if not self.main_magnitude_frame.winfo_ismapped():
                self.main_magnitude_frame.pack(fill="x", pady=(
                    5, 0), before=self.burst_mode_combo.master)

            new_unit = type_info['energy_unit']
            self.current_main_magnitude_unit.set(new_unit)

            min_val, max_val, default_val, is_int = self._get_yield_scale_params(
                new_unit, type_info)
            self.main_magnitude_label.config(text=f"Magnitud ({new_unit}):")
            self.main_magnitude_scale.config(from_=min_val, to=max_val)
            self.main_magnitude_input_value.set(default_val)
            self._update_yield_display_from_scale()
            self.burst_mode_combo.config(state="readonly")

        self._toggle_custom_altitude_entry()
        self.actual_controls_frame.event_generate("<Configure>")

    def _update_dynamic_input_display(self, value_str, key, params, display_label_widget):
        val = self.dynamic_input_vars[key].get()
        fmt = ".0f" if params.get("step", 0) == 1.0 or isinstance(
            params["default"], int) else ".1f"
        if "percent" in params["label"].lower():
            display_label_widget.config(text=f"{val:{fmt}} %")
        else:
            display_label_widget.config(text=f"{val:{fmt}}")

    def _update_yield_display_from_scale(self, value_str=None):
        current_val = self.main_magnitude_input_value.get()
        unit = self.current_main_magnitude_unit.get()
        fmt = ".3f"

        if unit == "Mt":
            if current_val < 0.01:
                fmt = ".5f"
            elif current_val < 0.1:
                fmt = ".4f"
            elif current_val < 1.0:
                fmt = ".3f"
            elif current_val < 10.0:
                fmt = ".2f"
            else:
                fmt = ".1f"
        elif unit == "kt":
            if current_val < 1.0:
                fmt = ".3f"
            elif current_val < 10.0:
                fmt = ".2f"
            elif current_val < 100.0:
                fmt = ".1f"
            else:
                fmt = ".0f"

        self.main_magnitude_display_label.config(
            text=f"{current_val:{fmt}} {unit}")

    def _detonate(self):
        if not self.detonation_point_orig_image_coords:
            messagebox.showwarning(
                "Punto no Seleccionado", "Haga clic en el mapa para seleccionar el punto de detonación.", parent=self)
            return

        explosion_type_key = self.selected_explosion_type_name.get()
        type_info = self.explosion_types[explosion_type_key]
        calc_method = type_info["calc_method"]

        actual_yield_kt = 0
        display_magnitude_val = 0
        display_magnitude_unit = ""

        if calc_method == "nuclear_device" or calc_method == "conventional_tnt_equivalent":
            display_magnitude_val = self.main_magnitude_input_value.get()
            display_magnitude_unit = self.current_main_magnitude_unit.get()
            if display_magnitude_unit == "kt":
                actual_yield_kt = display_magnitude_val
            elif display_magnitude_unit == "Mt":
                actual_yield_kt = display_magnitude_val * 1000.0

        elif calc_method == "facility_vce":
            masa_ton = self.dynamic_input_vars["masa_combustible_ton"].get()
            eficiencia_percent = self.dynamic_input_vars["eficiencia_explosion_percent"].get(
            )
            display_magnitude_val = masa_ton
            display_magnitude_unit = "ton combustible"
            masa_kg = masa_ton * 1000.0
            energia_total_MJ = masa_kg * self.DEFAULT_FUEL_HEAT_COMBUSTION_MJ_KG
            energia_explosiva_MJ = energia_total_MJ * \
                (eficiencia_percent / 100.0)
            tnt_kg = energia_explosiva_MJ / self.TNT_MJ_PER_KG
            actual_yield_kt = tnt_kg / 1e6

        elif calc_method == "facility_npp_meltdown":
            potencia_MWth = self.dynamic_input_vars["potencia_termica_MWth"].get(
            )
            tnt_eq_secundaria_ton = self.dynamic_input_vars["tnt_eq_explosion_secundaria_ton"].get(
            )
            display_magnitude_val = potencia_MWth
            display_magnitude_unit = "MWth"
            actual_yield_kt = tnt_eq_secundaria_ton / 1000.0

        if actual_yield_kt < 0:
            actual_yield_kt = 0
        if actual_yield_kt == 0 and calc_method not in ["facility_npp_meltdown"]:
            messagebox.showerror(
                "Error de Magnitud", "La magnitud calculada de la explosión es cero o insignificante.", parent=self)
            # No retornar si es NPP, ya que puede haber fuga sin explosión
            if calc_method != "facility_npp_meltdown":
                return

        selected_burst_mode_display = self.simulation_settings["burst_mode"].get(
        )
        burst_mode_internal = self.burst_modes_map.get(
            selected_burst_mode_display, "surface")

        burst_altitude_m = 0.0
        if type_info.get("calc_method").startswith("facility_"):
            burst_mode_internal = "surface"
            self.simulation_settings["burst_mode"].set(
                "Explosión de Superficie")
            self._toggle_custom_altitude_entry()

        if burst_mode_internal == "airburst_low":
            burst_altitude_m = 150.0 + 20 * \
                (actual_yield_kt**(1.0/3.0)) if actual_yield_kt > 0 else 150.0
            burst_altitude_m = max(100.0, burst_altitude_m)
        elif burst_mode_internal == "custom_altitude":
            try:
                burst_altitude_m = float(
                    self.simulation_settings["custom_burst_altitude_m"].get())
                if burst_altitude_m < 0:
                    messagebox.showerror(
                        "Error de Altitud", "La altitud personalizada no puede ser negativa.", parent=self)
                    return
            except ValueError:
                messagebox.showerror(
                    "Error de Altitud", "Valor de altitud personalizada inválido.", parent=self)
                return

        atmospheric_visibility_km_numeric = self.simulation_settings["atmospheric_visibility_km"].get(
        )
        facility_inputs = {k: v.get()
                           for k, v in self.dynamic_input_vars.items()}

        # Show progress bar during calculation
        if hasattr(self, "_calc_progress"):
            self._calc_progress.start(12)
        self.update_idletasks()

        results_m = self._calculate_effects_detailed(
            yield_kt=actual_yield_kt,
            explosion_type_info=type_info,
            burst_altitude_m=burst_altitude_m,
            atmospheric_visibility_km=atmospheric_visibility_km_numeric,
            facility_inputs=facility_inputs
        )

        if hasattr(self, "_calc_progress"):
            self._calc_progress.stop()
            self._calc_progress.config(mode="determinate", value=100)
            self.after(700, lambda: self._calc_progress.config(value=0))

        self._draw_effects_on_map_viewer(results_m, actual_yield_kt)

        self.simulation_active = True
        self.action_button.config(
            text="NUEVA SIMULACIÓN", style="NukeSim.Danger.TButton")
        self.type_combo.config(state="disabled")

        if hasattr(self, 'main_magnitude_scale'):
            self.main_magnitude_scale.config(state="disabled")
        # Iterar sobre las claves (no los valores directamente)
        for widget_key in self.dynamic_input_widgets:
            widget = self.dynamic_input_widgets[widget_key]
            if isinstance(widget, list):
                for sub_widget in widget:
                    if hasattr(sub_widget, 'config'):
                        sub_widget.config(state="disabled")
            elif hasattr(widget, 'config'):
                widget.config(state="disabled")

        self.burst_mode_combo.config(state="disabled")
        self.visibility_combo.config(state="disabled")
        if self.custom_alt_frame.winfo_ismapped():
            if self.custom_alt_entry.winfo_exists():
                self.custom_alt_entry.config(state="disabled")

    def _get_yield_scale_params(self, unit_str, type_info):
        default_yield_input = type_info.get("default_yield_input", 10.0)
        is_int = False
        min_val, max_val = 0.01, 100.0

        if unit_str == "Mt":
            min_val, max_val = 0.001, 100.0
        elif unit_str == "kt":
            if default_yield_input <= 50:
                min_val, max_val = 0.01, 100.0
            elif default_yield_input <= 500:
                min_val, max_val = 0.1, 1000.0
            else:
                min_val, max_val = 1.0, 10000.0

        if unit_str not in ["kt", "Mt"]:
            if isinstance(default_yield_input, int):
                is_int = True

        return min_val, max_val, default_yield_input, is_int

    def _toggle_controls_panel(self):
        if self.controls_panel_visible:
            self.main_paned_window.forget(self.controls_container_frame)
            self.toggle_controls_button.config(text="▼ Mostrar Controles")
        else:
            self.main_paned_window.add(self.controls_container_frame, weight=1)
            self.toggle_controls_button.config(text="▲ Ocultar Controles")
        self.controls_panel_visible = not self.controls_panel_visible

    def _reset_for_new_simulation(self):
        """
        Resetea completamente el estado de la simulación y la GUI a su estado inicial.
        """
        # --- INICIO: Lógica de Limpieza Visual Centralizada ---
        if self.map_viewer:
            # 1. Limpiar todos los overlays (anillos de colores, marcadores)
            self.map_viewer.clear_overlays(prefix_tag="effect_") # Borra todo lo que empiece por "effect_"
            self.map_viewer.remove_overlay("detonation_marker")

            # 2. Limpiar la máscara de escala de grises explícitamente
            self.map_viewer.set_effect_mask(clear=True)
            
            # 3. Forzar a la GUI a procesar estas solicitudes de limpieza AHORA
            self.map_viewer.canvas.update_idletasks()

        # Limpiar la leyenda
        self._clear_effect_rings_map_viewer()
        # --- FIN: Lógica de Limpieza Visual ---
        
        # Resetear el estado lógico de la simulación
        self.detonation_point_orig_image_coords = None
        self.detonation_point_lat_lon = None
        self.location_label.config(text="Ubicación: No seleccionada")
        
        # Resetear los controles de la GUI
        self.action_button.config(text="DETONAR", state=tk.DISABLED, style="NukeSim.Accent.TButton")
        self.simulation_active = False
        
        # Habilitar todos los controles de nuevo
        self.type_combo.config(state="readonly")
        if hasattr(self, 'main_magnitude_scale'): self.main_magnitude_scale.config(state="normal")
        for widget in self.dynamic_input_widgets.values():
            if hasattr(widget, 'config'):
                widget.config(state="normal")
        
        # Re-evaluar si el combobox de modo de detonación debe estar habilitado
        selected_type_name = self.selected_explosion_type_name.get()
        type_info = self.explosion_types.get(selected_type_name, {})
        if not (type_info.get("calc_method") == "facility_npp_meltdown" or \
                type_info.get("calc_method") == "facility_vce"):
            self.burst_mode_combo.config(state="readonly")
        else:
            self.burst_mode_combo.config(state="disabled")

        self.visibility_combo.config(state="readonly")
        if self.custom_alt_frame.winfo_ismapped():
            if self.custom_alt_entry.winfo_exists():
                self.custom_alt_entry.config(state="normal")
                
    def _action_button_click(self):
        if self.simulation_active:
            self._reset_for_new_simulation()
        else:
            self._detonate()

    def _auto_zoom_and_center_spain_map(self):
        if not self.map_viewer or not self.map_viewer.original_image:
            print("NukeSimGUI: _auto_zoom - map_viewer or original_image not ready.")
            return
        self.map_viewer.canvas.update_idletasks()
        canvas_w = self.map_viewer.canvas.winfo_width()
        canvas_h = self.map_viewer.canvas.winfo_height()
        if canvas_w <= 1 or canvas_h <= 1:
            self.map_viewer.canvas.after(
                100, self._auto_zoom_and_center_spain_map)
            return
        if self.map_viewer.original_image:
            self.map_image_width_px = self.map_viewer.original_image.width
            self.map_image_height_px = self.map_viewer.original_image.height
        else:
            print("Error: original_image became None in _auto_zoom_and_center_spain_map.")
            return
        if self.map_image_width_px == 0 or self.map_image_height_px == 0:
            print("Error: Dimensiones de imagen de mapa son cero en auto_zoom.")
            return
        img_w = self.map_image_width_px
        img_h = self.map_image_height_px
        zoom_w = (canvas_w * 0.95) / img_w if img_w > 0 else 1.0
        zoom_h = (canvas_h * 0.95) / img_h if img_h > 0 else 1.0
        fit_zoom = min(zoom_w, zoom_h)
        fit_zoom = max(0.01, fit_zoom)
        center_img_x = img_w / 2.0
        center_img_y = img_h / 2.0
        self.map_viewer.set_zoom_at_point(fit_zoom, center_img_x, center_img_y)

    def _toggle_custom_altitude_entry(self, *args):
        selected_display_mode = self.simulation_settings["burst_mode"].get()
        internal_mode = self.burst_modes_map.get(selected_display_mode)
        current_state_is_mapped = self.custom_alt_frame.winfo_ismapped()
        if self.burst_mode_combo.cget("state") == tk.DISABLED:
            if current_state_is_mapped:
                self.custom_alt_frame.pack_forget()
            return
        if internal_mode == "custom_altitude":
            if not current_state_is_mapped:
                self.custom_alt_frame.pack(fill="x", pady=(
                    3, 7), after=self.burst_mode_combo.master)
        else:
            if current_state_is_mapped:
                self.custom_alt_frame.pack_forget()
        if hasattr(self.actual_controls_frame, 'event_generate'):
            self.actual_controls_frame.event_generate("<Configure>")

    def _on_visibility_change(self, event=None):
        selected_text_display = self.simulation_settings["atmospheric_visibility_display"].get(
        )
        numeric_value = self.visibility_values_map.get(
            selected_text_display, 20.0)
        self.simulation_settings["atmospheric_visibility_km"].set(
            numeric_value)

    def _original_image_to_latlon(self, x_orig_px, y_orig_px):
        if self.map_image_width_px is None or self.map_image_height_px is None:
            if self.map_viewer and self.map_viewer.original_image:
                self.map_image_width_px = self.map_viewer.original_image.width
                self.map_image_height_px = self.map_viewer.original_image.height
            else:
                return None
        if self.map_image_width_px == 0 or self.map_image_height_px == 0:
            return None
        lon_range = self.map_geo_bounds["max_lon"] - \
            self.map_geo_bounds["min_lon"]
        lat_range = self.map_geo_bounds["max_lat"] - \
            self.map_geo_bounds["min_lat"]
        if abs(lon_range) < 1e-6 or abs(lat_range) < 1e-6:
            return None
        x_orig_px = max(0, min(x_orig_px, self.map_image_width_px))
        y_orig_px = max(0, min(y_orig_px, self.map_image_height_px))
        lon = self.map_geo_bounds["min_lon"] + \
            (x_orig_px / self.map_image_width_px) * lon_range
        lat = self.map_geo_bounds["max_lat"] - \
            (y_orig_px / self.map_image_height_px) * lat_range
        return lat, lon

    def _latlon_to_original_image_coords(self, lat, lon):
        if self.map_image_width_px is None or self.map_image_height_px is None:
            if self.map_viewer and self.map_viewer.original_image:
                self.map_image_width_px = self.map_viewer.original_image.width
                self.map_image_height_px = self.map_viewer.original_image.height
            else:
                return None, None
        if self.map_image_width_px == 0 or self.map_image_height_px == 0:
            return None, None
        lon_range = self.map_geo_bounds["max_lon"] - \
            self.map_geo_bounds["min_lon"]
        lat_range = self.map_geo_bounds["max_lat"] - \
            self.map_geo_bounds["min_lat"]
        if abs(lon_range) < 1e-6 or abs(lat_range) < 1e-6:
            return None, None
        x_orig_px = (
            (lon - self.map_geo_bounds["min_lon"]) / lon_range) * self.map_image_width_px
        y_orig_px = (
            (self.map_geo_bounds["max_lat"] - lat) / lat_range) * self.map_image_height_px
        return x_orig_px, y_orig_px

    def _get_map_pixels_per_meter(self, use_full_res=False):
        """Calcula la escala de píxeles por metro del mapa."""
        if not self.map_viewer:
            print("ADVERTENCIA: _get_map_pixels_per_meter llamado antes de que map_viewer exista.")
            return 0.0001

        if use_full_res:
            # Usa las dimensiones de la imagen original a máxima resolución para la mayor precisión
            map_width, map_height = self.map_viewer.original_full_res_size
        else:
            # Usa la imagen de trabajo de mayor resolución de la pirámide
            if not self.map_viewer.original_image:
                print("ADVERTENCIA: map_viewer.original_image no está disponible.")
                return 0.0001
            map_width, map_height = self.map_viewer.original_image.size

        if map_width == 0 or map_height == 0:
            print("ADVERTENCIA: Dimensiones del mapa son cero para el cálculo de px/m.")
            return 0.0001
        
        center_lat_deg = (self.map_geo_bounds["min_lat"] + self.map_geo_bounds["max_lat"]) / 2.0
        center_lat_rad = math.radians(center_lat_deg)
        earth_radius_m = 6371000.0
        
        m_per_deg_lon = (math.pi / 180.0) * earth_radius_m * math.cos(center_lat_rad)
        m_per_deg_lat = (math.pi / 180.0) * earth_radius_m
        
        map_lon_span_deg = self.map_geo_bounds["max_lon"] - self.map_geo_bounds["min_lon"]
        map_lat_span_deg = self.map_geo_bounds["max_lat"] - self.map_geo_bounds["min_lat"]
        
        map_width_m = map_lon_span_deg * m_per_deg_lon
        map_height_m = map_lat_span_deg * m_per_deg_lat
        
        if map_width_m <= 0 or map_height_m <= 0:
            print("ADVERTENCIA: La extensión del mapa en metros es cero.")
            return 0.0001
            
        px_per_m_w = map_width / map_width_m
        px_per_m_h = map_height / map_height_m
        
        # Devolver el promedio de las escalas horizontal y vertical
        return (px_per_m_w + px_per_m_h) / 2.0


    def _get_hob_for_current_settings(self, yield_kt):
        selected_burst_mode_display = self.simulation_settings["burst_mode"].get(
        )
        burst_mode_internal = self.burst_modes_map.get(
            selected_burst_mode_display, "surface")  # Default to surface
        hob_m = 0.0
        actual_yield_kt_calc = max(1e-9, yield_kt)

        # "airburst_optimal" no está en self.burst_modes_map, usar los que sí están
        if burst_mode_internal == "airburst_low":
            hob_m = 150.0 + 20 * (actual_yield_kt_calc**(1.0/3.0))
            hob_m = max(100.0, hob_m)
        elif burst_mode_internal == "custom_altitude":
            try:
                hob_m = float(
                    self.simulation_settings["custom_burst_altitude_m"].get())
            except ValueError:
                hob_m = 0.0
            if hob_m < 0:
                hob_m = 0.0
        # Si es "surface", hob_m permanece 0.0
        return hob_m

    def _m_to_km_str_detailed(self, meters, p_m=0, p_km=2):
        if meters is None or not isinstance(meters, (int, float)) or not math.isfinite(meters) or meters < 0:
            return "N/A"
        if meters <= 1e-3:
            return "~0 m"
        if meters < 0.01:
            return f"{meters*1000:.{p_m if p_m > 0 else 0}f} mm"
        if meters < 1.0:
            return f"{meters*100:.{p_m if p_m > 0 else 1}f} cm"
        if meters < 1000.0:
            return f"{meters:.{p_m if p_m > 0 else 1}f} m"
        return f"{meters/1000.0:.{p_km}f} km"

    def _hex_to_rgba(self, hex_color, alpha):
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            return (128, 128, 128, alpha)
        try:
            rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return rgb + (alpha,)
        except ValueError:
            return (128, 128, 128, alpha)

    def _clear_effect_rings_map_viewer(self):
        if self.map_viewer:
            # Limpiar los óvalos de relleno y contorno
            self.map_viewer.clear_overlays(prefix_tag="effect_fill_")
            self.map_viewer.clear_overlays(prefix_tag="effect_outline_")

        if self.legend_frame and self.legend_frame.winfo_exists():
            self.legend_frame.destroy()
            self.legend_frame = None
        self.legend_color_square_images = []

    def _draw_effect_legend(self, legend_data):
        if not self.map_viewer or not self.map_viewer.canvas or not self.map_viewer.canvas.winfo_exists():
            return

        if self.legend_frame and self.legend_frame.winfo_exists():
            self.legend_frame.destroy()
        self.legend_color_square_images = []

        self.legend_frame = tk.LabelFrame(self.map_viewer.canvas, text="Leyenda de Efectos",
                                          font=self.FONT_LEGEND_TITLE,
                                          bg=self.WIDGET_BG, fg=self.WIDGET_FG,
                                          bd=1, relief="solid", padx=5, pady=5)

        sorted_legend_data = sorted(
            legend_data, key=lambda item: item["radius_m"])

        for item in sorted_legend_data:
            entry_frame = tk.Frame(self.legend_frame, bg=self.WIDGET_BG)
            entry_frame.pack(anchor="w", fill="x", pady=1)

            color_for_swatch_str = item["config"].get(
                "outline_color", "#FFFFFF")
            color_square_size = 10
            try:
                img = PIL_Image.new(
                    'RGB', (color_square_size, color_square_size), color_for_swatch_str)
                photo_img = ImageTk.PhotoImage(image=img, master=entry_frame)
                self.legend_color_square_images.append(photo_img)
                color_swatch = tk.Label(
                    entry_frame, image=photo_img, bg=self.WIDGET_BG)
                color_swatch.image = photo_img
            except Exception as e_img:
                print(f"Error creando swatch de color para leyenda: {e_img}")
                color_swatch = tk.Label(entry_frame, text="■", fg=color_for_swatch_str, bg=self.WIDGET_BG, font=(
                    self.FONT_FAMILY_PRIMARY, 12))
            color_swatch.pack(side="left", padx=(0, 5))

            radius_text = self._m_to_km_str_detailed(item["radius_m"])
            display_name = item['config']['display_name']
            consequence_text = item['config'].get('consequence', '')

            legend_entry_text = f"{display_name}: {radius_text}"
            if consequence_text:
                legend_entry_text += f" - {consequence_text}"

            tk.Label(entry_frame, text=legend_entry_text, font=self.FONT_LEGEND,
                     bg=self.WIDGET_BG, fg=self.WIDGET_FG, anchor="w", justify="left",
                     wraplength=350).pack(side="left", fill="x", expand=True)

        self.legend_frame.place(
            in_=self.map_viewer.canvas, relx=0.98, rely=0.02, anchor="ne", bordermode="outside")

    def _export_simulation_png(self):
        from tkinter import filedialog
        from PIL import ImageDraw, ImageFont
        if not self.map_viewer or not self.map_viewer.processed_image:
            messagebox.showwarning("Sin simulación", "Ejecute una simulación primero.", parent=self)
            return
        filepath = filedialog.asksaveasfilename(
            parent=self, defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            title="Guardar simulación como PNG"
        )
        if not filepath:
            return
        try:
            img = self.map_viewer.processed_image.copy().convert("RGB")
            draw = ImageDraw.Draw(img)
            try:
                font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 13)
                font_body  = ImageFont.truetype("DejaVuSans.ttf", 11)
            except Exception:
                font_title = ImageFont.load_default()
                font_body  = font_title

            if self.legend_frame and self.legend_frame.winfo_exists() and self.map_viewer.canvas.winfo_exists():
                canvas = self.map_viewer.canvas
                lx = self.legend_frame.winfo_x() - canvas.winfo_rootx() + canvas.winfo_x()
                ly = self.legend_frame.winfo_y() - canvas.winfo_rooty() + canvas.winfo_y()
                if 0 <= lx < img.width and 0 <= ly < img.height:
                    pass

            if self.detonation_point_lat_lon:
                lat, lon = self.detonation_point_lat_lon
                exp_type = self.selected_explosion_type_name.get()[:40]
                caption = f"{exp_type} | Lat {lat:.4f}° Lon {lon:.4f}°"
                draw.rectangle([0, img.height - 22, img.width, img.height],
                               fill=(10, 15, 30, 200))
                draw.text((6, img.height - 19), caption, font=font_body, fill=(220, 220, 230))

            img.save(filepath, "PNG")
            messagebox.showinfo("Exportado", f"Imagen guardada en:\n{filepath}", parent=self)
        except Exception as e:
            messagebox.showerror("Error al exportar", str(e), parent=self)

    def _on_close_nuke_sim(self):
        if hasattr(self, 'map_viewer') and self.map_viewer:
            if hasattr(self.map_viewer, 'destroy_internal_widgets'):
                self.map_viewer.destroy_internal_widgets()
            self.map_viewer = None
        if self.legend_frame and self.legend_frame.winfo_exists():
            self.legend_frame.destroy()
            self.legend_frame = None
        self.legend_color_square_images = []

        self.destroy()
        if self.master_root and hasattr(self.master_root, 'deiconify') and self.master_root.winfo_exists():
            self.master_root.deiconify()

    def _on_map_click_image_coords(self, tk_event, orig_img_x, orig_img_y):
        if self.simulation_active:
            return

        if not self.map_viewer or orig_img_x is None or orig_img_y is None:
            self.location_label.config(
                text="Ubicación: Clic fuera del área del mapa")
            return

        self.detonation_point_orig_image_coords = (orig_img_x, orig_img_y)
        self.detonation_point_lat_lon = self._original_image_to_latlon(
            orig_img_x, orig_img_y)

        if self.detonation_point_lat_lon:
            lat, lon = self.detonation_point_lat_lon
            self.location_label.config(
                text=f"Ubicación: Lat {lat:.4f}°, Lon {lon:.4f}°")
        else:
            self.location_label.config(
                text=f"Ubicación: Img Coords ({orig_img_x:.0f}, {orig_img_y:.0f})")

        self.map_viewer.remove_overlay("detonation_marker")
        self.map_viewer.add_overlay_marker("detonation_marker", orig_img_x, orig_img_y,
                                           screen_size_px=5,
                                           color="red", outline="white", width=1)

        self.action_button.config(
            text="DETONAR", state=tk.NORMAL, style="NukeSim.Accent.TButton")
        self._clear_effect_rings_map_viewer()
