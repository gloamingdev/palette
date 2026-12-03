#!/usr/bin/env python3
"""Derive a light variant from each dark variant in palette.json.

Usage: python3 tools/light.py    rewrite every "<variant>-light" entry in palette.json

Upstream has no light theme, so each light variant is computed from its dark one
and written back to palette.json, where targets read it like any other variant.
Run this after changing a dark variant; tools/extract.py runs it after importing.

Colors are handled in OKLCH by kind:
  surfaces   keep their order: sidebars stay darker than the editor, popups lighter.
  borders    always go darker than the editor, so they stay visible.
  overlays   selection, hover, cursor line, guides. Each keeps its hue and its
             lightness step from the surface under it, inverted to go darker.
  text       each syntax and UI text color keeps its hue and gets the lightness that
             gives an APCA contrast of FLOOR + GAIN * its dark-mode contrast, capped
             at MAX_LC. This keeps the order of emphasis: comments recede, types and
             keywords sit in the middle, the neon colors stay strongest.
"""

import json
import math

import extract
import palette as palette_module

EDITOR_L = 0.975   # light editor background lightness
SPREAD = 1.0       # how far sidebars, panels and popups sit from the editor
OVERLAY = 0.75     # strength of selections, hovers and guides
OVERLAY_CHROMA = 1.2
FLOOR = 25         # light Lc of a color that had no contrast in dark mode
GAIN = 0.9
MAX_LC = 90        # keeps the neon colors from turning black
TEXT_CHROMA = 1.15 # darkened colors look duller; this compensates
TERMINAL_MIN_LC = 60

SURFACES = ["bg", "bg_dark", "bg_panel", "bg_float", "fold"]
LINES = ["border"]
OVERLAYS = [
    "cursorline", "colorcolumn", "selection", "search", "cur_search", "word", "word_strong",
    "match_paren", "menu_sel", "scrollbar", "whitespace", "indent", "indent_active", "inlay_bg",
    "inlay_type_bg", "diff_add", "diff_delete", "diff_change", "diff_text", "input_border", "focus",
    "button", "button_hover", "button_secondary", "button_secondary_hover", "list_active",
    "list_inactive", "list_hover", "list_focus", "hover", "activity_active",
]
KEEP = ["accent2"]  # a badge fill behind white text in both modes
# The surface each text role is read against; the rest are read against the editor.
TEXT_SURFACE = {
    "fg_ui": "bg_dark", "fg_sidebar": "bg_dark", "fg_inactive": "bg_dark",
    "fg_menu": "bg_float", "inlay": "inlay_bg", "inlay_type": "inlay_type_bg",
}


# Color math ------------------------------------------------------------------

def hex_rgb(value):
    return [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def rgb_hex(rgb):
    return "#" + "".join(f"{round(min(1, max(0, c)) * 255):02X}" for c in rgb)


def to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def to_gamma(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def cbrt(x):
    return math.copysign(abs(x) ** (1 / 3), x)


def oklch(value):
    r, g, b = (to_linear(c) for c in hex_rgb(value))
    l = cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A))


def oklch_linear(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3
    return [
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
    ]


def in_gamut(rgb):
    return all(-1e-4 <= c <= 1 + 1e-4 for c in rgb)


def oklch_hex(L, C, H):
    """OKLCH to #RRGGBB, lowering chroma until the color fits in sRGB."""
    L = min(1, max(0, L))
    rgb = oklch_linear(L, C, H)
    if not in_gamut(rgb):
        lo, hi = 0, C
        for _ in range(24):
            mid = (lo + hi) / 2
            if in_gamut(oklch_linear(L, mid, H)):
                lo = mid
            else:
                hi = mid
        rgb = oklch_linear(L, lo, H)
    return rgb_hex(to_gamma(min(1, max(0, c))) for c in rgb)


def apca(text, bg):
    """APCA 0.1.9 lightness contrast: positive for dark text on light, negative for light on dark."""
    def luminance(value):
        r, g, b = hex_rgb(value)
        y = 0.2126729 * r ** 2.4 + 0.7151522 * g ** 2.4 + 0.072175 * b ** 2.4
        return y if y > 0.022 else y + (0.022 - y) ** 1.414

    t, b = luminance(text), luminance(bg)
    if abs(b - t) < 0.0005:
        return 0
    if b > t:
        s = (b ** 0.56 - t ** 0.57) * 1.14
        return 0 if s < 0.1 else (s - 0.027) * 100
    s = (b ** 0.65 - t ** 0.62) * 1.14
    return 0 if s > -0.1 else (s + 0.027) * 100


# Derivation --------------------------------------------------------------------

def text_color(value, dark_surface, light_surface, minimum=0):
    """The color with `value`'s hue whose contrast on `light_surface` follows its dark contrast."""
    _, C, H = oklch(value)
    C *= TEXT_CHROMA
    target = min(MAX_LC, max(minimum, FLOOR + GAIN * abs(apca(value, dark_surface))))
    lo, hi = 0, oklch(light_surface)[0]
    best = oklch_hex(0, C, H)
    for _ in range(30):
        mid = (lo + hi) / 2
        candidate = oklch_hex(mid, C, H)
        if apca(candidate, light_surface) >= target:
            best, lo = candidate, mid
        else:
            hi = mid
    return best


def derive(variant):
    dark = variant["ui"]
    bg_l, bg_c, bg_h = oklch(dark["bg"])
    ui = {}

    for role in SURFACES:
        ui[role] = oklch_hex(EDITOR_L + (oklch(dark[role])[0] - bg_l) * SPREAD, bg_c, bg_h)
    for role in LINES:
        ui[role] = oklch_hex(EDITOR_L - abs(oklch(dark[role])[0] - bg_l) * SPREAD, bg_c, bg_h)

    for role in OVERLAYS:
        surface = extract.UI[role][1] or ("bg_dark" if role == "activity_active" else "bg")
        L, C, H = oklch(dark[role])
        step = L - oklch(dark[surface])[0]
        ui[role] = oklch_hex(oklch(ui[surface])[0] - step * OVERLAY, C * OVERLAY_CHROMA, H)

    for role in KEEP:
        ui[role] = dark[role]
    for role, value in dark.items():
        if role not in ui:
            surface = TEXT_SURFACE.get(role, "bg")
            ui[role] = text_color(value, dark[surface], ui[surface])

    syntax = {}
    for role, spec in variant["syntax"].items():
        syntax[role] = dict(spec)
        if "fg" in spec:
            syntax[role]["fg"] = text_color(spec["fg"], dark["bg"], ui["bg"])

    # Upstream's black is the editor background and its whites are the text color.
    # A light terminal needs the opposite: dark text for black, light greys for white.
    def ansi(i, value):
        if value == dark["bg"]:
            return ui["fg"] if i == 0 else ui["bg"]
        if i in (7, 15):
            return ui["fg_ui"] if i == 7 else ui["bg_dark"]
        return text_color(value, dark["bg"], ui["bg"], TERMINAL_MIN_LC)

    terminal = [ansi(i, value) for i, value in enumerate(variant["terminal"])]
    return ui, syntax, terminal


def add_light_variants(palette):
    """Replace every light variant in `palette` with one derived from its dark variant."""
    dark = {name: v for name, v in palette["variants"].items() if v["appearance"] == "dark"}
    variants = dict(dark)
    for name, variant in dark.items():
        ui, syntax, terminal = derive(variant)
        variants[f"{name}-light"] = {
            "appearance": "light",
            "description": f"{name.capitalize()} for light backgrounds, derived by tools/light.py.",
            "derived_from": name,
            "ui": ui,
            "syntax": syntax,
            "terminal": terminal,
        }
    palette["variants"] = variants
    return palette


def main():
    path = palette_module.ROOT / "palette.json"
    palette = add_light_variants(palette_module.load(path))
    path.write_text(json.dumps(palette, indent=2) + "\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
