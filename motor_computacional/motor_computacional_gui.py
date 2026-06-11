# motor_computacional/motor_computacional_gui.py

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import threading
import queue
import os
import re
import traceback
import tempfile
import shutil
import json
from rdkit import Chem
from collections import Counter
from .utils import atom_visualizer

try:
    import ase.io
    import matplotlib.pyplot as plt
    visualization_available = True
except ImportError:
    visualization_available = False

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    matplotlib_available = True
except ImportError:
    matplotlib_available = False

from .modules import module_A_inverse_design, module_B_nuclear, module_C_reactions, module_D_exotic_chem
from .utils.structure_utils import Crystal, Molecule
from .config_motor import DEFAULT_COMPUTATION_MODE
from .utils.relax_utils import ml_relaxer_available

import sys
project_base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_base_dir not in sys.path:
    sys.path.insert(0, project_base_dir)
from image_viewer import ImageViewer
import theme

# ---------------------------------------------------------------------------
# Atomic data
# ---------------------------------------------------------------------------
ATOMIC_DATA = {}
try:
    _apath = os.path.join(project_base_dir, "motor_computacional", "data", "atomic_data.json")
    with open(_apath) as _f:
        ATOMIC_DATA = json.load(_f)
except Exception as _e:
    print(f"ADVERTENCIA: No se pudo cargar 'atomic_data.json'. Error: {_e}")

# ---------------------------------------------------------------------------
# Presets per module
# ---------------------------------------------------------------------------
PRESETS_A = [
    {
        "name": "Semiconductor Solar (Si/O)",
        "desc": "Diseño inverso de óxido de silicio poroso para maximizar brecha de banda : base de celdas fotovoltaicas.",
        "elements": "Si, O",
        "props": [{"prop": "band_gap", "target": "max", "weight": 1.0}],
        "mode": "full_dft",
    },
    {
        "name": "Acero de alta dureza (Fe/C/Mn)",
        "desc": "Aleación de hierro con carbono y manganeso optimizada para máxima dureza y energía de cohesión mínima.",
        "elements": "Fe, C, Mn",
        "props": [
            {"prop": "hardness",        "target": "max", "weight": 1.5},
            {"prop": "cohesion_energy", "target": "min", "weight": 1.0},
        ],
        "mode": "lightweight_pi",
    },
    {
        "name": "Polímero biocompatible (C/H/O/N)",
        "desc": "Material orgánico de baja densidad y alta solubilidad acuosa : candidato para biomateriales implantables.",
        "elements": "C, H, O, N",
        "props": [
            {"prop": "density", "target": "min", "weight": 1.0},
            {"prop": "logp",    "target": "min", "weight": 1.0},
        ],
        "mode": "ml_potential",
    },
    {
        "name": "Superaleacion HEA (Ti/Zr/Nb/Mo)",
        "desc": "High-Entropy Alloy refractario de 4 componentes. Maximiza cohesión : candidato para turbinas y blindaje.",
        "elements": "Ti, Zr, Nb, Mo",
        "props": [{"prop": "cohesion_energy", "target": "max", "weight": 1.0}],
        "mode": "lightweight_pi",
    },
    {
        "name": "Dioxido de titanio (TiO2, fotocatalisis)",
        "desc": "Rutilo/anatasa TiO2 : fotocatalizador estándar para descomposición de agua y purificación del aire.",
        "elements": "Ti, O",
        "props": [
            {"prop": "band_gap", "target": "max", "weight": 1.0},
            {"prop": "density",  "target": "min", "weight": 0.5},
        ],
        "mode": "full_dft",
    },
]

PRESETS_B = [
    {
        "name": "Flerovio (Z=114) : Isla de Estabilidad",
        "desc": "El número magico Z=114 corresponde a Flerovio. Se predice una isla de estabilidad nuclear aumentada cerca de N=184.",
        "Z": 114, "N_range": "170,185",
    },
    {
        "name": "Uranio-235 (Z=92) : Fisión Nuclear",
        "desc": "U-235 es el isótopo fisionable del uranio. N=143 → núcleo con sección eficaz térmica de fisión ~584 barn.",
        "Z": 92, "N_range": "141,145",
    },
    {
        "name": "Bismuto-209 (Z=83) : Más pesado 'estable'",
        "desc": "Bi-209 es el núcleo estable más pesado conocido (t½ ~ 2×10¹⁹ años, mayor que la edad del universo).",
        "Z": 83, "N_range": "125,130",
    },
    {
        "name": "Elemento 119 (Z=119) : Más allá del periodo 7",
        "desc": "Ununennio, aún no sintetizado. Predicción teórica del primer elemento del periodo 8 (s-block, grupo 1).",
        "Z": 119, "N_range": "175,200",
    },
    {
        "name": "Plomo-208 (Z=82) : Núcleo mágico doble",
        "desc": "Pb-208 es doblemente mágico (Z=82, N=126), el núcleo más pesado con shell model completo.",
        "Z": 82, "N_range": "124,128",
    },
]

PRESETS_C = [
    {
        "name": "Combustion de etanol",
        "desc": "C2H5OH + 3O2 → 2CO2 + 3H2O : combustión completa del etanol, ΔG < 0 espontánea.",
        "smiles": "CCO.O=O",
    },
    {
        "name": "Sintesis de aspirin",
        "desc": "Acido salicilico + anhidrido acetico → aspirina + acido acetico. Esterificacion clasica.",
        "smiles": "OC(=O)c1ccccc1O.CC(=O)OC(C)=O",
    },
    {
        "name": "Reduccion de nitrogeno (Haber-Bosch)",
        "desc": "N2 + 3H2 → 2NH3 : sintesis de amoniaco con catalizador de hierro a 400°C, 200 atm.",
        "smiles": "N#N.[H][H]",
    },
    {
        "name": "Oxidacion de glucosa",
        "desc": "C6H12O6 + 6O2 → 6CO2 + 6H2O : respiracion celular aerobia, ΔG°' = -2870 kJ/mol.",
        "smiles": "OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O.O=O",
    },
    {
        "name": "Reaccion de Diels-Alder",
        "desc": "Butadieno + eteno → ciclohexeno. Cicloadicion [4+2] estereospecifica, clave en sintesis total.",
        "smiles": "C=CC=C.C=C",
    },
]

PRESETS_D = [
    {
        "name": "Xenon (Z=54) + Fluor : XeF2/XeF4/XeF6",
        "desc": "Los fluoruros de xenon fueron los primeros compuestos de gases nobles (1962). El Xe tiene pares solitarios accesibles.",
        "Z": 54, "smiles": "F",
    },
    {
        "name": "Radon (Z=86) + Fluor",
        "desc": "El radon reacciona espontaneamente con fluor para formar RnF2. Su radioactividad dificulta el estudio experimental.",
        "Z": 86, "smiles": "F",
    },
    {
        "name": "Oganesson (Z=118) + Fluor",
        "desc": "Og es el ultimo elemento de la tabla periodica (2002). DFT predice quimica del gas noble con caracter mas metalico.",
        "Z": 118, "smiles": "F",
    },
    {
        "name": "Elemento 122 (Z=122) + Agua",
        "desc": "Elemento supermasivo hipotetico. Predicciones relativistas sugieren caracter actinido extendido (5g-block).",
        "Z": 122, "smiles": "O",
    },
    {
        "name": "Krypton (Z=36) + Fluor : KrF2",
        "desc": "KrF2 es un oxidante potente usado en sintesis de compuestos de fluor. El enlace Kr-F es debil (bond order < 0.5).",
        "Z": 36, "smiles": "F",
    },
]

# ---------------------------------------------------------------------------
# MultiStructureVisualizer (unchanged logic, updated colors)
# ---------------------------------------------------------------------------

class MultiStructureVisualizer(tk.Toplevel):
    def __init__(self, master, structures_to_display: list, base_dir: str):
        super().__init__(master)
        self.title("Visor de Estructuras")
        self.geometry("800x700")
        self.configure(bg=theme.BG_ROOT)

        self.structures_data = structures_to_display
        self.base_dir = base_dir
        workdir = os.path.join(self.base_dir, "motor_computacional", "motor_workdir")
        os.makedirs(workdir, exist_ok=True)
        self.temp_dir = tempfile.mkdtemp(prefix="physdeck_vis_", dir=workdir)

        self._setup_ui()
        self.after(100, self._generate_all_views)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.transient(master)
        self.grab_set()

    def _setup_ui(self):
        style = ttk.Style(self)
        style.configure("TNotebook",        background=theme.BG_ROOT,  borderwidth=0)
        style.configure("TNotebook.Tab",    font=theme.FONT_SMALL,
                         padding=(14, 6),   background=theme.BG_CARD,  foreground=theme.FG_DIM)
        style.map("TNotebook.Tab",
                  background=[("selected", theme.ACCENT_MOTOR), ("active", theme.BG_CARD_HOV)],
                  foreground=[("selected", theme.BG_ROOT)])
        self.notebook = ttk.Notebook(self, style="TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

    def _generate_all_views(self):
        for label, data_string, data_format in self.structures_data:
            safe_label = re.sub(r"[^a-zA-Z0-9_-]", "_", label)
            img_path = os.path.join(self.temp_dir, f"view_{safe_label}.png")
            if self._create_structure_png(data_string, data_format, img_path, label=label):
                tab_frame = ttk.Frame(self.notebook, padding=5)
                self.notebook.add(tab_frame, text=label[:30])
                ImageViewer(tab_frame, img_path, enable_zoom_slider=True)
            else:
                messagebox.showerror("Error de Visualización",
                                     f"No se pudo generar la imagen para '{label}'.", parent=self)
        if not self.notebook.tabs():
            self.destroy()

    def _add_labels_to_image(self, image_path, atoms_obj, label_str):
        try:
            from PIL import Image, ImageDraw, ImageFont
            img = Image.open(image_path).convert("RGBA")
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
            except IOError:
                font = ImageFont.load_default()
            cx, cy = img.size[0] / 2, img.size[1] / 2
            ion_match = re.search(r"\[([A-Z][a-z]*)(\+\d+|\-\d+)\]", label_str)
            if len(atoms_obj) == 1:
                symbol = atoms_obj.get_chemical_symbols()[0]
                charge_str = ""
                if ion_match:
                    charge = ion_match.group(2)
                    charge_str = (charge.replace("+", "⁺").replace("-", "⁻")
                                  .replace("1", "¹").replace("2", "²")
                                  .replace("3", "³").replace("4", "⁴"))
                text = f"{symbol}{charge_str}"
                bbox = draw.textbbox((0, 0), text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text((cx - tw / 2, cy - th / 2), text, font=font, fill="white")
            img.save(image_path)
        except Exception as e:
            print(f"ADVERTENCIA: No se pudieron añadir etiquetas: {e}")

    def _create_structure_png(self, data_string, data_format, output_path, label, rotation="-75x,15y,10z"):
        if not visualization_available:
            return False
        if data_format == "atomic_schematic":
            try:
                parts = dict(p.split("=") for p in data_string.split(","))
                atom_visualizer.create_schematic_atom_image(int(parts["Z"]), int(parts["N"]), output_path)
                return True
            except Exception as e:
                print(f"ERROR diagrama atómico: {e}")
                return False
        if data_format == "nuclear_chart":
            try:
                import json as _json
                d = _json.loads(data_string)
                return atom_visualizer.create_binding_energy_chart(
                    d["Z"], d["N"], d["neutrons"], d["b_per_a"], output_path
                )
            except Exception as e:
                print(f"ERROR chart nuclear: {e}")
                return False
        data_ase = re.sub(r"\[([A-Z][a-z]*)(\+\d+|\-\d+)?\]", "Cm", data_string)
        suffix = ".xyz" if data_format == "xyz" else ".vasp"
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=suffix, dir=self.temp_dir) as tmp:
            tmp.write(data_ase)
            tmp_path = tmp.name
        try:
            atoms = ase.io.read(tmp_path, format=data_format)
            ase.io.write(output_path, atoms, format="png",
                         radii=0.8, rotation=rotation,
                         show_unit_cell=2 if data_format == "vasp" else 0, scale=150)
            self._add_labels_to_image(output_path, atoms, label)
            return True
        except Exception as e:
            print(f"ERROR PNG estructura: {e}")
            traceback.print_exc()
            return False
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def _on_close(self):
        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except Exception:
            pass
        self.destroy()


# ---------------------------------------------------------------------------
# MotorComputacionalGUI
# ---------------------------------------------------------------------------

class MotorComputacionalGUI(tk.Toplevel):

    def __init__(self, master=None, base_dir_path=None):
        super().__init__(master)
        self.master_root  = master
        self.base_dir     = base_dir_path
        self.title("Motor Quimico Computacional")
        self.configure(bg=theme.BG_ROOT)
        self.attributes("-fullscreen", True)

        self.result_queue               = queue.Queue()
        self.ga_progress_queue          = queue.Queue()
        self.log_queue                  = queue.Queue()
        self.current_calculation_thread = None
        self.last_visualizable_output   = None
        self._abort_requested           = False
        self._abort_event               = threading.Event()
        self._ga_gen_scores             = []

        self.VALID_PROPS_PER_MODE = {
            "lightweight_pi": ["density", "hardness", "cohesion_energy"],
            "ml_potential":   ["ml_energy", "density", "hardness", "logp"],
            "full_dft":       ["total_energy", "density", "hardness", "band_gap"],
        }

        self._setup_ttk_styles()
        self._setup_layout()
        self._create_module_views()
        self._show_view("welcome")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── TTK styles ────────────────────────────────────────────────────────────

    def _setup_ttk_styles(self):
        BG  = theme.BG_CARD
        BG2 = theme.BG_CARD_HOV
        FG  = theme.FG_PRIMARY
        AC  = theme.ACCENT_MOTOR
        INP = theme.BG_INPUT

        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure(".",              background=BG,  foreground=FG,
                    font=theme.FONT_BODY, borderwidth=0, focusthickness=0)
        s.configure("TFrame",         background=BG)
        s.configure("TLabel",         background=BG,  foreground=FG, padding=(4, 4))
        s.configure("Accent.TLabel",  background=BG,  foreground=AC,
                    font=theme.FONT_SECTION)
        s.configure("Dim.TLabel",     background=BG,  foreground=theme.FG_DIM,
                    font=theme.FONT_SMALL)
        s.configure("TLabelframe",    background=BG,  bordercolor=theme.BORDER_SUBTLE, relief=tk.SOLID)
        s.configure("TLabelframe.Label", background=BG, foreground=AC, font=theme.FONT_BODY)

        s.configure("TButton",        font=theme.FONT_BODY,  padding=(16, 10),
                    background=theme.BG_BUTTON, foreground=FG,
                    borderwidth=1, relief="flat")
        s.map("TButton",
              background=[("active", theme.BG_BUTTON_HOV)],
              foreground=[("active", AC)])
        s.configure("Run.TButton",    foreground=theme.FG_GREEN, background=theme.BG_BUTTON)
        s.map("Run.TButton",
              background=[("active", theme.BG_BUTTON_HOV)],
              foreground=[("active", "#86efac")])
        s.configure("Add.TButton",    foreground=theme.FG_ACCENT)
        s.configure("Remove.TButton", foreground=theme.FG_RED)

        s.configure("TEntry",         fieldbackground=INP, foreground="white",
                    insertbackground="white", font=theme.FONT_BODY, padding=8)
        s.configure("TCombobox",      fieldbackground=INP, foreground="white",
                    arrowcolor=AC, font=theme.FONT_BODY, padding=8)
        self.option_add("*TCombobox*Listbox.font",            theme.FONT_BODY)
        self.option_add("*TCombobox*Listbox.background",      INP)
        self.option_add("*TCombobox*Listbox.foreground",      "white")
        self.option_add("*TCombobox*Listbox.selectBackground", AC)
        self.option_add("*TCombobox*Listbox.selectForeground", theme.BG_ROOT)

        s.configure("TNotebook",      background=theme.BG_ROOT, borderwidth=0)
        s.configure("TNotebook.Tab",  font=theme.FONT_SMALL,    padding=(14, 6),
                    background=theme.BG_CARD, foreground=theme.FG_DIM)
        s.map("TNotebook.Tab",
              background=[("selected", AC), ("active", BG2)],
              foreground=[("selected", theme.BG_ROOT)])

        s.configure("Motor.Horizontal.TProgressbar",
                    troughcolor=theme.BG_ROOT, background=AC,
                    borderwidth=0, thickness=4)
        s.configure("TRadiobutton",   background=BG, foreground=FG)
        s.map("TRadiobutton",         background=[("active", BG)])

    # ── Layout ───────────────────────────────────────────────────────────────

    def _setup_layout(self):
        # Header
        hdr = tk.Frame(self, bg=theme.BG_CARD, pady=0)
        hdr.pack(fill="x")
        stripe = tk.Frame(hdr, bg=theme.ACCENT_MOTOR, width=5)
        stripe.pack(side="left", fill="y")
        tk.Label(hdr, text="Motor Quimico Computacional",
                 font=theme.FONT_SECTION, fg=theme.ACCENT_MOTOR,
                 bg=theme.BG_CARD, padx=16, pady=10).pack(side="left")
        tk.Button(hdr, text="← Volver", font=theme.FONT_SMALL,
                  fg=theme.FG_RED, bg=theme.BG_CARD,
                  activebackground="#1a0808", activeforeground=theme.FG_RED,
                  relief="flat", bd=0, padx=16, pady=8, cursor="hand2",
                  command=self._on_close).pack(side="right", padx=8)
        tk.Frame(self, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")

        # Main pane: controls (top) | results (bottom)
        pane = tk.PanedWindow(self, orient=tk.VERTICAL,
                              sashrelief=tk.FLAT, sashwidth=8,
                              bg=theme.BG_ROOT)
        pane.pack(fill="both", expand=True)

        # ── Controls pane ────────────────────────────────────────────────────
        ctrl = ttk.Frame(pane, padding=12)
        # Module selector + save/load config row
        sel_row = ttk.Frame(ctrl)
        sel_row.pack(fill="x", pady=(0, 10))
        ttk.Label(sel_row, text="Modulo:", style="Accent.TLabel").pack(side="left", padx=(0, 10))
        self.module_var = tk.StringVar()
        self._module_box = ttk.Combobox(
            sel_row, textvariable=self.module_var,
            values=["A: Diseno Inverso de Materiales",
                    "B: Prediccion de Estabilidad Nuclear",
                    "C: Prediccion de Reacciones Quimicas",
                    "D: Quimica Exotica y Superheavy"],
            state="readonly", font=theme.FONT_BODY,
        )
        self._module_box.pack(side="left", fill="x", expand=True)
        self._module_box.bind("<<ComboboxSelected>>", self._on_module_selected)
        ttk.Button(sel_row, text="Guardar", style="Add.TButton",
                   command=self._save_config).pack(side="left", padx=(8, 2), ipady=3)
        ttk.Button(sel_row, text="Cargar", style="TButton",
                   command=self._load_config).pack(side="left", padx=2, ipady=3)
        # Scrollable module view container
        scroll_wrap = ttk.Frame(ctrl)
        scroll_wrap.pack(fill="both", expand=True)
        mv_canvas = tk.Canvas(scroll_wrap, bg=theme.BG_CARD, highlightthickness=0)
        mv_sb = ttk.Scrollbar(scroll_wrap, orient="vertical", command=mv_canvas.yview)
        mv_canvas.configure(yscrollcommand=mv_sb.set)
        mv_sb.pack(side="right", fill="y")
        mv_canvas.pack(side="left", fill="both", expand=True)
        self.module_view_container = ttk.Frame(mv_canvas)
        _mv_wid = mv_canvas.create_window((0, 0), window=self.module_view_container, anchor="nw")
        def _mv_resize(e):
            mv_canvas.configure(scrollregion=mv_canvas.bbox("all"))
        def _mv_canvas_resize(e):
            mv_canvas.itemconfig(_mv_wid, width=e.width)
        self.module_view_container.bind("<Configure>", _mv_resize)
        mv_canvas.bind("<Configure>", _mv_canvas_resize)
        def _mv_scroll(e):
            if e.num == 5 or e.delta < 0: mv_canvas.yview_scroll(1, "units")
            elif e.num == 4 or e.delta > 0: mv_canvas.yview_scroll(-1, "units")
        mv_canvas.bind("<MouseWheel>", _mv_scroll)
        mv_canvas.bind("<Button-4>", _mv_scroll)
        mv_canvas.bind("<Button-5>", _mv_scroll)
        pane.add(ctrl, minsize=400)

        # ── Results pane ──────────────────────────────────────────────────────
        res = ttk.Frame(pane, padding=(10, 5, 10, 10))

        # Action buttons + progress
        act = ttk.Frame(res)
        act.pack(fill="x", pady=(0, 4))
        self.run_button = ttk.Button(act, text="Ejecutar Calculo",
                                     command=self._run_calculation, style="Run.TButton")
        self.run_button.pack(side="left", fill="x", expand=True, ipady=4)
        self.abort_button = ttk.Button(act, text="Abortar",
                                       command=self._abort_calculation, style="Remove.TButton")
        # hidden until a calculation is running
        self.visualize_button = ttk.Button(act, text="Visualizar Estructura",
                                           command=self._show_structure_visualization,
                                           state="disabled")
        self.visualize_button.pack(side="left", padx=(8, 0), ipady=4)

        # Progress bar
        self._progress = ttk.Progressbar(res, style="Motor.Horizontal.TProgressbar",
                                         orient="horizontal", mode="indeterminate",
                                         length=300)
        self._progress.pack(fill="x", pady=(0, 2))

        # Status label
        self.status_label = ttk.Label(res, text="Listo.", style="Dim.TLabel")
        self.status_label.pack(fill="x", pady=(0, 4))

        # Results notebook
        self.results_notebook = ttk.Notebook(res)
        self.results_notebook.pack(fill="both", expand=True)

        interp_frame    = ttk.Frame(self.results_notebook)
        raw_data_frame  = ttk.Frame(self.results_notebook)
        conv_frame      = ttk.Frame(self.results_notebook)
        log_frame       = ttk.Frame(self.results_notebook)
        self.results_notebook.add(interp_frame,   text="Interpretacion")
        self.results_notebook.add(raw_data_frame,  text="Datos Brutos")
        self.results_notebook.add(conv_frame,      text="Convergencia GA")
        self.results_notebook.add(log_frame,       text="Registro")

        self.interp_text = tk.Text(interp_frame, wrap="word",
                                   bg=theme.BG_ROOT, fg=theme.FG_PRIMARY,
                                   font=theme.FONT_BODY, relief=tk.FLAT,
                                   padx=12, pady=10)
        self.interp_text.pack(fill="both", expand=True)

        self.raw_data_text = tk.Text(raw_data_frame, wrap="none",
                                     bg=theme.BG_ROOT, fg=theme.FG_PRIMARY,
                                     font=theme.FONT_MONO, relief=tk.FLAT,
                                     padx=12, pady=10)
        self.raw_data_text.pack(fill="both", expand=True)

        # Log terminal (tab "Registro")
        _log_wrap = tk.Frame(log_frame, bg="#060610")
        _log_wrap.pack(fill="both", expand=True)
        _log_sb = tk.Scrollbar(_log_wrap, bg=theme.BG_CARD, troughcolor="#060610",
                               width=10, relief="flat")
        _log_sb.pack(side="right", fill="y")
        self.log_text = tk.Text(
            _log_wrap, wrap="word", bg="#060610", fg="#a3e635",
            font=("Courier", 10), padx=12, pady=10,
            yscrollcommand=_log_sb.set, relief="flat", state="disabled",
        )
        self.log_text.pack(fill="both", expand=True)
        _log_sb.config(command=self.log_text.yview)
        self.log_text.tag_configure("err", foreground="#f87171")

        # Convergence chart (matplotlib embedded, only when available)
        self._conv_canvas_widget = None
        self._conv_fig = None
        self._conv_ax = None
        if matplotlib_available:
            self._conv_fig = Figure(figsize=(5, 3), dpi=90,
                                    facecolor=theme.BG_ROOT)
            self._conv_ax = self._conv_fig.add_subplot(111)
            self._conv_ax.set_facecolor(theme.BG_CARD)
            self._conv_ax.tick_params(colors=theme.FG_DIM, labelsize=8)
            for spine in self._conv_ax.spines.values():
                spine.set_edgecolor(theme.BORDER_SUBTLE)
            self._conv_ax.set_xlabel("Generación", color=theme.FG_DIM, fontsize=9)
            self._conv_ax.set_ylabel("Mejor Fitness", color=theme.FG_DIM, fontsize=9)
            self._conv_ax.set_title("Convergencia del Algoritmo Genético",
                                    color=theme.ACCENT_MOTOR, fontsize=10)
            self._conv_fig.tight_layout(pad=1.5)
            self._conv_canvas_widget = FigureCanvasTkAgg(self._conv_fig, master=conv_frame)
            self._conv_canvas_widget.get_tk_widget().pack(fill="both", expand=True)
        else:
            tk.Label(conv_frame,
                     text="matplotlib no disponible.\nInstala matplotlib para ver la gráfica de convergencia.",
                     fg=theme.FG_DIM, bg=theme.BG_ROOT,
                     font=theme.FONT_SMALL, justify="center").pack(expand=True)

        pane.add(res, minsize=280)

    # ── Module views ─────────────────────────────────────────────────────────

    def _create_module_views(self):
        self.module_views = {}

        # Welcome
        wf = ttk.Frame(self.module_view_container)
        ttk.Label(wf, text="Motor Quimico Computacional",
                  style="Accent.TLabel").pack(pady=(30, 8))
        desc = (
            "Diseño inverso de materiales con algoritmos geneticos y CHGNet/DFT.\n"
            "Prediccion de estabilidad nuclear, reacciones quimicas y compuestos exoticos.\n\n"
            "Seleccione un modulo en el menu de arriba para comenzar."
        )
        ttk.Label(wf, text=desc, style="Dim.TLabel",
                  wraplength=550, justify="center").pack()
        self.module_views["welcome"] = wf

        self.module_views["A"] = self._create_module_A_view(self.module_view_container)
        self.module_views["B"] = self._create_module_B_view(self.module_view_container)
        self.module_views["C"] = self._create_module_C_view(self.module_view_container)
        self.module_views["D"] = self._create_module_D_view(self.module_view_container)

        for v in self.module_views.values():
            v.pack_forget()

    def _show_view(self, key):
        for k, v in self.module_views.items():
            if k == key:
                v.pack(fill="both", expand=True)
            else:
                v.pack_forget()

    def _on_module_selected(self, event=None):
        self.interp_text.delete("1.0", tk.END)
        self.raw_data_text.delete("1.0", tk.END)
        self.visualize_button.config(state="disabled")
        self.last_visualizable_output = None
        sel = self.module_var.get()
        if   "A:" in sel: self._show_view("A")
        elif "B:" in sel: self._show_view("B")
        elif "C:" in sel: self._show_view("C")
        elif "D:" in sel: self._show_view("D")
        else:             self._show_view("welcome")

    # ── Preset helpers ────────────────────────────────────────────────────────

    def _preset_panel(self, parent, presets, load_fn):
        """Scrollable preset card list at the top of a module view."""
        outer = ttk.Frame(parent)

        ttk.Label(outer, text="PRESETS DE EJEMPLO",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(4, 2))

        canvas = tk.Canvas(outer, bg=theme.BG_ROOT, highlightthickness=0, height=160)
        canvas.pack(fill="x")

        row = tk.Frame(canvas, bg=theme.BG_ROOT)
        canvas.create_window((0, 0), window=row, anchor="nw")

        def _resize(e):
            h = row.winfo_reqheight()
            if h > 10:
                canvas.config(height=h, scrollregion=canvas.bbox("all"))
            else:
                canvas.config(scrollregion=canvas.bbox("all"))
        row.bind("<Configure>", _resize)

        # Horizontal scroll via mousewheel (no visible scrollbar)
        def _hscroll(e):
            if e.num == 5 or e.delta < 0: canvas.xview_scroll(1, "units")
            elif e.num == 4 or e.delta > 0: canvas.xview_scroll(-1, "units")
        canvas.bind("<Shift-MouseWheel>", _hscroll)
        canvas.bind("<Shift-Button-4>", _hscroll)
        canvas.bind("<Shift-Button-5>", _hscroll)

        for p in presets:
            card = tk.Frame(row, bg=theme.BG_CARD, padx=10, pady=8,
                            relief="flat", bd=0, cursor="hand2")
            card.pack(side="left", padx=4, pady=2)

            tk.Label(card, text=p["name"], font=theme.FONT_SMALL,
                     fg=theme.ACCENT_MOTOR, bg=theme.BG_CARD,
                     wraplength=190, justify="left").pack(anchor="w")
            tk.Label(card, text=p["desc"],
                     font=theme.FONT_TINY, fg=theme.FG_DIM,
                     bg=theme.BG_CARD, wraplength=190, justify="left").pack(anchor="w", pady=(2, 4))
            tk.Button(card, text="Cargar", font=theme.FONT_TINY,
                      fg=theme.BG_ROOT, bg=theme.ACCENT_MOTOR,
                      activebackground=theme.FG_AMBER, activeforeground=theme.BG_ROOT,
                      relief="flat", bd=0, padx=8, pady=3, cursor="hand2",
                      command=lambda _p=p: load_fn(_p)).pack(anchor="w")

            def _enter(e, c=card):
                for w in c.winfo_children():
                    try: w.config(bg=theme.BG_CARD_HOV)
                    except tk.TclError: pass
                c.config(bg=theme.BG_CARD_HOV)
            def _leave(e, c=card):
                for w in c.winfo_children():
                    try: w.config(bg=theme.BG_CARD)
                    except tk.TclError: pass
                c.config(bg=theme.BG_CARD)
            for w in [card] + card.winfo_children():
                w.bind("<Enter>", _enter, add="+")
                w.bind("<Leave>", _leave, add="+")

        tk.Frame(outer, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x", pady=4)
        return outer

    # ── Module A ─────────────────────────────────────────────────────────────

    def _create_module_A_view(self, parent):
        frame = ttk.Frame(parent)

        ttk.Label(frame, text="Diseno Inverso de Materiales", style="Accent.TLabel").pack(anchor="w", pady=(6, 2))
        ttk.Label(frame,
                  text="Dado un conjunto de elementos quimicos, el motor usa un algoritmo genetico para encontrar "
                       "combinaciones estequiometricas que maximicen/minimicen propiedades objetivo. "
                       "Modo ML usa CHGNet (potencial neuronal entrenado en datos DFT); modo DFT usa Quantum ESPRESSO.",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4)

        preset_panel = self._preset_panel(frame, PRESETS_A, self._load_preset_A)
        preset_panel.pack(fill="x", pady=4)

        ttk.Label(frame, text="Paso 1: Elementos base (separados por coma):",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(6, 0))
        self.module_A_elements_var = tk.StringVar(value="Si, O")
        ttk.Entry(frame, textvariable=self.module_A_elements_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame, text="Paso 2: Propiedades objetivo:",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(6, 0))
        self.module_A_props_frame = ttk.Frame(frame)
        self.module_A_props_frame.pack(fill="x")
        self.module_A_prop_widgets = []
        ttk.Button(frame, text="+ Anadir Propiedad",
                   command=self._add_property_row, style="Add.TButton").pack(pady=6, fill="x")
        self._add_property_row()

        lf = ttk.LabelFrame(frame, text="Paso 3: Modo de Calculo", padding=8)
        lf.pack(fill="x", pady=(8, 4))
        self.module_A_computation_mode_var = tk.StringVar(value=DEFAULT_COMPUTATION_MODE)
        ttk.Radiobutton(lf, text="Rapido  (normalizacion simple)",
                        value="lightweight_pi", variable=self.module_A_computation_mode_var).pack(anchor="w", pady=2)
        rb_ml = ttk.Radiobutton(lf, text="Equilibrado  (CHGNet : RECOMENDADO)",
                                value="ml_potential", variable=self.module_A_computation_mode_var)
        rb_ml.pack(anchor="w", pady=2)
        if not ml_relaxer_available:
            rb_ml.config(state="disabled")
        ttk.Radiobutton(lf, text="Preciso  (DFT con Quantum ESPRESSO)",
                        value="full_dft", variable=self.module_A_computation_mode_var).pack(anchor="w", pady=2)
        help_txt = ("Rapido: sin relajacion estructural : velocidad maxima.\n"
                    "Equilibrado: relajacion con CHGNet, precision buena en ~segundos.\n"
                    "Preciso: calculo DFT completo, requiere QE instalado, puede tardar horas.")
        if not ml_relaxer_available:
            help_txt += "\n(ML deshabilitado: error al importar CHGNet/pymatgen)"
        ttk.Label(lf, text=help_txt, style="Dim.TLabel",
                  wraplength=520, justify="left").pack(anchor="w", pady=(4, 0))
        return frame

    def _load_preset_A(self, p):
        self.module_A_elements_var.set(p["elements"])
        # Clear existing property rows
        for item in list(self.module_A_prop_widgets):
            item["frame"].destroy()
        self.module_A_prop_widgets.clear()
        # Add preset rows
        for prop_def in p["props"]:
            self._add_property_row(
                prop=prop_def["prop"],
                target=prop_def["target"],
                weight=prop_def["weight"],
            )
        self.module_A_computation_mode_var.set(p["mode"])

    def _add_property_row(self, prop="ml_energy", target="min", weight=1.0):
        row = ttk.Frame(self.module_A_props_frame)
        row.pack(fill="x", pady=3, expand=True)
        available = ["ml_energy", "cohesion_energy", "density", "hardness", "logp", "band_gap"]
        pv = tk.StringVar(value=prop)
        ttk.Combobox(row, textvariable=pv, values=available,
                     state="readonly", width=14, font=theme.FONT_BODY).pack(side="left", padx=2, expand=True, fill="x")
        tv = tk.StringVar(value=target)
        ttk.Combobox(row, textvariable=tv, values=["min", "max"],
                     state="readonly", width=7, font=theme.FONT_BODY).pack(side="left", padx=2)
        ttk.Label(row, text="Peso:").pack(side="left", padx=(8, 0))
        wv = tk.DoubleVar(value=weight)
        ttk.Entry(row, textvariable=wv, width=5, font=theme.FONT_BODY).pack(side="left", padx=2)
        ttk.Button(row, text="X", width=3,
                   command=lambda r=row: self._remove_property_row(r),
                   style="Remove.TButton").pack(side="left", padx=4)
        self.module_A_prop_widgets.append({"frame": row, "prop": pv, "target": tv, "weight": wv})

    def _remove_property_row(self, frame):
        frame.destroy()
        self.module_A_prop_widgets = [d for d in self.module_A_prop_widgets if d["frame"] != frame]

    # ── Module B ─────────────────────────────────────────────────────────────

    def _create_module_B_view(self, parent):
        frame = ttk.Frame(parent)

        ttk.Label(frame, text="Prediccion de Estabilidad Nuclear", style="Accent.TLabel").pack(anchor="w", pady=(6, 2))
        ttk.Label(frame,
                  text="Dado Z (protones) y un rango de N (neutrones), predice cuales isótopos son estables "
                       "usando modelos de gotas liquidas (Bethe-Weizsacker) y efectos de capas (shell model). "
                       "Calcula energia de ligadura, modo de desintegracion y vida media estimada.",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4)

        self._preset_panel(frame, PRESETS_B, self._load_preset_B).pack(fill="x", pady=4)

        ttk.Label(frame, text="Numero de Protones Z:", style="Dim.TLabel").pack(anchor="w", padx=4, pady=(8, 0))
        self.module_B_protons_var = tk.IntVar(value=114)
        ttk.Entry(frame, textvariable=self.module_B_protons_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame, text="Rango de Neutrones (ej: 170,185  : dejar vacio para auto):",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(8, 0))
        self.module_B_neutrons_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.module_B_neutrons_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame,
                  text="Numeros magicos de protones: 2, 8, 20, 28, 50, 82, 114\n"
                       "Numeros magicos de neutrones: 2, 8, 20, 28, 50, 82, 126, 184\n"
                       "Los doblemente magicos (Z y N ambos magicos) presentan maxima estabilidad.",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4, pady=(4, 0))
        return frame

    def _load_preset_B(self, p):
        self.module_B_protons_var.set(p["Z"])
        self.module_B_neutrons_var.set(p.get("N_range", ""))

    # ── Module C ─────────────────────────────────────────────────────────────

    def _create_module_C_view(self, parent):
        frame = ttk.Frame(parent)

        ttk.Label(frame, text="Prediccion de Reacciones Quimicas", style="Accent.TLabel").pack(anchor="w", pady=(6, 2))
        ttk.Label(frame,
                  text="Recibe reactivos en formato SMILES separados por '.'. Predice los productos usando "
                       "plantillas de reaccion (RDKit/ASKCOS) y calcula DeltaG de Gibbs con datos termodinamicos "
                       "del NIST. Muestra la reaccion balanceada y su viabilidad.",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4)

        self._preset_panel(frame, PRESETS_C, self._load_preset_C).pack(fill="x", pady=4)

        ttk.Label(frame, text="Reactivos (SMILES, separar multiples con '.'):",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(8, 0))
        self.module_C_reactants_var = tk.StringVar(value="CCO.O=O")
        ttk.Entry(frame, textvariable=self.module_C_reactants_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame,
                  text="Ejemplos SMILES: agua=O  etanol=CCO  glucosa=OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O\n"
                       "CO2=O=C=O   NH3=N   H2=([H][H])   HCl=[H]Cl   benceno=c1ccccc1",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4, pady=(4, 0))
        return frame

    def _load_preset_C(self, p):
        self.module_C_reactants_var.set(p["smiles"])

    # ── Module D ─────────────────────────────────────────────────────────────

    def _create_module_D_view(self, parent):
        frame = ttk.Frame(parent)

        ttk.Label(frame, text="Quimica Exotica y Elementos Superheavy", style="Accent.TLabel").pack(anchor="w", pady=(6, 2))
        ttk.Label(frame,
                  text="Predice la quimica de elementos con Z > 54 (gases nobles) o Z > 103 (transactinidos). "
                       "Incluye correcciones relativistas al radio atomico y a la electronegatividad de Pauling. "
                       "Modela la formacion de enlaces con halogenos u otros reactivos.",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4)

        self._preset_panel(frame, PRESETS_D, self._load_preset_D).pack(fill="x", pady=4)

        ttk.Label(frame, text="Numero de Protones Z del elemento exotico:",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(8, 0))
        self.module_D_protons_var = tk.IntVar(value=54)
        ttk.Entry(frame, textvariable=self.module_D_protons_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame, text="Hacer reaccionar con (SMILES):",
                  style="Dim.TLabel").pack(anchor="w", padx=4, pady=(8, 0))
        self.module_D_reactants_var = tk.StringVar(value="F")
        ttk.Entry(frame, textvariable=self.module_D_reactants_var).pack(fill="x", pady=4, ipady=5)

        ttk.Label(frame,
                  text="Gases nobles con quimica conocida: He(2), Ne(10), Ar(18), Kr(36), Xe(54), Rn(86), Og(118)\n"
                       "Transactinidos sintetizados: Rf(104)..Og(118). Elementos hipoteticos: Z=119..172",
                  style="Dim.TLabel", wraplength=600, justify="left").pack(anchor="w", padx=4, pady=(4, 0))
        return frame

    def _load_preset_D(self, p):
        self.module_D_protons_var.set(p["Z"])
        self.module_D_reactants_var.set(p["smiles"])

    # ── Calculation ───────────────────────────────────────────────────────────

    def _run_calculation(self):
        if self.current_calculation_thread and self.current_calculation_thread.is_alive():
            messagebox.showwarning("Calculo en Progreso", "Espere a que termine el calculo actual.", parent=self)
            return
        sel = self.module_var.get()
        if not sel:
            messagebox.showerror("Error", "Seleccione un modulo primero.", parent=self)
            return

        target_fn, args = None, []
        try:
            if "A:" in sel:
                specs = {
                    "elements": [e.strip().capitalize() for e in self.module_A_elements_var.get().split(",")],
                    "properties": {},
                }
                if not specs["elements"] or "" in specs["elements"]:
                    raise ValueError("Especifique al menos un elemento.")
                selected_props = []
                for item in self.module_A_prop_widgets:
                    pname = item["prop"].get()
                    specs["properties"][pname] = {"target": item["target"].get(), "weight": item["weight"].get()}
                    selected_props.append(pname)
                if not specs["properties"]:
                    raise ValueError("Anada al menos una propiedad objetivo.")
                mode = self.module_A_computation_mode_var.get()
                valid = self.VALID_PROPS_PER_MODE.get(mode, [])
                for p in selected_props:
                    if p not in valid:
                        messagebox.showerror(
                            "Conflicto de Configuracion",
                            f"Propiedad '{p}' no compatible con modo '{mode}'.\n"
                            f"Propiedades validas: {', '.join(valid)}",
                            parent=self,
                        )
                        return
                target_fn, args = module_A_inverse_design.run, [specs, mode, self._ga_progress_callback, self._abort_event]

            elif "B:" in sel:
                z = self.module_B_protons_var.get()
                n_str = self.module_B_neutrons_var.get().strip()
                n_min, n_max = None, None
                if n_str:
                    n_min, n_max = [int(x.strip()) for x in n_str.split(",")]
                target_fn, args = module_B_nuclear.run, [z, n_min, n_max]

            elif "C:" in sel:
                reactants = [r.strip() for r in self.module_C_reactants_var.get().split(".")]
                if not reactants or "" in reactants:
                    raise ValueError("Especifique los reactivos.")
                target_fn, args = module_C_reactions.run, [reactants, None]

            elif "D:" in sel:
                z = self.module_D_protons_var.get()
                reactants = [r.strip() for r in self.module_D_reactants_var.get().split(".")]
                if not reactants or "" in reactants:
                    raise ValueError("Especifique al menos un reactivo.")
                target_fn, args = module_D_exotic_chem.run, [z, reactants]

        except Exception as e:
            messagebox.showerror("Error de Entrada", f"Datos invalidos:\n{e}", parent=self)
            return

        if target_fn:
            self.visualize_button.config(state="disabled")
            self.interp_text.delete("1.0", tk.END)
            self.raw_data_text.delete("1.0", tk.END)
            self.interp_text.insert("1.0",
                f"Ejecutando calculo para '{sel}'...\n\nEsto puede tardar unos momentos.")
            # Clear log and select appropriate tab
            self.log_text.config(state="normal")
            self.log_text.delete("1.0", tk.END)
            self.log_text.config(state="disabled")
            if "A:" in sel:
                self.results_notebook.select(3)  # Registro tab
            else:
                self.results_notebook.select(0)
            self.status_label.config(text="Calculando...")
            self.run_button.config(state="disabled")
            self._abort_requested = False
            self._abort_event.clear()
            self.abort_button.pack(side="left", padx=(8, 0), ipady=4)
            # Reset GA convergence data
            self._ga_gen_scores.clear()
            while not self.ga_progress_queue.empty():
                try: self.ga_progress_queue.get_nowait()
                except queue.Empty: break
            while not self.log_queue.empty():
                try: self.log_queue.get_nowait()
                except queue.Empty: break
            self._update_conv_chart()
            # Progress bar: determinate for module A (uses gen/total_gens), indeterminate for B/C/D
            if "A:" in sel:
                self._progress.config(mode="determinate", value=0)
            else:
                self._progress.config(mode="indeterminate")
                self._progress.start(10)

            self.current_calculation_thread = threading.Thread(
                target=self._calculation_worker, args=(target_fn, args), daemon=True
            )
            self.current_calculation_thread.start()
            self._check_result_queue()
            self.after(100, self._poll_log_queue)
            if "A:" in sel:
                self.after(400, self._poll_ga_progress)

    def _ga_progress_callback(self, gen, total_gens, best_score):
        self.ga_progress_queue.put((gen, total_gens, best_score))

    def _calculation_worker(self, fn, args):
        import sys as _sys

        class _Tee:
            def __init__(self, real, q):
                self._real = real
                self._q = q
            def write(self, s):
                self._real.write(s)
                if s:
                    self._q.put(s)
            def flush(self):
                self._real.flush()

        _real = _sys.stdout
        _sys.stdout = _Tee(_real, self.log_queue)
        try:
            self.result_queue.put(fn(*args))
        except Exception as e:
            self.result_queue.put(e)
        finally:
            _sys.stdout = _real

    def _abort_calculation(self):
        self._abort_requested = True
        self._abort_event.set()
        self._progress.stop()
        self._progress.config(mode="determinate", value=0)
        self.abort_button.pack_forget()
        self.run_button.config(state="normal")
        self.status_label.config(text="Calculo abortado.")
        self.interp_text.delete("1.0", tk.END)
        self.interp_text.insert("1.0", "Calculo abortado por el usuario.")

    def _update_conv_chart(self):
        if not matplotlib_available or self._conv_ax is None:
            return
        self._conv_ax.cla()
        self._conv_ax.set_facecolor(theme.BG_CARD)
        self._conv_ax.tick_params(colors=theme.FG_DIM, labelsize=8)
        for spine in self._conv_ax.spines.values():
            spine.set_edgecolor(theme.BORDER_SUBTLE)
        self._conv_ax.set_xlabel("Generación", color=theme.FG_DIM, fontsize=9)
        self._conv_ax.set_ylabel("Mejor Fitness", color=theme.FG_DIM, fontsize=9)
        self._conv_ax.set_title("Convergencia del Algoritmo Genético",
                                color=theme.ACCENT_MOTOR, fontsize=10)
        if self._ga_gen_scores:
            gens   = [s[0] for s in self._ga_gen_scores]
            scores = [s[1] for s in self._ga_gen_scores]
            self._conv_ax.plot(gens, scores, color=theme.ACCENT_MOTOR,
                               linewidth=1.8, marker="o", markersize=4)
            self._conv_ax.fill_between(gens, scores,
                                       alpha=0.15, color=theme.ACCENT_MOTOR)
        else:
            self._conv_ax.text(0.5, 0.5, "Sin datos aún",
                               ha="center", va="center",
                               color=theme.FG_DIM, fontsize=10,
                               transform=self._conv_ax.transAxes)
        self._conv_fig.tight_layout(pad=1.5)
        self._conv_canvas_widget.draw_idle()

    def _poll_log_queue(self):
        def _drain(limit=80):
            msgs = []
            for _ in range(limit):
                try:
                    msgs.append(self.log_queue.get_nowait())
                except queue.Empty:
                    break
            if msgs:
                try:
                    self.log_text.config(state="normal")
                    self.log_text.insert("end", "".join(msgs))
                    self.log_text.see("end")
                    self.log_text.config(state="disabled")
                except tk.TclError:
                    pass

        try:
            _drain()
        except tk.TclError:
            return
        if self.current_calculation_thread and self.current_calculation_thread.is_alive():
            self.after(100, self._poll_log_queue)
        else:
            _drain(limit=0xFFFF)  # flush all remaining

    def _poll_ga_progress(self):
        updated = False
        try:
            while True:
                gen, total_gens, best_score = self.ga_progress_queue.get_nowait()
                self._ga_gen_scores.append((gen, best_score))
                self.status_label.config(
                    text=f"Generación {gen}/{total_gens} : mejor fitness: {best_score:.4f}")
                self._progress["value"] = gen / total_gens * 100
                updated = True
        except queue.Empty:
            pass
        if updated:
            self._update_conv_chart()
        if self.current_calculation_thread and self.current_calculation_thread.is_alive():
            self.after(400, self._poll_ga_progress)

    def _check_result_queue(self):
        try:
            result = self.result_queue.get_nowait()
            self._progress.stop()
            self.abort_button.pack_forget()

            if self._abort_requested:
                return

            self._progress.config(mode="determinate", value=100)
            if isinstance(result, Exception):
                messagebox.showerror("Error en el Calculo",
                                     f"El calculo fallo:\n{result}", parent=self)
                self.interp_text.insert(tk.END,
                                        f"\n\n--- ERROR ---\n{traceback.format_exc()}")
                self._progress.config(value=0)
            else:
                self._display_results(result)
            self.status_label.config(text="Listo.")
            self.run_button.config(state="normal")
        except queue.Empty:
            self.after(100, self._check_result_queue)

    def _display_results(self, result_data):
        self.interp_text.delete("1.0", tk.END)
        self.raw_data_text.delete("1.0", tk.END)
        self.last_visualizable_output = None
        self.visualize_button.config(state="disabled")

        if result_data is None:
            self.interp_text.insert("1.0", "El modulo no devolvio resultados.")
            return

        interp = result_data.pop("interpretation", "Sin interpretacion.")
        self.interp_text.insert("1.0", interp)

        if "visualizable_data" in result_data:
            self.last_visualizable_output = result_data.pop("visualizable_data")
            if visualization_available:
                self.visualize_button.config(state="normal")

        if "best_structure_poscar" in result_data:
            self.last_visualizable_output = {
                "type": "crystal",
                "label": result_data.get("best_candidate_label", "Estructura"),
                "data": result_data["best_structure_poscar"],
            }
            if visualization_available:
                self.visualize_button.config(state="normal")

        raw = ""
        for key, val in result_data.items():
            raw += f"--- {key.replace('_', ' ').upper()} ---\n"
            if isinstance(val, dict):
                for sk, sv in val.items():
                    raw += f"  {sk}: {sv}\n"
            else:
                raw += f"{val}\n"
            raw += "\n"
        self.raw_data_text.insert("1.0", raw)
        self.results_notebook.select(0)

    def _show_structure_visualization(self):
        if not self.last_visualizable_output:
            messagebox.showinfo("Info", "No hay datos visualizables.", parent=self)
            return

        output_type = self.last_visualizable_output.get("type")
        structures = []

        if output_type == "crystal":
            label    = self.last_visualizable_output.get("label", "Cristal")
            poscar   = self.last_visualizable_output.get("data")
            if poscar:
                structures.append((label, poscar, "vasp"))

        elif output_type == "atomic_schematic":
            Z = self.last_visualizable_output.get("Z")
            N = self.last_visualizable_output.get("N")
            if Z is not None and N is not None:
                structures.append((f"Diagrama Z={Z}", f"Z={Z},N={N}", "atomic_schematic"))

        elif output_type == "nuclear_chart":
            import json as _json
            Z   = self.last_visualizable_output.get("Z")
            N   = self.last_visualizable_output.get("N")
            sym = self.last_visualizable_output.get("symbol", f"Z={Z}")
            if Z is not None and N is not None:
                chart_payload = _json.dumps({
                    "Z": Z, "N": N,
                    "neutrons": self.last_visualizable_output.get("neutrons", []),
                    "b_per_a":  self.last_visualizable_output.get("b_per_a",  []),
                })
                structures.append((f"Curva B/A : {sym}", chart_payload, "nuclear_chart"))
                structures.append((f"Diagrama atómico {sym}-{Z+N}", f"Z={Z},N={N}", "atomic_schematic"))

        elif output_type in ("reaction", "exotic_chemistry_result"):
            if output_type == "exotic_chemistry_result":
                import json as _json
                ad = self.last_visualizable_output.get("atom_schematic", {})
                Z, N = ad.get("Z"), ad.get("N")
                if Z is not None and N is not None:
                    structures.append((f"Diagrama Z={Z}", f"Z={Z},N={N}", "atomic_schematic"))

                ncd    = self.last_visualizable_output.get("nuclear_chart_data", {})
                nc_Z   = ncd.get("Z")
                nc_N   = ncd.get("N")
                nc_sym = ncd.get("symbol", f"Z={nc_Z}")
                if nc_Z is not None and nc_N is not None:
                    chart_payload = _json.dumps({
                        "Z": nc_Z, "N": nc_N,
                        "neutrons": ncd.get("neutrons", []),
                        "b_per_a":  ncd.get("b_per_a",  []),
                    })
                    structures.append((f"Curva B/A : {nc_sym}", chart_payload, "nuclear_chart"))

            rd = (self.last_visualizable_output
                  if output_type == "reaction"
                  else self.last_visualizable_output.get("reaction_molecules", {}))
            all_smi = rd.get("reactants_smiles", []) + rd.get("products_smiles", [])
            counts  = Counter(all_smi)

            for smi, cnt in counts.items():
                is_r  = smi in rd.get("reactants_smiles", [])
                lbl   = ("Reactivo" if is_r else "Producto")
                lbl  += f": {cnt} x {smi}" if cnt > 1 else f": {smi}"
                xyz   = None
                m     = re.match(r"\[([A-Z][a-z]*)(\+\d+|\-\d+)?\]", smi)
                if m and not Chem.MolFromSmiles(smi):
                    xyz = f"1\n{lbl}\nCm 0.0 0.0 0.0"
                else:
                    mol = Molecule(label=lbl, smiles=smi)
                    xyz = mol.to_xyz_string()
                if xyz:
                    structures.append((lbl, xyz, "xyz"))

        if not structures:
            messagebox.showwarning("Error", "No se pudieron generar estructuras.", parent=self)
            return
        MultiStructureVisualizer(self, structures, self.base_dir)

    # ── Config save / load ────────────────────────────────────────────────────

    def _config_dir(self):
        d = os.path.join(self.base_dir, "motor_computacional", "motor_workdir", "user_presets")
        os.makedirs(d, exist_ok=True)
        return d

    def _read_current_config(self):
        """Serialise the currently visible form values into a JSON-safe dict."""
        sel = self.module_var.get()
        cfg = {"module": sel}
        if "A:" in sel:
            cfg["elements"] = self.module_A_elements_var.get()
            cfg["mode"] = self.module_A_computation_mode_var.get()
            cfg["props"] = [
                {"prop": d["prop"].get(), "target": d["target"].get(), "weight": d["weight"].get()}
                for d in self.module_A_prop_widgets
            ]
        elif "B:" in sel:
            cfg["Z"] = self.module_B_protons_var.get()
            cfg["N_range"] = self.module_B_neutrons_var.get()
        elif "C:" in sel:
            cfg["smiles"] = self.module_C_reactants_var.get()
        elif "D:" in sel:
            cfg["Z"] = self.module_D_protons_var.get()
            cfg["smiles"] = self.module_D_reactants_var.get()
        return cfg

    def _apply_config(self, cfg):
        """Apply a loaded JSON config dict to the form."""
        mod = cfg.get("module", "")
        if mod:
            self.module_var.set(mod)
            self._show_view(mod[0])
        if "A:" in mod:
            self.module_A_elements_var.set(cfg.get("elements", ""))
            self.module_A_computation_mode_var.set(cfg.get("mode", "lightweight_pi"))
            for item in list(self.module_A_prop_widgets):
                item["frame"].destroy()
            self.module_A_prop_widgets.clear()
            for p in cfg.get("props", []):
                self._add_property_row(p["prop"], p["target"], p["weight"])
        elif "B:" in mod:
            self.module_B_protons_var.set(cfg.get("Z", 114))
            self.module_B_neutrons_var.set(cfg.get("N_range", ""))
        elif "C:" in mod:
            self.module_C_reactants_var.set(cfg.get("smiles", ""))
        elif "D:" in mod:
            self.module_D_protons_var.set(cfg.get("Z", 54))
            self.module_D_reactants_var.set(cfg.get("smiles", "F"))

    def _save_config(self):
        sel = self.module_var.get()
        if not sel:
            messagebox.showwarning("Sin módulo", "Seleccione un módulo antes de guardar.", parent=self)
            return
        name = simpledialog.askstring("Guardar configuración",
                                      "Nombre para este preset:", parent=self)
        if not name:
            return
        cfg = self._read_current_config()
        cfg["_name"] = name
        safe = re.sub(r"[^a-zA-Z0-9_\-]", "_", name)
        path = os.path.join(self._config_dir(), f"{safe}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
        messagebox.showinfo("Guardado", f"Preset '{name}' guardado.", parent=self)

    def _load_config(self):
        d = self._config_dir()
        files = sorted(f for f in os.listdir(d) if f.endswith(".json"))
        if not files:
            messagebox.showinfo("Sin presets", "No hay presets guardados aún.\n"
                                "Usa 'Guardar' para guardar tu configuración actual.", parent=self)
            return

        dlg = tk.Toplevel(self)
        dlg.title("Cargar preset")
        dlg.configure(bg=theme.BG_ROOT)
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Selecciona un preset guardado:", font=theme.FONT_BODY,
                 fg=theme.FG_PRIMARY, bg=theme.BG_ROOT).pack(padx=20, pady=(16, 8))

        lb_var = tk.StringVar()
        lb = tk.Listbox(dlg, listvariable=lb_var, font=theme.FONT_BODY,
                        bg=theme.BG_CARD, fg=theme.FG_PRIMARY, selectmode="single",
                        selectbackground=theme.ACCENT_MOTOR, selectforeground=theme.BG_ROOT,
                        relief="flat", bd=0, width=40, height=min(len(files), 10))
        lb.pack(padx=20, pady=4)
        for f in files:
            lb.insert("end", f[:-5])  # strip .json
        lb.selection_set(0)

        def _do_load():
            sel_idx = lb.curselection()
            if not sel_idx:
                return
            fname = files[sel_idx[0]]
            try:
                with open(os.path.join(d, fname), encoding="utf-8") as f:
                    cfg = json.load(f)
                self._apply_config(cfg)
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar:\n{e}", parent=dlg)

        def _do_delete():
            sel_idx = lb.curselection()
            if not sel_idx:
                return
            fname = files[sel_idx[0]]
            if messagebox.askyesno("Eliminar", f"¿Eliminar '{fname[:-5]}'?", parent=dlg):
                os.remove(os.path.join(d, fname))
                dlg.destroy()
                self._load_config()

        btn_row = tk.Frame(dlg, bg=theme.BG_ROOT)
        btn_row.pack(pady=(8, 16))
        tk.Button(btn_row, text="Cargar", font=theme.FONT_BODY,
                  fg=theme.BG_ROOT, bg=theme.ACCENT_MOTOR,
                  activebackground=theme.FG_AMBER, activeforeground=theme.BG_ROOT,
                  relief="flat", bd=0, padx=16, pady=6, cursor="hand2",
                  command=_do_load).pack(side="left", padx=6)
        tk.Button(btn_row, text="Eliminar", font=theme.FONT_BODY,
                  fg=theme.FG_RED, bg=theme.BG_CARD,
                  activebackground="#3a0000", activeforeground="#fca5a5",
                  relief="flat", bd=0, padx=16, pady=6, cursor="hand2",
                  command=_do_delete).pack(side="left", padx=6)
        tk.Button(btn_row, text="Cancelar", font=theme.FONT_BODY,
                  fg=theme.FG_DIM, bg=theme.BG_CARD,
                  activebackground=theme.BG_CARD_HOV,
                  relief="flat", bd=0, padx=16, pady=6, cursor="hand2",
                  command=dlg.destroy).pack(side="left", padx=6)

    def _on_close(self):
        # Salir de pantalla completa antes de destruir (algunos WMs dejan la pantalla rota si no)
        try:
            self.attributes("-fullscreen", False)
        except Exception:
            pass
        if self.master_root and hasattr(self.master_root, "winfo_exists"):
            try:
                if self.master_root.winfo_exists():
                    self.master_root.after(50, self.master_root.deiconify)
            except Exception:
                pass
        self.after(10, self.destroy)
