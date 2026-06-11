"""
terminal_window.py - Ventana de terminal reutilizable para PhysDeck.

Muestra el output de cualquier proceso o callable en una ventana con
tema oscuro unificado, barra de progreso y botón de Stop.

Uso básico:
    term = TerminalWindow(parent, title="CORSIKA", accent=theme.ACCENT_CORSIKA)
    term.run_subprocess(["xaos", "-autopilot"])
    # o
    term.run_callable(my_blocking_function, args=(a, b))
"""

import tkinter as tk
from tkinter import ttk
import subprocess
import threading
import queue
import os
import signal
import traceback
import sys
import io
import contextlib

import theme


class TerminalWindow(tk.Toplevel):
    """
    Ventana de terminal con tema oscuro, salida coloreada y barra de progreso.

    Parámetros
    ----------
    parent      : widget Tk padre (normalmente la ventana principal)
    title       : título de la ventana
    accent      : color de acento del módulo que la invoca
    on_close    : callable opcional ejecutado al cerrar la ventana
    geometry    : tamaño inicial, ej. "1000x650"
    """

    def __init__(self, parent, title="Terminal", accent=None,
                 on_close=None, geometry="1000x650"):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=theme.BG_ROOT)
        self.geometry(geometry)
        self.minsize(600, 400)

        self._accent     = accent or theme.FG_ACCENT
        self._on_close   = on_close
        self._process    = None
        self._running    = threading.Event()
        self._queue      = queue.Queue()
        self._progress_mode = "indeterminate"

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.stop)

    # ──────────────────────────────────────────────────────────────────
    # UI construction
    # ──────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar ────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=theme.BG_CARD, pady=0)
        hdr.pack(fill="x")

        stripe = tk.Frame(hdr, bg=self._accent, width=5)
        stripe.pack(side="left", fill="y")

        tk.Label(hdr, text=self.title(), font=theme.FONT_SECTION,
                 fg=self._accent, bg=theme.BG_CARD,
                 padx=16, pady=10).pack(side="left")

        # ── Progress bar ──────────────────────────────────────────────
        pb_frame = tk.Frame(self, bg=theme.BG_CARD)
        pb_frame.pack(fill="x")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Term.Horizontal.TProgressbar",
            troughcolor=theme.BG_ROOT,
            background=self._accent,
            borderwidth=0,
            thickness=4,
        )

        self._progress = ttk.Progressbar(
            pb_frame,
            style="Term.Horizontal.TProgressbar",
            orient="horizontal",
            mode="indeterminate",
            length=400,
        )
        self._progress.pack(fill="x", padx=0, pady=0)

        # ── Text area ─────────────────────────────────────────────────
        txt_frame = tk.Frame(self, bg=theme.BG_ROOT)
        txt_frame.pack(fill="both", expand=True, padx=0, pady=0)

        sb = tk.Scrollbar(txt_frame, bg=theme.BG_CARD,
                          troughcolor=theme.BG_ROOT,
                          activebackground=self._accent,
                          width=10, relief="flat")
        sb.pack(side="right", fill="y")

        self._text = tk.Text(
            txt_frame,
            wrap="word",
            bg="#060610",
            fg="#a3e635",
            font=("Courier", 11),
            padx=14, pady=12,
            insertbackground=self._accent,
            selectbackground=self._accent,
            yscrollcommand=sb.set,
            relief="flat",
            state="normal",
        )
        self._text.pack(fill="both", expand=True)
        sb.config(command=self._text.yview)

        # Text colour tags
        self._text.tag_configure("out",  foreground="#a3e635")
        self._text.tag_configure("err",  foreground="#f87171",
                                 font=("Courier", 11, "bold"))
        self._text.tag_configure("info", foreground=self._accent)
        self._text.tag_configure("warn", foreground="#fbbf24")
        self._text.tag_configure("done", foreground="#4ade80",
                                 font=("Courier", 11, "bold"))

        # ── Bottom status / control bar ───────────────────────────────
        bot = tk.Frame(self, bg=theme.BG_CARD, pady=0)
        bot.pack(fill="x", side="bottom")
        tk.Frame(bot, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")

        self._stop_btn = tk.Button(
            bot, text="Detener",
            font=theme.FONT_BODY,
            fg=theme.FG_RED, bg=theme.BG_CARD,
            activebackground="#3a0000", activeforeground="#fca5a5",
            relief="flat", bd=0, padx=22, pady=8, cursor="hand2",
            command=self.stop,
        )
        self._stop_btn.pack(side="right", padx=8, pady=4)

        self._status_lbl = tk.Label(
            bot, text="Esperando...",
            font=theme.FONT_SMALL,
            fg=theme.FG_DIM, bg=theme.BG_CARD,
            anchor="w",
        )
        self._status_lbl.pack(side="left", padx=14, fill="x", expand=True,
                              pady=6)

    # ──────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────

    def log(self, text, tag="out"):
        """Escribe texto directamente en el terminal (thread-safe vía after)."""
        if self.winfo_exists():
            self.after(0, self._write, text, tag)

    def set_progress(self, value):
        """
        Establece el progreso (0-100) cuando se conoce.
        Cambia el progressbar a modo determinado.
        """
        if self.winfo_exists():
            self.after(0, self._set_progress_ui, value)

    def set_status(self, text, color=None):
        """Actualiza el texto de estado inferior (thread-safe)."""
        if self.winfo_exists():
            self.after(0, self._set_status_ui, text, color)

    def run_subprocess(self, cmd, cwd=None, env=None):
        """
        Ejecuta un subproceso y muestra su output en tiempo real.

        Parameters
        ----------
        cmd  : list de strings, e.g. ["python", "-u", "script.py"]
        cwd  : directorio de trabajo
        env  : variables de entorno adicionales (se mezclan con os.environ)
        """
        self._running.set()
        self._progress.config(mode="indeterminate")
        self._progress.start(12)
        self._write(f"$ {' '.join(str(c) for c in cmd)}\n\n", "info")
        self._set_status_ui("Ejecutando...", self._accent)

        t = threading.Thread(
            target=self._subprocess_worker, args=(cmd, cwd, env), daemon=True
        )
        t.start()
        self._drain_loop()

    def run_callable(self, fn, args=(), kwargs=None, label=None):
        """
        Ejecuta un callable Python en un hilo y captura su stdout/stderr.

        Parameters
        ----------
        fn     : función a ejecutar
        args   : argumentos posicionales
        kwargs : argumentos con nombre
        label  : texto descriptivo para el log inicial
        """
        kwargs = kwargs or {}
        self._running.set()
        self._progress.config(mode="indeterminate")
        self._progress.start(12)
        header = label or f"Llamando a {getattr(fn, '__name__', str(fn))}()"
        self._write(f">>> {header}\n\n", "info")
        self._set_status_ui("Calculando...", self._accent)

        t = threading.Thread(
            target=self._callable_worker, args=(fn, args, kwargs), daemon=True
        )
        t.start()
        self._drain_loop()

    def stop(self):
        """Detiene el proceso/callable en ejecución y cierra la ventana."""
        self._running.clear()
        if self._process and self._process.poll() is None:
            try:
                if os.name != "nt":
                    os.killpg(os.getpgid(self._process.pid), signal.SIGTERM)
                else:
                    self._process.terminate()
            except Exception:
                pass
        if self._on_close:
            try:
                self._on_close()
            except Exception:
                pass
        try:
            self.destroy()
        except tk.TclError:
            pass

    # ──────────────────────────────────────────────────────────────────
    # Workers (background threads)
    # ──────────────────────────────────────────────────────────────────

    def _subprocess_worker(self, cmd, cwd, env):
        import select as _select
        try:
            merged_env = {**os.environ, **(env or {})}
            popen_kw = dict(
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True, bufsize=1,
                cwd=cwd, env=merged_env,
            )
            if os.name != "nt":
                popen_kw["preexec_fn"] = os.setsid

            proc = subprocess.Popen(cmd, **popen_kw)
            self._process = proc

            while self._running.is_set() and proc.poll() is None:
                try:
                    rds = [proc.stdout.fileno(), proc.stderr.fileno()]
                    ready, _, _ = _select.select(rds, [], [], 0.1)
                except (ValueError, OSError):
                    break
                for fd in ready:
                    if fd == proc.stdout.fileno():
                        line = proc.stdout.readline()
                        if line:
                            self._queue.put(("out", line))
                    else:
                        line = proc.stderr.readline()
                        if line:
                            self._queue.put(("err", line))

            for line in proc.stdout:
                self._queue.put(("out", line))
            for line in proc.stderr:
                self._queue.put(("err", line))

            rc = proc.returncode if proc.returncode is not None else 0
            if self._running.is_set():
                self._queue.put(("done",
                    f"\n{'─'*60}\nProceso completado  (código de salida: {rc})\n"))
            else:
                self._queue.put(("warn",
                    f"\n{'─'*60}\nDetenido por el usuario\n"))

        except FileNotFoundError as e:
            self._queue.put(("err", f"\nError: ejecutable no encontrado: {e}\n"))
            self._queue.put(("done", "--- Proceso terminado con error ---\n"))
        except Exception as e:
            self._queue.put(("err", f"\nError crítico: {e}\n{traceback.format_exc()}"))
            self._queue.put(("done", "--- Proceso terminado con error ---\n"))
        finally:
            self._queue.put(None)   # sentinel

    def _callable_worker(self, fn, args, kwargs):
        buf_out = io.StringIO()
        buf_err = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf_out), \
                 contextlib.redirect_stderr(buf_err):
                result = fn(*args, **kwargs)

            out = buf_out.getvalue()
            err = buf_err.getvalue()
            if out:
                self._queue.put(("out", out))
            if err:
                self._queue.put(("err", err))
            if result is not None:
                self._queue.put(("info", f"\nResultado devuelto: {result}\n"))
            self._queue.put(("done",
                f"\n{'─'*60}\nCálculo completado exitosamente\n"))

        except Exception as e:
            out = buf_out.getvalue()
            err = buf_err.getvalue()
            if out:
                self._queue.put(("out", out))
            if err:
                self._queue.put(("err", err))
            self._queue.put(("err",
                f"\nExcepción: {e}\n{traceback.format_exc()}"))
            self._queue.put(("done", "--- Proceso terminado con error ---\n"))
        finally:
            self._queue.put(None)   # sentinel

    # ──────────────────────────────────────────────────────────────────
    # Queue drainer (runs on main thread via after())
    # ──────────────────────────────────────────────────────────────────

    def _drain_loop(self):
        if not self.winfo_exists():
            return
        try:
            for _ in range(80):     # procesa hasta 80 líneas por tick (~50 ms)
                item = self._queue.get_nowait()
                if item is None:    # sentinel → tarea terminada
                    self._on_task_done()
                    return
                tag, text = item
                self._write(text, tag)
        except queue.Empty:
            pass
        self.after(50, self._drain_loop)

    def _on_task_done(self):
        self._running.clear()
        self._progress.stop()
        # Switch progress bar to full-green
        style = ttk.Style(self)
        style.configure(
            "Term.Horizontal.TProgressbar",
            background="#4ade80",
        )
        self._progress.config(mode="determinate", value=100)
        self._set_status_ui("Completado", "#4ade80")
        try:
            self._stop_btn.config(
                text="Cerrar",
                fg="#4ade80",
                activebackground="#003a00",
                command=self.destroy,
            )
        except tk.TclError:
            pass

    # ──────────────────────────────────────────────────────────────────
    # Internal UI helpers (always called on main thread)
    # ──────────────────────────────────────────────────────────────────

    def _write(self, text, tag="out"):
        try:
            if self._text.winfo_exists():
                self._text.insert("end", text, tag)
                self._text.see("end")
        except tk.TclError:
            pass

    def _set_status_ui(self, text, color=None):
        try:
            if self._status_lbl.winfo_exists():
                self._status_lbl.config(text=text, fg=color or theme.FG_DIM)
        except tk.TclError:
            pass

    def _set_progress_ui(self, value):
        try:
            if self._progress.winfo_exists():
                if self._progress_mode != "determinate":
                    self._progress.stop()
                    self._progress.config(mode="determinate")
                    self._progress_mode = "determinate"
                self._progress.config(value=float(value))
        except tk.TclError:
            pass


# ─────────────────────────────────────────────────────────────────────────────
# Convenience helpers
# ─────────────────────────────────────────────────────────────────────────────

def run_script(parent, script_path, title="Simulación",
               accent=None, conda_env="physdeck", on_close=None):
    """
    Abre una TerminalWindow y ejecuta un script Python en el entorno conda.

    Usa 'conda run -n <env>' para garantizar que los paquetes científicos
    (numpy, qmsolve, etc.) estén disponibles.
    """
    cmd = ["conda", "run", "--no-capture-output",
           "-n", conda_env,
           "python", "-u", script_path]
    term = TerminalWindow(parent, title=title, accent=accent, on_close=on_close)
    term.run_subprocess(cmd, cwd=os.path.dirname(script_path))
    return term
