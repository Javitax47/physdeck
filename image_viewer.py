
import tkinter as tk
from tkinter import Scale
from PIL import Image, ImageTk
import os
import traceback
import math

try:
    from PIL import Image as PIL_Image_Module
    PIL_Image_Module.MAX_IMAGE_PIXELS = None
except Exception:
    pass

LOD_BASE_WIDTH = 2048
MAX_WORKING_IMAGE_PIXELS = 24 * 1024 * 1024

class ImageViewer:

    def _create_image_pyramid(self, full_res_image):
        self.image_levels = [full_res_image]
        current_image = full_res_image
        while current_image.width > LOD_BASE_WIDTH:
            new_width = current_image.width // 2
            new_height = current_image.height // 2
            if new_width < LOD_BASE_WIDTH / 2:
                break
            current_image = current_image.resize((new_width, new_height), PIL_Image_Module.Resampling.LANCZOS)
            self.image_levels.append(current_image)
        self.image_levels.reverse()
        
    def _select_best_image_level(self):
        if not self.image_levels:
            return None
        target_display_width = self.original_full_res_size[0] * self.zoom_factor
        for level in self.image_levels:
            if level.width >= target_display_width:
                return level
        return self.image_levels[-1]
    
    def _update_zoom_from_slider(self, slider_value_str):
        slider_value = float(slider_value_str)
        log_zoom = self.min_log_zoom + (slider_value / 100.0) * (self.max_log_zoom - self.min_log_zoom)
        return 10**log_zoom

    def _update_slider_from_zoom(self):
        if not self.zoom_slider_widget: return
        clamped_zoom = max(10**self.min_log_zoom, min(self.zoom_factor, 10**self.max_log_zoom))
        log_zoom = math.log10(clamped_zoom)
        slider_value = 100.0 * (log_zoom - self.min_log_zoom) / (self.max_log_zoom - self.min_log_zoom)
        self.slider_var.set(slider_value)

    def on_zoom_slider_change(self, slider_value_str):
        new_zoom = self._update_zoom_from_slider(slider_value_str)
        canvas_center_x = self.canvas.winfo_width() / 2
        canvas_center_y = self.canvas.winfo_height() / 2
        img_center_x, img_center_y = self.canvas_to_original_image_coords(canvas_center_x, canvas_center_y)
        if img_center_x is not None and img_center_y is not None:
             self.set_zoom_at_point(new_zoom, img_center_x, img_center_y, update_slider=False)
        else:
             self.set_zoom(new_zoom, update_slider=False)

    def on_canvas_resize(self, event=None):
        self.update_display()
        
    def _display_error_on_canvas(self, message, color):
        if self.canvas_image_id: self.canvas.delete(self.canvas_image_id)
        self.canvas_image_id = None; self.photo_image = None
        self.canvas.after(10, lambda: self._draw_error_text(message, color))

    def _draw_error_text(self, message, color):
        if not hasattr(self.canvas, 'winfo_exists') or not self.canvas.winfo_exists(): return
        canvas_width = self.canvas.winfo_width(); canvas_height = self.canvas.winfo_height()
        if canvas_width > 1 and canvas_height > 1 :
            self.canvas.delete("error_message")
            self.canvas.create_text(
                canvas_width / 2, canvas_height / 2,
                text=message, fill=color, font=("Arial", 12),
                anchor="center", width=canvas_width - 20, tags="error_message"
            )
        else:
            self.canvas.after(50, lambda: self._draw_error_text(message, color))

    def __init__(self, root_container, image_path, initial_zoom_factor=1.0, enable_zoom_slider=True):
        self.root_container = root_container
        self.image_levels = []
        self.original_full_res_size = (0, 0)
        self.processed_image = None
        self.photo_image = None
        self.canvas_image_id = None
        self.effect_mask = None
        self.zoom_factor = initial_zoom_factor
        self.pan_offset_x = 0; self.pan_offset_y = 0
        self.last_drag_x = 0; self.last_drag_y = 0
        self.overlay_items = {}
        self.pil_overlays = {}
        self._external_click_handler = None
        self._tooltip_lbl = None
        self.canvas = tk.Canvas(self.root_container, bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.zoom_slider_widget = None

        self.min_log_zoom = math.log10(0.05)
        self.max_log_zoom = math.log10(50.0)

        if enable_zoom_slider:
            self.slider_var = tk.DoubleVar()
            self.zoom_slider_widget = Scale(self.root_container, from_=0, to=100, resolution=0.1,
                                     orient=tk.HORIZONTAL, label="Zoom", bg="black", fg="cyan",
                                     troughcolor="#333333", highlightbackground="black",
                                     activebackground="#004040", command=self.on_zoom_slider_change,
                                     variable=self.slider_var, showvalue=False)
            self._update_slider_from_zoom()
            self.zoom_slider_widget.pack(fill=tk.X, pady=(5,0), side="bottom")
        
        try:
            full_res_image = PIL_Image_Module.open(image_path)
            if full_res_image.mode != 'RGB':
                full_res_image = full_res_image.convert('RGB')
            self.original_full_res_size = full_res_image.size
            self._create_image_pyramid(full_res_image)
        except FileNotFoundError:
            self._display_error_on_canvas(f"Imagen no encontrada:\n{os.path.basename(image_path)}", "orange")
        except Exception as e:
            self._display_error_on_canvas(f"Error al cargar imagen: {e}", "red")
            traceback.print_exc()
            return

        self.canvas.bind("<ButtonPress-1>", self.on_canvas_press)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag_pan)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<Button-4>", self.on_mouse_wheel)
        self.canvas.bind("<Button-5>", self.on_mouse_wheel)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.canvas.after(10, self.center_image_on_load)

    @property
    def original_image(self):
        return self.image_levels[-1] if self.image_levels else None

    def set_effect_mask(self, mask_image=None, clear=False):
        if clear:
            self.effect_mask = None
        elif mask_image and self.original_full_res_size == mask_image.size and mask_image.mode == 'L':
            self.effect_mask = mask_image
        elif mask_image:
            print(f"ImageViewer ERROR: La máscara de efectos tiene un tamaño/modo incorrecto.")
            self.effect_mask = None
        self.update_display()

    def update_display(self):
        if not self.image_levels: return
        canvas_w = self.canvas.winfo_width(); canvas_h = self.canvas.winfo_height()
        if canvas_w <= 1 or canvas_h <= 1:
            self.canvas.after(50, self.update_display); return
        
        current_level_image = self._select_best_image_level()
        level_scale = current_level_image.width / self.original_full_res_size[0]
        
        pan_offset_x_level = self.pan_offset_x * level_scale
        pan_offset_y_level = self.pan_offset_y * level_scale
        zoom_factor_level = self.zoom_factor / level_scale
        
        img_w, img_h = current_level_image.size
        
        view_x1 = pan_offset_x_level; view_y1 = pan_offset_y_level
        view_x2 = pan_offset_x_level + canvas_w / zoom_factor_level
        view_y2 = pan_offset_y_level + canvas_h / zoom_factor_level

        crop_x1 = max(0, math.floor(view_x1)); crop_y1 = max(0, math.floor(view_y1))
        crop_x2 = min(img_w, math.ceil(view_x2)); crop_y2 = min(img_h, math.ceil(view_y2))

        if crop_x1 >= crop_x2 or crop_y1 >= crop_y2: return

        cropped_level = current_level_image.crop((crop_x1, crop_y1, crop_x2, crop_y2))
        
        image_to_resize = cropped_level
        if self.effect_mask:
            try:
                top_level_width = self.image_levels[-1].size[0]
                full_res_scale = self.original_full_res_size[0] / top_level_width
                mask_at_level = self.effect_mask.resize(current_level_image.size, PIL_Image_Module.Resampling.BILINEAR)
                cropped_mask = mask_at_level.crop((crop_x1, crop_y1, crop_x2, crop_y2))
                gray_crop = cropped_level.convert('L').convert('RGB')
                image_to_resize = PIL_Image_Module.composite(gray_crop, cropped_level, cropped_mask)
            except Exception as e_mask:
                print(f"ImageViewer ERROR: Fallo al aplicar máscara: {e_mask}")

        display_w = int((crop_x2 - crop_x1) * zoom_factor_level)
        display_h = int((crop_y2 - crop_y1) * zoom_factor_level)

        if display_w <= 0 or display_h <= 0: return
        
        resampler = PIL_Image_Module.Resampling.BICUBIC if self.zoom_factor > 1.0 else PIL_Image_Module.Resampling.BILINEAR

        self.processed_image = image_to_resize.resize((display_w, display_h), resampler)
        self.photo_image = ImageTk.PhotoImage(master=self.canvas, image=self.processed_image)
        self.canvas.delete("error_message")
        
        canvas_draw_x = (0 - view_x1) * zoom_factor_level if view_x1 < 0 else 0
        canvas_draw_y = (0 - view_y1) * zoom_factor_level if view_y1 < 0 else 0
        
        if self.canvas_image_id:
            self.canvas.coords(self.canvas_image_id, canvas_draw_x, canvas_draw_y)
            self.canvas.itemconfig(self.canvas_image_id, image=self.photo_image)
        else:
            self.canvas_image_id = self.canvas.create_image(
                canvas_draw_x, canvas_draw_y, anchor="nw", image=self.photo_image, tags="main_image")
        self._redraw_overlays()
    
    def center_image_on_load(self):
        if not self.image_levels: return
        canvas_w = self.canvas.winfo_width(); canvas_h = self.canvas.winfo_height()
        if canvas_w <= 1 or canvas_h <= 1:
            self.canvas.after(20, self.center_image_on_load); return
        img_w, img_h = self.original_full_res_size
        if img_w == 0 or img_h == 0 or self.zoom_factor == 0:
            self.update_display(); return
        self.pan_offset_x = (img_w / 2.0) - (canvas_w / (2.0 * self.zoom_factor))
        self.pan_offset_y = (img_h / 2.0) - (canvas_h / (2.0 * self.zoom_factor))
        self.update_display()

    def on_canvas_press(self, event):
        self.last_drag_x = event.x; self.last_drag_y = event.y
        if hasattr(self, '_external_click_handler') and callable(self._external_click_handler):
            orig_x, orig_y = self.canvas_to_original_image_coords(event.x, event.y)
            self._external_click_handler(event, orig_x, orig_y)

    def on_canvas_drag_pan(self, event):
        if not self.image_levels: return
        dx = event.x - self.last_drag_x; dy = event.y - self.last_drag_y
        if self.zoom_factor == 0: return
        self.pan_offset_x -= dx / self.zoom_factor
        self.pan_offset_y -= dy / self.zoom_factor
        self.last_drag_x = event.x; self.last_drag_y = event.y
        self.update_display()
        
    def on_mouse_wheel(self, event):
        if not self.image_levels: return
        zoom_delta_factor = 1.15
        center_x_orig, center_y_orig = self.canvas_to_original_image_coords(event.x, event.y)
        if center_x_orig is None or center_y_orig is None:
            img_w, img_h = self.original_full_res_size
            center_x_orig, center_y_orig = img_w / 2, img_h / 2
        if event.num == 4 or event.delta > 0:
            new_zoom = self.zoom_factor * zoom_delta_factor
        elif event.num == 5 or event.delta < 0:
            new_zoom = self.zoom_factor / zoom_delta_factor
        else: return
        self.set_zoom_at_point(new_zoom, center_x_orig, center_y_orig)

    def set_zoom(self, new_zoom_factor, update_slider=True):
        if not self.image_levels: return
        canvas_center_x = self.canvas.winfo_width() / 2
        canvas_center_y = self.canvas.winfo_height() / 2
        img_center_x, img_center_y = self.canvas_to_original_image_coords(canvas_center_x, canvas_center_y)
        if img_center_x is None or img_center_y is None:
            img_center_x, img_center_y = self.original_full_res_size
            img_center_x /= 2; img_center_y /= 2
        self.set_zoom_at_point(new_zoom_factor, img_center_x, img_center_y, update_slider)

    def set_zoom_at_point(self, new_zoom_factor, image_point_x, image_point_y, update_slider=True):
        if not self.image_levels: return
        old_zoom = self.zoom_factor
        self.zoom_factor = max(10**self.min_log_zoom, min(new_zoom_factor, 10**self.max_log_zoom))
        if abs(old_zoom) < 1e-9 or abs(self.zoom_factor) < 1e-9:
            self.update_display(); return
        self.pan_offset_x = image_point_x - (image_point_x - self.pan_offset_x) * (old_zoom / self.zoom_factor)
        self.pan_offset_y = image_point_y - (image_point_y - self.pan_offset_y) * (old_zoom / self.zoom_factor)
        if update_slider: self._update_slider_from_zoom()
        self.update_display()

    def canvas_to_original_image_coords(self, canvas_x, canvas_y):
        if not self.image_levels or abs(self.zoom_factor) < 1e-9: return None, None
        return self.pan_offset_x + (canvas_x / self.zoom_factor), self.pan_offset_y + (canvas_y / self.zoom_factor)

    def original_image_to_canvas_coords(self, original_x, original_y):
        if not self.image_levels: return None, None
        return (original_x - self.pan_offset_x) * self.zoom_factor, (original_y - self.pan_offset_y) * self.zoom_factor

    def _show_tooltip(self, text, canvas_x, canvas_y):
        if self._tooltip_lbl is None or not self._tooltip_lbl.winfo_exists():
            self._tooltip_lbl = tk.Label(
                self.canvas, text="",
                font=("Arial", 10), bg="#1a2744", fg="#e2e8f0",
                padx=9, pady=6, justify="left", relief="solid", bd=1)
        self._tooltip_lbl.config(text=text)
        self._tooltip_lbl.update_idletasks()
        tw = self._tooltip_lbl.winfo_reqwidth()
        th = self._tooltip_lbl.winfo_reqheight()
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        tx = canvas_x + 14
        ty = canvas_y + 14
        if tx + tw + 4 > cw: tx = canvas_x - tw - 10
        if ty + th + 4 > ch: ty = canvas_y - th - 10
        self._tooltip_lbl.place(x=max(2, tx), y=max(2, ty))
        self._tooltip_lbl.lift()

    def _hide_tooltip(self):
        if self._tooltip_lbl and self._tooltip_lbl.winfo_exists():
            self._tooltip_lbl.place_forget()

    def add_overlay_oval(self, tag, x_orig, y_orig, radius_orig, tooltip_text=None, **options):
        if not self.image_levels: return
        coords_orig = [x_orig - radius_orig, y_orig - radius_orig, x_orig + radius_orig, y_orig + radius_orig]
        self.overlay_items[tag] = {
            "type": "oval", "coords_orig": coords_orig, "options": options,
            "canvas_id": None, "tooltip_text": tooltip_text}
        self._redraw_overlays()

    def add_overlay_marker(self, tag, x_orig, y_orig, size_orig=None, screen_size_px=None, color="red", **options):
        default_options = {"fill": color, "outline": "white", "width": 1}
        default_options.update(options)
        if screen_size_px is not None:
            self.overlay_items[tag] = {
                "type": "oval_screen_const",
                "center_orig": (x_orig, y_orig),
                "screen_size_px": screen_size_px,
                "coords_orig": [x_orig - screen_size_px, y_orig - screen_size_px,
                               x_orig + screen_size_px, y_orig + screen_size_px],
                "options": default_options,
                "canvas_id": None,
                "tooltip_text": None,
            }
            self._redraw_overlays()
        else:
            if size_orig is None:
                size_orig = 5
            self.add_overlay_oval(tag, x_orig, y_orig, size_orig, **default_options)
        
    def remove_overlay(self, tag):
        if tag in self.overlay_items:
            item_data = self.overlay_items.pop(tag)
            canvas_id = item_data.get("canvas_id")
            if canvas_id and self.canvas.winfo_exists():
                try:
                    self.canvas.delete(canvas_id)
                except tk.TclError:
                    pass

    def clear_overlays(self, prefix_tag=None):
        tags_to_delete = [tag for tag in self.overlay_items if prefix_tag is None or tag.startswith(prefix_tag)]
        for tag in tags_to_delete:
            item_data = self.overlay_items.pop(tag)
            if item_data.get("canvas_id") and self.canvas.winfo_exists():
                try: self.canvas.delete(item_data["canvas_id"])
                except tk.TclError: pass
        self._redraw_overlays()

    def _redraw_overlays(self):
        if not self.image_levels or not self.canvas.winfo_exists(): return
        for tag, item_data in self.overlay_items.items():
            if item_data.get("canvas_id"):
                try: self.canvas.delete(item_data["canvas_id"])
                except tk.TclError: pass
            if item_data.get("type") == "oval_screen_const" and self.zoom_factor > 1e-6:
                cx, cy = item_data["center_orig"]
                screen_r = item_data["screen_size_px"]
                c_cx, c_cy = self.original_image_to_canvas_coords(cx, cy)
                if c_cx is None:
                    item_data["canvas_id"] = None
                    continue
                c_x1, c_y1 = c_cx - screen_r, c_cy - screen_r
                c_x2, c_y2 = c_cx + screen_r, c_cy + screen_r
            else:
                coords_orig = item_data["coords_orig"]
                c_x1, c_y1 = self.original_image_to_canvas_coords(coords_orig[0], coords_orig[1])
                c_x2, c_y2 = self.original_image_to_canvas_coords(coords_orig[2], coords_orig[3])
            if c_x1 is not None and abs(c_x2 - c_x1) >= 1 and abs(c_y2 - c_y1) >= 1:
                try:
                    new_id = self.canvas.create_oval(c_x1, c_y1, c_x2, c_y2, **item_data["options"])
                    self.overlay_items[tag]["canvas_id"] = new_id
                    tt = item_data.get("tooltip_text")
                    if tt:
                        self.canvas.tag_bind(new_id, "<Enter>",
                            lambda e, t=tt: self._show_tooltip(t, e.x, e.y))
                        self.canvas.tag_bind(new_id, "<Leave>",
                            lambda e: self._hide_tooltip())
                        self.canvas.tag_bind(new_id, "<Motion>",
                            lambda e, t=tt: self._show_tooltip(t, e.x, e.y))
                except tk.TclError: pass
    
    def set_external_click_handler(self, handler_function):
        self._external_click_handler = handler_function

    def destroy_internal_widgets(self):
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            self.clear_overlays()
            if self.zoom_slider_widget: self.zoom_slider_widget.destroy()
            self.canvas.destroy()
        self.photo_image = None
        self.image_levels = []
        self.processed_image = None
        self.overlay_items.clear()
        self.pil_overlays.clear()
        self._external_click_handler = None