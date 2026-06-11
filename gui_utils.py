import tkinter as tk
import numpy as np
import theme


class NuevoGUI(tk.Toplevel):
    """Generic fullscreen submenu with styled card-buttons and optional descriptions."""

    def __init__(self, master=None, nombre=None, nombres_botones=None,
                 funciones=None, descriptions=None, accent=None):
        super().__init__(master)
        self.title(nombre or "Menú")
        self.configure(bg=theme.BG_ROOT)
        self.attributes("-fullscreen", True)

        _accent = accent or theme.FG_ACCENT

        if nombres_botones is None: nombres_botones = []
        if funciones       is None: funciones       = []
        if descriptions    is None: descriptions    = [""] * len(nombres_botones)

        # ── Header ────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg="#0d0d1a", height=60)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=nombre or "Menú",
                 font=theme.FONT_TITLE, fg=_accent, bg="#0d0d1a").pack(
                     side="left", padx=24, pady=14)
        tk.Frame(self, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")

        # ── Button cards ─────────────────────────────────────────────────
        tk.Frame(self, bg=theme.BG_ROOT, height=16).pack()

        for label, func, desc in zip(nombres_botones, funciones, descriptions):
            cmd = func if callable(func) else lambda: None
            self._make_card(label, desc, cmd, _accent)
            tk.Frame(self, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x", padx=24)

        tk.Frame(self, bg=theme.BG_ROOT).pack(fill="both", expand=True)

        # ── Back button ───────────────────────────────────────────────────
        btm = tk.Frame(self, bg="#0d0d1a", height=52)
        btm.pack(fill="x", side="bottom")
        btm.pack_propagate(False)
        tk.Frame(btm, bg=theme.BORDER_SUBTLE, height=1).pack(fill="x")
        back = tk.Button(btm, text="← Volver al Menú Principal",
                         font=theme.FONT_BUTTON, fg=theme.FG_RED, bg="#0d0d1a",
                         activebackground="#1a0808", activeforeground=theme.FG_RED,
                         relief="flat", bd=0, cursor="hand2",
                         command=self.close_gui)
        back.pack(fill="both", expand=True)
        theme.hover(back, "#0d0d1a", "#1a0808", theme.FG_RED, "#ff9090")

        self.protocol("WM_DELETE_WINDOW", self.close_gui)

    def _make_card(self, label, desc, command, accent):
        NORMAL = theme.BG_ROOT
        HOVER  = theme.BG_CARD_HOV

        card = tk.Frame(self, bg=NORMAL, cursor="hand2")
        card.pack(fill="x")

        stripe = tk.Frame(card, bg=accent, width=4)
        stripe.pack(side="left", fill="y")

        txt = tk.Frame(card, bg=NORMAL, pady=14, padx=20)
        txt.pack(side="left", fill="both", expand=True)

        lbl = tk.Label(txt, text=label,
                       font=theme.FONT_SECTION, fg=theme.FG_PRIMARY,
                       bg=NORMAL, anchor="w")
        lbl.pack(fill="x")

        lbl_d = None
        if desc:
            lbl_d = tk.Label(txt, text=desc,
                              font=theme.FONT_SMALL, fg=theme.FG_DIM,
                              bg=NORMAL, anchor="w")
            lbl_d.pack(fill="x", pady=(2, 0))

        arrow = tk.Label(card, text="›", font=("Arial", 26),
                         fg="#333355", bg=NORMAL, padx=20)
        arrow.pack(side="right")

        tracked = [card, stripe, txt, lbl, arrow] + ([lbl_d] if lbl_d else [])

        def on_enter(e):
            for w in tracked:
                try: w.config(bg=HOVER)
                except tk.TclError: pass
            arrow.config(fg=accent)

        def on_leave(e):
            for w in tracked:
                try: w.config(bg=NORMAL)
                except tk.TclError: pass
            arrow.config(fg="#333355")

        for w in tracked:
            w.bind("<Enter>", on_enter, add="+")
            w.bind("<Leave>", on_leave, add="+")
            w.bind("<Button-1>", lambda e, c=command: c(), add="+")

    def close_gui(self):
        master = self.master
        try:
            self.attributes("-fullscreen", False)
        except Exception:
            pass
        self.destroy()
        try:
            if master and master.winfo_exists():
                master.deiconify()
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────────────────────
# ValueAdjuster
# ─────────────────────────────────────────────────────────────────────────────

class ValueAdjuster(tk.Frame):
    def __init__(self, master, label_text, initial_value, min_val, max_val, step,
                 display_format="{:.1f}", is_int=False, font=None, label_width=14,
                 desc_text=None, desc_font=None):
        super().__init__(master, bg=theme.BG_ROOT)
        self.value = initial_value
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
        self.display_format = display_format
        self.is_int = is_int
        self.font = font or theme.FONT_BODY
        self.desc_font = desc_font or theme.FONT_SMALL
        self.label_width = label_width

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Label + description
        ldf = tk.Frame(self, bg=theme.BG_ROOT)
        tk.Label(ldf, text=label_text, font=self.font,
                 fg=theme.FG_PRIMARY, bg=theme.BG_ROOT,
                 width=self.label_width, anchor="w", justify="left").pack(
                     side="top", anchor="w", fill="x", pady=(0, 2))
        if desc_text:
            try:
                wrap = max(150, int(self.winfo_screenwidth() * 0.4))
            except Exception:
                wrap = 280
            tk.Label(ldf, text=desc_text, font=self.desc_font,
                     fg=theme.FG_DIM, bg=theme.BG_ROOT,
                     wraplength=wrap, justify="left", anchor="nw").pack(
                         side="top", padx=(6, 0), anchor="w", fill="x")
        ldf.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Controls
        cf = tk.Frame(self, bg=theme.BG_ROOT)
        btn_kw = dict(font=self.font, fg=theme.FG_AMBER, bg=theme.BG_BUTTON,
                      activebackground=theme.BG_BUTTON_HOV, activeforeground=theme.FG_AMBER,
                      relief="flat", bd=0, width=3, height=1, cursor="hand2")
        tk.Button(cf, text="−", command=self.decrease, **btn_kw).pack(side="left", padx=3)
        self.value_label = tk.Label(cf, text=self.display_format.format(self.value),
                                    font=self.font, fg=theme.FG_GREEN,
                                    bg=theme.BG_INPUT, width=7,
                                    relief="flat", bd=0, padx=6)
        self.value_label.pack(side="left", padx=3)
        tk.Button(cf, text="+", command=self.increase, **btn_kw).pack(side="left", padx=3)
        cf.grid(row=0, column=1, sticky="ne")

    def _round(self, v):
        if self.is_int:
            return int(round(v))
        prec = 1
        if self.step != 0 and abs(self.step) < 1:
            prec = max(0, -int(np.floor(np.log10(abs(self.step))))) + 1
        return round(v, prec)

    def increase(self):
        self.value = self._round(min(self.max_val, self.value + self.step))
        self.value_label.config(text=self.display_format.format(self.value))

    def decrease(self):
        self.value = self._round(max(self.min_val, self.value - self.step))
        self.value_label.config(text=self.display_format.format(self.value))

    def get(self):
        return self.value
