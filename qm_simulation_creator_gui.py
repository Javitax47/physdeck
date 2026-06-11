# --- START OF FILE qm_simulation_creator_gui.py ---

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from tkinter import messagebox, ttk
import traceback
import threading
import queue
import subprocess
import signal
import numpy as np

from gui_utils import ValueAdjuster
import theme

# This global would ideally be passed in or managed by the main app's configuration
# For now, to make it runnable standalone for testing, it's here.
# In the final app, main_app.py should define base_dir and pass it if needed.
BASE_DIR_QM_CREATOR = os.path.dirname(os.path.abspath(__file__))

class QMSimulationCreatorGUI(tk.Toplevel):
    def __init__(self, master=None, base_dir_path=None):
        super().__init__(master)
        self.title("Crear Simulación QMSolve")
        self.configure(bg=theme.BG_ROOT)
        self.attributes("-fullscreen", True)
        self.master_root = master # Reference to the main application window
        
        self.base_dir = base_dir_path if base_dir_path else BASE_DIR_QM_CREATOR

        # --- Fuentes ---
        self.title_font = ("Arial", 22, "bold") # Slightly smaller for sub-views
        self.button_font = ("Arial", 18, "bold") 
        self.status_font = ("Arial", 11, "italic") # Smaller for status bar, italic
        self.value_font = ("Arial", 20, "bold") 
        self.param_font = ("Arial", 14) # For ValueAdjuster labels, OptionMenu
        self.ui_font = ("Arial", 13)    # For general UI text labels
        self.desc_font = ("Arial", 10, "italic") 
        
        # --- Estado de la Simulación ---
        self.simulation_config = {
            "sim_type": "Eigenstates", # "Eigenstates" or "Time Dependent"
            "ndim": 1, # 1, 2, or 3
            "mass": "m_e", # String like "m_e", "2*m_e", "1.0"
            "N": 128, # Integer, points per dimension
            "extent": 20.0, # Float, Angstroms
            "potential_key": None, # Key from potential_options_map
            "potential_params": {}, # Populated based on chosen potential
            # Eigenstate specific
            "eigen_max_states": 10,
            "eigen_method": "eigsh", # "eigsh" or "lobpcg" based on qmsolve
            # Time dependent specific
            "time_total_fs": 5.0,
            "time_dt_divisor": 2000, # T_total / this = dt
            "time_store_steps": 200,
            "time_method": "crank-nicolson", # "crank-nicolson" or "split-step"
            # Initial Wavefunction (Gaussian)
            "wf_sigma_A": 0.7, # Angstroms
            "wf_x0_A": 0.0,    # Angstroms
            "wf_y0_A": 0.0,    # Angstroms
            "wf_z0_A": 0.0,    # Angstroms
            "wf_px0_active": False, # Boolean for initial momentum in x
            "wf_px0_v0_A_fs": 10.0, # Initial velocity in Angstroms/femtosecond if px0_active
        }
        
        self.ndim_map = {"1D": 1, "2D": 2, "3D": 3} # For display to value
        
        self.potential_options_map = {
            "Harmonic": {
                "name": "HarmonicOscillator", "dims": [1, 2, 3],
                "params": {"k_factor": 100},
                "desc": "Oscilador armónico V(r)=½kr². Niveles equiespaciados Eₙ=(n+½)ℏω. Solución analítica exacta."},
            "InfiniteWell": {
                "name": "InfiniteSquareWell", "dims": [1, 2],
                "params": {"V0_wall": 1000},
                "desc": "Partícula en caja : paredes de potencial muy altas. Eₙ∝n². El ejemplo más simple con niveles discretos."},
            "GaussBump": {
                "name": "GaussianBarrier", "dims": [1, 2],
                "params": {"V_bump": 3.0, "sigma_bump": 0.8},
                "desc": "Barrera/pozo gaussiano. V(x)=V₀·exp(-x²/2σ²). Ideal para estudiar tunelización o estados ligados."},
            "DblWell": {
                "name": "DoubleWell", "dims": [1, 2],
                "params": {"V_barrier": 3.0, "x_sep": 3.0},
                "desc": "Doble pozo simétrico. Los estados se hibridan en bonding/antibonding con splitting exponencial en la barrera."},
            "Morse": {
                "name": "MorsePotential", "dims": [1],
                "params": {"D_eV": 5.0, "alpha_A": 1.0, "r0_A": 0.0},
                "desc": "Potencial de Morse V(x)=D(1-e^{-α(x-x₀)})²-D. Modela la anharmonicidad en moléculas diatómicas."},
            "Coulomb": {
                "name": "CoulombPotential3D", "dims": [3],
                "params": {},
                "desc": "Potencial Coulombiano -e²/r (solo 3D). Reproduce los orbitales del átomo de hidrógeno (1s, 2s, 2p…)."},
            "GaussWells2D": {
                "name": "DoubleGaussianWells2D", "dims": [2],
                "params": {"V_gauss": 25.7, "mu_gauss": 0.7, "sigma_gauss": 0.5},
                "desc": "Dos pozos gaussianos 2D. Muestra desdoblamiento de estados enlazantes/antienlazantes."},
            "MagField2D": {
                "name": "MagneticField2D", "dims": [2],
                "params": {"Bz_tesla": 1.0},
                "desc": "Campo magnético perpendicular uniforme Bz (solo 2D). Genera niveles de Landau degenerados."},
            "DblBarrier": {
                "name": "DoubleBarrierPotential", "dims": [1, 2],
                "params": {"V0_barrier": 1.7, "a_barrier": 3.0, "b_barrier": 5.0},
                "desc": "Doble barrera rectangular : tunelización resonante: transmisión T→1 cuando E coincide con cuasi-nivel del pozo central."},
        }


        # --- Widgets Principales ---
        self.status_frame = tk.Frame(self, bg=theme.BG_CARD, height=120) # Slightly taller for more info
        self.status_frame.pack(side="top", fill="x", pady=(0,5)) # Small gap below status
        self.status_label = tk.Label(self.status_frame, text="Configuración Actual: ...", 
                                     font=self.status_font, fg=theme.FG_AMBER, bg=theme.BG_CARD, 
                                     justify="left", anchor="nw", 
                                     wraplength=self.winfo_screenwidth() - 40, padx=10)
        self.status_label.pack(padx=10, pady=5, fill="both", expand=True)

        self.main_content_frame = tk.Frame(self, bg=theme.BG_ROOT) # Renamed for clarity
        self.main_content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.main_content_frame.grid_columnconfigure(0, weight=1) 

        self.action_buttons_frame = tk.Frame(self, bg=theme.BG_ROOT) # Renamed for clarity
        self.action_buttons_frame.pack(side="bottom", fill="x", pady=10)
        self.action_buttons_frame.grid_columnconfigure(0, weight=1)
        self.action_buttons_frame.grid_columnconfigure(1, weight=1)
        self.action_buttons_frame.grid_columnconfigure(2, weight=1)

        self.show_main_categories()
        self.update_status_label()

        self.protocol("WM_DELETE_WINDOW", self._on_close_creator)

    def _on_close_creator(self):
        try:
            self.attributes("-fullscreen", False)
        except Exception:
            pass
        if self.master_root and hasattr(self.master_root, 'winfo_exists'):
            try:
                if self.master_root.winfo_exists():
                    self.master_root.after(50, self.master_root.deiconify)
            except Exception:
                pass
        self.after(10, self.destroy)

    def clear_main_frame(self):
        for widget in self.main_content_frame.winfo_children():
            widget.destroy()
        # Reset row weights
        for i in range(self.main_content_frame.grid_size()[1]):
             self.main_content_frame.grid_rowconfigure(i, weight=0)

    def update_status_label(self):
        cfg = self.simulation_config
        pot_key = cfg['potential_key']
        pot_name_display = pot_key if pot_key else "No seleccionado"
        
        status_lines = [
            f"Tipo: {cfg['sim_type']}   |   Dimensiones: {cfg['ndim']}D   |   Masa: {cfg['mass']}",
            f"Malla: N={cfg['N']}, Extent={cfg['extent']:.1f} Å",
            f"Potencial: {pot_name_display}",
        ]
        if pot_key and cfg['potential_params']:
             params_str = ", ".join([f"{k.replace('_', ' ').title()}={v}" for k,v in cfg['potential_params'].items()])
             status_lines.append(f"  └ Parámetros Potencial: {params_str}")
        
        if cfg['sim_type'] == 'Eigenstates':
             status_lines.append(f"Autoestados: Máx. Estados={cfg['eigen_max_states']}, Método Solver='{cfg['eigen_method']}'")
        else: # Time Dependent
             status_lines.append(f"Temporal: T_total={cfg['time_total_fs']:.1f} fs, dt_div={cfg['time_dt_divisor']}, Pasos Guardados={cfg['time_store_steps']}, Método='{cfg['time_method']}'")
             wf_pos = f"x0={cfg['wf_x0_A']:.1f}"
             if cfg['ndim'] >= 2: wf_pos += f", y0={cfg['wf_y0_A']:.1f}"
             if cfg['ndim'] >= 3: wf_pos += f", z0={cfg['wf_z0_A']:.1f}"
             px0_status = "Activo" if cfg['wf_px0_active'] else "Inactivo"
             status_lines.append(f"  └ Onda Inicial (Gaussiana): σ={cfg['wf_sigma_A']:.1f} Å, {wf_pos} Å, Px0: {px0_status} (v0={cfg['wf_px0_v0_A_fs']:.1f} Å/fs)")
        
        self.status_label.config(text="\n".join(status_lines))


    def create_main_category_button(self, text, command, fg_color="lightgreen"): # Renamed for clarity
        btn = tk.Button(self.main_content_frame, text=text, font=self.button_font, 
                        fg=fg_color, bg=theme.BG_CARD, activebackground=theme.BG_CARD_HOV, activeforeground=fg_color, 
                        command=command, relief="raised", borderwidth=2, pady=8) # Standardized padding
        return btn

    def show_main_categories(self):
        self.clear_main_frame()
        categories = [
            ("Tipo de Simulación", self.select_sim_type),
            ("Dimensionalidad del Espacio", self.select_ndim),
            ("Masa de la Partícula", self.select_mass),
            ("Resolución de Malla (N)", lambda: self.adjust_value_view_config("N", "Número de Puntos de Malla (N)", 32, 512, 32, "{:d}", True, 
                                                                     "Puntos por dimensión. Mayor N mejora la precisión pero aumenta el tiempo de cálculo.")),
            ("Tamaño de Malla (Extent Å)", lambda: self.adjust_value_view_config("extent", "Extensión de la Malla (Å)", 5.0, 100.0, 1.0, "{:.1f}", False,
                                                                        "Tamaño físico de la caja de simulación en Angstroms (Å) para cada dimensión.")),
            ("Seleccionar Potencial", self.select_potential_type),
        ]
        if self.simulation_config['potential_key'] and self.potential_options_map[self.simulation_config['potential_key']]['params']:
            categories.append((f"Parámetros de '{self.simulation_config['potential_key']}'", self.select_potential_params_view))
        
        if self.simulation_config['sim_type'] == "Eigenstates":
             categories.append(("Opciones de Autoestados", self.select_eigen_options_view))
        else: # Time Dependent
             categories.append(("Opciones de Simulación Temporal", self.select_time_options_view))
             categories.append(("Configurar Función de Onda Inicial", self.select_wf_options_view))

        for i, (text, command) in enumerate(categories):
            btn = self.create_main_category_button(text, command)
            btn.grid(row=i, column=0, sticky="nsew", padx=20, pady=(3,3)) # Reduced pady
            self.main_content_frame.grid_rowconfigure(i, weight=1) # Distribute space
        
        self.add_action_buttons_to_bottom()
        self.update_status_label()

    def select_sim_type(self):
        self.clear_main_frame()
        options = ["Eigenstates", "Time Dependent"]
        descriptions = {
            "Eigenstates": "Calcula los autoestados estacionarios (niveles de energía y funciones de onda) del sistema.",
            "Time Dependent": "Simula la evolución temporal de una función de onda inicial bajo la influencia del potencial."
        }
        tk.Label(self.main_content_frame, text="Seleccione el Tipo de Simulación", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15))
        
        for i, option in enumerate(options):
            cmd = lambda o=option: self.set_config_value_and_return("sim_type", o, self.show_main_categories)
            btn = self.create_main_category_button(option, cmd)
            btn.grid(row=i+1, column=0, sticky="nsew", padx=40, pady=5)
            
            desc_label = tk.Label(self.main_content_frame, text=descriptions[option], font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, wraplength=self.winfo_screenwidth() - 100, justify="center")
            desc_label.grid(row=i+2, column=0, sticky="ew", padx=50, pady=(0,10))
            
            self.main_content_frame.grid_rowconfigure(i+1, weight=0) # Button row
            self.main_content_frame.grid_rowconfigure(i+2, weight=0) # Description row
        
        self.main_content_frame.grid_rowconfigure(0, weight=0) # Title row
        self.main_content_frame.grid_rowconfigure(len(options)*2 + 1, weight=1) # Spacer row to push buttons up
        self.add_back_button_to_view(self.show_main_categories)


    def select_ndim(self):
        self.clear_main_frame()
        options_map = self.ndim_map # {"1D": 1, "2D": 2, "3D": 3}
        descriptions = {
            "1D": "Simulación en una dimensión espacial (eje X).",
            "2D": "Simulación en dos dimensiones espaciales (plano XY).",
            "3D": "Simulación en tres dimensiones espaciales (espacio XYZ)."
        }
        tk.Label(self.main_content_frame, text="Seleccione la Dimensionalidad", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15))

        row_idx = 1
        for display_text, ndim_value in options_map.items():
            def set_ndim_and_check_potential(new_ndim_val):
                current_potential_key = self.simulation_config['potential_key']
                if current_potential_key:
                    allowed_dims = self.potential_options_map[current_potential_key]['dims']
                    if new_ndim_val not in allowed_dims:
                        messagebox.showwarning("Advertencia de Potencial", 
                                               f"El potencial '{current_potential_key}' no es compatible con {new_ndim_val}D. "
                                               "El potencial será deseleccionado.")
                        self.simulation_config['potential_key'] = None
                        self.simulation_config['potential_params'] = {}
                self.set_config_value_and_return("ndim", new_ndim_val, self.show_main_categories)

            cmd = lambda v=ndim_value: set_ndim_and_check_potential(v)
            btn = self.create_main_category_button(display_text, cmd)
            btn.grid(row=row_idx, column=0, sticky="nsew", padx=40, pady=5)
            row_idx += 1
            desc_label = tk.Label(self.main_content_frame, text=descriptions[display_text], font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, wraplength=self.winfo_screenwidth() - 100, justify="center")
            desc_label.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=(0,10))
            row_idx += 1
        
        self.main_content_frame.grid_rowconfigure(0, weight=0) # Title
        for i in range(1, row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0) # Content rows
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        self.add_back_button_to_view(self.show_main_categories)


    def select_mass(self):
        self.clear_main_frame()
        # Options are strings that will be used directly in the generated qmsolve script
        options = ["m_e", "2*m_e", "0.5*m_e", "1.0"] 
        descriptions = {
            "m_e": "Masa del electrón (valor por defecto en QMSolve).",
            "2*m_e": "Dos veces la masa del electrón.",
            "0.5*m_e": "La mitad de la masa del electrón.",
            "1.0": "Masa igual a 1.0 en unidades atómicas de QMSolve (aproximadamente m_e)."
        }
        tk.Label(self.main_content_frame, text="Seleccione la Masa de la Partícula", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15))

        row_idx = 1
        for option_str in options:
            cmd = lambda o=option_str: self.set_config_value_and_return("mass", o, self.show_main_categories)
            btn = self.create_main_category_button(option_str, cmd)
            btn.grid(row=row_idx, column=0, sticky="nsew", padx=40, pady=5)
            row_idx += 1
            desc_label = tk.Label(self.main_content_frame, text=descriptions[option_str], font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, wraplength=self.winfo_screenwidth() - 100, justify="center")
            desc_label.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=(0,10))
            row_idx += 1

        for i in range(row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        self.add_back_button_to_view(self.show_main_categories)
        
    def select_potential_type(self): # Renamed to avoid conflict with internal var
        self.clear_main_frame()
        current_ndim_val = self.simulation_config['ndim']
        
        # Filter potentials compatible with current ndim
        available_potentials_items = []
        for key, data in self.potential_options_map.items():
            if current_ndim_val in data["dims"]:
                available_potentials_items.append((key, data))

        tk.Label(self.main_content_frame, text="Seleccione un Tipo de Potencial", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15))
        row_idx = 1

        if not available_potentials_items:
            tk.Label(self.main_content_frame, text=f"No hay potenciales predefinidos\ncompatibles con {current_ndim_val}D.", 
                     font=self.ui_font, fg=theme.FG_AMBER, bg=theme.BG_ROOT, justify="center").grid(row=row_idx, column=0, pady=20)
            row_idx +=1
        else:
            for pot_key, pot_data in available_potentials_items:
                def set_potential_choice(key_chosen, params_default):
                     self.simulation_config['potential_key'] = key_chosen
                     # Initialize with default params from map, deepcopy if mutable
                     self.simulation_config['potential_params'] = params_default.copy() if isinstance(params_default, dict) else {}
                     self.show_main_categories()

                cmd = lambda k=pot_key, p=pot_data['params']: set_potential_choice(k, p)
                btn = self.create_main_category_button(pot_key, cmd)
                btn.grid(row=row_idx, column=0, sticky="nsew", padx=40, pady=5)
                row_idx += 1
                desc_text = pot_data.get("desc", "Sin descripción disponible.")
                desc_label = tk.Label(self.main_content_frame, text=desc_text, font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, wraplength=self.winfo_screenwidth() - 100, justify="center")
                desc_label.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=(0,10))
                row_idx += 1
        
        for i in range(row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        self.add_back_button_to_view(self.show_main_categories)

    def select_potential_params_view(self): # Renamed
        potential_key_selected = self.simulation_config['potential_key']
        if not potential_key_selected: 
            messagebox.showinfo("Info", "Primero seleccione un tipo de potencial.")
            self.show_main_categories()
            return

        param_definitions_for_potential = self.potential_options_map[potential_key_selected]['params']
        if not param_definitions_for_potential: # No parameters to adjust
             messagebox.showinfo("Info", f"El potencial '{potential_key_selected}' no tiene parámetros ajustables desde esta interfaz.")
             self.show_main_categories()
             return
        
        param_ui_details_map = {
            "k_factor":   {"label": "Factor k (eV/Å²)",     "min": 10,   "max": 500,  "step": 10,  "fmt": "{:d}",   "int": True,  "desc": "Constante de fuerza del OA. Mayor k → niveles más separados."},
            "V0_wall":    {"label": "Altura pared V₀ (eV)", "min": 100,  "max": 5000, "step": 100, "fmt": "{:d}",   "int": True,  "desc": "Energía de las paredes (caja infinita si V₀≫E_sistema)."},
            "V_bump":     {"label": "Amplitud V₀ (eV)",     "min": -20,  "max": 20.0, "step": 0.5, "fmt": "{:.1f}",              "desc": "Altura de la gaussiana. Positivo=barrera, negativo=pozo."},
            "sigma_bump": {"label": "Anchura σ (Å)",        "min": 0.2,  "max": 5.0,  "step": 0.1, "fmt": "{:.1f}",              "desc": "Anchura de la barrera/pozo gaussiano."},
            "V_barrier":  {"label": "Altura barrera (eV)",  "min": 0.5,  "max": 30.0, "step": 0.5, "fmt": "{:.1f}",              "desc": "Altura de la barrera central del doble pozo."},
            "x_sep":      {"label": "Separación pozos (Å)", "min": 0.5,  "max": 10.0, "step": 0.5, "fmt": "{:.1f}",              "desc": "Distancia entre los mínimos de los dos pozos."},
            "D_eV":       {"label": "Profundidad D (eV)",   "min": 0.5,  "max": 20.0, "step": 0.5, "fmt": "{:.1f}",              "desc": "Profundidad del pozo de Morse (energía de disociación)."},
            "alpha_A":    {"label": "α (Å⁻¹)",              "min": 0.2,  "max": 5.0,  "step": 0.1, "fmt": "{:.1f}",              "desc": "Ancho del pozo. Mayor α → pozo más angosto (molécula rígida)."},
            "r0_A":       {"label": "r₀ (Å)",               "min": -8.0, "max": 8.0,  "step": 0.5, "fmt": "{:.1f}",              "desc": "Posición del mínimo del potencial de Morse."},
            "V_gauss":    {"label": "Amplitud V (factor)",  "min": 1.0,  "max": 100.0,"step": 0.1, "fmt": "{:.1f}",              "desc": "Profundidad/altura de los pozos gaussianos 2D."},
            "mu_gauss":   {"label": "Separación μ (Å)",     "min": 0.1,  "max": 5.0,  "step": 0.1, "fmt": "{:.1f}",              "desc": "Distancia del centro a cada pozo gaussiano."},
            "sigma_gauss":{"label": "Ancho σ (Å)",          "min": 0.1,  "max": 3.0,  "step": 0.1, "fmt": "{:.1f}",              "desc": "Anchura (σ) de los pozos gaussianos."},
            "Bz_tesla":   {"label": "Campo Bz (Tesla)",     "min": 0.01, "max": 20.0, "step": 0.1, "fmt": "{:.2f}",              "desc": "Intensidad del campo magnético perpendicular (Tesla)."},
            "V0_barrier": {"label": "Altura V₀ (eV)",       "min": 0.1,  "max": 20.0, "step": 0.1, "fmt": "{:.1f}",              "desc": "Altura de las barreras rectangulares."},
            "a_barrier":  {"label": "Ancho barrera a (Å)",  "min": 0.1,  "max": 10.0, "step": 0.1, "fmt": "{:.1f}",              "desc": "Anchura de cada barrera rectangular."},
            "b_barrier":  {"label": "Ancho pozo b (Å)",     "min": 0.1,  "max": 20.0, "step": 0.1, "fmt": "{:.1f}",              "desc": "Anchura del pozo central entre las dos barreras."},
        }
        self.clear_main_frame()
        tk.Label(self.main_content_frame, text=f"Ajustar Parámetros para '{potential_key_selected}'", 
                 font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15), sticky="ew")
        
        self.adjusters_temp_store = {} # Store adjusters to get values later
        row_idx = 1
        for param_key_code, default_val_from_map in param_definitions_for_potential.items():
            ui_details = param_ui_details_map.get(param_key_code)
            if not ui_details: 
                print(f"Advertencia: No hay detalles de UI para el parámetro de potencial '{param_key_code}'. Omitiendo.")
                continue 
            
            # Use current value from config if already set, else default from map
            current_val_for_adj = self.simulation_config['potential_params'].get(param_key_code, default_val_from_map)
            
            adj = ValueAdjuster(self.main_content_frame, ui_details['label'], current_val_for_adj, 
                                ui_details['min'], ui_details['max'], ui_details['step'], 
                                display_format=ui_details['fmt'], 
                                is_int=ui_details.get('int', False), 
                                font=self.param_font, label_width=22, # Increased label width
                                desc_text=ui_details.get("desc"), 
                                desc_font=self.desc_font)
            adj.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15) # Use ew for ValueAdjuster
            self.main_content_frame.grid_rowconfigure(row_idx, weight=0) # Don't let adjuster rows expand too much
            self.adjusters_temp_store[param_key_code] = adj
            row_idx += 1

        # Spacer to push content up if few parameters
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) 
        row_idx +=1

        def confirm_potential_params_action():
            for key, adj_widget in self.adjusters_temp_store.items():
                self.simulation_config['potential_params'][key] = adj_widget.get()
            delattr(self, 'adjusters_temp_store') # Clean up temporary storage
            self.show_main_categories()

        confirm_btn = self.create_main_category_button("Confirmar Parámetros", confirm_potential_params_action, fg_color="yellow")
        confirm_btn.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=10)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=0)
        self.add_back_button_to_view(self.show_main_categories)

    def select_eigen_options_view(self): # Renamed
        self.clear_main_frame()
        tk.Label(self.main_content_frame, text="Opciones de Cálculo de Autoestados", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15), sticky="ew")
        
        self.adjusters_temp_store = {}
        row_idx = 1
        
        adj_max_states = ValueAdjuster(self.main_content_frame, "Máximo de Estados", self.simulation_config['eigen_max_states'], 
                                     2, 50, 1, "{:d}", True, self.param_font, 22,
                                     "Número máximo de autoestados (niveles de energía) a calcular y mostrar.", self.desc_font)
        adj_max_states.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15)
        self.adjusters_temp_store['eigen_max_states'] = adj_max_states
        row_idx+=1
        self.main_content_frame.grid_rowconfigure(row_idx-1, weight=0)

        # Dropdown for eigen_method
        method_label_frame = tk.Frame(self.main_content_frame, bg=theme.BG_ROOT)
        method_label_frame.grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(10,0))
        tk.Label(method_label_frame, text="Método del Solver:", font=self.ui_font, fg=theme.FG_PRIMARY, bg=theme.BG_ROOT, anchor="w").pack(side="left")
        row_idx+=1
        
        eigen_method_options = ["eigsh", "lobpcg"] 
        current_method = self.simulation_config['eigen_method']
        if current_method not in eigen_method_options: current_method = "eigsh" # Default
        self.temp_eigen_method_var = tk.StringVar(value=current_method) 
        
        method_menu = tk.OptionMenu(self.main_content_frame, self.temp_eigen_method_var, *eigen_method_options)
        method_menu.config(font=self.param_font, bg=theme.BG_BUTTON, fg=theme.FG_GREEN, relief="raised", borderwidth=2, width=20, anchor="w")
        if eigen_method_options: 
            method_menu["menu"].config(font=self.param_font, bg=theme.BG_ROOT, fg=theme.FG_GREEN, relief="flat")
        method_menu.grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(2,5))
        row_idx+=1
        self.main_content_frame.grid_rowconfigure(row_idx-1, weight=0)

        method_desc_text = ("'eigsh': Basado en ARPACK (algoritmo de Arnoldi implícitamente reiniciado), eficiente para pocos autoestados.\n"
                            "'lobpcg': Locally Optimal Block Preconditioned Conjugate Gradient, puede ser mejor para un mayor número de autoestados o matrices grandes.")
        tk.Label(self.main_content_frame, text=method_desc_text, font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, 
                 wraplength=self.winfo_screenwidth() - 60, justify="left").grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(0,10))
        row_idx+=1

        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        row_idx+=1

        def confirm_eigen_options_action():
            self.simulation_config['eigen_max_states'] = self.adjusters_temp_store['eigen_max_states'].get()
            self.simulation_config['eigen_method'] = self.temp_eigen_method_var.get()
            delattr(self, 'temp_eigen_method_var'); delattr(self, 'adjusters_temp_store')
            self.show_main_categories()
        
        confirm_btn = self.create_main_category_button("Confirmar Opciones de Autoestados", confirm_eigen_options_action, fg_color="yellow")
        confirm_btn.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=10)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=0)
        self.add_back_button_to_view(self.show_main_categories)

    def select_time_options_view(self): # Renamed
        self.clear_main_frame()
        tk.Label(self.main_content_frame, text="Opciones de Simulación Temporal", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15), sticky="ew")
        
        self.adjusters_temp_store = {}
        row_idx = 1

        adj_total_time = ValueAdjuster(self.main_content_frame, "Tiempo Total (fs)", self.simulation_config['time_total_fs'], 
                                       0.1, 5000.0, 0.1, "{:.1f}", False, self.param_font, 22,
                                       "Duración total de la simulación en femtosegundos (1 fs = 10^-15 s).", self.desc_font)
        adj_total_time.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['time_total_fs'] = adj_total_time; row_idx+=1

        adj_dt_divisor = ValueAdjuster(self.main_content_frame, "Divisor de dt (T_total / X)", self.simulation_config['time_dt_divisor'], 
                                       100, 50000, 100, "{:d}", True, self.param_font, 22,
                                       "El paso de tiempo dt se calcula como Tiempo Total / Divisor. Mayor divisor = dt más pequeño, más precisión y más lento.", self.desc_font)
        adj_dt_divisor.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['time_dt_divisor'] = adj_dt_divisor; row_idx+=1
        
        adj_store_steps = ValueAdjuster(self.main_content_frame, "Pasos a Guardar", self.simulation_config['time_store_steps'], 
                                        10, 5000, 10, "{:d}", True, self.param_font, 22,
                                        "Número de 'fotogramas' de la función de onda a guardar para la animación. Menos pasos = animación más rápida / menos uso de memoria.", self.desc_font)
        adj_store_steps.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['time_store_steps'] = adj_store_steps; row_idx+=1
        
        for i in range(1, row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0) # Adjuster rows

        # Dropdown for time_method
        method_label_frame = tk.Frame(self.main_content_frame, bg=theme.BG_ROOT)
        method_label_frame.grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(10,0))
        tk.Label(method_label_frame, text="Método de Evolución Temporal:", font=self.ui_font, fg=theme.FG_PRIMARY, bg=theme.BG_ROOT, anchor="w").pack(side="left")
        row_idx+=1
        
        time_method_options = ["crank-nicolson", "split-step"]
        current_method = self.simulation_config['time_method']
        if current_method not in time_method_options: current_method = "crank-nicolson"
        self.temp_time_method_var = tk.StringVar(value=current_method)
        
        method_menu = tk.OptionMenu(self.main_content_frame, self.temp_time_method_var, *time_method_options)
        method_menu.config(font=self.param_font, bg=theme.BG_BUTTON, fg=theme.FG_GREEN, relief="raised", borderwidth=2, width=20, anchor="w")
        method_menu["menu"].config(font=self.param_font, bg=theme.BG_ROOT, fg=theme.FG_GREEN, relief="flat")
        method_menu.grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(2,5)); row_idx+=1
        self.main_content_frame.grid_rowconfigure(row_idx-1, weight=0)

        method_desc_text = ("'crank-nicolson': Método implícito, incondicionalmente estable, bueno para precisión general.\n"
                            "'split-step': Método explícito, puede ser más rápido para ciertos potenciales pero requiere dt pequeño para estabilidad/precisión.")
        tk.Label(self.main_content_frame, text=method_desc_text, font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, 
                 wraplength=self.winfo_screenwidth() - 60, justify="left").grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(0,10))
        row_idx+=1
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        row_idx+=1

        def confirm_time_options_action():
            self.simulation_config['time_total_fs'] = self.adjusters_temp_store['time_total_fs'].get()
            self.simulation_config['time_dt_divisor'] = self.adjusters_temp_store['time_dt_divisor'].get()
            self.simulation_config['time_store_steps'] = self.adjusters_temp_store['time_store_steps'].get()
            self.simulation_config['time_method'] = self.temp_time_method_var.get()
            delattr(self, 'temp_time_method_var'); delattr(self, 'adjusters_temp_store')
            self.show_main_categories()

        confirm_btn = self.create_main_category_button("Confirmar Opciones Temporales", confirm_time_options_action, fg_color="yellow")
        confirm_btn.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=10)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=0)
        self.add_back_button_to_view(self.show_main_categories)
        
    def select_wf_options_view(self): # Renamed
        self.clear_main_frame()
        tk.Label(self.main_content_frame, text="Configurar Función de Onda Inicial (Gaussiana)", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,15), sticky="ew")
        
        self.adjusters_temp_store = {}
        row_idx = 1
        
        adj_sigma = ValueAdjuster(self.main_content_frame, "Ancho σ (Å)", self.simulation_config['wf_sigma_A'], 
                                  0.1, self.simulation_config['extent']/2, 0.1, "{:.1f}", False, self.param_font, 22,
                                  "Anchura inicial (desviación estándar) del paquete de ondas Gaussiano en Angstroms.", self.desc_font)
        adj_sigma.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['wf_sigma_A'] = adj_sigma; row_idx+=1
        
        ndim_val = self.simulation_config['ndim']
        current_extent_half = self.simulation_config['extent'] / 2.0 
        pos_step_calc = max(0.1, round(current_extent_half / 20.0, 1)) # Step relative to extent

        if ndim_val >= 1:
            adj_x0 = ValueAdjuster(self.main_content_frame, "Posición Inicial x0 (Å)", self.simulation_config['wf_x0_A'], 
                                   -current_extent_half, current_extent_half, pos_step_calc, "{:.1f}", False, self.param_font, 22,
                                   "Coordenada X inicial del centro del paquete de ondas.", self.desc_font)
            adj_x0.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['wf_x0_A'] = adj_x0; row_idx+=1
            
            # Checkbutton for Px0
            self.temp_wf_px0_active_var = tk.BooleanVar(value=self.simulation_config['wf_px0_active'])
            px0_check_frame = tk.Frame(self.main_content_frame, bg=theme.BG_ROOT)
            px0_check_frame.grid(row=row_idx, column=0, sticky="ew", padx=15, pady=(5,0))
            px0_check = tk.Checkbutton(px0_check_frame, text="Activar Momento Inicial Px0?", variable=self.temp_wf_px0_active_var, 
                                       font=self.param_font, fg=theme.FG_AMBER, bg=theme.BG_ROOT, selectcolor=theme.BG_BUTTON_HOV, 
                                       activebackground=theme.BG_CARD_HOV, activeforeground=theme.FG_AMBER, anchor="w", highlightthickness=0)
            px0_check.pack(side="left")
            tk.Label(px0_check_frame, text="(Define una velocidad inicial en X)", font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT).pack(side="left", padx=5)
            row_idx+=1
            
            adj_px0_v0 = ValueAdjuster(self.main_content_frame, "Velocidad v0_x (Å/fs)", self.simulation_config['wf_px0_v0_A_fs'], 
                                       -50.0, 50.0, 0.5, "{:.1f}", False, self.param_font, 22,
                                       "Velocidad inicial en dirección X si Px0 está activado (Angstroms / femtosegundo).", self.desc_font)
            adj_px0_v0.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['wf_px0_v0_A_fs'] = adj_px0_v0; row_idx+=1

        if ndim_val >= 2:
            adj_y0 = ValueAdjuster(self.main_content_frame, "Posición Inicial y0 (Å)", self.simulation_config['wf_y0_A'], 
                                   -current_extent_half, current_extent_half, pos_step_calc, "{:.1f}", False, self.param_font, 22,
                                   "Coordenada Y inicial del centro del paquete de ondas.", self.desc_font)
            adj_y0.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['wf_y0_A'] = adj_y0; row_idx+=1
        if ndim_val >= 3:
            adj_z0 = ValueAdjuster(self.main_content_frame, "Posición Inicial z0 (Å)", self.simulation_config['wf_z0_A'], 
                                   -current_extent_half, current_extent_half, pos_step_calc, "{:.1f}", False, self.param_font, 22,
                                   "Coordenada Z inicial del centro del paquete de ondas.", self.desc_font)
            adj_z0.grid(row=row_idx, column=0, sticky="ew", pady=3, padx=15); self.adjusters_temp_store['wf_z0_A'] = adj_z0; row_idx+=1
        
        for i in range(1, row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=1) # Spacer
        row_idx+=1
        
        def confirm_wf_options_action():
            for key, adj_widget in self.adjusters_temp_store.items(): self.simulation_config[key] = adj_widget.get()
            if hasattr(self, 'temp_wf_px0_active_var'): # Check if it was created
                self.simulation_config['wf_px0_active'] = self.temp_wf_px0_active_var.get()
                delattr(self, 'temp_wf_px0_active_var')
            delattr(self, 'adjusters_temp_store')
            self.show_main_categories()

        confirm_btn = self.create_main_category_button("Confirmar Función de Onda", confirm_wf_options_action, fg_color="yellow")
        confirm_btn.grid(row=row_idx, column=0, sticky="ew", padx=50, pady=10)
        self.main_content_frame.grid_rowconfigure(row_idx, weight=0)
        self.add_back_button_to_view(self.show_main_categories)

    def adjust_value_view_config(self, config_key, title_text, min_val, max_val, step_val, fmt_str, is_int_type, desc_text_val=None): # Renamed
        self.clear_main_frame()
        
        tk.Label(self.main_content_frame, text=f"Ajustar: {title_text}", font=self.title_font, fg=theme.FG_CYAN, bg=theme.BG_ROOT).grid(row=0, column=0, pady=(10,5), sticky="ew")
        
        current_row_idx = 1
        if desc_text_val:
            tk.Label(self.main_content_frame, text=desc_text_val, font=self.desc_font, fg=theme.FG_DIM, bg=theme.BG_ROOT, 
                     wraplength=self.winfo_screenwidth() - 60, justify="center").grid(row=current_row_idx, column=0, pady=(0,15), sticky="ew")
            current_row_idx += 1
        
        current_value_from_config = self.simulation_config[config_key]
        
        display_value_frame = tk.Frame(self.main_content_frame, bg=theme.BG_ROOT)
        display_value_frame.grid(row=current_row_idx, column=0, pady=20) # Centered display
        current_row_idx += 1
        
        self.main_content_frame.grid_rowconfigure(0, weight=0)
        for i in range(1,current_row_idx): self.main_content_frame.grid_rowconfigure(i, weight=0) # Non-expanding rows for title/desc
        self.main_content_frame.grid_rowconfigure(current_row_idx -1 , weight=1) # Allow value display and buttons to center

        value_display_label = tk.Label(display_value_frame, text=fmt_str.format(current_value_from_config), 
                                       font=self.value_font, fg=theme.FG_GREEN, bg=theme.BG_CARD, 
                                       relief="sunken", borderwidth=2, padx=20, pady=10, width=10)
        value_display_label.pack(pady=10)

        control_buttons_frame = tk.Frame(display_value_frame, bg=theme.BG_ROOT)
        control_buttons_frame.pack(pady=5)
        
        # Temporary variable to hold value during adjustment
        self.temp_value_for_adjuster = current_value_from_config 
        
        def update_displayed_value(direction_is_inc):
            current = self.temp_value_for_adjuster 
            if direction_is_inc: current = min(max_val, current + step_val)
            else: current = max(min_val, current - step_val)
            
            if is_int_type: current = int(round(current))
            else: # Handle float precision based on step
                 precision = 1
                 if step_val != 0 and abs(step_val) < 1: precision = max(0, -int(np.floor(np.log10(abs(step_val))))) + 1
                 current = round(current, precision)
            self.temp_value_for_adjuster = current 
            value_display_label.config(text=fmt_str.format(current))

        btn_minus = tk.Button(control_buttons_frame, text="-", font=self.button_font, fg=theme.FG_AMBER, bg=theme.BG_BUTTON_HOV, width=5, height=1, command=lambda: update_displayed_value(False))
        btn_minus.pack(side="left", padx=20)
        btn_plus = tk.Button(control_buttons_frame, text="+", font=self.button_font, fg=theme.FG_AMBER, bg=theme.BG_BUTTON_HOV, width=5, height=1, command=lambda: update_displayed_value(True))
        btn_plus.pack(side="left", padx=20)

        # --- Confirmation Button ---
        self.main_content_frame.grid_rowconfigure(current_row_idx, weight=0) # Confirm button row should not expand
        def confirm_adjusted_value():
            self.set_config_value_and_return(config_key, self.temp_value_for_adjuster, self.show_main_categories)
            delattr(self, 'temp_value_for_adjuster') 

        confirm_btn = self.create_main_category_button(f"Confirmar {title_text.split('(')[0].strip()}", confirm_adjusted_value, fg_color="yellow")
        confirm_btn.grid(row=current_row_idx, column=0, sticky="ew", padx=50, pady=(20,10)) # Below adjust area
        current_row_idx +=1

        self.add_back_button_to_view(self.show_main_categories, grid_row_override=current_row_idx)


    def set_config_value_and_return(self, key_in_config, new_value, next_view_callable): # Renamed
        self.simulation_config[key_in_config] = new_value
        self.update_status_label()
        if callable(next_view_callable):
            next_view_callable()

    def add_back_button_to_view(self, command_on_back, grid_row_override=None): # Renamed
         back_btn = self.create_main_category_button("<< Volver Atrás", command_on_back, fg_color="red")
         
         # Determine row for back button
         if grid_row_override is not None:
             target_row = grid_row_override
         else:
             # Find next available row or a suitable fixed position
             # This simple logic might place it overlapping if not careful with row_idx management
             target_row = self.main_content_frame.grid_size()[1] 
             if target_row < 3: target_row = 3 # Ensure it's reasonably low
         
         back_btn.grid(row=target_row, column=0, sticky="ew", padx=50, pady=(15,10))
         self.main_content_frame.grid_rowconfigure(target_row, weight=0) # Back button row should not expand


    def add_action_buttons_to_bottom(self): # Renamed
        for widget in self.action_buttons_frame.winfo_children(): widget.destroy()
        
        action_button_font = ("Arial", 16, "bold")
        btn_height = 1 # Adjusted height for a sleeker look

        btn_generate_run = tk.Button(self.action_buttons_frame, text="Generar y Ejecutar", font=action_button_font, 
                                     fg=theme.FG_CYAN, bg=theme.BG_BUTTON, activebackground=theme.BG_BUTTON_HOV, activeforeground=theme.FG_ACCENT, 
                                     command=self.generate_and_run_script, relief="raised", borderwidth=2, height=btn_height, pady=5)
        btn_generate_run.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
        
        btn_generate_save = tk.Button(self.action_buttons_frame, text="Generar y Guardar", font=action_button_font, 
                                      fg=theme.FG_ORANGE, bg=theme.BG_BUTTON, activebackground=theme.BG_BUTTON_HOV, activeforeground=theme.FG_AMBER, 
                                      command=self.generate_and_save_script, relief="raised", borderwidth=2, height=btn_height, pady=5)
        btn_generate_save.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)
        
        # Main exit from this creator GUI
        btn_back_main_menu = tk.Button(self.action_buttons_frame, text="Volver al Menú Principal", font=action_button_font, 
                                 fg=theme.FG_RED, bg=theme.BG_BUTTON, activebackground=theme.BG_BUTTON_HOV, activeforeground=theme.FG_RED, 
                                 command=self._on_close_creator, relief="raised", borderwidth=2, height=btn_height, pady=5)
        btn_back_main_menu.grid(row=0, column=2, sticky="nsew", padx=10, pady=5)

    def _generate_script_filename(self): # Renamed
        cfg = self.simulation_config
        sim_type_abbr = "Eigen" if cfg['sim_type'] == "Eigenstates" else "TimeDep"
        
        # Get display string for ndim (e.g., "1D")
        ndim_display_str = "ND" # Default
        for k, v in self.ndim_map.items():
            if v == cfg['ndim']:
                ndim_display_str = k
                break
        
        potential_key_name = cfg['potential_key'] if cfg['potential_key'] else "NoPot"
        # Sanitize potential name for filename (e.g., remove spaces, special chars)
        potential_filename_part = "".join(c if c.isalnum() else "_" for c in potential_key_name)

        n_val = cfg['N']
        extent_val = int(cfg['extent']) # Use int for filename consistency
        
        name_parts = [sim_type_abbr, ndim_display_str, potential_filename_part]
        name_parts.append(f"N{n_val}")
        name_parts.append(f"Ext{extent_val}A")

        if sim_type_abbr == "TimeDep":
            total_time_val = cfg['time_total_fs']
            name_parts.append(f"Tt{int(total_time_val)}fs")
        
        filename = "_".join(name_parts) + ".py"
        return filename.replace(" ", "").replace("__", "_") # Clean up multiple underscores

    def _get_potential_code_for_script(self): # Renamed
        cfg = self.simulation_config
        potential_key_ui_name = cfg['potential_key']
        if not potential_key_ui_name: return None, None, None # No potential selected

        ndim_val = cfg['ndim']
        params_from_config = cfg['potential_params']
        
        # The actual function name in the script
        script_potential_func_name = "user_defined_potential" 
        
        # Optional string to add to Hamiltonian, e.g., for potential_type="matrix"
        hamiltonian_potential_type_option = "" 

        potential_code_lines = [] # Lines of Python code for the potential function

        if potential_key_ui_name == "InfiniteWell":
            V0 = params_from_config.get("V0_wall", 1000)
            if ndim_val == 1:
                potential_code_lines.extend([
                    f"\tV0 = {V0} * eV",
                    "\t# Place high walls at the grid boundary (approx. infinite well)",
                    "\thalf = particle.extent / 2",
                    "\treturn np.where(np.abs(particle.x) > half * 0.92, V0, 0.0 * eV)",
                ])
            else:
                potential_code_lines.extend([
                    f"\tV0 = {V0} * eV",
                    "\thalf = particle.extent / 2",
                    "\twall_x = np.abs(particle.x) > half * 0.92",
                    "\twall_y = np.abs(particle.y) > half * 0.92",
                    "\treturn np.where(wall_x | wall_y, V0, 0.0 * eV)",
                ])

        elif potential_key_ui_name == "GaussBump":
            V_bump = params_from_config.get("V_bump", 3.0)
            sigma  = params_from_config.get("sigma_bump", 0.8)
            if ndim_val == 1:
                potential_code_lines.extend([
                    f"\tV0 = {V_bump} * eV",
                    f"\tsigma = {sigma} * Å",
                    "\treturn V0 * np.exp(-particle.x**2 / (2 * sigma**2))",
                ])
            else:
                potential_code_lines.extend([
                    f"\tV0 = {V_bump} * eV",
                    f"\tsigma = {sigma} * Å",
                    "\tr2 = particle.x**2 + particle.y**2",
                    "\treturn V0 * np.exp(-r2 / (2 * sigma**2))",
                ])

        elif potential_key_ui_name == "DblWell":
            Vb  = params_from_config.get("V_barrier", 3.0)
            sep = params_from_config.get("x_sep", 3.0)
            if ndim_val == 1:
                potential_code_lines.extend([
                    f"\tVb = {Vb} * eV",
                    f"\tsep = {sep} * Å",
                    "\t# Quartic double well: V(x) = Vb * (x²/sep² - 1)²",
                    "\treturn Vb * ((particle.x / sep)**2 - 1)**2",
                ])
            else:
                potential_code_lines.extend([
                    f"\tVb = {Vb} * eV",
                    f"\tsep = {sep} * Å",
                    "\treturn Vb * ((particle.x / sep)**2 - 1)**2",
                ])

        elif potential_key_ui_name == "Morse":
            D     = params_from_config.get("D_eV", 5.0)
            alpha = params_from_config.get("alpha_A", 1.0)
            r0    = params_from_config.get("r0_A", 0.0)
            potential_code_lines.extend([
                f"\tD = {D} * eV",
                f"\talpha = {alpha} / Å",
                f"\tr0 = {r0} * Å",
                "\treturn D * (1 - np.exp(-alpha * (particle.x - r0)))**2 - D",
            ])

        elif potential_key_ui_name == "Harmonic":
            k_factor_config = params_from_config.get('k_factor', 100) 
            potential_code_lines.append(f"\tk_eV_A2 = {k_factor_config} * eV / Å**2")
            if ndim_val == 1: r_sq_expr = "particle.x**2"
            elif ndim_val == 2: r_sq_expr = "(particle.x**2 + particle.y**2)"
            else: r_sq_expr = "(particle.x**2 + particle.y**2 + particle.z**2)" # 3D
            potential_code_lines.append(f"\treturn 0.5 * k_eV_A2 * ({r_sq_expr})")

        elif potential_key_ui_name == "Coulomb": # Assumes 3D as per map
            potential_code_lines.extend([
                "\tk_coulomb_eV_A = 14.3996 # e^2 / (4*pi*eps0) in eV*Å units",
                "\tr_vec = np.sqrt(particle.x**2 + particle.y**2 + particle.z**2)",
                "\tr_safe = np.where(r_vec < 1e-9*Å, 1e-9*Å, r_vec) # Avoid division by zero at origin",
                "\treturn -k_coulomb_eV_A / (r_safe / Å) * eV"
            ])
        elif potential_key_ui_name == "GaussWells2D": # Assumes 2D
            V_gauss_factor = params_from_config.get('V_gauss', 25.7)
            mu_gauss_A = params_from_config.get('mu_gauss', 0.7)
            sigma_gauss_A = params_from_config.get('sigma_gauss', 0.5)
            potential_code_lines.extend([
                f"\tV0 = {V_gauss_factor} * eV",
                f"\tmu = {mu_gauss_A} * Å",
                f"\tsigma = {sigma_gauss_A} * Å",
                # Original code had (V0/eV) * (2 + ...), assuming V0 is the depth, so it should be negative.
                # If V0 is positive for depth, then return V0 * (exp1 + exp2)
                # Let's assume V0 from UI means depth, so potential is -V0 * (sum of Gaussians)
                # Or, if V0 is an energy scale, and the expression is for a barrier, then positive.
                # QMSolve examples often use V0 as a positive factor for barrier height or well depth scale.
                # For wells, usually V = -V0 * exp(...). If the formula expects V_gauss to be positive for wells,
                # then it should be `return -V0 * (np.exp(...) + np.exp(...))`
                # The original (2 + -exp() -exp()) seems like a barrier with a baseline shift.
                # Let's try to match common Gaussian well formulation: V(x,y) = -V1*exp_well1 - V2*exp_well2
                # Or if V_gauss is a general energy scale for the structure:
                 "\twell1 = np.exp(-((particle.x - mu)**2 + particle.y**2) / (2 * sigma**2))",
                 "\twell2 = np.exp(-((particle.x + mu)**2 + particle.y**2) / (2 * sigma**2))",
                 "\treturn -V0 * (well1 + well2) # Two attractive Gaussian wells"
            ])

        elif potential_key_ui_name == "MagField2D": # Assumes 2D
            hamiltonian_potential_type_option = ", potential_type=\"matrix\""
            Bz_T_val = params_from_config.get('Bz_tesla', 1.0)
            potential_code_lines.extend([
                f"\tBz = {Bz_T_val} * T",
                "\t# mu_B_div_hbar = e / (2 * m_e) # Bohr magneton / hbar",
                "\t# paramagnetic_term = -mu_B_div_hbar * Bz * (-particle.px @ particle.y + particle.py @ particle.x) # Zeeman term L_z",
                "\t# The above is for spin interaction. For orbital interaction of a charged particle:",
                "\t# H = (1/2m) * (p - qA)^2 = p^2/2m - (q/2m)(p.A + A.p) + (q^2/2m)A^2",
                "\t# For A = 0.5 * (-y*Bz, x*Bz, 0) [symmetric gauge for B=(0,0,Bz)]",
                "\t# p.A + A.p term gives: - (q*Bz / 2m) * Lz = - (e*Bz / 2m) * (x*py - y*px)",
                "\t# A^2 term gives: (q^2*Bz^2 / 8m) * (x^2+y^2)",
                "\t# QMSolve handles p^2/2m. We need to provide the terms involving A.",
                "\t# Lz operator in QMSolve: (particle.x @ particle.py - particle.y @ particle.px)",
                "\tterm_Lz = (e * Bz / (2 * particle.mass)) * (particle.x @ particle.py - particle.y @ particle.px)",
                "\tterm_A_sq = (e**2 * Bz**2 / (8 * particle.mass)) * (particle.x**2 + particle.y**2)",
                "\treturn term_Lz + term_A_sq"
            ])

        elif potential_key_ui_name == "DblBarrier":
            V0_eV_val = params_from_config.get('V0_barrier', 1.7)
            a_A_val = params_from_config.get('a_barrier', 3.0) # Width of each barrier
            b_A_val = params_from_config.get('b_barrier', 5.0) # Width of well between barriers
            potential_code_lines.extend([
                f"\tV0 = {V0_eV_val} * eV",
                f"\ta_barrier_width = {a_A_val} * Å",
                f"\tb_well_width = {b_A_val} * Å",
                "\t# Barrier 1: from - (b_well_width/2 + a_barrier_width) to -b_well_width/2",
                "\t# Well:      from -b_well_width/2 to +b_well_width/2",
                "\t# Barrier 2: from +b_well_width/2 to + (b_well_width/2 + a_barrier_width)",
                "\tx_coord = particle.x", # Assuming barrier is along x
                "\tpotential_x = np.zeros_like(x_coord)",
                "\t# Barrier 1 centered at -(b+a)/2, Barrier 2 centered at (b+a)/2 if well is centered at 0",
                "\t# More general: barrier1 from x1 to x1+a, well from x1+a to x1+a+b, barrier2 from x1+a+b to x1+a+b+a",
                "\t# Let's define barriers relative to extent for centering if x0 is not used",
                "\tcenter_offset = 0.0 * Å # Or particle.extent / 2 for specific positioning",
                "\tbarrier1_start = center_offset - b_well_width/2 - a_barrier_width",
                "\tbarrier1_end = center_offset - b_well_width/2",
                "\tbarrier2_start = center_offset + b_well_width/2",
                "\tbarrier2_end = center_offset + b_well_width/2 + a_barrier_width",

                "\tcondition1 = (x_coord >= barrier1_start) & (x_coord <= barrier1_end)",
                "\tcondition2 = (x_coord >= barrier2_start) & (x_coord <= barrier2_end)",
                "\tpotential_x = np.where(condition1 | condition2, V0, 0.0*eV)",
                
                "\tif particle.spatial_ndim == 1: return potential_x",
                "\t# For 2D/3D, assume barrier is only along x, constant along y/z"
                "\t# Create a potential array that broadcasts correctly with x,y,z from QMSolve",
                "\t# For 2D, potential_x is (N,). particle.y is (N,N). We need (N,N)",
                "\t# This requires reshaping potential_x to (N,1) then broadcasting with np.zeros_like(particle.y)",
                "\tif particle.spatial_ndim == 2:",
                "\t    return potential_x.reshape(-1,1) + np.zeros_like(particle.y)",
                "\telif particle.spatial_ndim == 3:",
                 # For 3D, potential_x is (N,). particle.z is (N,N,N). Reshape to (N,1,1)
                "\t    return potential_x.reshape(-1,1,1) + np.zeros_like(particle.z)",
                "\treturn potential_x # Should not be reached if ndim is 1,2, or 3"
            ])
        else:
            return None, None, None # Unknown potential

        full_potential_code = f"def {script_potential_func_name}(particle):\n" + "\n".join(potential_code_lines) + "\n"
        return full_potential_code, script_potential_func_name, hamiltonian_potential_type_option


    def _get_initial_wavefunction_code_for_script(self): # Renamed
        cfg = self.simulation_config
        script_wf_func_name = "initial_gaussian_wavefunction"
        ndim_val = cfg['ndim']
        
        sigma_A_val = cfg['wf_sigma_A']
        x0_A_val = cfg['wf_x0_A']
        y0_A_val = cfg['wf_y0_A'] # Will be used if ndim >= 2
        z0_A_val = cfg['wf_z0_A'] # Will be used if ndim >= 3
        
        px0_is_active = cfg['wf_px0_active']
        v0_x_A_fs_val = cfg['wf_px0_v0_A_fs'] # Angstroms per femtosecond

        wf_code_lines = [f"\tsigma = {sigma_A_val} * Å"]
        
        # Position terms for Gaussian exponent
        pos_terms_for_exp = []
        if ndim_val >= 1: pos_terms_for_exp.append(f"(particle.x - ({x0_A_val}*Å))**2")
        if ndim_val >= 2: pos_terms_for_exp.append(f"(particle.y - ({y0_A_val}*Å))**2")
        if ndim_val >= 3: pos_terms_for_exp.append(f"(particle.z - ({z0_A_val}*Å))**2")
        sum_sq_dist_expr = " + ".join(pos_terms_for_exp) if pos_terms_for_exp else "0.0" # Ensure valid expression
        
        wf_code_lines.append(f"\texponent_spatial = -({sum_sq_dist_expr}) / (4 * sigma**2)")

        # Momentum term (phase factor for initial momentum in x)
        momentum_phase_expr = ""
        if px0_is_active and ndim_val >= 1:
            # p_x0 = m * v0_x
            wf_code_lines.append(f"\tv0_x = {v0_x_A_fs_val} * Å / femtoseconds")
            wf_code_lines.append(f"\tp_x0 = particle.mass * v0_x")
            momentum_phase_expr = f"* np.exp(1j * p_x0/hbar * particle.x)"
        
        # Normalization factor
        norm_factor_base = f"(2 * np.pi * sigma**2)"
        if ndim_val == 1: norm_power = "1/4"
        elif ndim_val == 2: norm_power = "1/2" # For 2D, (2*pi*sig^2)^(-1/2)
        else: norm_power = "3/4" # For 3D, (2*pi*sig^2)^(-3/4)
        wf_code_lines.append(f"\tnormalization = 1.0 / ({norm_factor_base}**({norm_power}))")
        
        wf_code_lines.append(f"\treturn normalization * np.exp(exponent_spatial) {momentum_phase_expr}")
        
        full_wf_code = f"def {script_wf_func_name}(particle):\n" + "\n".join(wf_code_lines) + "\n"
        return full_wf_code, script_wf_func_name

    def generate_script_content_for_qmsolve(self): # Renamed
        try:
            cfg = self.simulation_config
            if not cfg['potential_key']: 
                messagebox.showerror("Error de Configuración", "Debe seleccionar un potencial antes de generar el script.")
                return None

            potential_code_block, pot_func_name_in_script, pot_type_opt_str_for_H = self._get_potential_code_for_script()
            if potential_code_block is None: 
                messagebox.showerror("Error de Potencial", "No se pudo generar el código para el potencial seleccionado.")
                return None
            
            # --- Script Header ---
            script_parts = [
                "import numpy as np",
                "from qmsolve import Hamiltonian, SingleParticle, TimeSimulation, init_visualization",
                "from qmsolve import Å, eV, femtoseconds, m_e, hbar, e, T, V, m # Common units and constants"
            ]
            
            # --- Potential Definition ---
            script_parts.append(potential_code_block)
            
            # --- Hamiltonian Setup ---
            # Note: QMSolve's SingleParticle takes mass `m` not `mass`. `m_e` is a constant for electron mass.
            mass_str_for_H = cfg['mass'] # This should be like "m_e", "2*m_e", or a float string like "1.0"
                                         # If "1.0", it's unitless in QMSolve's atomic units (where m_e is also 1.0)
            
            hamiltonian_setup_code = f"""
H = Hamiltonian(particles = SingleParticle(m = {mass_str_for_H}), 
                potential = {pot_func_name_in_script}, 
                spatial_ndim = {cfg['ndim']}, 
                N = {cfg['N']}, 
                extent = {cfg['extent']}*Å
                {pot_type_opt_str_for_H})
"""
            script_parts.append(hamiltonian_setup_code)

            # --- Simulation Type Specific Code ---
            if cfg['sim_type'] == "Eigenstates":
                eigen_method_str = cfg['eigen_method']
                eigenstates_code = f"""
eigenstates = H.solve(max_states = {cfg['eigen_max_states']}, method='{eigen_method_str}')
print("\\nEnergías de los autoestados (en eV):")
for i, energy_eV in enumerate(eigenstates.energies):
    print(f"  E{{i}}: {{energy_eV:.4f}} eV")

visualization = init_visualization(eigenstates)
print("\\nVisualizando autoestados... Cierre la ventana de visualización para continuar.")
# Default plotting behavior based on dimensionality
if H.spatial_ndim == 1:
    visualization.plot_eigenstate(0) # Plot ground state for 1D
elif H.spatial_ndim == 2:
    visualization.plot_eigenstate(0) # Plot ground state for 2D (might be a contour plot)
elif H.spatial_ndim == 3:
    # For 3D, qmsolve might need more specific plotting commands if default is not suitable
    # e.g. visualization.plot_eigenstate(L=0, E_n=0) or specific slice/isosurface
    # Defaulting to plotting the ground state, QMSolve will handle how it renders
    visualization.plot_eigenstate(0) 
    # Or, for a slider plot if available for 3D eigenstates (check QMSolve docs for 3D)
    # visualization.slider_plot() 
else:
    print("Dimensionalidad no soportada para la visualización automática de autoestados.")
print("Visualización de autoestados completada.")
"""
                script_parts.append(eigenstates_code)

            elif cfg['sim_type'] == "Time Dependent":
                initial_wf_code_block, initial_wf_func_name_in_script = self._get_initial_wavefunction_code_for_script()
                script_parts.append(initial_wf_code_block)
                
                time_sim_code = f"""
total_time_fs = {cfg['time_total_fs']} * femtoseconds
dt_for_sim = total_time_fs / {cfg['time_dt_divisor']} # Calculated dt

sim = TimeSimulation(hamiltonian = H, method = "{cfg['time_method']}")
print(f"\\nIniciando simulación temporal para {{total_time_fs/femtoseconds:.2f}} fs con dt={{dt_for_sim/femtoseconds:.4e}} fs...")
sim.run(initial_wavefunction = {initial_wf_func_name_in_script}, 
        total_time = total_time_fs, 
        dt = dt_for_sim, # Pass the calculated dt
        store_steps = {cfg['time_store_steps']})

visualization = init_visualization(sim)
print("\\nVisualizando evolución temporal... Cierre la ventana de animación para continuar.")
visualization.animate(animation_duration = 10, # seconds for the animation to play in the GUI
                      fps = 30, 
                      save_animation = False) # Set to True to save as .gif or .mp4
print("Visualización de evolución temporal completada.")
"""
                script_parts.append(time_sim_code)
            
            return "\n".join(script_parts)

        except KeyError as ke: 
            messagebox.showerror("Error de Configuración", f"Falta un parámetro de configuración esencial: {ke}.\nVerifique todas las selecciones.")
            traceback.print_exc()
            return None
        except Exception as e: 
            messagebox.showerror("Error Inesperado", f"Ocurrió un error al generar el script: {e}\n\n{traceback.format_exc()}")
            return None

    def generate_and_run_script(self): # Renamed
        if not self.simulation_config['potential_key']: 
            messagebox.showerror("Error", "Por favor, seleccione un tipo de potencial primero.")
            return
            
        script_filename = self._generate_script_filename()
        script_content_str = self.generate_script_content_for_qmsolve()
        
        if script_content_str:
            # Check for base_dir (should be passed from main app or configured)
            if not hasattr(self, 'base_dir') or not self.base_dir:
                messagebox.showerror("Error de Configuración", "La ruta base (base_dir) no está configurada.")
                return

            temp_scripts_dir = os.path.join(self.base_dir, "qm_presets", "_temp_custom_scripts")
            os.makedirs(temp_scripts_dir, exist_ok=True)
            full_temp_script_path = os.path.join(temp_scripts_dir, script_filename)
            
            try:
                with open(full_temp_script_path, "w", encoding="utf-8") as f: 
                    f.write(script_content_str)
                print(f"Script temporal para QMSolve generado en: {full_temp_script_path}")
                
                self._run_script_inline(full_temp_script_path)

            except Exception as e: 
                messagebox.showerror("Error de Ejecución", f"No se pudo generar o ejecutar el script: {e}\n{traceback.format_exc()}")

    def _run_script_inline(self, script_path):
        """Replace main_content_frame with an inline terminal and run the script."""
        self.main_content_frame.pack_forget()

        term_frame = tk.Frame(self, bg=theme.BG_ROOT)
        term_frame.pack(fill="both", expand=True)

        _style = ttk.Style(self)
        _style.configure("QMC.Horizontal.TProgressbar",
                         troughcolor=theme.BG_ROOT, background=theme.ACCENT_QM,
                         borderwidth=0, thickness=4)
        prog = ttk.Progressbar(term_frame, style="QMC.Horizontal.TProgressbar",
                               orient="horizontal", mode="indeterminate")
        prog.pack(fill="x")

        hdr = tk.Frame(term_frame, bg=theme.BG_CARD)
        hdr.pack(fill="x")
        tk.Frame(hdr, bg=theme.ACCENT_QM, width=4).pack(side="left", fill="y")
        tk.Label(hdr, text=f"QMSolve : {os.path.basename(script_path)}",
                 font=theme.FONT_SMALL, fg=theme.ACCENT_QM,
                 bg=theme.BG_CARD, padx=12, pady=6).pack(side="left")

        txt_wrap = tk.Frame(term_frame, bg=theme.BG_ROOT)
        txt_wrap.pack(fill="both", expand=True)
        _sb = tk.Scrollbar(txt_wrap, bg=theme.BG_CARD, troughcolor=theme.BG_ROOT,
                           width=10, relief="flat")
        _sb.pack(side="right", fill="y")
        txt = tk.Text(txt_wrap, wrap="word", bg="#060610", fg="#a3e635",
                      font=("Courier", 11), padx=12, pady=10,
                      yscrollcommand=_sb.set, relief="flat")
        txt.pack(fill="both", expand=True)
        _sb.config(command=txt.yview)
        txt.tag_configure("err",  foreground="#f87171")
        txt.tag_configure("info", foreground=theme.ACCENT_QM)
        txt.tag_configure("done", foreground="#4ade80", font=("Courier", 11, "bold"))

        bot = tk.Frame(term_frame, bg=theme.BG_CARD)
        bot.pack(fill="x")
        tk.Frame(bot, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
        status_lbl = tk.Label(bot, text="Ejecutando…",
                              font=theme.FONT_SMALL, fg=theme.ACCENT_QM, bg=theme.BG_CARD)
        status_lbl.pack(side="left", padx=12)
        stop_btn = tk.Button(bot, text="Detener",
                             font=theme.FONT_BODY, fg=theme.FG_RED, bg=theme.BG_CARD,
                             activebackground="#3a0000", activeforeground="#fca5a5",
                             relief="flat", bd=0, padx=20, pady=8, cursor="hand2")
        stop_btn.pack(side="right", padx=8, pady=4)

        _q = queue.Queue()
        _proc = [None]
        _running = [True]

        def _write(text, tag=""):
            try:
                txt.insert("end", text, tag)
                txt.see("end")
            except tk.TclError:
                pass

        def _drain():
            for _ in range(80):
                try:
                    item = _q.get_nowait()
                    if item is None:
                        _running[0] = False
                        prog.stop()
                        prog.config(mode="determinate", value=100)
                        _write("\n─── Completado ───\n", "done")
                        status_lbl.config(text="Completado", fg="#4ade80")
                        stop_btn.config(text="← Volver",
                                        fg=theme.ACCENT_QM, activebackground="#0a1a2a",
                                        command=_back)
                        return
                    tag, line = item
                    _write(line, tag)
                except queue.Empty:
                    break
            if _running[0]:
                self.after(50, _drain)

        def _worker():
            import select as _sel
            try:
                cmd = ["conda", "run", "--no-capture-output",
                       "-n", "physdeck", "python", "-u", script_path]
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        text=True, bufsize=1,
                                        cwd=os.path.dirname(script_path),
                                        preexec_fn=os.setsid)
                _proc[0] = proc
                _q.put(("info", f"$ python -u {os.path.basename(script_path)}\n\n"))
                while _running[0] and proc.poll() is None:
                    try:
                        rds = [proc.stdout.fileno(), proc.stderr.fileno()]
                        ready, _, _ = _sel.select(rds, [], [], 0.1)
                    except (ValueError, OSError):
                        break
                    for fd in ready:
                        if fd == proc.stdout.fileno():
                            line = proc.stdout.readline()
                            if line: _q.put(("", line))
                        else:
                            line = proc.stderr.readline()
                            if line: _q.put(("err", line))
                for line in proc.stdout: _q.put(("", line))
                for line in proc.stderr: _q.put(("err", line))
            except Exception as e:
                _q.put(("err", f"\nError: {e}\n"))
            finally:
                _q.put(None)

        def _stop():
            _running[0] = False
            if _proc[0] and _proc[0].poll() is None:
                try:
                    os.killpg(os.getpgid(_proc[0].pid), signal.SIGTERM)
                except Exception:
                    pass
            _back()

        def _back():
            term_frame.pack_forget()
            self.main_content_frame.pack(fill="both", expand=True, padx=10, pady=5)
            term_frame.destroy()

        stop_btn.config(command=_stop)
        prog.start(12)
        threading.Thread(target=_worker, daemon=True).start()
        _drain()

    def generate_and_save_script(self): # Renamed
        if not self.simulation_config['potential_key']: 
            messagebox.showerror("Error", "Por favor, seleccione un tipo de potencial primero.")
            return

        script_filename = self._generate_script_filename()
        script_content_str = self.generate_script_content_for_qmsolve()
        
        if script_content_str:
            if not hasattr(self, 'base_dir') or not self.base_dir:
                messagebox.showerror("Error de Configuración", "La ruta base (base_dir) no está configurada.")
                return

            custom_qm_presets_dir = os.path.join(self.base_dir, "qm_presets", "custom_created")
            os.makedirs(custom_qm_presets_dir, exist_ok=True)
            full_save_path = os.path.join(custom_qm_presets_dir, script_filename)
            
            try:
                with open(full_save_path, "w", encoding="utf-8") as f: 
                    f.write(script_content_str)
                messagebox.showinfo("Guardado Exitoso", 
                                    f"El preset de simulación ha sido guardado como:\n'{script_filename}'\n\n"
                                    f"En la carpeta: qm_presets/custom_created")
            except Exception as e: 
                messagebox.showerror("Error al Guardar", f"No se pudo guardar el script: {e}\n{traceback.format_exc()}")

# --- END OF FILE qm_simulation_creator_gui.py ---