"""Minimal pycairo-compatible shim over libcairo via ctypes (only the API the reel scripts use)."""
import ctypes as C, ctypes.util

_lib = C.CDLL(ctypes.util.find_library("cairo") or "libcairo.so.2")
D, I, P = C.c_double, C.c_int, C.c_void_p

def _f(name, res, *args):
    fn = getattr(_lib, name); fn.restype = res; fn.argtypes = list(args); return fn

FORMAT_ARGB32 = 0
ANTIALIAS_BEST = 6
FILTER_BEST = 2
FONT_SLANT_NORMAL = 0
FONT_WEIGHT_NORMAL, FONT_WEIGHT_BOLD = 0, 1
LINE_CAP_BUTT, LINE_CAP_ROUND, LINE_CAP_SQUARE = 0, 1, 2
LINE_JOIN_MITER, LINE_JOIN_ROUND, LINE_JOIN_BEVEL = 0, 1, 2

_surf_create = _f("cairo_image_surface_create", P, I, I, I)
_surf_create_data = _f("cairo_image_surface_create_for_data", P, P, I, I, I, I)
_surf_data = _f("cairo_image_surface_get_data", P, P)
_surf_stride = _f("cairo_image_surface_get_stride", I, P)
_surf_h = _f("cairo_image_surface_get_height", I, P)
_surf_flush = _f("cairo_surface_flush", None, P)
_surf_png = _f("cairo_surface_write_to_png", I, P, C.c_char_p)
_surf_destroy = _f("cairo_surface_destroy", None, P)
_stride_for = _f("cairo_format_stride_for_width", I, I, I)


class ImageSurface:
    def __init__(self, fmt, w, h, _ptr=None, _keep=None):
        self._p = _ptr or _surf_create(fmt, w, h); self._keep = _keep

    @staticmethod
    def format_stride_for_width(fmt, w): return _stride_for(fmt, w)

    @classmethod
    def create_for_data(cls, data, fmt, w, h, stride):
        buf = (C.c_ubyte * len(data)).from_buffer(data)
        return cls(fmt, w, h, _surf_create_data(C.addressof(buf), fmt, w, h, stride), (data, buf))

    def get_data(self):
        _surf_flush(self._p)
        n = _surf_stride(self._p) * _surf_h(self._p)
        return memoryview((C.c_ubyte * n).from_address(_surf_data(self._p)))

    def write_to_png(self, path): _surf_png(self._p, path.encode())

    def __del__(self):
        try: _surf_destroy(self._p)
        except Exception: pass


_pat_lin = _f("cairo_pattern_create_linear", P, D, D, D, D)
_pat_rad = _f("cairo_pattern_create_radial", P, D, D, D, D, D, D)
_pat_stop = _f("cairo_pattern_add_color_stop_rgba", None, P, D, D, D, D, D)
_pat_filter = _f("cairo_pattern_set_filter", None, P, I)
_pat_destroy = _f("cairo_pattern_destroy", None, P)
_pat_ref = _f("cairo_pattern_reference", P, P)


class _Pattern:
    def __init__(self, p): self._p = p
    def add_color_stop_rgba(self, o, r, g, b, a=1.0): _pat_stop(self._p, o, r, g, b, a)
    def add_color_stop_rgb(self, o, r, g, b): _pat_stop(self._p, o, r, g, b, 1.0)
    def set_filter(self, f): _pat_filter(self._p, f)
    def __del__(self):
        try: _pat_destroy(self._p)
        except Exception: pass

class LinearGradient(_Pattern):
    def __init__(self, x0, y0, x1, y1): super().__init__(_pat_lin(x0, y0, x1, y1))

class RadialGradient(_Pattern):
    def __init__(self, *a): super().__init__(_pat_rad(*a))


class TextExtents(C.Structure):
    _fields_ = [(n, D) for n in ("x_bearing", "y_bearing", "width", "height", "x_advance", "y_advance")]


_cr = {n: _f("cairo_" + n, None, P, *a) for n, a in {
    "save": (), "restore": (), "fill": (), "stroke": (), "fill_preserve": (), "stroke_preserve": (),
    "paint": (), "clip": (), "reset_clip": (), "new_path": (), "new_sub_path": (), "close_path": (),
    "push_group": (),
    "set_source_rgba": (D, D, D, D), "set_source_rgb": (D, D, D),
    "arc": (D, D, D, D, D), "arc_negative": (D, D, D, D, D), "line_to": (D, D), "move_to": (D, D),
    "rel_line_to": (D, D), "rel_move_to": (D, D),
    "translate": (D, D), "scale": (D, D), "rotate": (D,), "set_line_width": (D,),
    "rectangle": (D, D, D, D), "curve_to": (D, D, D, D, D, D), "set_antialias": (I,),
    "set_line_cap": (I,), "set_line_join": (I,), "set_font_size": (D,), "show_text": (C.c_char_p,),
    "text_path": (C.c_char_p,), "paint_with_alpha": (D,), "pop_group_to_source": (),
    "set_source": (P,), "set_source_surface": (P, D, D), "set_operator": (I,),
}.items()}
_create = _f("cairo_create", P, P)
_destroy = _f("cairo_destroy", None, P)
_sel_font = _f("cairo_select_font_face", None, P, C.c_char_p, I, I)
_text_ext = _f("cairo_text_extents", None, P, C.c_char_p, C.POINTER(TextExtents))
_get_source = _f("cairo_get_source", P, P)


class Context:
    def __init__(self, surf):
        self._s = surf; self._p = _create(surf._p)

    def __del__(self):
        try: _destroy(self._p)
        except Exception: pass

    def __getattr__(self, name):
        fn = _cr.get(name)
        if fn is None: raise AttributeError(name)
        p = self._p
        if name in ("show_text", "text_path"):
            return lambda s: fn(p, s.encode())
        if name == "set_source":
            return lambda pat: (fn(p, pat._p), setattr(self, "_src", pat))
        if name == "set_source_surface":
            return lambda s, x=0, y=0: (fn(p, s._p, x, y), setattr(self, "_srcs", s))
        return lambda *a: fn(p, *[float(v) if not isinstance(v, int) or name not in ("set_antialias", "set_line_cap", "set_line_join", "set_operator") else v for v in a])

    def select_font_face(self, family, slant=0, weight=0): _sel_font(self._p, family.encode(), slant, weight)

    def text_extents(self, s):
        e = TextExtents(); _text_ext(self._p, s.encode(), C.byref(e)); return e

    def get_source(self): return _Pattern(_pat_ref(_get_source(self._p)))
