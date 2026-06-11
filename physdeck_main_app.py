import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont
import os
import queue
import threading
import subprocess
import signal

from simulation_controller import SimulationController
from gui_utils import NuevoGUI
from qm_simulation_creator_gui import QMSimulationCreatorGUI
from feynman_data import CONCEPT_DATA, DIAGRAM_DATA_PLACEHOLDER, DIAGRAM_IMAGE_BASE_DIR
from feynman_viewer_gui import FeynmanDiagramViewerGUI
from motor_computacional.motor_computacional_gui import MotorComputacionalGUI
from nuke_sim_gui import NuclearExplosionSimulatorGUI
import corsika_utils
import xaos_utils
import theme

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────────────────────────────────────────────────────────
# Module card definitions
# ─────────────────────────────────────────────────────────────────────────────
_MODULES = [
    ("☄",  "Simulaciones CORSIKA",
     "Cascadas de rayos cósmicos : protones, núcleos, fotones hasta 10⁹ GeV",
     theme.ACCENT_CORSIKA,  "open_corsika_menu"),
    ("Ψ",  "Simulaciones QMSolve",
     "Ecuación de Schrödinger 1D / 2D / 3D : autoestados y evolución temporal",
     theme.ACCENT_QM,       "open_qmsolve_menu"),
    ("⊕",  "Diagramas de Feynman",
     "~200 diagramas del Modelo Estándar con explicaciones interactivas",
     theme.ACCENT_FEYNMAN,  "open_feynman_viewer"),
    ("☢",  "Simulador de Explosiones",
     "Efectos catastróficos sobre España : nuclear, convencional, dispersión radiológica",
     theme.ACCENT_NUKE,     "open_nuke_simulator"),
    ("⚗",  "Motor Químico Computacional",
     "Diseño de materiales con algoritmo genético + CHGNet (ML) / Quantum ESPRESSO (DFT)",
     theme.ACCENT_MOTOR,    "open_computational_engine"),
    ("∞",  "Explorador de Fractales (XaoS)",
     "Fractales interactivos : zoom infinito, paletas dinámicas, animación",
     theme.ACCENT_XAOS,     "launch_xaos_module"),
]


class PhysDeckApp:
    def __init__(self, root_tk):
        self.root = root_tk
        self.root.title("PhysDeck")
        self.root.configure(bg=theme.BG_ROOT)
        self.root.attributes("-fullscreen", True)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_program)
        self.root.bind("<Escape>", lambda e: None)

        self._build_ui()

    # ── UI construction ────────────────────────────────────────────────────

    def _build_ui(self):
        # Header bar
        hdr = tk.Frame(self.root, bg="#0d0d1a", height=72)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="PhysDeck",
                 font=("Arial", 30, "bold"),
                 fg=theme.FG_ACCENT, bg="#0d0d1a").pack(side="left", padx=28, pady=16)
        tk.Label(hdr, text="Laboratorio de Simulación de Física Computacional",
                 font=theme.FONT_BODY, fg=theme.FG_DIM, bg="#0d0d1a").pack(side="left", pady=16)
        tk.Label(hdr, text="Esc: pantalla completa  |  Alt+F4: salir",
                 font=theme.FONT_TINY, fg="#444466", bg="#0d0d1a").pack(side="right", padx=20)

        # Separator
        tk.Frame(self.root, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")

        # Footer/exit va primero para que quede anclado al fondo antes de los cards
        footer = tk.Frame(self.root, bg="#0d0d1a", height=56)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Frame(footer, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
        exit_btn = tk.Button(footer, text="Salir de PhysDeck",
                             font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
                             activebackground="#1a0808", activeforeground=theme.FG_RED,
                             relief="flat", bd=0, cursor="hand2",
                             command=self.exit_program)
        exit_btn.pack(expand=True, fill="both", padx=0)
        theme.hover(exit_btn, "#0d0d1a", "#1a0808", theme.FG_RED, "#ff9090")

        # Cards: cada uno ocupa una fracción igual del espacio restante
        cards_frame = tk.Frame(self.root, bg=theme.BG_ROOT)
        cards_frame.pack(fill="both", expand=True)

        for i, (icon, title, desc, accent, cmd_attr) in enumerate(_MODULES):
            self._make_card(cards_frame, icon, title, desc, accent,
                            getattr(self, cmd_attr))
            if i < len(_MODULES) - 1:
                tk.Frame(cards_frame, bg=theme.BORDER_SUBTLE, height=1).pack(
                    fill="x", padx=24)

    def _make_card(self, parent, icon, title, desc, accent, command):
        NORMAL = theme.BG_ROOT
        HOVER  = theme.BG_CARD_HOV

        card = tk.Frame(parent, bg=NORMAL, cursor="hand2")
        card.pack(fill="both", expand=True)

        # Left accent stripe
        stripe = tk.Frame(card, bg=accent, width=5)
        stripe.pack(side="left", fill="y")

        # Content area (fills and centers vertically using grid)
        content_outer = tk.Frame(card, bg=NORMAL)
        content_outer.pack(side="left", fill="both", expand=True)
        content_outer.grid_rowconfigure(0, weight=1)
        content_outer.grid_rowconfigure(2, weight=1)
        content_outer.grid_columnconfigure(0, weight=1)

        content = tk.Frame(content_outer, bg=NORMAL, padx=14, pady=6)
        content.grid(row=1, column=0, sticky="ew")

        icon_lbl = tk.Label(content, text=icon,
                            font=("Arial", 24), fg=accent, bg=NORMAL,
                            padx=8)
        icon_lbl.pack(side="left")

        txt = tk.Frame(content, bg=NORMAL, pady=4, padx=6)
        txt.pack(side="left", fill="x", expand=True)

        lbl_title = tk.Label(txt, text=title,
                             font=theme.FONT_SECTION, fg=theme.FG_PRIMARY,
                             bg=NORMAL, anchor="w")
        lbl_title.pack(fill="x")

        lbl_desc = tk.Label(txt, text=desc,
                            font=theme.FONT_SMALL, fg=theme.FG_DIM,
                            bg=NORMAL, anchor="w")
        lbl_desc.pack(fill="x", pady=(2, 0))

        # Arrow
        arrow = tk.Label(card, text="›", font=("Arial", 28),
                         fg="#333355", bg=NORMAL, padx=20)
        arrow.pack(side="right")

        tracked = [card, stripe, content_outer, content, icon_lbl, txt,
                   lbl_title, lbl_desc, arrow]

        def on_enter(e):
            for w in tracked:
                try:
                    w.config(bg=HOVER)
                except tk.TclError:
                    pass
            arrow.config(fg=accent)

        def on_leave(e):
            for w in tracked:
                try:
                    w.config(bg=NORMAL)
                except tk.TclError:
                    pass
            arrow.config(fg="#333355")

        for w in tracked:
            w.bind("<Enter>", on_enter, add="+")
            w.bind("<Leave>", on_leave, add="+")
            w.bind("<Button-1>", lambda e, c=command: c(), add="+")

    # ── Launchers ──────────────────────────────────────────────────────────

    def open_corsika_menu(self):
        self.root.withdraw()
        nombres = [
            "Partícula Aleatoria",
            "Elegir Partícula Manualmente",
            "Simulación Default (Protón 500 TeV)",
            "Cargar Preset Guardado",
        ]
        descs = [
            "Selecciona al azar una partícula primaria y energía entre 10⁴ y 10⁹ GeV",
            "Elige la partícula primaria y la energía del rayo cósmico manualmente",
            "Ejecuta el preset estándar: protón vertical a 5×10⁵ GeV, EPOS+UrQMD",
            "Carga una tarjeta de entrada CORSIKA guardada en corsika_presets/",
        ]
        funciones = [
            lambda: corsika_utils.corsika_aleatorio_gui(self.root, BASE_DIR),
            lambda: corsika_utils.corsika_elegir_particula_gui(self.root, BASE_DIR),
            lambda: corsika_utils.corsika_default_simulation(self.root, BASE_DIR),
            lambda: corsika_utils.corsika_presets_gui(self.root, BASE_DIR),
        ]
        m = NuevoGUI(self.root, nombre="Simulaciones CORSIKA",
                     nombres_botones=nombres, funciones=funciones, descriptions=descs,
                     accent=theme.ACCENT_CORSIKA)
        m.protocol("WM_DELETE_WINDOW", lambda: self._close_sub(m))

    def open_qmsolve_menu(self):
        self.root.withdraw()
        nombres = ["Crear Nueva Simulación QMSolve", "Cargar Preset QMSolve"]
        descs = [
            "Configura potencial, dimensiones y parámetros con el configurador gráfico",
            "Ejecuta una simulación predefinida (oscilador, átomo de H, doble rendija…)",
        ]
        funciones = [self.launch_qmsolve_creator, self.launch_qmsolve_presets_viewer]
        self._qm_submenu = NuevoGUI(self.root, nombre="Simulaciones QMSolve",
                                    nombres_botones=nombres, funciones=funciones,
                                    descriptions=descs, accent=theme.ACCENT_QM)
        self._qm_submenu.protocol("WM_DELETE_WINDOW",
                                  lambda: self._close_sub(self._qm_submenu))

    def launch_qmsolve_creator(self):
        # Withdraw the submenu; creator will deiconify it (not root) on close
        sub = getattr(self, "_qm_submenu", None)
        if sub and sub.winfo_exists():
            sub.withdraw()
            parent = sub
        else:
            parent = self.root
        QMSimulationCreatorGUI(master=parent, base_dir_path=BASE_DIR)

    def launch_qmsolve_presets_viewer(self):
        sub = getattr(self, "_qm_submenu", None)
        if sub and sub.winfo_exists():
            sub.withdraw()

        directorio_base = os.path.join(BASE_DIR, "qm_presets")
        if not os.path.isdir(directorio_base):
            messagebox.showerror("Error", f"Directorio no encontrado: {directorio_base}",
                                 parent=self.root)
            return

        win = tk.Toplevel(self.root)
        win.title("Presets QMSolve")
        win.configure(bg=theme.BG_ROOT)
        win.attributes("-fullscreen", True)

        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(win, bg="#0d0d1a", height=56)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)
        tk.Frame(hdr, bg=theme.ACCENT_QM, height=3).pack(fill="x", side="bottom")
        tk.Label(hdr, text="Ψ  Presets de Simulación Cuántica",
                 font=theme.FONT_TITLE, fg=theme.ACCENT_QM, bg="#0d0d1a").pack(
                     side="left", padx=20, pady=12)

        # ── Bottom bar ────────────────────────────────────────────────────────
        btm = tk.Frame(win, bg="#0d0d1a", height=50)
        btm.pack(fill="x", side="bottom")
        btm.pack_propagate(False)
        tk.Frame(btm, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
        back_btn = tk.Button(btm, text="← Volver",
                             font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
                             activebackground="#1a0808", activeforeground="#ff9090",
                             relief="flat", bd=0, cursor="hand2",
                             command=lambda: self._close_presets_viewer(win))
        back_btn.pack(expand=True, fill="both")
        win.protocol("WM_DELETE_WINDOW", lambda: self._close_presets_viewer(win))

        # ── Content area (fills remaining space between header and bottom) ────
        content = tk.Frame(win, bg=theme.BG_ROOT)
        content.pack(fill="both", expand=True)

        # ── Terminal panel (hidden initially; shown inside content) ───────────
        from tkinter import ttk
        _style = ttk.Style(win)
        _style.configure("QM.Horizontal.TProgressbar",
                         troughcolor=theme.BG_ROOT, background=theme.ACCENT_QM,
                         borderwidth=0, thickness=4)

        term_panel = tk.Frame(content, bg=theme.BG_ROOT)
        term_progress = ttk.Progressbar(term_panel, style="QM.Horizontal.TProgressbar",
                                        orient="horizontal", mode="indeterminate")
        term_progress.pack(fill="x")
        term_hdr = tk.Frame(term_panel, bg=theme.BG_CARD)
        term_hdr.pack(fill="x")
        tk.Frame(term_hdr, bg=theme.ACCENT_QM, width=4).pack(side="left", fill="y")
        term_title_lbl = tk.Label(term_hdr, text="Terminal",
                                  font=theme.FONT_SMALL, fg=theme.ACCENT_QM,
                                  bg=theme.BG_CARD, padx=12, pady=6)
        term_title_lbl.pack(side="left")
        txt_wrap = tk.Frame(term_panel, bg=theme.BG_ROOT)
        txt_wrap.pack(fill="both", expand=True)
        _tsb = tk.Scrollbar(txt_wrap, bg=theme.BG_CARD, troughcolor=theme.BG_ROOT,
                            width=10, relief="flat")
        _tsb.pack(side="right", fill="y")
        term_text = tk.Text(txt_wrap, wrap="word", bg="#060610", fg="#a3e635",
                            font=("Courier", 11), padx=12, pady=10,
                            yscrollcommand=_tsb.set, relief="flat")
        term_text.pack(fill="both", expand=True)
        _tsb.config(command=term_text.yview)
        term_text.tag_configure("err",  foreground="#f87171")
        term_text.tag_configure("info", foreground=theme.ACCENT_QM)
        term_text.tag_configure("done", foreground="#4ade80",
                                font=("Courier", 11, "bold"))
        term_bot = tk.Frame(term_panel, bg=theme.BG_CARD)
        term_bot.pack(fill="x")
        tk.Frame(term_bot, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
        term_action_btn = tk.Button(term_bot, text="Detener",
                                    font=theme.FONT_BODY, fg=theme.FG_RED,
                                    bg=theme.BG_CARD,
                                    activebackground="#3a0000",
                                    activeforeground="#fca5a5",
                                    relief="flat", bd=0, padx=20, pady=8,
                                    cursor="hand2")
        term_action_btn.pack(side="right", padx=8, pady=4)
        term_status_lbl = tk.Label(term_bot, text="",
                                   font=theme.FONT_SMALL, fg=theme.FG_DIM,
                                   bg=theme.BG_CARD)
        term_status_lbl.pack(side="left", padx=12)

        _proc_ref = [None]
        _running  = [False]
        _term_q   = queue.Queue()

        def _write_term(text, tag=""):
            try:
                term_text.insert("end", text, tag)
                term_text.see("end")
            except tk.TclError:
                pass

        def _drain_term():
            for _ in range(80):
                try:
                    item = _term_q.get_nowait()
                    if item is None:
                        _running[0] = False
                        term_progress.stop()
                        term_progress.config(mode="determinate", value=100)
                        _write_term("\n─── Completado ───\n", "done")
                        term_status_lbl.config(text="Completado", fg="#4ade80")
                        term_action_btn.config(text="← Volver a presets",
                                               fg=theme.ACCENT_QM,
                                               command=_hide_terminal)
                        return
                    tag_name, text = item
                    _write_term(text, tag_name)
                except queue.Empty:
                    break
            if _running[0]:
                win.after(50, _drain_term)

        def _subprocess_worker(cmd, cwd):
            import select as _sel
            try:
                proc = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    text=True, bufsize=1, cwd=cwd, preexec_fn=os.setsid)
                _proc_ref[0] = proc
                while _running[0] and proc.poll() is None:
                    try:
                        rds = [proc.stdout.fileno(), proc.stderr.fileno()]
                        ready, _, _ = _sel.select(rds, [], [], 0.1)
                    except (ValueError, OSError):
                        break
                    for fd in ready:
                        if fd == proc.stdout.fileno():
                            line = proc.stdout.readline()
                            if line: _term_q.put(("", line))
                        else:
                            line = proc.stderr.readline()
                            if line: _term_q.put(("err", line))
                for line in proc.stdout: _term_q.put(("", line))
                for line in proc.stderr: _term_q.put(("err", line))
            except Exception as e:
                _term_q.put(("err", f"\nError: {e}\n"))
            finally:
                _term_q.put(None)

        def _stop_preset():
            _running[0] = False
            if _proc_ref[0] and _proc_ref[0].poll() is None:
                try:
                    os.killpg(os.getpgid(_proc_ref[0].pid), signal.SIGTERM)
                except Exception:
                    pass
            _hide_terminal()

        def _show_terminal(title, cmd, cwd):
            term_title_lbl.config(text=title)
            term_text.config(state="normal")
            term_text.delete("1.0", "end")
            _write_term(f"$ {' '.join(cmd)}\n\n", "info")
            term_progress.config(mode="indeterminate")
            term_progress.start(12)
            term_status_lbl.config(text="Ejecutando…", fg=theme.ACCENT_QM)
            term_action_btn.config(text="Detener", fg=theme.FG_RED,
                                   command=_stop_preset)
            list_frame.pack_forget()
            term_panel.pack(fill="both", expand=True)
            back_btn.config(state="disabled")
            _running[0] = True
            threading.Thread(target=_subprocess_worker, args=(cmd, cwd),
                             daemon=True).start()
            _drain_term()

        def _hide_terminal():
            term_panel.pack_forget()
            list_frame.pack(fill="both", expand=True)
            back_btn.config(state="normal")

        term_action_btn.config(command=_stop_preset)

        # ── Preset list : Treeview (canvas-free, Wayland-safe) ───────────────
        list_frame = tk.Frame(content, bg=theme.BG_ROOT)
        list_frame.pack(fill="both", expand=True)

        # Action bar at bottom of list_frame (hidden with list_frame when terminal opens)
        act_bar = tk.Frame(list_frame, bg="#0d0d1a", height=52)
        act_bar.pack(side="bottom", fill="x")
        act_bar.pack_propagate(False)
        tk.Frame(act_bar, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x", side="top")

        run_sel_btn = tk.Button(act_bar, text="▶  Ejecutar seleccionado",
                                font=theme.FONT_BUTTON, fg=theme.ACCENT_QM, bg="#0d0d1a",
                                activebackground="#0a1020", activeforeground="#7dd3fc",
                                relief="flat", bd=0, padx=20, cursor="hand2")
        run_sel_btn.pack(side="left", padx=8, pady=8)

        del_sel_btn = tk.Button(act_bar, text="X  Eliminar (custom)",
                                font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
                                activebackground="#1a0808", activeforeground="#fca5a5",
                                relief="flat", bd=0, padx=16, cursor="hand2")
        del_sel_btn.pack(side="left", padx=4, pady=8)

        tk.Label(act_bar, text="Doble clic para ejecutar  •  ✕ solo para Mis Simulaciones",
                 font=theme.FONT_SMALL, fg=theme.FG_DIM, bg="#0d0d1a").pack(
                     side="right", padx=16)

        # Treeview + scrollbar
        tree_wrap = tk.Frame(list_frame, bg=theme.BG_ROOT)
        tree_wrap.pack(fill="both", expand=True)

        tree_sb = tk.Scrollbar(tree_wrap, orient="vertical",
                               bg=theme.BG_CARD, troughcolor=theme.BG_ROOT,
                               width=14, relief="flat")
        tree_sb.pack(side="right", fill="y")

        _tvs = ttk.Style()
        _tvs.configure("QMPreset.Treeview",
                       background=theme.BG_ROOT,
                       foreground=theme.FG_PRIMARY,
                       fieldbackground=theme.BG_ROOT,
                       borderwidth=0,
                       relief="flat",
                       rowheight=54)
        _tvs.configure("QMPreset.Treeview.Heading",
                       background="#0e0e1c",
                       foreground=theme.ACCENT_QM,
                       borderwidth=0,
                       relief="flat",
                       padding=(10, 6))
        _tvs.map("QMPreset.Treeview",
                 background=[("selected", theme.BG_CARD_HOV)],
                 foreground=[("selected", theme.ACCENT_QM)])

        tree = ttk.Treeview(tree_wrap, style="QMPreset.Treeview",
                            columns=("desc",),
                            show="tree headings",
                            selectmode="browse",
                            yscrollcommand=tree_sb.set)
        tree.heading("#0", text="  Preset", anchor="w")
        tree.column("#0", stretch=True, minwidth=250)
        tree.heading("desc", text="Descripción", anchor="w")
        tree.column("desc", stretch=True, minwidth=300)
        tree.pack(side="left", fill="both", expand=True)
        tree_sb.configure(command=tree.yview)

        def _mwheel(e):
            if e.num == 5 or e.delta < 0: tree.yview_scroll(3, "units")
            elif e.num == 4 or e.delta > 0: tree.yview_scroll(-3, "units")
        for _w in (win, tree):
            _w.bind("<MouseWheel>", _mwheel, add="+")
            _w.bind("<Button-4>",   _mwheel, add="+")
            _w.bind("<Button-5>",   _mwheel, add="+")

        # ── Category / preset metadata ────────────────────────────────────────
        CAT_INFO = {
            "eigenstate_solver_examples": (
                "Autoestados : Ecuación de Schrödinger Independiente del Tiempo (TISE)",
                "Resuelve H|ψ⟩ = E|ψ⟩. Obtén los niveles de energía y funciones de onda estacionarias.",
                theme.ACCENT_QM,
            ),
            "time_dependent_solver_examples": (
                "Evolución Temporal : Ecuación de Schrödinger Dependiente del Tiempo (TDSE)",
                "Evoluciona iℏ ∂|ψ⟩/∂t = H|ψ⟩. Simula la dinámica cuántica y efectos de tunelización.",
                theme.FG_ACCENT,
            ),
            "custom_created": (
                "Mis Simulaciones Guardadas",
                "Presets personalizados generados desde el configurador.",
                theme.FG_AMBER,
            ),
        }
        PRESET_DESC = {
            "1D_harmonic_oscillator":              "Oscilador armónico 1D : niveles equiespaciados ℏω",
            "1D_harmonic_oscillator_superpositions": "Superposición de autoestados del OA : estados de Schrödinger",
            "1D_interactive_fermions":             "Dos fermiones interactuantes 1D : exclusión de Pauli",
            "1D_interactive_fermions_HO":          "Fermiones en OA con interacción repulsiva",
            "1D_interactive_fermions_HO_superpositions": "Superposición de estados fermiónicos correlacionados",
            "1D_non_interactive_bosons":           "Bosones no interactuantes 1D : acumulación en estado base",
            "1D_non_interactive_fermions":         "Fermiones no interactuantes 1D : principio de Pauli",
            "1D_non_interactive_fermions_HO":      "Fermiones no interactuantes en oscilador armónico",
            "1D_infinite_square_well":             "Partícula en caja 1D : solución analítica exacta Eₙ ∝ n²",
            "1D_anharmonic_oscillator":            "Oscilador anarmónico 1D : perturbación λx⁴ sobre el OA",
            "1D_double_well_splitting":            "Doble pozo 1D : desdoblamiento bonding/antibonding",
            "1D_morse_potential":                  "Potencial de Morse 1D : modelo de molécula diatómica",
            "2D_harmonic_oscillator":              "Oscilador armónico 2D : degeneración de niveles",
            "2D_harmonic_oscillator_magneticfield":"OA 2D con campo magnético : niveles de Landau",
            "2D_four_gaussian_wells":              "Cuatro pozos gaussianos 2D : estados enlazantes y antienlazantes",
            "2D_particle_in_a_box_magneticfield":  "Partícula en caja 2D con campo magnético",
            "2D_quantum_tunneling":                "Túnel cuántico 2D : transmisión a través de barrera",
            "2D_circular_quantum_dot":             "Punto cuántico circular : estados angulares l=0,1,2…",
            "3D_harmonic_oscillator":              "Oscilador armónico 3D : degeneración máxima (n+1)(n+2)/2",
            "3D_hydrogen_atom":                    "Átomo de hidrógeno : orbitales 1s, 2s, 2p, 3d…",
            "3D_hydrogen_atom_magnetic_field":     "Átomo de H con campo magnético : efecto Zeeman",
            "3D_dihydrogen_cation":                "Catión H₂⁺ : enlace covalente de un electrón",
            "3D_four_gaussian_wells":              "Cuatro pozos gaussianos 3D : estructura tipo cristal FCC",
            "3D_two_gaussian_wells":               "Dos pozos gaussianos 3D : dímero cuántico",
            "1D_potential_barrier":                "Tunelización 1D : paquete de onda a través de barrera rectangular",
            "1D_coherent_state_HO":                "Estado coherente en OA : movimiento clásico sin dispersión",
            "1D_free_wave_packet":                 "Paquete libre 1D : ensanchamiento gaussiano por dispersión",
            "2D_cyclotron_orbit_magneticfield":    "Órbita ciclotrón 2D : movimiento circular en campo magnético",
            "2D_double_slit":                      "Doble rendija 2D : patrón de interferencia cuántica",
            "2D_lattice_scattering":               "Dispersión en red 2D : difracción de Bragg cuántica",
            "2D_quantum_resonant_tunneling":       "Tunelización resonante 2D : transmisión selectiva en energía",
            "2D_vortex_state":                     "Estado vorticoso 2D : momento angular cuantizado l=1",
        }

        _item_paths   = {}
        _item_folders = {}

        def populate():
            for iid in list(tree.get_children()):
                tree.delete(iid)
            _item_paths.clear()
            _item_folders.clear()

            ordered = ["eigenstate_solver_examples",
                       "time_dependent_solver_examples", "custom_created"]
            any_preset = False

            for folder in ordered:
                folder_path = os.path.join(directorio_base, folder)
                if not os.path.isdir(folder_path):
                    continue

                cat_title, _cat_desc, accent = CAT_INFO.get(
                    folder, (folder, "", theme.FG_ACCENT))

                cat_tag = f"cat_{folder}"
                cat_id  = tree.insert("", "end",
                                      text=f"  {cat_title}",
                                      values=("",),
                                      open=True,
                                      tags=(cat_tag,))
                tree.tag_configure(cat_tag,
                                   foreground=accent,
                                   font=theme.FONT_SECTION,
                                   background="#0e0e1c")

                scripts = sorted(f for f in os.listdir(folder_path)
                                 if f.endswith(".py"))

                if not scripts:
                    tree.insert(cat_id, "end",
                                text="      (sin presets guardados)",
                                values=("",),
                                tags=("empty",))
                    tree.tag_configure("empty",
                                       foreground=theme.FG_DIM,
                                       font=theme.FONT_SMALL,
                                       background=theme.BG_ROOT)
                    continue

                any_preset = True
                for fname in scripts:
                    stem      = fname[:-3]
                    display   = stem.replace("_", " ").title()
                    desc_txt  = PRESET_DESC.get(stem, "")
                    full_path = os.path.join(folder_path, fname)

                    ptag = f"preset_{folder}"
                    iid  = tree.insert(cat_id, "end",
                                       text=f"    {display}",
                                       values=(desc_txt,),
                                       tags=("preset", ptag))
                    tree.tag_configure(ptag,
                                       foreground=theme.FG_PRIMARY,
                                       background=theme.BG_ROOT)
                    _item_paths[iid]   = full_path
                    _item_folders[iid] = folder

            if not any_preset:
                tree.insert("", "end",
                            text="  No se encontraron presets en el directorio.",
                            values=("",),
                            tags=("empty",))
                tree.tag_configure("empty", foreground=theme.FG_DIM)

        def run_preset(path, _folder=None):
            fname   = os.path.basename(path)[:-3]
            display = fname.replace("_", " ").title()
            cmd = ["conda", "run", "--no-capture-output",
                   "-n", "physdeck", "python", "-u", path]
            _show_terminal(f"QMSolve : {display}", cmd, os.path.dirname(path))

        def delete_preset(path):
            if messagebox.askyesno("Eliminar", f"¿Eliminar '{os.path.basename(path)}'?",
                                   parent=win):
                try:
                    os.remove(path)
                    populate()
                except Exception as ex:
                    messagebox.showerror("Error", str(ex), parent=win)

        def _run_selected():
            sel = tree.selection()
            if not sel or sel[0] not in _item_paths:
                messagebox.showinfo("Sin selección",
                                    "Selecciona un preset (no una categoría) para ejecutar.",
                                    parent=win)
                return
            run_preset(_item_paths[sel[0]])

        def _delete_selected():
            sel = tree.selection()
            if not sel or sel[0] not in _item_paths:
                return
            if _item_folders.get(sel[0]) != "custom_created":
                messagebox.showinfo("No eliminable",
                                    "Solo se pueden eliminar presets de\n'Mis Simulaciones Guardadas'.",
                                    parent=win)
                return
            delete_preset(_item_paths[sel[0]])

        run_sel_btn.config(command=_run_selected)
        del_sel_btn.config(command=_delete_selected)
        tree.bind("<Double-1>", lambda e: _run_selected())

        populate()

    def open_feynman_viewer(self):
        self.root.withdraw()
        FeynmanDiagramViewerGUI(master=self.root,
                                diagram_data=DIAGRAM_DATA_PLACEHOLDER,
                                concept_data=CONCEPT_DATA,
                                image_base_dir=DIAGRAM_IMAGE_BASE_DIR)

    def open_nuke_simulator(self):
        self.root.withdraw()
        NuclearExplosionSimulatorGUI(master=self.root, base_dir_path=BASE_DIR)

    def open_computational_engine(self):
        self.root.withdraw()
        MotorComputacionalGUI(master=self.root, base_dir_path=BASE_DIR)

    def launch_xaos_module(self):
        xaos_utils.ejecutar_xaos_interactive(self.root, xaos_exe_name="xaos")

    def _close_presets_viewer(self, win):
        """Close the presets viewer and restore the QMSolve submenu (or root if gone)."""
        try:
            win.attributes("-fullscreen", False)
        except Exception:
            pass
        if win.winfo_exists():
            win.destroy()
        sub = getattr(self, "_qm_submenu", None)
        if sub and sub.winfo_exists():
            sub.deiconify()
        elif self.root.winfo_exists():
            self.root.deiconify()

    def _close_sub(self, win):
        if win.winfo_exists():
            win.destroy()
        if self.root.winfo_exists():
            self.root.deiconify()

    def exit_program(self):
        xaos_utils.stop_xaos_listener()
        if self.root and self.root.winfo_exists():
            self.root.quit()
            self.root.destroy()


# ─────────────────────────────────────────────────────────────────────────────
# Splash screen
# ─────────────────────────────────────────────────────────────────────────────

def show_splash_screen():
    splash = tk.Tk()
    splash.configure(bg="#050510")
    # Use WM fullscreen (no overrideredirect) so Wayland/XWayland gives us real dimensions
    splash.attributes("-fullscreen", True)

    canvas = tk.Canvas(splash, bg="#050510", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    _drawn = [False]

    def _draw_splash(e=None):
        if _drawn[0]:
            return
        sw = canvas.winfo_width()
        sh = canvas.winfo_height()
        if sw < 200 or sh < 200:
            splash.after(50, _draw_splash)
            return
        _drawn[0] = True

        canvas.create_text(sw // 2, sh // 2 - 60,
                           text="PhysDeck",
                           font=("Arial", 96, "bold"),
                           fill=theme.FG_ACCENT)
        canvas.create_text(sw // 2, sh // 2 + 30,
                           text="Laboratorio de Simulación de Física Computacional",
                           font=("Arial", 22),
                           fill=theme.FG_DIM)
        canvas.create_text(sw // 2, sh // 2 + 80,
                           text="CORSIKA  ·  QMSolve  ·  Feynman  ·  Motor Computacional  ·  XaoS",
                           font=("Arial", 13),
                           fill="#444466")
        canvas.create_text(sw // 2, sh - 40,
                           text="Haz clic o presiona cualquier tecla para continuar",
                           font=("Arial", 12),
                           fill="#333355")

    # <Configure> fires when the canvas is first sized by the WM fullscreen
    canvas.bind("<Configure>", _draw_splash)
    splash.after(50, _draw_splash)  # fallback poll in case <Configure> fires before binding

    def close_splash(e=None):
        if splash.winfo_exists():
            splash.destroy()

    splash.after(2800, close_splash)
    splash.bind("<Button-1>", close_splash)
    splash.bind("<Key>", close_splash)
    splash.mainloop()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    show_splash_screen()
    root = tk.Tk()
    PhysDeckApp(root)
    root.mainloop()
