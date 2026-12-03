"""T3 Code: one theme file per variant in themes/ of gloamingdev/t3code, with its light version as
the theme's light appearance, so T3 Code switches between them with the system.

Each role maps to the VS Code workbench color that plays the same part upstream:
sidebar rows use list selection colors, the send button uses the button color.
The tinted surfaces behind errors, warnings and the accent have no upstream
counterpart, so they mix the signal color into the editor background.
"""

import json

from palette import dark_variants, mix, title

TINT = 0.15


def colors(ui):
    def tint(color):
        return mix(color, ui["bg"], TINT)

    return {
        "canvas": ui["bg"],
        "chrome": ui["bg_dark"],
        "toolbar": ui["bg_dark"],
        "toolbarForeground": ui["fg_ui"],
        "toolbarBorder": ui["border"],
        "toolbarControl": ui["bg_float"],
        "toolbarControlForeground": ui["fg"],
        "toolbarControlHover": ui["hover"],
        "surface": ui["bg_panel"],
        "surfaceRaised": ui["bg_float"],
        "surfaceOverlay": ui["bg_float"],
        "text": ui["fg"],
        "textMuted": ui["fg_ui"],
        "border": ui["input_border"],
        "input": ui["input_border"],
        "focus": ui["focus"],
        "accent": ui["accent"],
        "accentForeground": ui["bg"],
        "secondary": ui["button_secondary"],
        "secondaryForeground": ui["fg"],
        "muted": ui["bg_float"],
        "mutedForeground": ui["fg_ui"],
        "placeholder": ui["placeholder"],
        "secondaryLabel": ui["fg_ui"],
        "iconMuted": ui["icon"],
        "error": ui["error"],
        "errorForeground": ui["bg"],
        "errorSurface": tint(ui["error"]),
        "warning": ui["warning"],
        "warningForeground": ui["bg"],
        "warningSurface": tint(ui["warning"]),
        "update": ui["ok"],
        "updateForeground": ui["bg"],
        "updateSurface": tint(ui["ok"]),
        "accentSurface": tint(ui["accent"]),
        "accentSurfaceForeground": ui["fg"],
        "messageSurface": ui["bg_float"],
        "messageForeground": ui["fg"],
        "messageAction": ui["button"],
        "messageActionForeground": ui["fg"],
        "messageActionHover": ui["button_hover"],
        "codeBackground": ui["bg_dark"],
        "codeForeground": ui["fg"],
        "searchMatchBackground": ui["search"],
        "searchMatchForeground": ui["fg"],
        "searchMatchActiveBackground": ui["cur_search"],
        "searchMatchActiveForeground": ui["fg_bright"],
        "sidebar": ui["bg_dark"],
        "sidebarForeground": ui["fg_sidebar"],
        "sidebarMutedForeground": ui["fg_inactive"],
        "sidebarControlSurface": ui["bg_float"],
        "sidebarRowHover": ui["list_hover"],
        "sidebarRowActive": ui["list_active"],
        "sidebarRowSelected": ui["list_inactive"],
        "sidebarBorder": ui["border"],
        "terminalBackground": ui["bg_panel"],
        "terminalForeground": ui["fg"],
        "terminalCursor": ui["accent"],
        "terminalSelection": ui["selection"],
        "terminalScrollbar": ui["fg_inactive"],
        "terminalScrollbarHover": ui["scrollbar"],
    }


def render(palette):
    files = {}
    for name, (dark, light) in dark_variants(palette).items():
        theme = {
            "version": 1,
            "name": title(name),
            "appearance": "dark",
            "canvas": dark["ui"]["bg"],
            "accent": dark["ui"]["accent"],
            "colors": colors(dark["ui"]),
        }
        if light is not None:
            theme["variants"] = {"light": colors(light["ui"])}
        files[f"themes/gloaming-{name}.json"] = json.dumps(theme, indent=2) + "\n"
    return files
