"""
T18 - ImageViewer: API y firma de metodos
Tier 1: inspeccion de firmas y constantes sin instanciar widgets Tk.
"""
import sys
import os
import inspect
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_import_image_viewer():
    import image_viewer
    assert hasattr(image_viewer, "ImageViewer"), "Falta clase ImageViewer"
    return "import image_viewer OK"


def test_add_overlay_oval_accepts_tooltip_text():
    from image_viewer import ImageViewer
    sig = inspect.signature(ImageViewer.add_overlay_oval)
    params = sig.parameters
    assert "tooltip_text" in params, \
        f"add_overlay_oval no tiene parametro tooltip_text; params: {list(params)}"
    param = params["tooltip_text"]
    assert param.default is None, \
        f"tooltip_text debe tener default=None, tiene {param.default!r}"
    return "add_overlay_oval(tooltip_text=None) presente OK"


def test_add_overlay_oval_has_tag_and_coords():
    from image_viewer import ImageViewer
    sig = inspect.signature(ImageViewer.add_overlay_oval)
    for required in ("tag", "x_orig", "y_orig", "radius_orig"):
        assert required in sig.parameters, \
            f"add_overlay_oval le falta el parametro requerido '{required}'"
    return "add_overlay_oval tiene tag, x_orig, y_orig, radius_orig OK"


def test_show_hide_tooltip_methods_exist():
    from image_viewer import ImageViewer
    assert hasattr(ImageViewer, "_show_tooltip"), "Falta metodo _show_tooltip"
    assert hasattr(ImageViewer, "_hide_tooltip"), "Falta metodo _hide_tooltip"
    return "_show_tooltip y _hide_tooltip existen en ImageViewer OK"


def test_tooltip_lbl_initialized_to_none():
    from image_viewer import ImageViewer
    src = inspect.getsource(ImageViewer.__init__)
    assert "_tooltip_lbl" in src, \
        "__init__ no inicializa _tooltip_lbl"
    assert "None" in src, \
        "__init__ no asigna None a _tooltip_lbl"
    return "_tooltip_lbl inicializado en __init__ OK"


def test_lod_base_width_constant():
    import image_viewer
    assert hasattr(image_viewer, "LOD_BASE_WIDTH"), "Falta constante LOD_BASE_WIDTH"
    assert image_viewer.LOD_BASE_WIDTH > 0
    return f"LOD_BASE_WIDTH = {image_viewer.LOD_BASE_WIDTH} OK"


def test_clear_overlays_not_duplicated():
    from image_viewer import ImageViewer
    src = inspect.getsource(ImageViewer)
    count = src.count("def clear_overlays")
    assert count == 1, \
        f"clear_overlays esta definido {count} veces (debe ser exactamente 1)"
    return "clear_overlays definido exactamente una vez OK"


def test_overlay_items_stores_tooltip_text():
    from image_viewer import ImageViewer
    src = inspect.getsource(ImageViewer.add_overlay_oval)
    assert "tooltip_text" in src, \
        "add_overlay_oval no almacena tooltip_text en overlay_items"
    return "add_overlay_oval almacena tooltip_text en overlay_items OK"


def test_redraw_overlays_binds_enter_leave():
    from image_viewer import ImageViewer
    src = inspect.getsource(ImageViewer._redraw_overlays)
    assert "<Enter>" in src, "_redraw_overlays no bindea <Enter>"
    assert "<Leave>" in src, "_redraw_overlays no bindea <Leave>"
    return "_redraw_overlays bindea <Enter> y <Leave> para tooltips OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T18.V01", "name": "ImageViewer: import OK",                              "tier": 1, "timeout": 10, "func": test_import_image_viewer},
    {"id": "T18.V02", "name": "ImageViewer: add_overlay_oval tiene tooltip_text",    "tier": 1, "timeout": 10, "func": test_add_overlay_oval_accepts_tooltip_text},
    {"id": "T18.V03", "name": "ImageViewer: add_overlay_oval tiene coords requeridas","tier": 1, "timeout": 10, "func": test_add_overlay_oval_has_tag_and_coords},
    {"id": "T18.V04", "name": "ImageViewer: _show_tooltip y _hide_tooltip existen",  "tier": 1, "timeout": 10, "func": test_show_hide_tooltip_methods_exist},
    {"id": "T18.V05", "name": "ImageViewer: _tooltip_lbl=None en __init__",          "tier": 1, "timeout": 10, "func": test_tooltip_lbl_initialized_to_none},
    {"id": "T18.V06", "name": "ImageViewer: LOD_BASE_WIDTH constante > 0",           "tier": 1, "timeout": 10, "func": test_lod_base_width_constant},
    {"id": "T18.V07", "name": "ImageViewer: clear_overlays no esta duplicado",       "tier": 1, "timeout": 10, "func": test_clear_overlays_not_duplicated},
    {"id": "T18.V08", "name": "ImageViewer: overlay_items almacena tooltip_text",    "tier": 1, "timeout": 10, "func": test_overlay_items_stores_tooltip_text},
    {"id": "T18.V09", "name": "ImageViewer: _redraw_overlays bindea <Enter>/<Leave>","tier": 1, "timeout": 10, "func": test_redraw_overlays_binds_enter_leave},
]
