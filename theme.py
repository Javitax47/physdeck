"""Shared visual theme constants and helpers for PhysDeck."""
import tkinter as tk

# --- Color Palette ---
BG_ROOT       = "#0a0a0f"
BG_CARD       = "#12121c"
BG_CARD_HOV   = "#1c1c2e"
BG_BUTTON     = "#1a1a2a"
BG_BUTTON_HOV = "#26263e"
BG_BUTTON_ACT = "#30305a"
BG_INPUT      = "#111120"
BG_STATUS     = "#0d0d18"

FG_PRIMARY    = "#e2e2ff"
FG_DIM        = "#7070a0"
FG_ACCENT     = "#38bdf8"   # sky-blue
FG_VIOLET     = "#a78bfa"   # violet
FG_GREEN      = "#34d399"   # emerald
FG_AMBER      = "#fbbf24"   # amber
FG_RED        = "#f87171"   # red
FG_ORANGE     = "#fb923c"   # orange
FG_CYAN       = "#22d3ee"   # cyan

BORDER_SUBTLE = "#1e1e38"
BORDER_BRIGHT = "#38bdf8"

# --- Module accent colors ---
ACCENT_CORSIKA  = "#38bdf8"  # sky
ACCENT_QM       = "#a78bfa"  # violet
ACCENT_FEYNMAN  = "#34d399"  # emerald
ACCENT_NUKE     = "#f87171"  # red
ACCENT_MOTOR    = "#fbbf24"  # amber
ACCENT_XAOS     = "#fb923c"  # orange

# --- Typography ---
FONT_HERO    = ("Arial", 32, "bold")
FONT_TITLE   = ("Arial", 22, "bold")
FONT_SECTION = ("Arial", 18, "bold")
FONT_BUTTON  = ("Arial", 17, "bold")
FONT_BODY    = ("Arial", 13)
FONT_SMALL   = ("Arial", 11)
FONT_TINY    = ("Arial", 9)
FONT_MONO    = ("Courier", 12)

# --- Helpers ---

def hover(widget, bg_normal, bg_hover, fg_normal=None, fg_hover=None):
    """Attach Enter/Leave hover color change to a widget."""
    def _enter(e):
        try:
            kw = {"bg": bg_hover}
            if fg_hover: kw["fg"] = fg_hover
            widget.config(**kw)
        except tk.TclError:
            pass
    def _leave(e):
        try:
            kw = {"bg": bg_normal}
            if fg_normal: kw["fg"] = fg_normal
            widget.config(**kw)
        except tk.TclError:
            pass
    widget.bind("<Enter>", _enter, add="+")
    widget.bind("<Leave>", _leave, add="+")


def propagate_hover(widgets_list, bg_normal, bg_hover):
    """Apply coordinated hover across multiple widgets (e.g. a card row)."""
    def _enter(e):
        for w in widgets_list:
            try: w.config(bg=bg_hover)
            except tk.TclError: pass
    def _leave(e):
        for w in widgets_list:
            try: w.config(bg=bg_normal)
            except tk.TclError: pass
    for w in widgets_list:
        w.bind("<Enter>", _enter, add="+")
        w.bind("<Leave>", _leave, add="+")


def hsep(parent, color=BORDER_SUBTLE, pady=6, padx=20):
    """Thin horizontal separator."""
    f = tk.Frame(parent, bg=color, height=1)
    f.pack(fill="x", padx=padx, pady=pady)
    return f


def section_label(parent, text, fg=FG_DIM, font=FONT_SMALL, **kw):
    lbl = tk.Label(parent, text=text.upper(), font=font,
                   fg=fg, bg=parent.cget("bg"), anchor="w", **kw)
    lbl.pack(fill="x", padx=24, pady=(10, 2))
    return lbl
