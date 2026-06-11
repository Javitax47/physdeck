# --- START OF FILE xaos_utils.py ---
#
# XaoS fractal explorer integration.
# Wayland-safe: uses xdotool for X11 input injection via XWayland.
# No pynput: a floating control panel provides palette/fractal/exit buttons.

import subprocess
import threading
import time
import os
import random
import psutil
import tkinter as tk
from tkinter import messagebox

_xaos_exe = "xaos"


# ---------------------------------------------------------------------------
# xdotool helpers
# ---------------------------------------------------------------------------

def _xdt(*args, timeout=3):
    """Run xdotool with DISPLAY forced to the XWayland server."""
    env = {**os.environ, "DISPLAY": os.environ.get("DISPLAY", ":0")}
    try:
        r = subprocess.run(
            ["xdotool"] + list(args),
            capture_output=True, text=True, timeout=timeout, env=env
        )
        return r.stdout.strip(), r.returncode == 0
    except Exception as e:
        print(f"xdotool error ({' '.join(str(a) for a in args)}): {e}")
        return "", False


def _find_xaos_wid(exe_name="xaos"):
    """
    Returns the X11 window ID for XaoS using several search strategies.
    XaoS registers differently depending on SDL version and compositor.
    """
    for strategy in [
        ("search", "--onlyvisible", "--classname", exe_name),
        ("search", "--onlyvisible", "--class",     exe_name),
        ("search", "--onlyvisible", "--name",      "XaoS"),
        ("search", "--onlyvisible", "--name",      exe_name),
        # Without --onlyvisible as last resort (covers minimised window)
        ("search", "--classname",  exe_name),
        ("search", "--name",       "XaoS"),
    ]:
        stdout, ok = _xdt(*strategy)
        if ok and stdout:
            ids = [i for i in stdout.split() if i]
            if ids:
                return ids[-1]
    return None


def _key(key, exe_name="xaos"):
    """Send a keystroke to the XaoS window."""
    wid = _find_xaos_wid(exe_name)
    if wid:
        _, ok = _xdt("key", "--window", wid, key)
        if ok:
            return
        # If targeted send fails, try activating the window first
        _xdt("windowactivate", "--sync", wid)
        _xdt("key", "--window", wid, key)
    else:
        # No window found: send to whatever has focus (last resort)
        _xdt("key", key)


# ---------------------------------------------------------------------------
# Process helpers
# ---------------------------------------------------------------------------

def _launch(exe_name="xaos"):
    """Launch XaoS with autopilot enabled from the start."""
    try:
        subprocess.Popen([exe_name, "-autopilot"])
        return True
    except FileNotFoundError:
        return False
    except Exception as e:
        print(f"XAOS launch error: {e}")
        return False


def _running(exe_name="xaos"):
    """Return True if an XaoS process is currently alive."""
    try:
        for p in psutil.process_iter(["name"]):
            if exe_name.lower() in p.info["name"].lower():
                return True
    except Exception:
        pass
    return False


def _kill(exe_name="xaos"):
    """Terminate all XaoS processes."""
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            if exe_name.lower() in proc.info["name"].lower():
                p = psutil.Process(proc.info["pid"])
                p.terminate()
                try:
                    p.wait(timeout=2)
                except psutil.TimeoutExpired:
                    p.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass


# ---------------------------------------------------------------------------
# Post-launch configuration (runs in a background thread)
# ---------------------------------------------------------------------------

def _configure(exe_name):
    """
    Waits for XaoS to open its window, then seeds it with a random fractal,
    a colour palette cycle and animation.
    """
    # Wait up to 5 s for the XaoS window to appear in xdotool
    deadline = time.time() + 5.0
    while time.time() < deadline:
        if _find_xaos_wid(exe_name):
            break
        time.sleep(0.3)
    else:
        print("XAOS config: window not found via xdotool after 5 s.")
        return

    time.sleep(0.4)  # Brief settle before sending keys
    _key(random.choice(list("1234567890")), exe_name)   # random fractal
    time.sleep(0.15)
    _key("p", exe_name)                                  # cycle palette
    # Note: autopilot is already active via -autopilot launch flag
    print("XAOS: initial configuration sent.")


# ---------------------------------------------------------------------------
# Floating control panel
# ---------------------------------------------------------------------------

def _make_panel(tk_root, exe_name):
    """
    Creates a small always-on-top control bar positioned at the top-centre
    of the screen.  Uses only Tkinter (no pynput, no pyautogui).

    Buttons:
      Paleta     → sends 'p' to XaoS (cycles colour palette)
      Fractal    → sends a random fractal key to XaoS
      Autopiloto → toggles autopilot via Tab key (already on at launch)
      Salir      → kills XaoS and restores PhysDeck

    NOTE: emoji characters (e.g. emoji) are intentionally avoided because
    Tkinter's Tk renderer on Linux does not support CBDT/colour-font glyphs;
    they appear as boxes.  Plain ASCII labels are used instead.
    """
    panel = tk.Toplevel(tk_root)
    panel.overrideredirect(True)     # No title-bar chrome
    panel.attributes("-topmost", True)
    panel.configure(bg="#111111")

    sw = panel.winfo_screenwidth()
    pw, ph = 430, 50
    panel.geometry(f"{pw}x{ph}+{(sw - pw)//2}+6")

    _autopilot_on = [True]   # mutable container so the closure can update it

    def change_palette():
        threading.Thread(target=lambda: _key("p", exe_name), daemon=True).start()

    def change_fractal():
        k = random.choice(list("1234567890"))
        threading.Thread(target=lambda: _key(k, exe_name), daemon=True).start()

    def toggle_autopilot():
        # XaoS 4.x: 'a' key toggles autopilot (same shortcut as SDL era)
        threading.Thread(target=lambda: _key("a", exe_name), daemon=True).start()
        _autopilot_on[0] = not _autopilot_on[0]
        state = "ON" if _autopilot_on[0] else "OFF"
        btn_auto.config(text=f"Autopiloto [{state}]",
                        fg="#4ade80" if _autopilot_on[0] else "#facc15")

    def close_xaos():
        _kill(exe_name)
        panel.destroy()
        if tk_root and tk_root.winfo_exists():
            tk_root.after(200, tk_root.deiconify)

    sep_kw  = dict(fg="#444", bg="#111111", font=("Arial", 10))
    base    = dict(bg="#1e1e1e", activebackground="#333333",
                   font=("Arial", 11, "bold"), relief="flat", bd=0,
                   padx=12, pady=10, cursor="hand2")
    close_kw = dict(bg="#1e1e1e", activebackground="#3a0000",
                    font=("Arial", 11, "bold"), relief="flat", bd=0,
                    padx=12, pady=10, cursor="hand2")

    fr = tk.Frame(panel, bg="#111111")
    fr.pack(expand=True, fill="both", padx=4, pady=4)

    tk.Button(fr, text="Paleta",           fg="white",   command=change_palette,   **base).pack(side="left", padx=2)
    tk.Label( fr, text="|", **sep_kw).pack(side="left")
    tk.Button(fr, text="Fractal",          fg="white",   command=change_fractal,   **base).pack(side="left", padx=2)
    tk.Label( fr, text="|", **sep_kw).pack(side="left")
    btn_auto = tk.Button(fr, text="Autopiloto [ON]", fg="#4ade80",
                         command=toggle_autopilot, **base)
    btn_auto.pack(side="left", padx=2)
    tk.Label( fr, text="|", **sep_kw).pack(side="left")
    tk.Button(fr, text="Salir",            fg="#ff5555", command=close_xaos,       **close_kw).pack(side="left", padx=2)

    # Keep the panel on top while XaoS is running
    def _keep_on_top():
        if panel.winfo_exists() and _running(exe_name):
            panel.attributes("-topmost", True)
            panel.lift()
            panel.after(2000, _keep_on_top)

    panel.after(2000, _keep_on_top)
    return panel


# ---------------------------------------------------------------------------
# Process monitor
# ---------------------------------------------------------------------------

def _monitor(tk_root, exe_name, panel):
    """
    Polls every 1.5 s.  When XaoS exits on its own (user presses Q inside it,
    or closes the window via the WM), PhysDeck is automatically restored.
    """
    def _tick():
        if not _running(exe_name):
            print("XAOS: process gone - restoring PhysDeck.")
            if panel and panel.winfo_exists():
                panel.destroy()
            if tk_root and tk_root.winfo_exists():
                tk_root.deiconify()
        else:
            if tk_root and tk_root.winfo_exists():
                tk_root.after(1500, _tick)

    if tk_root and tk_root.winfo_exists():
        tk_root.after(1500, _tick)


# ---------------------------------------------------------------------------
# Public entry point (called from physdeck_main_app.py)
# ---------------------------------------------------------------------------

def ejecutar_xaos_interactive(main_tk_root, xaos_exe_name="xaos"):
    """
    Launches XaoS, hides the PhysDeck main window, and shows a floating
    control panel so the user can change palettes, switch fractals, and exit.

    Architecture:
      • xdotool sends X11 keystrokes to the XaoS window via XWayland.
      • A Tkinter Toplevel panel provides the UI (no pynput required).
      • A 1.5 s poll loop restores PhysDeck when XaoS exits naturally.
    """
    global _xaos_exe
    _xaos_exe = xaos_exe_name

    if not _launch(xaos_exe_name):
        messagebox.showerror(
            "Error : XaoS no encontrado",
            f"No se encontró el ejecutable '{xaos_exe_name}'.\n\n"
            "Instálalo con:\n    sudo pacman -S xaos\n\n"
            "Después reinicia PhysDeck.",
            parent=main_tk_root,
        )
        return

    def _after_launch():
        if not _running(xaos_exe_name):
            messagebox.showwarning(
                "XaoS no arrancó",
                "XaoS no se detectó en ejecución tras el lanzamiento.",
                parent=main_tk_root,
            )
            if main_tk_root and main_tk_root.winfo_exists():
                main_tk_root.deiconify()
            return

        # Hide the main PhysDeck window
        main_tk_root.withdraw()

        # Send initial configuration in the background
        threading.Thread(
            target=_configure, args=(xaos_exe_name,), daemon=True
        ).start()

        # Show the floating control panel
        panel = _make_panel(main_tk_root, xaos_exe_name)

        # Start the process monitor
        _monitor(main_tk_root, xaos_exe_name, panel)

    # Give XaoS 2.5 s to start before checking
    main_tk_root.after(2500, _after_launch)


# ---------------------------------------------------------------------------
# Compatibility stubs (kept so existing imports don't break)
# ---------------------------------------------------------------------------

def start_xaos_listener(_root):
    pass   # pynput listener removed; control panel replaces it

def stop_xaos_listener():
    pass

# --- END OF FILE xaos_utils.py ---
