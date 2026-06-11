# --- START OF FILE corsika_utils.py ---

import tkinter as tk
from tkinter import messagebox, Scale, ttk
import os
import random
import signal
import numpy as np
import subprocess
import glob
import traceback
import queue
import threading
import re

from image_viewer import ImageViewer
from PIL import Image
import theme
from corsika_input_builder import build_corsika_input_card

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.ticker as mticker
    _mpl_ok = True
except ImportError:
    _mpl_ok = False

# Dark-theme palette for matplotlib figures
_C_BG   = "#0a0a0f"
_C_AX   = "#0e0e18"
_C_FG   = "#c4c4e0"
_C_GRID = "#1e1e30"

# Global base_dir: This should ideally be passed to functions or set by the main app.
# For now, functions will assume it's available or might need it passed.
# It's better to avoid global variables directly within utility modules if possible.
# Let's make functions accept base_dir where needed.

# --- Particle Data (originally within functions, now module level for wider use) ---
CORSIKA_PARTICLE_NAMES = ["γ", "e+", "e-", "µ+", "µ−", "πº", "π+", "π-", "Kº_L", "K+", "K-", "n", "p", "p̄", 
               "Kº_S", "η", "Λ", "Σ-", "Σº", "Σ+", "Ξº", "Ξ-", "Ω−", "n¯", "Λ¯", "Σ¯+", "Σ¯º", "Σ¯-", 
               "Ξ¯º", "Ξ¯+", "Ω¯+", "η'", "φ", "ω", "ρº", "ρ+", "ρ-", "∆++", "∆+", "∆º", "∆-", "∆¯--", 
               "∆¯-", "∆¯º", "∆¯+", "K*º", "K*+", "K*¯-", "K*¯º", "ν_e", "ν¯_e", "ν_µ", "ν¯_µ", 
               "η → γγ", "η → 3πº", "η → π+π−πº", "η → π+π−γ", "µ+ add. info.", "µ- add. info.", 
               "decaying µ+ at start95", "decaying µ- at start95", "decaying µ+ at end95", 
               "decaying µ- at end95", "Dº", "D+", "D¯-", "D¯º", "D+_s", "D¯-_s", "ηc", "D*º", 
               "D*+", "D*¯-", "D*¯º", "D*_s+", "D*¯_s", "J/ψ", "τ+", "τ-", "ντ", "ν¯τ", "Λ+_c", 
               "Ξ+_c", "Ξº_c", "Σ++_c", "Σ+_c", "Σº_c", "Ξ'+_c", "Ξ'º_c", "Ωº_c", "Λ¯-_c", "Ξ¯-_c", 
               "Ξ¯º_c", "Σ¯--_c", "Σ¯-_c", "Σ¯º_c", "Ξ'¯-_c", "Ξ'¯º_c", "Ω¯º_c", "Σ*++_c", "Σ*+_c", 
               "Σ*º_c", "Σ*¯--_c", "Σ*¯-_c", "Σ*¯º_c", "Bº", "B+", "B¯-", "B¯º", "Bº_s", "B¯º_s", 
               "B+_c", "B¯-_c", "Λº_b", "Σ-_b", "Σ+_b", "Ξº_b", "Ξ-_b", "Ω-_b", "Λ¯º_b", "Σ¯+_b", 
               "Σ¯-_b", "Ξ¯º_b", "Ξ¯+_b", "Ω¯+_b"]

CORSIKA_ATOM_NAMES = [
        "Deuterio", "Tritio", "Helio-4", "Litio-6", "Litio-7", "Berilio-9", "Boro-10",
        "Carbono-11", "Carbono-12", "Nitrógeno-13", "Nitrógeno-14", "Oxígeno-15",
        "Oxígeno-16", "Flúor-17", "Flúor-18", "Neón-19", "Neón-20", "Sodio-21",
        "Magnesio-22", "Magnesio-23", "Aluminio-24", "Aluminio-25", "Silicio-26",
        "Silicio-27", "Fósforo-28", "Fósforo-30", "Azufre-31", "Azufre-32", "Cloro-33",
        "Cloro-35", "Argón-36", "Potasio-39", "Potasio-40", "Calcio-40", "Calcio-42",
        "Escandio-43", "Titanio-44", "Titanio-45", "Vanadio-46", "Cromo-48",
        "Manganeso-50", "Manganeso-52", "Hierro-54", "Hierro-56"
    ]

CORSIKA_PARTICLE_VALUES = {
        # Leptons and light mesons : CORSIKA 7 official codes
        # (code 4 is unused in CORSIKA; µ+ starts at 5)
        "γ": 1,   "e+": 2,   "e-": 3,   "µ+": 5,   "µ−": 6,   "πº": 7,   "π+": 8,   "π-": 9,
        "Kº_L": 10, "K+": 11, "K-": 12,  "n": 13,   "p": 14,   "p̄": 15,  "Kº_S": 16,
        "η": 17,  "Λ": 18,   "Σ+": 19,  "Σº": 20,  "Σ-": 21,  "Ξº": 22,  "Ξ-": 23,
        "Ω−": 24, "n¯": 25,  "Λ¯": 26,  "Σ¯+": 27, "Σ¯º": 28, "Σ¯-": 29, "Ξ¯º": 30,
        "Ξ¯+": 31, "Ω¯+": 32, "η'": 33, "φ": 48,   "ω": 49,   "ρº": 50,  "ρ+": 51,
        "ρ-": 52,  "∆++": 53, "∆+": 54,  "∆º": 55,  "∆-": 56,  "∆¯--": 57, "∆¯-": 58,
        "∆¯º": 59, "∆¯+": 60, "K*º": 61, "K*+": 62, "K*¯-": 63, "K*¯º": 64,
        "ν_e": 65, "ν¯_e": 66, "ν_µ": 67, "ν¯_µ": 68, "η → γγ": 69, "η → 3πº": 71,
        "η → π+π−πº": 72, "η → π+π−γ": 73, "µ+ add. info.": 74, "µ- add. info.": 75,
        "decaying µ+ at start95": 76, "decaying µ- at start95": 85,
        "decaying µ+ at end95": 86, "decaying µ- at end95": 95, "Dº": 96,
        "D+": 116, "D¯-": 117, "D¯º": 118, "D+_s": 119, "D¯-_s": 120, "ηc": 121,
        "D*º": 122, "D*+": 123, "D*¯-": 124, "D*¯º": 125, "D*_s+": 126, "D*¯_s": 127,
        "J/ψ": 128, "τ+": 130, "τ-": 131, "ντ": 132, "ν¯τ": 133, "Λ+_c": 134,
        "Ξ+_c": 137, "Ξº_c": 138, "Σ++_c": 139, "Σ+_c": 140, "Σº_c": 141,
        "Ξ'+_c": 142, "Ξ'º_c": 143, "Ωº_c": 144, "Λ¯-_c": 145, "Ξ¯-_c": 149,
        "Ξ¯º_c": 150, "Σ¯--_c": 151, "Σ¯-_c": 152, "Σ¯º_c": 153, "Ξ'¯-_c": 154,
        "Ξ'¯º_c": 155, "Ω¯º_c": 156, "Σ*++_c": 157, "Σ*+_c": 161, "Σ*º_c": 162,
        "Σ*¯--_c": 163, "Σ*¯-_c": 171, "Σ*¯º_c": 172, "Bº": 173, "B+": 176,
        "B¯-": 177, "B¯º": 178, "Bº_s": 179, "B¯º_s": 180, "B+_c": 181, "B¯-_c": 182,
        "Λº_b": 183, "Σ-_b": 184, "Σ+_b": 185, "Ξº_b": 186, "Ξ-_b": 187, "Ω-_b": 188,
        "Λ¯º_b": 189, "Σ¯+_b": 190, "Σ¯-_b": 191, "Ξ¯º_b": 192, "Ξ¯+_b": 193, "Ω¯+_b": 194,
        
        "Deuterio": 201, "Tritio": 301, "Helio-4": 402, "Litio-6": 603, "Litio-7": 703,
        "Berilio-9": 904, "Boro-10": 1005, "Carbono-11": 1106, "Carbono-12": 1206,
        "Nitrógeno-13": 1307, "Nitrógeno-14": 1407, "Oxígeno-15": 1508, "Oxígeno-16": 1608,
        "Flúor-17": 1709, "Flúor-18": 1809, "Neón-19": 1910, "Neón-20": 2010,
        "Sodio-21": 2111, "Magnesio-22": 2212, "Magnesio-23": 2312, "Aluminio-24": 2413,
        "Aluminio-25": 2513, "Silicio-26": 2614, "Silicio-27": 2714, "Fósforo-28": 2815,
        "Fósforo-30": 3015, "Azufre-31": 3116, "Azufre-32": 3216, "Cloro-33": 3317,
        "Cloro-35": 3517, "Argón-36": 3618, "Potasio-39": 3919, "Potasio-40": 4019,
        "Calcio-40": 4020, "Calcio-42": 4220, "Escandio-43": 4321, "Titanio-44": 4422,
        "Titanio-45": 4523, "Vanadio-46": 4624, "Cromo-48": 4824, "Manganeso-50": 5025,
        "Manganeso-52": 5225, "Hierro-54": 5426, "Hierro-56": 5626
    }

def _find_corsika_executable():
    """
    Busca el ejecutable de CORSIKA en las siguientes ubicaciones por orden de prioridad:
      1. Variables de entorno CORSIKA_DIR + CORSIKA_EXE
      2. Directorio de instalación por defecto ~/corsika/run/
      3. Búsqueda recursiva en rutas comunes (~/, ~/Proyectos/, ~/software/, ~/Escritorio/)
      4. shutil.which para cualquier ejecutable 'corsika*' en el PATH

    Devuelve (exe_dir: str, exe_name: str) si lo encuentra, o (None, None) si no.
    También devuelve (None, None, searched_paths: list) con todas las rutas probadas
    para construir un mensaje de error útil.
    """
    import shutil
    import fnmatch

    searched = []

    # --- 1. Variables de entorno explícitas ---
    env_dir  = os.getenv("CORSIKA_DIR")
    env_exe  = os.getenv("CORSIKA_EXE")
    if env_dir and env_exe:
        candidate = os.path.join(env_dir, env_exe)
        searched.append(candidate)
        if os.path.isfile(candidate):
            return env_dir, env_exe, searched

    # --- 2. Default clásico ---
    default_dir = os.path.join(os.path.expanduser("~"), "corsika", "run")
    default_exe = env_exe or "corsika77500Linux_EPOS_urqmd"
    candidate = os.path.join(default_dir, default_exe)
    searched.append(candidate)
    if os.path.isfile(candidate):
        return default_dir, default_exe, searched

    # --- 3. Búsqueda en rutas comunes ---
    home = os.path.expanduser("~")
    search_roots = [
        home,
        os.path.join(home, "Proyectos"),
        os.path.join(home, "software"),
        os.path.join(home, "Escritorio"),
        os.path.join(home, "Escritorio", "Proyectos"),
        "/opt",
    ]
    for root in search_roots:
        if not os.path.isdir(root):
            continue
        # Walk un nivel para encontrar corsika-*/run/
        try:
            for entry in os.scandir(root):
                if entry.is_dir() and "corsika" in entry.name.lower():
                    run_dir = os.path.join(entry.path, "run")
                    if os.path.isdir(run_dir):
                        try:
                            for f in os.scandir(run_dir):
                                if f.is_file() and fnmatch.fnmatch(f.name, "corsika*Linux*"):
                                    searched.append(f.path)
                                    return run_dir, f.name, searched
                        except PermissionError:
                            pass
        except PermissionError:
            pass

    # --- 4. PATH del sistema ---
    for pattern in ("corsika77500Linux_EPOS_urqmd", "corsika*"):
        found = shutil.which(pattern)
        if found:
            searched.append(found)
            return os.path.dirname(found), os.path.basename(found), searched

    return None, None, searched


# --- UI for Random Particle ---
def corsika_aleatorio_gui(master, base_dir_path):
    aleatorio_window = tk.Toplevel(master)
    aleatorio_window.title("Partícula Aleatoria para CORSIKA")
    aleatorio_window.configure(bg=theme.BG_ROOT)
    aleatorio_window.attributes("-fullscreen", True)

    _particle_data_storage = {"name": None, "code": None, "energy_str": None, "energy_val": None}

    energia_min_gev = 1.0E4  # GeV
    energia_max_gev = 9.9E9  # GeV
    log_energia_min = np.log10(energia_min_gev)
    log_energia_max = np.log10(energia_max_gev)

    display_frame = tk.Frame(aleatorio_window, bg=theme.BG_ROOT)
    display_frame.place(relx=0.5, rely=0.35, anchor="center") # Centered display
    label_particula_display = tk.Label(display_frame, text="", font=("Arial", 40, "bold"), fg=theme.FG_GREEN, bg=theme.BG_ROOT, justify="center")
    label_particula_display.pack(pady=10)
    label_energy_display = tk.Label(display_frame, text="", font=("Arial", 30, "bold"), fg=theme.FG_PRIMARY, bg=theme.BG_ROOT, justify="center")
    label_energy_display.pack(pady=5)

    def update_random_particle_display():
        chosen_name = random.choice(CORSIKA_PARTICLE_NAMES + CORSIKA_ATOM_NAMES)
        chosen_code = CORSIKA_PARTICLE_VALUES.get(chosen_name, "N/A") # Get code
        
        random_log_energy = np.random.uniform(log_energia_min, log_energia_max)
        random_energy_gev = 10**random_log_energy
        
        _particle_data_storage["name"] = chosen_name
        _particle_data_storage["code"] = chosen_code
        _particle_data_storage["energy_val"] = f"{random_energy_gev:.1E}".replace("+0", "").replace("+", "") # For saving
        _particle_data_storage["energy_str"] = f"{_particle_data_storage['energy_val']} GeV" # For display

        label_particula_display.config(text=f"Partícula: {chosen_name} (Código: {chosen_code})")
        label_energy_display.config(text=f"Energía: {_particle_data_storage['energy_str']}")

    def save_random_data_and_exit():
        try:
            presets_corsika_dir = os.path.join(base_dir_path, "corsika_presets")
            os.makedirs(presets_corsika_dir, exist_ok=True)
            # Use name and energy value (without GeV) for filename
            filename = f"{_particle_data_storage['name'].replace(' ', '_').replace('→', 'to')}_{_particle_data_storage['energy_val']}.txt"
            filepath = os.path.join(presets_corsika_dir, filename)
            with open(filepath, "w") as f:
                f.write(f"Partícula: {_particle_data_storage['name']} -> {_particle_data_storage['code']}\n")
                f.write(f"Energía: {_particle_data_storage['energy_val']} GeV\n") # Save with GeV for consistency
            messagebox.showinfo("Guardado", f"Preset aleatorio guardado como:\n{filename}", parent=aleatorio_window)
        except Exception as e:
            messagebox.showerror("Error al Guardar", f"No se pudo guardar: {e}", parent=aleatorio_window)
            traceback.print_exc()
        _close_aleatorio_window() # Close after saving or error

    def _close_aleatorio_window():
        aleatorio_window.destroy()
        if master and hasattr(master, 'deiconify') and master.winfo_exists():
            master.deiconify()
    
    def simulate_current_random():
        if _particle_data_storage["code"] != "N/A" and _particle_data_storage["energy_val"]:
            # Hide current window, launch sim, then this window will be closed by sim controller
            aleatorio_window.withdraw() 
            comenzar_simulacion_corsika(str(_particle_data_storage["code"]), 
                                        _particle_data_storage["energy_val"], 
                                        base_dir_path, 
                                        parent_for_sim_console=master, # The main app root
                                        on_sim_close_callback=_close_aleatorio_window) # Ensure this window is closed
        else:
            messagebox.showerror("Error", "Datos de partícula inválidos para simular.", parent=aleatorio_window)

    buttons_frame = tk.Frame(aleatorio_window, bg=theme.BG_ROOT)
    buttons_frame.pack(side="bottom", fill="x", pady=20, padx=20)
    _btn = {"font": theme.FONT_BUTTON, "bg": theme.BG_BUTTON,
             "activebackground": theme.BG_BUTTON_HOV, "relief": "flat", "bd": 0,
             "pady": 10, "cursor": "hand2"}
    tk.Button(buttons_frame, text="Nueva Partícula Aleatoria", fg=theme.FG_AMBER,
              activeforeground=theme.FG_AMBER, command=update_random_particle_display, **_btn).pack(fill="x", pady=3)
    tk.Button(buttons_frame, text="Guardar y Salir", fg=theme.FG_ACCENT,
              activeforeground=theme.FG_ACCENT, command=save_random_data_and_exit, **_btn).pack(fill="x", pady=3)
    tk.Button(buttons_frame, text="Simular Partícula Actual", fg=theme.FG_GREEN,
              activeforeground=theme.FG_GREEN, command=simulate_current_random, **_btn).pack(fill="x", pady=3)
    tk.Button(buttons_frame, text="Volver al Menú CORSIKA", fg=theme.FG_RED,
              activeforeground="#ff9090", command=_close_aleatorio_window, **_btn).pack(fill="x", pady=3)

    update_random_particle_display() # Initial population
    aleatorio_window.protocol("WM_DELETE_WINDOW", _close_aleatorio_window)


# --- UI for Choosing Particle ---
def corsika_elegir_particula_gui(master, base_dir_path):
    elegir_particula_window = tk.Toplevel(master)
    elegir_particula_window.title("Seleccionar Partícula para CORSIKA")
    elegir_particula_window.configure(bg=theme.BG_ROOT)
    elegir_particula_window.attributes("-fullscreen", True)

    main_frame = tk.Frame(elegir_particula_window, bg=theme.BG_ROOT)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    canvas_list = tk.Canvas(main_frame, bg=theme.BG_CARD, highlightthickness=0)
    scrollbar_list = tk.Scrollbar(main_frame, orient="vertical", command=canvas_list.yview,
                                  bg=theme.BG_CARD, troughcolor=theme.BG_ROOT, width=14, activebackground=theme.FG_ACCENT)
    canvas_list.configure(yscrollcommand=scrollbar_list.set)
    scrollbar_list.pack(side="right", fill="y")
    canvas_list.pack(side="left", fill="both", expand=True)

    scrollable_buttons_frame = tk.Frame(canvas_list, bg=theme.BG_CARD)
    canvas_list.create_window((0, 0), window=scrollable_buttons_frame, anchor="nw", tags="button_frame_tag")

    def _on_buttons_frame_configure(event):
        canvas_list.configure(scrollregion=canvas_list.bbox("all"))
        cv_w = canvas_list.winfo_width()
        if cv_w > 1:
            canvas_list.itemconfig("button_frame_tag", width=cv_w)
    scrollable_buttons_frame.bind("<Configure>", _on_buttons_frame_configure)

    def on_mouse_wheel_scroll(event): # Generic scroll handler
        if event.num == 5 or event.delta < 0: canvas_list.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0: canvas_list.yview_scroll(-1, "units")

    for widget in [elegir_particula_window, canvas_list, scrollable_buttons_frame]:
        widget.bind("<MouseWheel>", on_mouse_wheel_scroll) # Windows/macOS
        widget.bind("<Button-4>", on_mouse_wheel_scroll)   # Linux scroll up
        widget.bind("<Button-5>", on_mouse_wheel_scroll)   # Linux scroll down

    def particle_selected_action(particle_name, particle_code):
        elegir_particula_window.withdraw() # Hide this window
        corsika_elegir_energia_gui(master, base_dir_path, particle_name, particle_code, 
                                   on_close_callback=lambda: _close_elegir_particula_window(True))


    all_selectable_particles = CORSIKA_ATOM_NAMES + CORSIKA_PARTICLE_NAMES

    for name in all_selectable_particles:
        code = CORSIKA_PARTICLE_VALUES.get(name, "N/A")
        display_text = f"{name} (Código: {code})"
        btn = tk.Button(scrollable_buttons_frame, text=display_text, font=theme.FONT_BODY,
                        fg=theme.FG_GREEN, bg=theme.BG_CARD, activebackground=theme.BG_CARD_HOV,
                        activeforeground=theme.FG_GREEN,
                        relief="flat", bd=0, anchor="w", padx=14,
                        command=lambda n=name, c=code: particle_selected_action(n, c))
        btn.pack(fill="x", pady=1, ipady=6)
        tk.Frame(scrollable_buttons_frame, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")

    # Force inner frame to fill canvas width (Wayland Configure arrives with width=1)
    scrollable_buttons_frame.update_idletasks()
    canvas_list.update_idletasks()
    _cw = canvas_list.winfo_width()
    if _cw > 1:
        canvas_list.itemconfig("button_frame_tag", width=_cw)
        scrollable_buttons_frame.update_idletasks()
    canvas_list.configure(scrollregion=canvas_list.bbox("all"))

    def _close_elegir_particula_window(deiconify_master=True):
        elegir_particula_window.destroy()
        if deiconify_master and master and hasattr(master, 'deiconify') and master.winfo_exists():
            master.deiconify()
            
    exit_button_frame = tk.Frame(elegir_particula_window, bg=theme.BG_ROOT)
    exit_button_frame.pack(side="bottom", fill="x", pady=10, padx=10)
    tk.Button(exit_button_frame, text="Volver al Menú CORSIKA", font=("Arial", 18, "bold"), 
              fg=theme.FG_RED, bg=theme.BG_ROOT, relief="raised", borderwidth=2, pady=8,
              command=_close_elegir_particula_window).pack(fill="x")

    elegir_particula_window.protocol("WM_DELETE_WINDOW", _close_elegir_particula_window)


# --- UI for Choosing Energy ---
def corsika_elegir_energia_gui(master, base_dir_path, particle_name, particle_code, on_close_callback=None):
    energy_window = tk.Toplevel(master)
    energy_window.title(f"Elegir Energía para {particle_name}")
    energy_window.configure(bg=theme.BG_ROOT)
    energy_window.attributes("-fullscreen", True)

    # State for current energy value (mantissa, exponent)
    current_energy_state = {"mantissa_digits": [5, 0], "exponent": 5} # Default 5.0E+05

    title_label = tk.Label(energy_window, text=f"Partícula: {particle_name} (Código: {particle_code})", 
                           font=("Arial", 30, "bold"), fg=theme.FG_GREEN, bg=theme.BG_ROOT)
    title_label.pack(pady=20)

    energy_display_label = tk.Label(energy_window, text="5.0E+05 GeV", 
                                    font=("Arial", 50, "bold"), fg=theme.FG_PRIMARY, bg=theme.BG_ROOT)
    energy_display_label.pack(pady=30)

    def _update_energy_display():
        m1, m2 = current_energy_state["mantissa_digits"]
        exp = current_energy_state["exponent"]
        energy_str = f"{m1}.{m2}E+{exp:02d} GeV" # Always positive exponent for CORSIKA energy range
        energy_display_label.config(text=energy_str)

    def _modify_energy_component(component_type, direction):
        if component_type == "mantissa1":
            val = current_energy_state["mantissa_digits"][0]
            val = (val + direction + 10) % 10 # Loop 0-9
            current_energy_state["mantissa_digits"][0] = val
        elif component_type == "mantissa2":
            val = current_energy_state["mantissa_digits"][1]
            val = (val + direction + 10) % 10
            current_energy_state["mantissa_digits"][1] = val
        elif component_type == "exponent":
            val = current_energy_state["exponent"]
            val = val + direction
            # CORSIKA ERANGE usually positive, typical astrophysical energies (e.g., E+03 to E+11 GeV)
            # Max from original code was 9.9E9 GeV, min 1E4 GeV
            # So exponent range can be 3 to 9 (or 4 to 9). Let's use 3-9 for this UI.
            val = max(3, min(val, 9)) 
            current_energy_state["exponent"] = val
        _update_energy_display()

    controls_frame = tk.Frame(energy_window, bg=theme.BG_ROOT)
    controls_frame.pack(pady=20)
    adj_button_font = ("Arial", 24, "bold")
    adj_button_args = {"font": adj_button_font, "fg": theme.FG_AMBER, "bg": theme.BG_BUTTON,
                        "activebackground": theme.BG_BUTTON_HOV, "activeforeground": theme.FG_AMBER,
                        "width": 3, "pady": 5, "relief": "flat", "bd": 0}

    # Mantissa digit 1
    tk.Button(controls_frame, text="▲", command=lambda: _modify_energy_component("mantissa1", 1), **adj_button_args).grid(row=0, column=0, padx=10)
    tk.Label(controls_frame, text="X . Y  E + Z Z", font=("Arial", 16, "italic"), fg="grey", bg=theme.BG_ROOT).grid(row=1, column=0, columnspan=3, pady=5) # Guide
    tk.Button(controls_frame, text="▼", command=lambda: _modify_energy_component("mantissa1", -1), **adj_button_args).grid(row=2, column=0, padx=10)
    # Mantissa digit 2
    tk.Button(controls_frame, text="▲", command=lambda: _modify_energy_component("mantissa2", 1), **adj_button_args).grid(row=0, column=1, padx=10)
    tk.Button(controls_frame, text="▼", command=lambda: _modify_energy_component("mantissa2", -1), **adj_button_args).grid(row=2, column=1, padx=10)
    # Exponent
    tk.Button(controls_frame, text="▲", command=lambda: _modify_energy_component("exponent", 1), **adj_button_args).grid(row=0, column=2, padx=10)
    tk.Button(controls_frame, text="▼", command=lambda: _modify_energy_component("exponent", -1), **adj_button_args).grid(row=2, column=2, padx=10)

    def _get_current_energy_value_str(): # Returns "5.0E05" without " GeV"
        m1, m2 = current_energy_state["mantissa_digits"]
        exp = current_energy_state["exponent"]
        return f"{m1}.{m2}E+{exp:02d}"

    def _save_chosen_data_and_exit():
        try:
            energy_val_str = _get_current_energy_value_str()
            presets_corsika_dir = os.path.join(base_dir_path, "corsika_presets")
            os.makedirs(presets_corsika_dir, exist_ok=True)
            filename = f"{particle_name.replace(' ', '_').replace('→', 'to')}_{energy_val_str}.txt"
            filepath = os.path.join(presets_corsika_dir, filename)
            with open(filepath, "w") as f:
                f.write(f"Partícula: {particle_name} -> {particle_code}\n")
                f.write(f"Energía: {energy_val_str} GeV\n")
            messagebox.showinfo("Guardado", f"Preset guardado como:\n{filename}", parent=energy_window)
        except Exception as e:
            messagebox.showerror("Error al Guardar", f"No se pudo guardar: {e}", parent=energy_window)
            traceback.print_exc()
        _close_energy_window()

    # ── Simulation parameters : scrollable panel ─────────────────────────
    # Preset look-up tables
    MAGNET_OPTS = {
        "europa":   {"bx": 20.0, "bz":  42.8, "label": "Europa central",     "detail": "Bx=20.0 µT · Bz=42.8 µT"},
        "auger":    {"bx": 18.8, "bz": -14.9, "label": "Pierre Auger",        "detail": "Bx=18.8 µT · Bz=−14.9 µT"},
        "canarias": {"bx": 28.0, "bz":  26.7, "label": "Canarias / La Palma", "detail": "Bx=28.0 µT · Bz=26.7 µT"},
        "tibet":    {"bx": 32.5, "bz":  43.8, "label": "Tibet / LHAASO",      "detail": "Bx=32.5 µT · Bz=43.8 µT"},
        "ecuador":  {"bx": 25.5, "bz":   1.0, "label": "Ecuador / LAGO",      "detail": "Bx=25.5 µT · Bz=1.0 µT"},
    }
    ECUTS_OPTS = {
        "rapido":   {"had": 1.0, "mu": 1.0, "em": 0.003, "label": "Rápido",   "detail": "Hadr/µ: 1 GeV · e±/γ: 3 MeV"},
        "estandar": {"had": 1.0, "mu": 1.0, "em": 0.001, "label": "Estándar", "detail": "Hadr/µ: 1 GeV · e±/γ: 1 MeV"},
        "preciso":  {"had": 0.3, "mu": 0.3, "em": 0.001, "label": "Preciso",  "detail": "Hadr/µ: 300 MeV · e±/γ: 1 MeV"},
    }
    RADNKG_OPTS = {
        "100":  {"m": 100,  "label": "100 m"},
        "200":  {"m": 200,  "label": "200 m"},
        "500":  {"m": 500,  "label": "500 m"},
        "1000": {"m": 1000, "label": "1 km"},
    }
    ELMFLG_OPTS = {
        "nkg":     {"egs": False, "label": "NKG solo  (rápido)"},
        "nkg_egs": {"egs": True,  "label": "NKG + EGS  (preciso)"},
    }

    # State variables (read by _simulate_chosen_data via closure)
    zenith_var = tk.DoubleVar(value=0.0)
    nshow_var  = tk.IntVar(value=1)
    obslev_var = tk.DoubleVar(value=0.0)
    magnet_key = tk.StringVar(value="europa")
    ecuts_key  = tk.StringVar(value="estandar")
    radnkg_key = tk.StringVar(value="200")
    elmflg_key = tk.StringVar(value="nkg")

    # ── Close / Simulate actions ──────────────────────────────────────────
    def _close_energy_window():
        energy_window.destroy()
        if callable(on_close_callback):
            on_close_callback()
        elif master and hasattr(master, 'deiconify') and master.winfo_exists():
            master.deiconify()

    def _simulate_chosen_data():
        mag  = MAGNET_OPTS[magnet_key.get()]
        ecut = ECUTS_OPTS[ecuts_key.get()]
        rad  = RADNKG_OPTS[radnkg_key.get()]
        elm  = ELMFLG_OPTS[elmflg_key.get()]
        energy_window.withdraw()
        comenzar_simulacion_corsika(
            str(particle_code), _get_current_energy_value_str(), base_dir_path,
            parent_for_sim_console=master,
            on_sim_close_callback=_close_energy_window,
            zenith_deg=float(zenith_var.get()),
            n_showers=int(nshow_var.get()),
            obslev_m=float(obslev_var.get()),
            magnet_bx=mag["bx"], magnet_bz=mag["bz"],
            ecuts_had=ecut["had"], ecuts_mu=ecut["mu"], ecuts_em=ecut["em"],
            radnkg_m=rad["m"], use_egs=elm["egs"],
        )

    # Action bar : packed BEFORE the canvas so side="bottom" reserves space
    _abtn = {"font": theme.FONT_BUTTON, "bg": theme.BG_BUTTON,
             "activebackground": theme.BG_BUTTON_HOV, "relief": "flat",
             "bd": 0, "pady": 10, "cursor": "hand2"}
    action_bar = tk.Frame(energy_window, bg=theme.BG_ROOT)
    action_bar.pack(side="bottom", fill="x", pady=20, padx=20)
    tk.Button(action_bar, text="Guardar y Salir",         fg=theme.FG_ACCENT,
              activeforeground=theme.FG_ACCENT,   command=_save_chosen_data_and_exit, **_abtn).pack(fill="x", pady=3)
    tk.Button(action_bar, text="Simular con esta Energía", fg=theme.FG_GREEN,
              activeforeground=theme.FG_GREEN,    command=_simulate_chosen_data,      **_abtn).pack(fill="x", pady=3)
    tk.Button(action_bar, text="Volver a Selec. Partícula", fg=theme.FG_RED,
              activeforeground="#ff9090",          command=_close_energy_window,       **_abtn).pack(fill="x", pady=3)

    # ── Scrollable canvas (fills remaining vertical space) ────────────────
    scrl_wrap = tk.Frame(energy_window, bg=theme.BG_ROOT)
    scrl_wrap.pack(fill="both", expand=True)
    cfg_sb = tk.Scrollbar(scrl_wrap, orient="vertical",
                          bg=theme.BG_CARD, troughcolor=theme.BG_ROOT, width=12)
    cfg_sb.pack(side="right", fill="y")
    cfg_cv = tk.Canvas(scrl_wrap, bg=theme.BG_ROOT, highlightthickness=0,
                       yscrollcommand=cfg_sb.set)
    cfg_cv.pack(side="left", fill="both", expand=True)
    cfg_sb.config(command=cfg_cv.yview)

    cfg_inner = tk.Frame(cfg_cv, bg=theme.BG_ROOT)
    _cfg_win  = cfg_cv.create_window((0, 0), window=cfg_inner, anchor="nw")

    def _cfg_cv_resize(e):
        if e.width > 10:
            cfg_cv.itemconfig(_cfg_win, width=e.width)
    cfg_cv.bind("<Configure>", _cfg_cv_resize)
    cfg_inner.bind("<Configure>", lambda e: cfg_cv.configure(
        scrollregion=cfg_cv.bbox("all")))

    def _mwheel(e):
        if e.num == 5 or e.delta < 0: cfg_cv.yview_scroll(3, "units")
        elif e.num == 4 or e.delta > 0: cfg_cv.yview_scroll(-3, "units")
    for _w in (energy_window, cfg_cv, cfg_inner):
        _w.bind("<MouseWheel>", _mwheel)
        _w.bind("<Button-4>",   _mwheel)
        _w.bind("<Button-5>",   _mwheel)

    # ── UI building helpers ───────────────────────────────────────────────
    _CB  = theme.BG_ROOT          # canvas/window background
    _CK  = "#0d0d1c"              # card background
    _ACC = theme.ACCENT_CORSIKA
    _PRI = theme.FG_PRIMARY
    _DIM = theme.FG_DIM

    def _section_hdr(parent, title):
        hdr = tk.Frame(parent, bg=_CB)
        hdr.pack(fill="x", padx=16, pady=(14, 2))
        tk.Frame(hdr, bg=_ACC, height=1).pack(fill="x")
        tk.Label(hdr, text=f"  {title}", font=("Arial", 10, "bold"),
                 fg=_ACC, bg=_CB, anchor="w").pack(fill="x")

    def _slider_card(parent, title, desc, from_, to_, res, init, fmt, var):
        card = tk.Frame(parent, bg=_CK)
        card.pack(fill="x", padx=16, pady=4)
        top = tk.Frame(card, bg=_CK)
        top.pack(fill="x", padx=14, pady=(8, 0))
        tk.Label(top, text=title, font=("Arial", 12, "bold"),
                 fg=_PRI, bg=_CK, anchor="w").pack(side="left")
        val_lbl = tk.Label(top, text=fmt(init),
                           font=("Arial", 12, "bold"), fg=_ACC, bg=_CK)
        val_lbl.pack(side="right")
        tk.Scale(card, from_=from_, to=to_, resolution=res, orient="horizontal",
                 variable=var, bg=_CK, fg=_PRI, troughcolor="#1a1a2e",
                 highlightthickness=0, showvalue=False,
                 command=lambda v: val_lbl.config(text=fmt(float(v)))).pack(
                     fill="x", padx=14, pady=(2, 4))
        tk.Label(card, text=desc, font=("Arial", 9), fg=_DIM, bg=_CK,
                 anchor="w", justify="left", wraplength=0).pack(
                     fill="x", padx=14, pady=(0, 8))

    def _choice_card(parent, title, desc, opts, sv, detail_fn):
        card = tk.Frame(parent, bg=_CK)
        card.pack(fill="x", padx=16, pady=4)
        tk.Label(card, text=title, font=("Arial", 12, "bold"),
                 fg=_PRI, bg=_CK, anchor="w").pack(fill="x", padx=14, pady=(8, 2))
        tk.Label(card, text=desc, font=("Arial", 9), fg=_DIM, bg=_CK,
                 anchor="w", justify="left", wraplength=0).pack(fill="x", padx=14)
        btn_row = tk.Frame(card, bg=_CK)
        btn_row.pack(anchor="w", padx=12, pady=(8, 4))
        detail_lbl = tk.Label(card, text=detail_fn(sv.get()),
                               font=("Arial", 9, "bold"), fg=_ACC, bg=_CK, anchor="w")
        detail_lbl.pack(fill="x", padx=14, pady=(0, 8))
        btns = {}
        def _sel(key):
            sv.set(key)
            detail_lbl.config(text=detail_fn(key))
            for k, b in btns.items():
                if k == key:
                    b.config(bg=_ACC, fg="#060610", relief="solid", bd=1)
                else:
                    b.config(bg="#1a1a2e", fg=_DIM, relief="flat", bd=0)
        for key, meta in opts.items():
            b = tk.Button(btn_row, text=meta["label"], font=("Arial", 10),
                          relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                          command=lambda k=key: _sel(k))
            b.pack(side="left", padx=3)
            btns[key] = b
        _sel(sv.get())

    def _info_card(parent, rows):
        card = tk.Frame(parent, bg=_CK)
        card.pack(fill="x", padx=16, pady=4)
        for key, val, exp in rows:
            row = tk.Frame(card, bg=_CK)
            row.pack(fill="x", padx=14, pady=(6, 0))
            tk.Label(row, text=key, font=("Arial", 9, "bold"), fg=_DIM,
                     bg=_CK, anchor="w", width=26).pack(side="left")
            right = tk.Frame(row, bg=_CK)
            right.pack(side="left", fill="x", expand=True)
            tk.Label(right, text=val, font=("Arial", 9, "bold"),
                     fg=_PRI, bg=_CK, anchor="w").pack(anchor="w")
            tk.Label(right, text=exp, font=("Arial", 8), fg=_DIM,
                     bg=_CK, anchor="w", wraplength=0,
                     justify="left").pack(anchor="w")
        tk.Frame(card, bg=_CK, height=6).pack()

    # ── SECTION: Geometría ────────────────────────────────────────────────
    _section_hdr(cfg_inner, "GEOMETRÍA DE LA LLUVIA")

    _slider_card(cfg_inner,
        title="Ángulo cenital  θ",
        desc=("Ángulo entre el primario y la vertical local. "
              "θ=0°: lluvia vertical, máxima densidad de partículas en el detector. "
              "θ>60°: lluvia inclinada; la componente EM se absorbe antes de llegar al suelo "
              "y dominan los muones. Por encima de 75° se habla de lluvia horizontal (HAS), "
              "usada en Auger para detectar neutrinos y rayos cósmicos ultra-energéticos."),
        from_=0, to_=90, res=0.5, init=0.0,
        fmt=lambda v: f"{v:.1f}°", var=zenith_var)

    _slider_card(cfg_inner,
        title="Nº de lluvias  (NSHOW)",
        desc=("Cascadas independientes con la misma E₀ y tipo de primario pero semillas RNG distintas. "
              "La posición de X_max fluctúa ~20 g cm⁻² shower-to-shower. "
              "1 lluvia: vista individual. ≥5: perfil promedio suavizado. "
              "El tiempo de CPU escala linealmente con NSHOW."),
        from_=1, to_=10, res=1, init=1.0,
        fmt=lambda v: str(int(v)), var=nshow_var)

    _slider_card(cfg_inner,
        title="Nivel de observación  (OBSLEV)",
        desc=("Altitud del plano detector sobre el nivel del mar. "
              "Determina cuánta atmósfera residual atraviesan las partículas secundarias. "
              "Referencias: nivel del mar 0 m · Pierre Auger 1 400 m · "
              "Sierra Nevada / MAGIC 2 200 m · La Palma / CTA Norte 2 200 m · "
              "Tibet AS-γ / LHAASO 4 300 m."),
        from_=0, to_=5000, res=50, init=0.0,
        fmt=lambda v: f"{int(v)} m", var=obslev_var)

    # ── SECTION: Modelo físico (editable) ─────────────────────────────────
    _section_hdr(cfg_inner, "MODELO FÍSICO  (seleccionable)")

    _choice_card(cfg_inner,
        title="Campo geomagnético  (MAGNET)",
        desc=("El campo de la Tierra desvía muones y separa µ⁺ de µ⁻, desplazando "
              "asimétricamente el frente de partículas. Bx: componente horizontal Norte. "
              "Bz: componente vertical abajo (negativo en hemisferio sur = apunta hacia arriba)."),
        opts=MAGNET_OPTS, sv=magnet_key,
        detail_fn=lambda k: MAGNET_OPTS[k]["detail"])

    _choice_card(cfg_inner,
        title="Cortes de energía  (ECUTS)",
        desc=("Umbral mínimo de energía cinética para rastrear una partícula. "
              "Por debajo del umbral se absorbe instantáneamente en el punto actual. "
              "Umbrales más bajos aumentan la precisión pero multiplican el tiempo de CPU, "
              "especialmente en la componente EM (e±, γ), la más numerosa de la cascada."),
        opts=ECUTS_OPTS, sv=ecuts_key,
        detail_fn=lambda k: ECUTS_OPTS[k]["detail"])

    _choice_card(cfg_inner,
        title="Radio NKG  (RADNKG)",
        desc=("Radio máximo de muestreo para la distribución lateral NKG "
              "(Nishimura-Kamata-Greisen) de partículas EM. "
              "Radios mayores mejoran la estadística periférica. "
              "Para primarios > PeV se recomiendan ≥500 m."),
        opts=RADNKG_OPTS, sv=radnkg_key,
        detail_fn=lambda k: f"Radio NKG: {RADNKG_OPTS[k]['label']}")

    _choice_card(cfg_inner,
        title="Transporte electromagnético  (ELMFLG)",
        desc=("NKG solo (T F): fórmula analítica para contar partículas EM; muy rápido. "
              "NKG+EGS (T T): código EGS4 rastrea e±/γ individualmente; "
              "necesario para distribuciones laterales precisas y detectores Cherenkov-imaging. "
              "EGS puede ser 5-10× más lento dependiendo de la energía del primario."),
        opts=ELMFLG_OPTS, sv=elmflg_key,
        detail_fn=lambda k: ("EGS4 activo : tracking individual e±/γ" if ELMFLG_OPTS[k]["egs"]
                             else "Solo NKG : aproximación analítica EM (rápido)"))

    # ── SECTION: Configuración fija ───────────────────────────────────────
    _section_hdr(cfg_inner, "CONFIGURACIÓN FIJA DEL EJECUTABLE")

    _info_card(cfg_inner, [
        ("Modelo hadrónico alta E:", "EPOS-LHC",
         "Calibrado con colisiones pp del LHC (√s hasta 7 TeV). Activo para E_lab > 200 GeV."),
        ("Modelo hadrónico baja E:", "UrQMD",
         "Ultra-relativistic Quantum Molecular Dynamics. Activo para E_lab < 200 GeV."),
        ("Modelo atmosférico:", "US Standard Atmosphere",
         "Densidad ρ(h) exponencial por capas hasta ~112 km. "
         "Profundidad total ≈ 1033 g cm⁻² al nivel del mar."),
        ("Perfil longitudinal:", "Step 10 g cm⁻²  →  DAT*.long",
         "Registra nº de partículas en 104 pasos de profundidad X. "
         "Permite visualizar X_max y el desarrollo de la cascada."),
        ("Fotones Cherenkov:", "Conteo en .long  (--enable-CERENKOV)",
         "Cuenta fotones Cherenkov por step sin tracking individual (CERFIL 0). "
         "Velocidad similar al build estándar."),
        ("Distribución lateral:", "NKG  (EGS si se selecciona arriba)",
         "Fórmula de Nishimura-Kamata-Greisen para partículas EM. "
         "No genera fichero de partículas al suelo salvo activación de PLOTSH."),
    ])

    tk.Frame(cfg_inner, bg=_CB, height=16).pack()

    # Force inner frame to fill canvas width (Wayland Configure arrives with width=1)
    cfg_inner.update_idletasks()
    cfg_cv.update_idletasks()
    _cw = cfg_cv.winfo_width()
    if _cw > 1:
        cfg_cv.itemconfig(_cfg_win, width=_cw)
        cfg_inner.update_idletasks()
    cfg_cv.configure(scrollregion=cfg_cv.bbox("all"))

    _update_energy_display()
    energy_window.protocol("WM_DELETE_WINDOW", _close_energy_window)


# --- Default Simulation ---
def corsika_default_simulation(master, base_dir_path):
    # Default is Proton 500 TeV (5.0E5 GeV)
    # Hide master, launch sim, master will be deiconified by sim controller
    if master and hasattr(master, 'withdraw') and master.winfo_exists(): master.withdraw()
    comenzar_simulacion_corsika("14", "5.0E+05", base_dir_path, parent_for_sim_console=master)

# --- CORSIKA Simulation Execution & Output Display ---
# This is a CORSIKA-specific simulation runner.
# It creates its own Toplevel for output and then calls rotar_imagen.
_corsika_sim_process_global = None # To hold the subprocess globally for this specific sim

def comenzar_simulacion_corsika(particle_code_str, energy_gev_str, base_dir_path,
                                parent_for_sim_console=None, on_sim_close_callback=None,
                                zenith_deg=0.0, n_showers=1, obslev_m=0.0,
                                magnet_bx=20.0, magnet_bz=42.8,
                                ecuts_had=1.0, ecuts_mu=1.0, ecuts_em=0.001,
                                radnkg_m=200, use_egs=False):
    global _corsika_sim_process_global

    output_console_window = tk.Toplevel(parent_for_sim_console)
    output_console_window.title(f"CORSIKA : Particula {particle_code_str} a {energy_gev_str} GeV")
    output_console_window.configure(bg=theme.BG_ROOT)
    output_console_window.attributes("-fullscreen", True)

    # ── Themed header ────────────────────────────────────────────────
    hdr = tk.Frame(output_console_window, bg=theme.BG_CARD, pady=0)
    hdr.pack(fill="x")
    tk.Frame(hdr, bg=theme.ACCENT_CORSIKA, width=5).pack(side="left", fill="y")
    tk.Label(hdr, text=f"CORSIKA : Particula {particle_code_str}  |  Energia {energy_gev_str} GeV",
             font=theme.FONT_SECTION, fg=theme.ACCENT_CORSIKA,
             bg=theme.BG_CARD, padx=14, pady=8).pack(side="left")

    # ── Progress bar ──────────────────────────────────────────────────
    pb_style = ttk.Style(output_console_window)
    pb_style.configure("Corsika.Horizontal.TProgressbar",
                       troughcolor=theme.BG_ROOT, background=theme.ACCENT_CORSIKA,
                       borderwidth=0, thickness=4)
    _pb = ttk.Progressbar(output_console_window,
                           style="Corsika.Horizontal.TProgressbar",
                           orient="horizontal", mode="indeterminate")
    _pb.pack(fill="x")
    _pb.start(10)

    # ── Text output widget ────────────────────────────────────────────
    text_widget_output = tk.Text(
        output_console_window, wrap="word",
        bg="#060610", fg=theme.FG_GREEN,
        font=("Courier", 11), padx=12, pady=10,
        insertbackground=theme.ACCENT_CORSIKA, relief="flat")
    text_widget_output.pack(expand=True, fill="both")
    text_widget_output.tag_configure("err",  foreground=theme.FG_RED)
    text_widget_output.tag_configure("info", foreground=theme.ACCENT_CORSIKA)
    text_widget_output.insert("end",
        f"Iniciando simulacion CORSIKA : particula {particle_code_str} a {energy_gev_str} GeV...\n"
        f"Presione 'Detener' en el boton de abajo para cancelar.\n\n", "info")

    # ── Stop button ───────────────────────────────────────────────────
    bot = tk.Frame(output_console_window, bg=theme.BG_CARD, pady=4)
    bot.pack(fill="x", side="bottom")
    tk.Frame(bot, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
    _stop_btn_ref = [None]
    def _do_stop_from_btn():
        _stop_corsika_simulation_attempt()
    _stop_btn = tk.Button(bot, text="Detener simulacion",
                          font=theme.FONT_BODY, fg=theme.FG_RED, bg=theme.BG_CARD,
                          activebackground="#3a0000", activeforeground="#fca5a5",
                          relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                          command=_do_stop_from_btn)
    _stop_btn.pack(side="right", padx=8, pady=4)
    _stop_btn_ref[0] = _stop_btn

    output_queue_corsika = queue.Queue()
    sim_running_event = threading.Event()
    sim_running_event.set()
    _long_path_ref = [None]   # filled by thread when .long file is found
    user_stopped    = [False]  # True when user explicitly clicked Stop

    def _run_corsika_subprocess_thread():
        global _corsika_sim_process_global
        original_cwd = os.getcwd()  # save before any chdir; restored in finally
        try:
            temporal_input_path = os.path.join(base_dir_path, "corsika_presets", "temporal_corsika_input.run")
            os.makedirs(os.path.dirname(temporal_input_path), exist_ok=True)

            # Buscar el ejecutable de CORSIKA automáticamente
            corsika_executable_dir, corsika_exe_name, searched_paths = _find_corsika_executable()

            if corsika_executable_dir is None:
                searched_str = "\n  - ".join(searched_paths) if searched_paths else "(ninguna)"
                output_queue_corsika.put(
                    "ERROR: Ejecutable de CORSIKA no encontrado.\n"
                    f"Rutas buscadas:\n  - {searched_str}\n\n"
                    "Solución: define las variables de entorno antes de lanzar PhysDeck:\n"
                    "  export CORSIKA_DIR=/ruta/a/corsika/run\n"
                    "  export CORSIKA_EXE=corsika77500Linux_EPOS_urqmd\n"
                )
                return

            corsika_full_exe_path = os.path.join(corsika_executable_dir, corsika_exe_name)
            output_queue_corsika.put(f"CORSIKA encontrado: {corsika_full_exe_path}\n")

            os.chdir(corsika_executable_dir)

            # RUNS/ subdirectory keeps DAT output isolated from the corsika run dir
            runs_subdir = "RUNS"
            os.makedirs(runs_subdir, exist_ok=True)

            for old_file in glob.glob(os.path.join(runs_subdir, "DAT*")) + \
                            glob.glob(os.path.join(runs_subdir, "CER*")):
                try: os.remove(old_file)
                except OSError as e:
                    output_queue_corsika.put(f"Advertencia: No se pudo borrar {old_file}: {e}\n")

            # Write input card : DIRECT points to ./RUNS/ so CORSIKA writes there
            input_card_content = build_corsika_input_card(
                particle_code_str, energy_gev_str,
                direct_output_path=f"./{runs_subdir}/",
                zenith_deg=zenith_deg, n_showers=n_showers, obslev_m=obslev_m,
                magnet_bx=magnet_bx, magnet_bz=magnet_bz,
                ecuts_had=ecuts_had, ecuts_mu=ecuts_mu, ecuts_em=ecuts_em,
                radnkg_m=radnkg_m, use_egs=use_egs)
            with open(temporal_input_path, "w") as f:
                f.write(input_card_content)

            # map2png output path
            map2png_output_filename = f"{particle_code_str}_{energy_gev_str}.png"
            map2png_output_full_path = os.path.join(base_dir_path, "corsika_presets", map2png_output_filename)
            os.makedirs(os.path.dirname(map2png_output_full_path), exist_ok=True)

            corsika_command_str = f"./{corsika_exe_name} < \"{temporal_input_path}\""
            dat_file_for_map2png = os.path.join(runs_subdir, "DAT000001")
            
            # map2png command (assuming map2png is also in corsika_executable_dir)
            # Ensure map2png can correctly find DAT000001 from its CWD.
            map2png_exe_path = "./map2png" # Assuming it's in the same CWD as corsika exe
            map2png_command_str = f"{map2png_exe_path} -log -em -1,0,0 -mu 0,0,-1 -hd 0,-1,0 -depth 8 \"{dat_file_for_map2png}\" \"{map2png_output_full_path}\""

            output_queue_corsika.put("Ejecutando CORSIKA...\n")
            _corsika_sim_process_global = subprocess.Popen(corsika_command_str, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, preexec_fn=os.setsid if os.name != 'nt' else None)
            
            for line in iter(_corsika_sim_process_global.stdout.readline, ''):
                if not sim_running_event.is_set(): break
                output_queue_corsika.put(line)
            for line in iter(_corsika_sim_process_global.stderr.readline, ''):
                if not sim_running_event.is_set(): break
                output_queue_corsika.put(f"CORSIKA ERR: {line}")
            
            _corsika_sim_process_global.stdout.close()
            _corsika_sim_process_global.stderr.close()
            return_code_corsika = _corsika_sim_process_global.wait()
            output_queue_corsika.put(f"CORSIKA finalizado (código: {return_code_corsika}).\n")

            if return_code_corsika == 0 and sim_running_event.is_set():
                # Store .long path so the analysis window can read it
                long_candidate = os.path.join(runs_subdir, "DAT000001.long")
                if os.path.exists(long_candidate):
                    _long_path_ref[0] = os.path.abspath(long_candidate)
                    output_queue_corsika.put(f"Perfil longitudinal encontrado: {_long_path_ref[0]}\n")
                if os.path.exists(dat_file_for_map2png):
                    output_queue_corsika.put("Ejecutando map2png para generar imagen...\n")
                    map2png_process = subprocess.run(map2png_command_str, shell=True, capture_output=True, text=True)
                    if map2png_process.stdout: output_queue_corsika.put(map2png_process.stdout + "\n")
                    if map2png_process.stderr: output_queue_corsika.put(f"map2png ERR: {map2png_process.stderr}\n")
                    output_queue_corsika.put(f"map2png finalizado (código: {map2png_process.returncode}).\n")
                    if map2png_process.returncode != 0 or not os.path.exists(map2png_output_full_path):
                        output_queue_corsika.put("ERROR: map2png falló o no generó la imagen.\n")
                else:
                    output_queue_corsika.put(f"ERROR: Archivo DAT '{dat_file_for_map2png}' no encontrado para map2png.\n")
            elif sim_running_event.is_set(): # CORSIKA failed
                 output_queue_corsika.put("ERROR: CORSIKA falló. No se ejecutará map2png.\n")
        
        except Exception as e:
            output_queue_corsika.put(f"EXCEPCIÓN en Hilo de Simulación: {e}\n{traceback.format_exc()}\n")
        finally:
            os.chdir(original_cwd)
            output_queue_corsika.put(None) # Sentinel to signal end of output processing
            _corsika_sim_process_global = None

    def _update_output_console_display():
        sentinel_received = False
        try:
            for _ in range(80):   # drain up to 80 lines per tick → real-time feel
                try:
                    line = output_queue_corsika.get_nowait()
                except queue.Empty:
                    break
                if line is None:
                    sentinel_received = True
                    break
                if text_widget_output.winfo_exists():
                    tag = "err" if line.startswith(("CORSIKA ERR", "ERROR")) else ""
                    text_widget_output.insert("end", line, tag)
            if text_widget_output.winfo_exists():
                text_widget_output.see("end")   # single scroll after batch insert
        except tk.TclError:
            sim_running_event.clear()
            return
        except Exception as e_upd:
            if text_widget_output.winfo_exists():
                text_widget_output.insert("end", f"ERROR al actualizar consola: {e_upd}\n")
            sim_running_event.clear()
            return

        if sentinel_received:
            sim_running_event.clear()
            try:
                _pb.stop()
            except Exception:
                pass
            if user_stopped[0]:
                # User explicitly clicked Stop : just close the console
                _handle_corsika_console_close()
                return
            # CORSIKA finished (success or failure) : always open analysis window
            # so the user can see what data was produced and the parameter summary
            output_console_window.destroy()
            show_cascade_analysis_gui(
                parent_for_sim_console, base_dir_path,
                particle_code_str, energy_gev_str,
                long_file_path=_long_path_ref[0],
                on_close_callback=on_sim_close_callback)
            return

        if sim_running_event.is_set() and output_console_window.winfo_exists():
            output_console_window.after(50, _update_output_console_display)
        elif not sim_running_event.is_set() and output_console_window.winfo_exists():
            output_console_window.after(500, _handle_corsika_console_close)

    def _stop_corsika_simulation_attempt():
        global _corsika_sim_process_global
        user_stopped[0] = True
        sim_running_event.clear() # Signal thread and poller to stop
        if _corsika_sim_process_global and _corsika_sim_process_global.poll() is None:
            try:
                if os.name != 'nt':
                    os.killpg(os.getpgid(_corsika_sim_process_global.pid), signal.SIGTERM)
                    _corsika_sim_process_global.wait(timeout=1) # brief wait
                    os.killpg(os.getpgid(_corsika_sim_process_global.pid), signal.SIGKILL) # ensure kill
                else:
                    _corsika_sim_process_global.terminate()
                    _corsika_sim_process_global.wait(timeout=1)
                    _corsika_sim_process_global.kill()
                output_queue_corsika.put("Simulación CORSIKA detenida por el usuario.\n")
            except Exception as e_stop:
                output_queue_corsika.put(f"Error al intentar detener CORSIKA: {e_stop}\n")
            _corsika_sim_process_global = None
        # Don't destroy window here, let poller handle it or user close it explicitly
        # after seeing the "stopped" message. Or add a timeout to close it.

    def _handle_corsika_console_close(event=None): # Can be bound to click or called
        _stop_corsika_simulation_attempt() # Attempt to stop process if running
        if output_console_window.winfo_exists():
            output_console_window.destroy()
        if callable(on_sim_close_callback):
            on_sim_close_callback() # Call the callback passed from aleatorio/elegir_energia
        elif parent_for_sim_console and hasattr(parent_for_sim_console, 'deiconify') and parent_for_sim_console.winfo_exists():
            parent_for_sim_console.deiconify() # Fallback

    output_console_window.protocol("WM_DELETE_WINDOW", _handle_corsika_console_close)

    threading.Thread(target=_run_corsika_subprocess_thread, daemon=True).start()
    _update_output_console_display()


# --- Rotate and Display Image ---
def rotar_imagen_gui(master, base_dir_path, particle_code_str, energy_gev_str, on_close_callback=None):
    # kept as thin wrapper so old call sites still work
    show_cascade_analysis_gui(master, base_dir_path, particle_code_str, energy_gev_str,
                              long_file_path=None, on_close_callback=on_close_callback)


# ── helpers ──────────────────────────────────────────────────────────────────

def _parse_long_file(path):
    """
    Parse a CORSIKA longitudinal distribution file (DAT*.long).
    Returns a dict with lists: depths, gammas, positrons, electrons,
    mu_plus, mu_minus, hadrons, charged, cherenkov.
    Returns None if file can't be parsed.
    """
    result = {k: [] for k in ("depths", "gammas", "positrons", "electrons",
                               "mu_plus", "mu_minus", "hadrons", "charged", "nuclei", "cherenkov")}
    try:
        with open(path) as fh:
            in_data = False
            for raw in fh:
                line = raw.strip()
                if line.upper().startswith("DEPTH"):
                    in_data = True
                    continue
                if not in_data or not line:
                    continue
                # stop at "FIT" section or blank section separators
                if line.upper().startswith(("FIT", "LONGI", "SHOWER")):
                    break
                parts = line.split()
                if len(parts) < 8:
                    continue
                try:
                    vals = [float(p) for p in parts[:10]]
                    result["depths"].append(vals[0])
                    result["gammas"].append(vals[1])
                    result["positrons"].append(vals[2])
                    result["electrons"].append(vals[3])
                    result["mu_plus"].append(vals[4])
                    result["mu_minus"].append(vals[5])
                    result["hadrons"].append(vals[6])
                    result["charged"].append(vals[7])
                    result["nuclei"].append(vals[8] if len(vals) > 8 else 0.0)
                    result["cherenkov"].append(vals[9] if len(vals) > 9 else 0.0)
                except (ValueError, IndexError):
                    continue
    except Exception:
        return None
    return result if result["depths"] else None


def _style_ax(ax, title="", xlabel="", ylabel=""):
    """Apply dark-theme styling to a matplotlib Axes."""
    ax.set_facecolor(_C_AX)
    ax.set_title(title, color=_C_FG, fontsize=10, pad=6)
    ax.set_xlabel(xlabel, color=_C_FG, fontsize=9)
    ax.set_ylabel(ylabel, color=_C_FG, fontsize=9)
    ax.tick_params(colors=_C_FG, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor(_C_GRID)
    ax.grid(color=_C_GRID, linestyle="--", linewidth=0.5, alpha=0.7)
    ax.xaxis.label.set_color(_C_FG)
    ax.yaxis.label.set_color(_C_FG)


def _build_longitudinal_figure(ld):
    """
    Build and return a matplotlib Figure showing the longitudinal shower profile.
    ld = result from _parse_long_file().
    """
    fig = Figure(figsize=(5, 4), dpi=96, facecolor=_C_BG, tight_layout=True)
    ax = fig.add_subplot(111)
    _style_ax(ax,
              title="Perfil Longitudinal de la Cascada",
              xlabel="Profundidad X  [g cm⁻²]",
              ylabel="Número de partículas")

    X = ld["depths"]
    em   = [e + p for e, p in zip(ld["electrons"], ld["positrons"])]
    mu   = [a + b for a, b in zip(ld["mu_plus"],   ld["mu_minus"])]

    ax.plot(X, ld["charged"],  color="#38bdf8", lw=2.0, label="Cargadas (total)")
    ax.plot(X, ld["gammas"],   color="#fbbf24", lw=1.2, ls="--", label="Fotones (γ)")
    ax.plot(X, em,             color="#34d399", lw=1.2, ls="-.", label="e⁺ + e⁻")
    ax.plot(X, mu,             color="#c084fc", lw=1.2, ls=":",  label="µ⁺ + µ⁻")
    ax.plot(X, ld["hadrons"],  color="#f87171", lw=1.0, ls="--", label="Hadrones")

    # Mark Xmax
    if ld["charged"]:
        nmax   = max(ld["charged"])
        xmax_i = ld["charged"].index(nmax)
        xmax   = X[xmax_i]
        ax.axvline(xmax, color="#f97316", lw=1.2, ls="--", alpha=0.85,
                   label=f"X$_{{max}}$ = {xmax:.0f} g/cm²")
        ax.annotate(f"X$_{{max}}$\n{xmax:.0f}",
                    xy=(xmax, nmax), xytext=(xmax + max(X) * 0.04, nmax * 0.85),
                    color="#f97316", fontsize=7,
                    arrowprops=dict(arrowstyle="->", color="#f97316", lw=0.8))

    leg = ax.legend(fontsize=7, facecolor="#0e0e18", edgecolor=_C_GRID,
                    labelcolor=_C_FG, loc="upper right")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(mticker.LogFormatterSciNotation())
    return fig


def _build_composition_figure(ld):
    """
    Build a Figure with two panels:
    - Left: stacked area at observation level (final composition)
    - Right: evolution of EM vs muon vs hadron fraction along the shower axis
    """
    fig = Figure(figsize=(5, 4), dpi=96, facecolor=_C_BG, tight_layout=True)
    gs  = fig.add_gridspec(1, 2, wspace=0.35)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # ── Panel 1: bar chart at observation level (last depth) ────────────────
    _style_ax(ax1, title="Composición final (X_obs)", ylabel="Partículas")
    if ld["depths"]:
        labels = ["γ", "e±", "µ±", "Hadr.", "Carg."]
        em_last  = ld["electrons"][-1] + ld["positrons"][-1]
        mu_last  = ld["mu_plus"][-1]   + ld["mu_minus"][-1]
        vals     = [ld["gammas"][-1], em_last, mu_last,
                    ld["hadrons"][-1], ld["charged"][-1]]
        colors   = ["#fbbf24", "#34d399", "#c084fc", "#f87171", "#38bdf8"]
        bars = ax1.bar(labels, vals, color=colors, edgecolor=_C_GRID, linewidth=0.6)
        ax1.set_yscale("log")
        ax1.yaxis.set_major_formatter(mticker.LogFormatterSciNotation())
        for bar, v in zip(bars, vals):
            if v > 0:
                ax1.text(bar.get_x() + bar.get_width() / 2, v * 1.3,
                         f"{v:.1e}", ha="center", va="bottom",
                         color=_C_FG, fontsize=6)

    # ── Panel 2: fraction evolution (EM, µ, hadron) ─────────────────────────
    _style_ax(ax2, title="Fracción de partículas vs X",
              xlabel="X  [g cm⁻²]", ylabel="Fracción de cargadas")
    X = ld["depths"]
    ch = ld["charged"]
    if X and any(n > 0 for n in ch):
        em_frac = [(e + p) / max(c, 1) for e, p, c in
                   zip(ld["electrons"], ld["positrons"], ch)]
        mu_frac = [(a + b) / max(c, 1) for a, b, c in
                   zip(ld["mu_plus"], ld["mu_minus"], ch)]
        ha_frac = [h / max(c, 1) for h, c in zip(ld["hadrons"], ch)]
        ax2.plot(X, em_frac, color="#34d399", lw=1.4, label="e±  / N_ch")
        ax2.plot(X, mu_frac, color="#c084fc", lw=1.4, label="µ±  / N_ch")
        ax2.plot(X, ha_frac, color="#f87171", lw=1.0, ls="--", label="Had / N_ch")
        leg = ax2.legend(fontsize=7, facecolor="#0e0e18", edgecolor=_C_GRID,
                         labelcolor=_C_FG, loc="upper right")
        ax2.set_ylim(0, 1.05)
    return fig


def _build_cherenkov_figure(ld):
    """Build a Figure showing Cherenkov photon production along the shower axis."""
    fig = Figure(figsize=(5, 3.5), dpi=96, facecolor=_C_BG, tight_layout=True)
    ax  = fig.add_subplot(111)
    _style_ax(ax,
              title="Fotones Cherenkov vs Profundidad",
              xlabel="Profundidad X  [g cm⁻²]",
              ylabel="Fotones Cherenkov (bunches)")
    X  = ld["depths"]
    ch = ld["cherenkov"]
    if any(v > 0 for v in ch):
        ax.fill_between(X, ch, color="#7dd3fc", alpha=0.35, linewidth=0)
        ax.plot(X, ch, color="#7dd3fc", lw=1.5)
    else:
        ax.text(0.5, 0.5, "Sin datos Cherenkov\n(CERSIZ/CERFRAC no habilitado)",
                ha="center", va="center", transform=ax.transAxes,
                color=_C_FG, fontsize=9, alpha=0.6)
    return fig


def _embed_figure(parent, fig):
    """Embed a matplotlib Figure inside a Tkinter parent frame. Returns the canvas widget."""
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    w = canvas.get_tk_widget()
    w.configure(bg=_C_BG, highlightthickness=0)
    w.pack(fill="both", expand=True)
    return canvas


def _shower_summary_text(particle_code_str, energy_gev_str, ld):
    """Return a multi-line string summarising shower parameters."""
    # Particle name lookup
    pname = next((k for k, v in CORSIKA_PARTICLE_VALUES.items()
                  if str(v) == str(particle_code_str)), f"código {particle_code_str}")
    try:
        E_GeV = float(energy_gev_str.replace("E+", "e+").replace("E-", "e-"))
        E_str = f"{E_GeV:.3e} GeV"
        if E_GeV >= 1e6:
            E_str += f"  =  {E_GeV/1e6:.2f} EeV"
        elif E_GeV >= 1e3:
            E_str += f"  =  {E_GeV/1e3:.2f} TeV"
    except ValueError:
        E_str = f"{energy_gev_str} GeV"

    lines = [
        "━" * 44,
        "  SIMULACIÓN DE CASCADA ATMOSFÉRICA",
        "  CORSIKA 7 : Análisis de resultados",
        "━" * 44,
        "",
        f"  Partícula primaria : {pname}",
        f"  Código CORSIKA     : {particle_code_str}",
        f"  Energía primaria   : {E_str}",
        "",
    ]

    if ld:
        nmax_val  = max(ld["charged"]) if ld["charged"] else 0
        xmax_val  = 0.0
        if ld["charged"]:
            xi = ld["charged"].index(nmax_val)
            xmax_val = ld["depths"][xi]

        xobs      = ld["depths"][-1]  if ld["depths"] else 0.0
        nobs_ch   = ld["charged"][-1] if ld["charged"] else 0
        em_obs    = (ld["electrons"][-1] + ld["positrons"][-1]) if ld["electrons"] else 0
        mu_obs    = (ld["mu_plus"][-1]   + ld["mu_minus"][-1])  if ld["mu_plus"]   else 0
        gam_obs   = ld["gammas"][-1]   if ld["gammas"]   else 0
        had_obs   = ld["hadrons"][-1]  if ld["hadrons"]  else 0

        # Shower age parameter  s = 3X / (X + 2·Xmax)
        s_obs = 3 * xobs / (xobs + 2 * xmax_val) if xmax_val > 0 else 0.0

        # Radiation length in air X0 ≈ 36.7 g/cm²
        X0 = 36.7
        t_obs = xobs / X0   # shower age in radiation lengths

        lines += [
            "  DESARROLLO LONGITUDINAL",
            "  " + "─" * 40,
            f"  X_max (N_ch máx)  : {xmax_val:.1f} g cm⁻²",
            f"  N_max (cargadas)  : {nmax_val:.3e}",
            f"  X_obs (nivel obs) : {xobs:.1f} g cm⁻²",
            f"  Edad del shower s : {s_obs:.3f}  (s=1 en X_max)",
            f"  Longitudes radn.  : t = {t_obs:.1f}·X₀   (X₀ = {X0} g/cm²)",
            "",
            "  COMPOSICIÓN EN X_obs",
            "  " + "─" * 40,
            f"  Partículas carg.  : {nobs_ch:.3e}",
            f"  Fotones γ         : {gam_obs:.3e}",
            f"  Electrones e±     : {em_obs:.3e}",
            f"  Muones µ±         : {mu_obs:.3e}",
            f"  Hadrones          : {had_obs:.3e}",
        ]
        if nobs_ch > 0:
            lines.append(f"  Fracción µ/carg.  : {mu_obs / nobs_ch:.4f}")
            lines.append(f"  Fracción e±/carg. : {em_obs / nobs_ch:.4f}")
    else:
        lines.append("  (Perfil longitudinal no disponible)")

    lines += [
        "",
        "━" * 44,
        "  Modelo: EPOS-LHC + UrQMD",
        "  Campo magnético: 20 µT (N) / 42.8 µT (Z)",
        "  Nivel observación: 0 m s.n.m.",
        "━" * 44,
    ]
    return "\n".join(lines)


def show_cascade_analysis_gui(master, base_dir_path, particle_code_str, energy_gev_str,
                               long_file_path=None, on_close_callback=None):
    """
    Comprehensive post-simulation analysis window.
    Left half : interactive cascade image (ImageViewer).
    Right half : Notebook with longitudinal profile, composition, Cherenkov,
                 and shower parameter summary.
    """
    win = tk.Toplevel(master)
    win.title(f"Análisis de Cascada : {particle_code_str} @ {energy_gev_str} GeV")
    win.configure(bg=theme.BG_ROOT)
    win.attributes("-fullscreen", True)

    # ── paths ────────────────────────────────────────────────────────────────
    orig_png  = os.path.join(base_dir_path, "corsika_presets",
                             f"{particle_code_str}_{energy_gev_str}.png")
    rot_png   = os.path.join(base_dir_path, "corsika_presets",
                             f"{particle_code_str}_{energy_gev_str}_rotada.png")

    viewer    = [None]
    mpl_figs  = []

    def _exit():
        for fig in mpl_figs:
            try:
                fig.figure.clf()
            except Exception:
                pass
        if viewer[0] and hasattr(viewer[0], "destroy_internal_widgets"):
            viewer[0].destroy_internal_widgets()
            viewer[0] = None
        if win.winfo_exists():
            win.destroy()
        if callable(on_close_callback):
            on_close_callback()
        elif master and hasattr(master, "deiconify") and master.winfo_exists():
            master.deiconify()

    win.protocol("WM_DELETE_WINDOW", _exit)

    # ── header ───────────────────────────────────────────────────────────────
    hdr = tk.Frame(win, bg=theme.BG_CARD, pady=0)
    hdr.pack(fill="x")
    tk.Frame(hdr, bg=theme.ACCENT_CORSIKA, height=3).pack(fill="x", side="bottom")
    tk.Frame(hdr, bg=theme.ACCENT_CORSIKA, width=5).pack(side="left", fill="y")
    tk.Label(hdr, text=f"Ψ  Cascada Atmosférica : Partícula {particle_code_str}  |"
                       f"  {energy_gev_str} GeV",
             font=theme.FONT_SECTION, fg=theme.ACCENT_CORSIKA,
             bg=theme.BG_CARD, padx=12, pady=8).pack(side="left")

    # ── bottom bar ───────────────────────────────────────────────────────────
    bot = tk.Frame(win, bg=theme.BG_CARD)
    bot.pack(fill="x", side="bottom")
    tk.Frame(bot, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
    tk.Button(bot, text="← Cerrar análisis",
              font=theme.FONT_BODY, fg=theme.FG_RED, bg=theme.BG_CARD,
              activebackground="#1a0808", activeforeground=theme.FG_RED,
              relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
              command=_exit).pack(side="right", padx=8, pady=4)

    # ── main paned area ───────────────────────────────────────────────────────
    paned = tk.PanedWindow(win, orient="horizontal",
                           bg=theme.BG_ROOT, sashwidth=5,
                           sashrelief="flat", sashpad=1)
    paned.pack(fill="both", expand=True)

    # ── LEFT: cascade image ───────────────────────────────────────────────────
    left_frm = tk.Frame(paned, bg=theme.BG_ROOT)
    paned.add(left_frm, stretch="always", minsize=200)

    img_label = tk.Label(left_frm,
                         text="Imagen de la cascada",
                         font=("Arial", 10, "bold"),
                         fg=theme.ACCENT_CORSIKA, bg=theme.BG_ROOT)
    img_label.pack(anchor="w", padx=8, pady=(4, 0))

    try:
        if not os.path.exists(orig_png):
            raise FileNotFoundError(orig_png)
        img = Image.open(orig_png)
        if img.mode != "RGB":
            img = img.convert("RGB")
        img.transpose(Image.FLIP_LEFT_RIGHT).transpose(
            Image.FLIP_TOP_BOTTOM).save(rot_png)
        viewer[0] = ImageViewer(left_frm, rot_png, enable_zoom_slider=True)
        img_label.config(text="Distribución lateral de la cascada (proyección XY)")
    except Exception as e_img:
        tk.Label(left_frm, text=f"Imagen no disponible:\n{e_img}",
                 fg=theme.FG_DIM, bg=theme.BG_ROOT,
                 font=theme.FONT_SMALL).pack(expand=True)

    # ── RIGHT: notebook with plots ────────────────────────────────────────────
    right_frm = tk.Frame(paned, bg=theme.BG_ROOT)
    paned.add(right_frm, stretch="always", minsize=200)

    # ttk notebook styling
    nb_style = ttk.Style(win)
    nb_style.configure("Corsika.TNotebook",
                        background=theme.BG_ROOT, borderwidth=0)
    nb_style.configure("Corsika.TNotebook.Tab",
                        background=theme.BG_CARD, foreground=theme.FG_DIM,
                        padding=[12, 5], font=("Arial", 10))
    nb_style.map("Corsika.TNotebook.Tab",
                 background=[("selected", theme.BG_CARD_HOV)],
                 foreground=[("selected", theme.ACCENT_CORSIKA)])

    nb = ttk.Notebook(right_frm, style="Corsika.TNotebook")
    nb.pack(fill="both", expand=True, padx=4, pady=4)

    # ── parse longitudinal data once ─────────────────────────────────────────
    ld = None
    if long_file_path and os.path.exists(long_file_path):
        ld = _parse_long_file(long_file_path)

    # ── Tab 1: Longitudinal profile ───────────────────────────────────────────
    tab_long = tk.Frame(nb, bg=_C_BG)
    nb.add(tab_long, text=" Perfil Longitudinal ")
    if _mpl_ok and ld:
        fig_long = _build_longitudinal_figure(ld)
        c = _embed_figure(tab_long, fig_long)
        mpl_figs.append(c)
    else:
        msg = ("matplotlib no disponible" if not _mpl_ok
               else "Archivo .long no encontrado\n(LONGI keyword necesario)")
        tk.Label(tab_long, text=msg, fg=theme.FG_DIM, bg=_C_BG,
                 font=theme.FONT_BODY).pack(expand=True)

    # ── Tab 2: Composition ────────────────────────────────────────────────────
    tab_comp = tk.Frame(nb, bg=_C_BG)
    nb.add(tab_comp, text=" Composición ")
    if _mpl_ok and ld:
        fig_comp = _build_composition_figure(ld)
        c = _embed_figure(tab_comp, fig_comp)
        mpl_figs.append(c)
    else:
        tk.Label(tab_comp, text="Datos no disponibles",
                 fg=theme.FG_DIM, bg=_C_BG,
                 font=theme.FONT_BODY).pack(expand=True)

    # ── Tab 3: Cherenkov ──────────────────────────────────────────────────────
    tab_cher = tk.Frame(nb, bg=_C_BG)
    nb.add(tab_cher, text=" Cherenkov ")
    if _mpl_ok and ld:
        _ch_vals = ld.get("cherenkov", [])
        if any(v > 0 for v in _ch_vals):
            fig_cher = _build_cherenkov_figure(ld)
            c = _embed_figure(tab_cher, fig_cher)
            mpl_figs.append(c)
        else:
            tk.Label(tab_cher, text="Fotones Cherenkov",
                     font=("Arial", 14, "bold"),
                     fg=theme.ACCENT_CORSIKA, bg=_C_BG).pack(pady=(40, 8))
            tk.Label(tab_cher,
                     text="La columna Cherenkov del archivo .long\n"
                          "contiene únicamente ceros.\n\n"
                          "CORSIKA solo rellena esta columna si fue\n"
                          "compilado con la opción CERENKOV activa.\n\n"
                          "El ejecutable instalado no tiene soporte\n"
                          "para fotones Cherenkov.",
                     font=("Arial", 11), fg=_C_FG, bg=_C_BG,
                     justify="center").pack(expand=True)
    else:
        tk.Label(tab_cher, text="Datos no disponibles",
                 fg=theme.FG_DIM, bg=_C_BG,
                 font=theme.FONT_BODY).pack(expand=True)

    # ── Tab 4: Summary text ───────────────────────────────────────────────────
    tab_sum = tk.Frame(nb, bg=_C_BG)
    nb.add(tab_sum, text=" Parámetros ")
    sum_sb  = tk.Scrollbar(tab_sum, bg=theme.BG_CARD, troughcolor=_C_BG,
                            width=10, relief="flat")
    sum_sb.pack(side="right", fill="y")
    sum_txt = tk.Text(tab_sum, wrap="none",
                      bg=_C_BG, fg=_C_FG,
                      font=("Courier", 11), padx=14, pady=10,
                      yscrollcommand=sum_sb.set, relief="flat",
                      state="normal")
    sum_txt.pack(fill="both", expand=True)
    sum_sb.config(command=sum_txt.yview)
    # colour tags for the summary
    sum_txt.tag_configure("hdr",  foreground=theme.ACCENT_CORSIKA,
                           font=("Courier", 11, "bold"))
    sum_txt.tag_configure("val",  foreground="#fbbf24")
    sum_txt.tag_configure("dim",  foreground="#555575")
    sum_txt.tag_configure("err",  foreground=theme.FG_RED,
                           font=("Courier", 11, "bold"))
    if not ld:
        no_data_notice = (
            "⚠  CORSIKA no produjo datos de cascada.\n\n"
            "  Causas habituales:\n"
            "  • La partícula seleccionada no es una primaria\n"
            "    válida en CORSIKA (neutrinos, resonancias,\n"
            "    mesones D/B, bariones de charm/bottom…).\n"
            "  • Error en la tarjeta de entrada o en el\n"
            "    ejecutable de CORSIKA.\n\n"
            "  Primarias recomendadas: γ, e±, µ±, p, n, Fe,\n"
            "  núcleos atómicos y hadrones ligeros (π, K).\n\n"
        )
        sum_txt.insert("end", no_data_notice, "err")
    summary = _shower_summary_text(particle_code_str, energy_gev_str, ld)
    for line in summary.splitlines(keepends=True):
        if line.startswith("━") or line.strip().startswith("─"):
            sum_txt.insert("end", line, "hdr")
        elif ":" in line:
            pre, _, post = line.partition(":")
            sum_txt.insert("end", pre + ":", "hdr")
            sum_txt.insert("end", post, "val")
        else:
            sum_txt.insert("end", line, "dim")
    sum_txt.config(state="disabled")

    # Equalise the two panes after the window is drawn
    def _equalise_panes():
        if win.winfo_exists():
            w = win.winfo_width()
            if w > 10:
                paned.sash_place(0, w // 2, 0)
    win.after(80, _equalise_panes)


# --- CORSIKA Presets Management ---
def corsika_presets_gui(master, base_dir_path):
    presets_window = tk.Toplevel(master)
    presets_window.title("Presets Guardados de CORSIKA")
    presets_window.configure(bg=theme.BG_ROOT)
    presets_window.attributes("-fullscreen", True)

    presets_dir = os.path.join(base_dir_path, "corsika_presets")
    if not os.path.isdir(presets_dir):
        messagebox.showerror("Error", f"Directorio de presets no encontrado: {presets_dir}",
                             parent=presets_window)
        presets_window.destroy()
        if master and hasattr(master, 'deiconify') and master.winfo_exists():
            master.deiconify()
        return

    preset_file_list = []

    # ── Logic (defined before widgets so lambdas can reference them) ──────
    def _close_presets_window(deiconify_master=True):
        presets_window.destroy()
        if deiconify_master and master and hasattr(master, 'deiconify') and master.winfo_exists():
            master.deiconify()

    def _load_and_run_preset(preset_file_path):
        try:
            with open(preset_file_path, 'r') as f_preset:
                content = f_preset.read()
        except Exception as e_read:
            messagebox.showerror("Error de Lectura",
                                 f"No se pudo leer el preset:\n{os.path.basename(preset_file_path)}\n{e_read}",
                                 parent=presets_window)
            return
        match_particle = re.search(r'Partícula:\s*.*?\s*->\s*(\S+)', content)
        match_energy   = re.search(r'Energía:\s*([\d.E+-]+)\s*GeV', content)
        if match_particle and match_energy:
            code   = match_particle.group(1)
            energy = match_energy.group(1)
            presets_window.withdraw()
            comenzar_simulacion_corsika(code, energy, base_dir_path,
                                        parent_for_sim_console=master,
                                        on_sim_close_callback=lambda: _close_presets_window(True))
        else:
            messagebox.showerror("Error de Formato",
                                 f"Formato incorrecto en preset:\n{os.path.basename(preset_file_path)}",
                                 parent=presets_window)

    def _delete_corsika_preset_file(preset_file_path_to_delete):
        filename_only = os.path.basename(preset_file_path_to_delete)
        if messagebox.askyesno("Confirmar Eliminación",
                               f"¿Eliminar el preset '{filename_only}' y su imagen .png asociada?",
                               parent=presets_window):
            try:
                os.remove(preset_file_path_to_delete)
                base_no_ext  = preset_file_path_to_delete.replace('.txt', '')
                png_path     = base_no_ext + ".png"
                png_rot_path = base_no_ext + "_rotada.png"
                if os.path.exists(png_path):     os.remove(png_path)
                if os.path.exists(png_rot_path): os.remove(png_rot_path)
                _repopulate_presets_list()
            except Exception as e_del:
                messagebox.showerror("Error al Eliminar", str(e_del), parent=presets_window)

    def _repopulate_presets_list():
        listbox.delete(0, "end")
        preset_file_list.clear()
        preset_files = sorted(f for f in os.listdir(presets_dir)
                              if f.endswith('.txt') and 'temporal' not in f.lower())
        if not preset_files:
            listbox.insert("end", "  (No hay presets guardados)")
            listbox.config(fg=theme.FG_DIM)
            return
        listbox.config(fg=theme.FG_GREEN)
        for filename in preset_files:
            listbox.insert("end", f"  {filename.replace('.txt', '')}")
            preset_file_list.append(os.path.join(presets_dir, filename))

    def _load_selected():
        sel = listbox.curselection()
        if not sel or not preset_file_list or sel[0] >= len(preset_file_list):
            messagebox.showinfo("Sin selección", "Selecciona un preset para cargar.",
                                parent=presets_window)
            return
        _load_and_run_preset(preset_file_list[sel[0]])

    def _delete_selected():
        sel = listbox.curselection()
        if not sel or not preset_file_list or sel[0] >= len(preset_file_list):
            return
        _delete_corsika_preset_file(preset_file_list[sel[0]])

    # ── Header ────────────────────────────────────────────────────────────
    hdr = tk.Frame(presets_window, bg="#0d0d1a", height=56)
    hdr.pack(fill="x", side="top")
    hdr.pack_propagate(False)
    tk.Frame(hdr, bg=theme.FG_GREEN, height=3).pack(fill="x", side="bottom")
    tk.Label(hdr, text="☢  Presets Guardados de CORSIKA",
             font=theme.FONT_TITLE, fg=theme.FG_GREEN, bg="#0d0d1a").pack(
                 side="left", padx=20, pady=12)

    # ── Bottom bar ────────────────────────────────────────────────────────
    btm = tk.Frame(presets_window, bg="#0d0d1a", height=50)
    btm.pack(fill="x", side="bottom")
    btm.pack_propagate(False)
    tk.Frame(btm, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
    tk.Button(btm, text="← Volver al Menú CORSIKA",
              font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
              activebackground="#1a0808", activeforeground="#ff9090",
              relief="flat", bd=0, cursor="hand2",
              command=_close_presets_window).pack(expand=True, fill="both")

    # ── Action bar ────────────────────────────────────────────────────────
    act_bar = tk.Frame(presets_window, bg="#0d0d1a", height=52)
    act_bar.pack(fill="x", side="bottom")
    act_bar.pack_propagate(False)
    tk.Frame(act_bar, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x", side="top")

    tk.Button(act_bar, text="▶  Cargar y Ejecutar",
              font=theme.FONT_BUTTON, fg=theme.FG_GREEN, bg="#0d0d1a",
              activebackground="#0a1a0a", activeforeground="#86efac",
              relief="flat", bd=0, padx=20, cursor="hand2",
              command=_load_selected).pack(side="left", padx=8, pady=8)

    tk.Button(act_bar, text="✕  Eliminar",
              font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
              activebackground="#1a0808", activeforeground="#fca5a5",
              relief="flat", bd=0, padx=16, cursor="hand2",
              command=_delete_selected).pack(side="left", padx=4, pady=8)

    tk.Label(act_bar, text="Doble clic para cargar",
             font=theme.FONT_SMALL, fg=theme.FG_DIM, bg="#0d0d1a").pack(
                 side="right", padx=16)

    # ── Listbox (canvas-free, Wayland-safe) ───────────────────────────────
    lb_outer = tk.Frame(presets_window, bg=theme.BG_ROOT)
    lb_outer.pack(fill="both", expand=True)

    lb_sb = tk.Scrollbar(lb_outer, orient="vertical",
                         bg=theme.BG_CARD, troughcolor=theme.BG_ROOT,
                         width=14, relief="flat")
    lb_sb.pack(side="right", fill="y")

    listbox = tk.Listbox(lb_outer,
                         bg=theme.BG_ROOT, fg=theme.FG_GREEN,
                         selectbackground=theme.BG_CARD_HOV,
                         selectforeground="#86efac",
                         font=("Arial", 15, "bold"),
                         relief="flat", borderwidth=0,
                         yscrollcommand=lb_sb.set,
                         activestyle="none",
                         cursor="hand2",
                         highlightthickness=0)
    listbox.pack(side="left", fill="both", expand=True, padx=12, pady=12)
    lb_sb.configure(command=listbox.yview)

    def _mwheel(e):
        if e.num == 5 or e.delta < 0: listbox.yview_scroll(1, "units")
        elif e.num == 4 or e.delta > 0: listbox.yview_scroll(-1, "units")
    for _w in (presets_window, listbox):
        _w.bind("<MouseWheel>", _mwheel, add="+")
        _w.bind("<Button-4>",   _mwheel, add="+")
        _w.bind("<Button-5>",   _mwheel, add="+")

    listbox.bind("<Double-1>", lambda e: _load_selected())

    _repopulate_presets_list()
    presets_window.protocol("WM_DELETE_WINDOW", _close_presets_window)

# --- END OF FILE corsika_utils.py ---