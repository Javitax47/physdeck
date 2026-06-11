# --- START OF FILE feynman_viewer_gui.py ---

import sys
import os
import re
import tkinter as tk
import tkinter.font as tkFont
from tkinter import messagebox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from feynman_data import CONCEPT_DATA, DIAGRAM_DATA_PLACEHOLDER, DIAGRAM_IMAGE_BASE_DIR
from image_viewer import ImageViewer
import theme

class FeynmanDiagramViewerGUI(tk.Toplevel):
    def __init__(self, master=None, diagram_data=None, concept_data=None, image_base_dir=None):
        super().__init__(master)
        self.master_root = master
        self.title("Visor de Diagramas de Feynman")
        self.configure(bg=theme.BG_ROOT)
        self.attributes("-fullscreen", True)

        self.diagram_data = diagram_data if diagram_data is not None else DIAGRAM_DATA_PLACEHOLDER
        self.concept_data = concept_data if concept_data is not None else CONCEPT_DATA
        self.image_base_dir = image_base_dir if image_base_dir is not None else DIAGRAM_IMAGE_BASE_DIR

        self.current_page = 0
        self.total_diagram_pages = len(self.diagram_data)
        self.total_pages = 1 + self.total_diagram_pages

        _default_font_family = "Arial"
        _pixel_font_family = "PixelFont" if "PixelFont" in tkFont.families() else _default_font_family
        
        self.ui_font = (_pixel_font_family, 16)
        self.title_font = (_pixel_font_family, 20, "bold") # Slightly smaller for better fit
        self.text_font = (_default_font_family, 12) # Smaller for more text
        self.concept_tag_font = (_default_font_family, 12, "underline")
        self.nav_button_font = (_pixel_font_family, 16, "bold") # Smaller nav buttons
        self.page_num_font = (_pixel_font_family, 14)
        self.section_header_font = (_pixel_font_family, 15, "bold") 
        self.concept_title_font = (_default_font_family, 12, "bold")

        # --- Main Layout Frames ---
        # Corrected packing order:
        # 1. Return Button (Packed LAST, at the very bottom, after everything else)
        # 2. Navigation Frame (Packed before Return Button)
        # 3. Content Frame (Packed first, fills remaining space above Nav and Return)

        self.content_frame = tk.Frame(self, bg=theme.BG_ROOT)
        # Content frame now fills space ABOVE the nav and return button
        self.content_frame.pack(side="top", fill=tk.BOTH, expand=True, padx=20, pady=(20, 10))

        # Pack the "Return to Main Menu" button *first* with side="bottom"
        # Keyboard hints bar
        hints = tk.Frame(self, bg=theme.BG_CARD, height=22)
        hints.pack(side="bottom", fill="x")
        hints.pack_propagate(False)
        tk.Label(hints,
                 text="◀ ▶ : navegar   Home/End : inicio/fin   Ctrl+F : buscar diagrama   Esc : salir   clic en concepto subrayado : definición",
                 font=("Arial", 9), fg=theme.FG_DIM, bg=theme.BG_CARD).pack(side="left", padx=16)

        self.return_button = tk.Button(self, text="← Volver al Menú Principal", font=self.ui_font,
                                       fg="#f87171", bg=theme.BG_CARD,
                                       activebackground="#1a0808", activeforeground="#ff9090",
                                       command=self._on_close_viewer, relief="flat", bd=0, pady=6)
        self.return_button.pack(side="bottom", fill="x", padx=0)

        # Pack the navigation frame *second* with side="bottom"
        # This will place it *above* the return_button because it's packed later on the same side.
        self.nav_frame = tk.Frame(self, bg=theme.BG_ROOT, height=50) 
        self.nav_frame.pack(side="top", fill="x", pady=(5, 5), padx=20) 

        self.nav_frame.grid_columnconfigure(0, weight=1) 
        self.nav_frame.grid_columnconfigure(1, weight=1) 
        self.nav_frame.grid_columnconfigure(2, weight=1) 

        # --- Navigation Widgets (in self.nav_frame) ---
        self.prev_button = tk.Button(self.nav_frame, text="◀ Anterior",
                                     font=self.nav_button_font,
                                     fg=theme.ACCENT_FEYNMAN, bg=theme.BG_CARD,
                                     activebackground=theme.BG_CARD_HOV, activeforeground=theme.FG_GREEN,
                                     command=self.prev_page, relief="flat", bd=0, padx=10)
        self.prev_button.grid(row=0, column=0, sticky="ew", padx=10, ipady=6)

        self.page_label_button = tk.Button(self.nav_frame, text="",
                                           font=self.page_num_font,
                                           fg=theme.FG_AMBER, bg=theme.BG_CARD,
                                           activebackground=theme.BG_CARD_HOV, activeforeground=theme.FG_PRIMARY,
                                           command=self.show_page_jump_list, relief="flat", bd=0,
                                           cursor="hand2")
        self.page_label_button.grid(row=0, column=1, sticky="ew", padx=10, ipady=6)

        self.next_button = tk.Button(self.nav_frame, text="Siguiente ▶",
                                     font=self.nav_button_font,
                                     fg=theme.ACCENT_FEYNMAN, bg=theme.BG_CARD,
                                     activebackground=theme.BG_CARD_HOV, activeforeground=theme.FG_GREEN,
                                     command=self.next_page, relief="flat", bd=0, padx=10)
        self.next_button.grid(row=0, column=2, sticky="ew", padx=10, ipady=6)
        
        self.image_viewer_instance = None

        # Keyboard navigation
        self.bind("<Left>",  lambda e: self.prev_page())
        self.bind("<Right>", lambda e: self.next_page())
        self.bind("<Escape>", lambda e: self._on_close_viewer())
        self.bind("<Home>",  lambda e: self.go_to_page_by_internal_index(0))
        self.bind("<End>",   lambda e: self.go_to_page_by_internal_index(self.total_pages - 1))
        self.bind("<Control-f>", lambda e: self.show_page_jump_list(focus_search=True))
        self.focus_set()

        self.update_page_content()
        self.protocol("WM_DELETE_WINDOW", self._on_close_viewer)


    def _on_close_viewer(self):
        if self.image_viewer_instance:
            self.image_viewer_instance.destroy_internal_widgets()
            self.image_viewer_instance = None
        
        self.destroy()
        if self.master_root and hasattr(self.master_root, 'winfo_exists') and self.master_root.winfo_exists():
            self.master_root.deiconify()

    def clear_content_frame(self):
        if self.image_viewer_instance:
            self.image_viewer_instance.destroy_internal_widgets()
            self.image_viewer_instance = None
            
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def update_page_content(self):
        self.clear_content_frame()
        self.update_nav_buttons_state()

        page_display_text = f"Página {self.current_page + 1} de {self.total_pages}"
        if self.current_page == 0:
            page_display_text = f"Introducción (Pág. {self.current_page + 1}/{self.total_pages})"
        else:
            diagram_idx = self.current_page -1
            if 0 <= diagram_idx < len(self.diagram_data):
                code = self.diagram_data[diagram_idx].get('code', 'Diagrama')
                page_display_text = f"{code} (Pág. {self.current_page + 1}/{self.total_pages})"
        self.page_label_button.config(text=page_display_text)

        if self.current_page == 0:
            self.display_introduction_page()
        else:
            diagram_index = self.current_page - 1
            if 0 <= diagram_index < len(self.diagram_data):
                self.display_diagram_page_content(self.diagram_data[diagram_index])
            else:
                tk.Label(self.content_frame, text="Error: Página de diagrama no encontrada.",
                         font=self.title_font, fg=theme.FG_RED, bg=theme.BG_ROOT).pack(pady=20, expand=True, fill="both")

    def display_introduction_page(self):
        intro_title_label = tk.Label(self.content_frame, text="Conceptos Clave de Física de Partículas",
                               font=self.title_font, fg=theme.FG_ACCENT, bg=theme.BG_ROOT)
        intro_title_label.pack(pady=(0, 10), fill="x") # Reduced pady

        text_area_container = tk.Frame(self.content_frame, bg=theme.BG_ROOT)
        text_area_container.pack(fill="both", expand=True)

        intro_text_widget = tk.Text(text_area_container, wrap="word", bg=theme.BG_CARD, fg=theme.FG_DIM,
                                    font=self.text_font, relief="flat", highlightthickness=0,
                                    padx=15, pady=10, spacing1=2, spacing3=2) # Reduced spacing slightly

        scrollbar = tk.Scrollbar(text_area_container, command=intro_text_widget.yview,
                                 bg=theme.BG_CARD, troughcolor=theme.BG_ROOT, width=16, activebackground=theme.FG_ACCENT)
        intro_text_widget.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        intro_text_widget.pack(side="left", fill="both", expand=True)

        intro_text_widget.insert("end", "Bienvenido al visor de Diagramas de Feynman.\n", ("intro_main_title",))
        intro_text_widget.tag_configure("intro_main_title", font=(self.title_font[0], self.title_font[1]-2, "bold"), foreground=theme.FG_GREEN, justify="center", spacing3=8)
        intro_text_widget.insert("end", "Para comprender mejor los diagramas y sus explicaciones, es útil revisar los siguientes conceptos fundamentales de la física de partículas:\n\n", ("intro_subtitle",))
        intro_text_widget.tag_configure("intro_subtitle", font=self.text_font, foreground=theme.FG_PRIMARY, spacing3=4)
        
        concept_sections_map = {
            "I. Partículas Fundamentales": ["Quarks", "Leptones", "Bosones de Gauge", "Bosón de Higgs"],
            "II. Interacciones Fundamentales": ["Interacción Electromagnética", "Interacción Fuerte", "Interacción Débil"],
            "III. Conceptos de Diagramas de Feynman": ["Diagramas de Feynman", "Líneas", "Vértices", "Partículas Virtuales", "Tiempo y Espacio", "Canales de Scattering"],
            "IV. Hadrones": ["Hadrones", "Bariones", "Mesones"],
            "V. Fenómenos y Procesos Clave": ["Aniquilación", "Producción de Pares", "FSR", "ISR", "Desintegración", "Mezcla de Partículas", "Diagramas de Bucle", "Pingüinos", "Violación de CP", "Proceso Drell-Yan", "Fusión de Gluones", "Jets", "Partones"],
            "VI. Terminología General y Modelos": ["SM", "BSM", "SUSY", "EDM", "CKM", "Vαβ"]
        }

        intro_text_widget.tag_configure("section_header", font=self.section_header_font, foreground=theme.FG_ACCENT, spacing1=10, spacing3=5, underline=True)
        intro_text_widget.tag_configure("concept_title_intro", font=self.concept_title_font, foreground=theme.FG_GREEN, spacing1=3, lmargin1=15)
        intro_text_widget.tag_configure("concept_explanation_intro", font=self.text_font, foreground=theme.FG_DIM, spacing3=4, lmargin1=30, lmargin2=30, wrap="word")

        for section_title, concept_keys_list in concept_sections_map.items():
            intro_text_widget.insert("end", f"{section_title}\n", ("section_header",))
            if not concept_keys_list:
                 intro_text_widget.insert("end", "   (Sin conceptos listados para esta sección)\n\n", "concept_explanation_intro")
            else:
                for concept_key_item in concept_keys_list:
                    explanation_text = self.concept_data.get(concept_key_item, "Explicación no disponible.")
                    intro_text_widget.insert("end", f"{concept_key_item}:\n", ("concept_title_intro",))
                    intro_text_widget.insert("end", f"  {explanation_text}\n\n", "concept_explanation_intro")
            
        intro_text_widget.config(state="disabled")


    def display_diagram_page_content(self, diagram_info_dict):
        # --- Image Container (Top part, fixed height) ---
        image_container_height = int(self.winfo_screenheight() * 0.38) # Slightly smaller for more text space
        image_container_frame = tk.Frame(self.content_frame, bg=theme.BG_CARD, height=image_container_height)
        image_container_frame.pack(side="top", fill="x", expand=False, pady=(0, 10))
        image_container_frame.pack_propagate(False)

        image_filename = diagram_info_dict.get("filename", "placeholder.png")
        full_image_path = os.path.join(self.image_base_dir, image_filename)
        
        self.image_viewer_instance = ImageViewer(
            image_container_frame, full_image_path, enable_zoom_slider=False
        )

        # --- Text Info Container (Bottom part, scrollable) ---
        text_info_outer_frame = tk.Frame(self.content_frame, bg=theme.BG_ROOT)
        text_info_outer_frame.pack(side="top", fill="both", expand=True)

        text_canvas = tk.Canvas(text_info_outer_frame, bg=theme.BG_ROOT, highlightthickness=0)
        scrollbar_text = tk.Scrollbar(text_info_outer_frame, orient="vertical", command=text_canvas.yview,
                                     bg=theme.BG_CARD, troughcolor=theme.BG_ROOT, width=16, activebackground=theme.FG_ACCENT)
        text_canvas.configure(yscrollcommand=scrollbar_text.set)
        
        scrollbar_text.pack(side="right", fill="y")
        text_canvas.pack(side="left", fill="both", expand=True)

        scrollable_text_frame = tk.Frame(text_canvas, bg=theme.BG_CARD)
        # Ensure the frame expands to the width of the canvas for proper wraplength calculation
        text_canvas_window_id = text_canvas.create_window((0,0), window=scrollable_text_frame, anchor="nw", tags="scrollable_text_frame")


        def _on_text_frame_configure_for_scroll(event_canvas_configure):
            # Configure scrollregion based on the content of scrollable_text_frame
            text_canvas.configure(scrollregion=text_canvas.bbox("all"))
            # Set the width of the scrollable_text_frame to match the canvas width
            # This ensures that Labels with wraplength inside scrollable_text_frame wrap correctly.
            text_canvas.itemconfig(text_canvas_window_id, width=event_canvas_configure.width)

        # Bind to canvas configure event to update inner frame width
        text_canvas.bind("<Configure>", _on_text_frame_configure_for_scroll)
        
        # Diagram Code and Description
        diag_code = diagram_info_dict.get('code', 'N/A')
        desc_title_label = tk.Label(scrollable_text_frame, text=f"Diagrama: {diag_code}",
                                    font=self.title_font, fg=theme.ACCENT_FEYNMAN, bg=theme.BG_CARD,
                                    anchor="w", justify="left", padx=10)
        desc_title_label.pack(side="top", fill="x", pady=(8,3)) # More top padding for title

        desc_content_text = diagram_info_dict.get('description', 'Sin descripción.')
        # For Labels, wraplength needs to be explicitly set. 
        # The width of scrollable_text_frame (set by canvas's width) is a good reference.
        # We might need to subtract scrollbar width and some padding.
        # Initial wraplength, might be refined by the <Configure> event if label is updated.
        desc_content_label = tk.Label(scrollable_text_frame, text=desc_content_text,
                                      font=self.text_font, fg=theme.FG_PRIMARY, bg=theme.BG_CARD, 
                                      anchor="w", justify="left", padx=10,
                                      wraplength=self.winfo_screenwidth() - 80) # Initial guess
        desc_content_label.pack(side="top", fill="x", pady=(0,12))

        # Explanation Title
        expl_title_label = tk.Label(scrollable_text_frame, text="Explicación Detallada:",
                                    font=(self.title_font[0], self.title_font[1]-2, "bold"),
                                    fg=theme.ACCENT_FEYNMAN, bg=theme.BG_CARD, anchor="w", justify="left", padx=10)
        expl_title_label.pack(side="top", fill="x", pady=(10,3))

        # Explanation Text Widget (inside scrollable_text_frame)
        # For tk.Text, set height to a reasonable number of lines and let expand handle vertical space.
        # Horizontal wrapping is automatic.
        explanation_text_widget = tk.Text(scrollable_text_frame, wrap="word", bg=theme.BG_CARD, fg=theme.FG_DIM,
                                          font=self.text_font, relief="flat", highlightthickness=0,
                                          padx=10, pady=5, spacing1=1, spacing3=1, height=15) # Increased height
        explanation_text_widget.pack(side="top", fill="both", expand=True, pady=(0,10))
        
        explanation_raw_text = diagram_info_dict.get('explanation', 'Explicación no disponible.')
        self.format_and_insert_explanation_text(explanation_text_widget, explanation_raw_text)
        explanation_text_widget.config(state="disabled")

        # Force an update of the scrollable_text_frame to get its actual size for scrollregion
        scrollable_text_frame.update_idletasks()
        text_canvas.config(scrollregion=text_canvas.bbox("all"))


    def format_and_insert_explanation_text(self, text_widget, explanation_str):
        text_widget.config(state="normal")
        text_widget.delete("1.0", "end")
        
        for concept_name_key in self.concept_data.keys():
            tag_name_safe = f"concept_{re.sub(r'[^a-zA-Z0-9_]', '_', concept_name_key)}"
            text_widget.tag_configure(tag_name_safe, font=self.concept_tag_font, foreground=theme.FG_CYAN, underline=True)
            text_widget.tag_bind(tag_name_safe, "<Button-1>", 
                                 lambda event, cn=concept_name_key: self.show_concept_popup_window(cn))
            text_widget.tag_bind(tag_name_safe, "<Enter>", lambda e, tw=text_widget: tw.config(cursor="hand2"))
            text_widget.tag_bind(tag_name_safe, "<Leave>", lambda e, tw=text_widget: tw.config(cursor=""))

        sorted_concept_keys = sorted(self.concept_data.keys(), key=len, reverse=True)
        escaped_concept_keys = [re.escape(c) for c in sorted_concept_keys]
        regex_pattern = r'\b(' + '|'.join(escaped_concept_keys) + r')\b'
        compiled_regex = re.compile(regex_pattern, re.IGNORECASE)
        
        last_match_end_idx = 0
        for match_obj in compiled_regex.finditer(explanation_str):
            match_start_idx, match_end_idx = match_obj.span()
            matched_text_segment = match_obj.group(1)
            
            if match_start_idx > last_match_end_idx:
                text_widget.insert("end", explanation_str[last_match_end_idx:match_start_idx])
            
            original_key_for_tag = None
            for key in sorted_concept_keys:
                if key.lower() == matched_text_segment.lower():
                    original_key_for_tag = key
                    break
            
            if original_key_for_tag:
                tag_name_to_apply = f"concept_{re.sub(r'[^a-zA-Z0-9_]', '_', original_key_for_tag)}"
                text_widget.insert("end", matched_text_segment, (tag_name_to_apply,))
            else:
                text_widget.insert("end", matched_text_segment)
            
            last_match_end_idx = match_end_idx
        
        if last_match_end_idx < len(explanation_str):
            text_widget.insert("end", explanation_str[last_match_end_idx:])
        
        text_widget.config(state="disabled")


    def show_concept_popup_window(self, concept_name_str):
        explanation_content = self.concept_data.get(concept_name_str, "Explicación no disponible.")
        
        popup_win = tk.Toplevel(self)
        popup_win.title(f"Detalle: {concept_name_str}")
        popup_win.configure(bg=theme.BG_ROOT)

        parent_width = self.winfo_width()
        parent_height = self.winfo_height()
        popup_width = min(550, int(parent_width * 0.65)) # Slightly narrower
        popup_height = min(350, int(parent_height * 0.55))
        
        x_pos = self.winfo_x() + (parent_width // 2) - (popup_width // 2)
        y_pos = self.winfo_y() + (parent_height // 2) - (popup_height // 2)
        popup_win.geometry(f"{popup_width}x{popup_height}+{x_pos}+{y_pos}")

        popup_win.grab_set()
        popup_win.focus_set()

        title_label_popup = tk.Label(popup_win, text=f"{concept_name_str}:",
                                     font=(self.text_font[0], self.text_font[1]+1, "bold"),
                                     fg=theme.ACCENT_FEYNMAN, bg=theme.BG_ROOT, pady=8, padx=10, anchor="w")
        title_label_popup.pack(fill="x")
        
        text_area_popup = tk.Text(popup_win, wrap="word", bg=theme.BG_CARD, fg=theme.FG_PRIMARY, 
                                  font=self.text_font, relief="flat", padx=10, pady=8,
                                  spacing1=1, spacing3=1)
        text_area_popup.insert("1.0", explanation_content)
        text_area_popup.config(state="disabled")
        text_area_popup.pack(fill="both", expand=True, padx=10, pady=(0,8))

        close_button_popup = tk.Button(popup_win, text="Cerrar",
                                       font=(self.ui_font[0], self.ui_font[1]-3),
                                       fg=theme.FG_ORANGE, bg=theme.BG_BUTTON, activebackground=theme.BG_BUTTON_HOV,
                                       activeforeground=theme.FG_PRIMARY,
                                       command=popup_win.destroy, relief="flat", borderwidth=0, padx=8, pady=4)
        close_button_popup.pack(pady=8)
        
        popup_win.bind("<Escape>", lambda e: popup_win.destroy())


    def show_page_jump_list(self, focus_search=False):
        jump_list_popup = tk.Toplevel(self)
        jump_list_popup.title("Buscar / Saltar a Diagrama")
        jump_list_popup.configure(bg=theme.BG_ROOT)

        parent_w = self.winfo_width()
        parent_h = self.winfo_height()
        popup_w = min(680, int(parent_w * 0.60))
        popup_h = min(500, int(parent_h * 0.70))
        x = self.winfo_x() + (parent_w // 2) - (popup_w // 2)
        y = self.winfo_y() + (parent_h // 2) - (popup_h // 2)
        jump_list_popup.geometry(f"{popup_w}x{popup_h}+{x}+{y}")

        jump_list_popup.grab_set()

        # ── Search bar ────────────────────────────────────────────────────────
        search_row = tk.Frame(jump_list_popup, bg=theme.BG_ROOT)
        search_row.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(search_row, text="Buscar:", font=(self.text_font[0], self.text_font[1]),
                 fg=theme.FG_DIM, bg=theme.BG_ROOT).pack(side="left", padx=(0, 6))
        search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_row, textvariable=search_var,
            font=(self.text_font[0], self.text_font[1]),
            bg=theme.BG_CARD, fg=theme.FG_PRIMARY,
            insertbackground=theme.FG_PRIMARY,
            relief="flat", bd=0, highlightthickness=1,
            highlightcolor=theme.ACCENT_FEYNMAN,
            highlightbackground=theme.BG_CARD)
        search_entry.pack(side="left", fill="x", expand=True, ipady=5)

        # ── Build full item list ──────────────────────────────────────────────
        listbox_font = (self.text_font[0], self.text_font[1] - 1)
        list_frame_container = tk.Frame(jump_list_popup, bg=theme.BG_ROOT)
        list_frame_container.pack(fill="both", expand=True, padx=10, pady=4)

        listbox_jump = tk.Listbox(
            list_frame_container, font=listbox_font,
            bg=theme.BG_CARD, fg=theme.FG_DIM,
            selectbackground=theme.ACCENT_FEYNMAN, selectforeground=theme.BG_ROOT,
            relief="flat", borderwidth=0, activestyle="dotbox",
            exportselection=False, width=70)
        scrollbar_jump = tk.Scrollbar(
            list_frame_container, orient="vertical", command=listbox_jump.yview,
            bg=theme.BG_CARD, troughcolor=theme.BG_ROOT, width=14,
            activebackground=theme.FG_ACCENT)
        listbox_jump.configure(yscrollcommand=scrollbar_jump.set)
        scrollbar_jump.pack(side="right", fill="y")
        listbox_jump.pack(side="left", fill="both", expand=True)

        # Master list: (display_text, internal_page_index)
        all_items = [("Página 1: Introducción a Conceptos", 0)]
        for i, diag_item in enumerate(self.diagram_data):
            code = diag_item.get('code', '')
            desc = diag_item.get('description', 'N/A')
            short = desc[:60] + ("…" if len(desc) > 60 else "")
            all_items.append((f"Pág. {i + 2}: {code} - {short}", i + 1))

        # Mutable list of page indices currently visible in the listbox
        visible_indices = []

        def _rebuild_list(term=""):
            listbox_jump.delete(0, "end")
            visible_indices.clear()
            term_lower = term.lower()
            for display_text, page_idx in all_items:
                if term_lower in display_text.lower():
                    listbox_jump.insert("end", display_text)
                    visible_indices.append(page_idx)

        search_var.trace("w", lambda *_: _rebuild_list(search_var.get()))
        _rebuild_list()  # initial population

        def on_jump_selection(event_ignored=None):
            sel = listbox_jump.curselection()
            if sel:
                page_idx = visible_indices[sel[0]]
                self.go_to_page_by_internal_index(page_idx)
                jump_list_popup.destroy()

        listbox_jump.bind("<<ListboxSelect>>", on_jump_selection)
        listbox_jump.bind("<Double-Button-1>", on_jump_selection)
        listbox_jump.bind("<Return>", on_jump_selection)

        # Arrow keys in search entry move listbox selection
        def _arrow_down(e):
            cur = listbox_jump.curselection()
            nxt = (cur[0] + 1) if cur else 0
            if nxt < listbox_jump.size():
                listbox_jump.selection_clear(0, "end")
                listbox_jump.selection_set(nxt)
                listbox_jump.see(nxt)
        def _arrow_up(e):
            cur = listbox_jump.curselection()
            prev = (cur[0] - 1) if cur else 0
            if prev >= 0:
                listbox_jump.selection_clear(0, "end")
                listbox_jump.selection_set(prev)
                listbox_jump.see(prev)
        search_entry.bind("<Down>", _arrow_down)
        search_entry.bind("<Up>", _arrow_up)
        search_entry.bind("<Return>", on_jump_selection)

        cancel_btn = tk.Button(
            jump_list_popup, text="Cerrar",
            font=(self.ui_font[0], self.ui_font[1] - 3),
            fg=theme.FG_ORANGE, bg=theme.BG_BUTTON,
            activebackground=theme.BG_BUTTON_HOV, activeforeground=theme.FG_PRIMARY,
            command=jump_list_popup.destroy, relief="flat", borderwidth=0, padx=8, pady=4)
        cancel_btn.pack(pady=8)
        jump_list_popup.bind("<Escape>", lambda e: jump_list_popup.destroy())

        if focus_search:
            search_entry.focus_set()
        else:
            jump_list_popup.focus_set()


    def update_nav_buttons_state(self):
        self.prev_button.config(state="normal" if self.current_page > 0 else "disabled")
        self.next_button.config(state="normal" if self.current_page < self.total_pages - 1 else "disabled")

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_page_content()

    def next_page(self):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.update_page_content()

    def go_to_page_by_internal_index(self, internal_page_index):
        if 0 <= internal_page_index < self.total_pages:
            self.current_page = internal_page_index
            self.update_page_content()

# --- END OF FILE feynman_viewer_gui.py ---