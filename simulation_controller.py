"""
simulation_controller.py - Ejecuta presets QM en una TerminalWindow tematica.

La ventana de terminal es un Toplevel hijo de la raíz principal de PhysDeck,
NO un Tk() independiente (lo que evitaba problemas con el event-loop de Tk).
"""

import os
import subprocess

import theme
from terminal_window import TerminalWindow


class SimulationController:
    """
    Controlador de simulaciones QMSolve.

    Uso
    ---
        ctrl = SimulationController()
        ctrl.simulacion_qm_preset("/ruta/al/preset.py", parent_window=main_root)
    """

    def __init__(self):
        self.process       = None
        self.parent_window = None
        self._term         = None
        # Atributos de compatibilidad con código legado
        self.listener      = None
        self.running       = None
        self.root          = None
        self.console_window = None
        self.text_widget   = None

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    def simulacion_qm_preset(self, nombre_archivo, parent_window=None):
        """
        Lanza el preset QMSolve en una TerminalWindow y oculta parent_window
        mientras corre.  parent_window se restaura al cerrar la terminal.
        """
        self.parent_window = parent_window

        if parent_window and hasattr(parent_window, "withdraw"):
            try:
                parent_window.withdraw()
            except Exception:
                pass

        def on_close():
            if self.parent_window and hasattr(self.parent_window, "winfo_exists"):
                try:
                    if self.parent_window.winfo_exists():
                        self.parent_window.deiconify()
                except Exception:
                    pass

        title = f"QMSolve : {os.path.basename(nombre_archivo)}"
        cmd   = ["conda", "run", "--no-capture-output",
                 "-n", "physdeck", "python", "-u", nombre_archivo]

        # El padre real del Toplevel es la raíz Tk principal
        tk_root = self._get_tk_root(parent_window)

        self._term = TerminalWindow(
            tk_root, title=title,
            accent=theme.ACCENT_QM,
            on_close=on_close,
        )
        self._term.run_subprocess(cmd, cwd=os.path.dirname(nombre_archivo))

    # ──────────────────────────────────────────────────────────────────────────
    # Legacy stubs (keep imports from breaking)
    # ──────────────────────────────────────────────────────────────────────────

    def start_click_listener(self):
        pass

    def stop_simulation(self, event=None):
        if self._term and self._term.winfo_exists():
            self._term.stop()

    def setup_gui(self):
        pass

    # ──────────────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _get_tk_root(widget):
        """Walk up the widget tree to find the Tk() root."""
        if widget is None:
            return None
        try:
            return widget.winfo_toplevel()
        except Exception:
            return widget
