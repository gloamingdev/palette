"""Firefox: one static theme per variant, themes/gloaming-<variant>/manifest.json in gloamingdev/firefox.

The tab strip is VS Code's tab bar: inactive tabs sit on the sidebar color and
the selected tab joins the toolbar in the editor color, under an accent line.
Inactive tab titles use the status bar color, not upstream's tab.inactiveForeground,
which is too dim to read across a row of browser tabs.
"""

import json

from palette import title


def theme_colors(ui):
    return {
        "frame": ui["bg_dark"],
        "frame_inactive": ui["border"],
        "tab_background_text": ui["fg_ui"],
        "tab_background_separator": ui["border"],
        "tab_selected": ui["bg"],
        "tab_text": ui["fg_bright"],
        "tab_line": ui["accent"],
        "tab_loading": ui["accent"],
        "toolbar": ui["bg"],
        "toolbar_text": ui["fg"],
        "toolbar_top_separator": ui["border"],
        "toolbar_bottom_separator": ui["border"],
        "toolbar_vertical_separator": ui["input_border"],
        "toolbar_field": ui["bg_dark"],
        "toolbar_field_text": ui["fg"],
        "toolbar_field_border": ui["input_border"],
        "toolbar_field_focus": ui["bg_dark"],
        "toolbar_field_text_focus": ui["fg"],
        "toolbar_field_border_focus": ui["accent"],
        "toolbar_field_highlight": ui["selection"],
        "toolbar_field_highlight_text": ui["fg_bright"],
        "button_background_hover": ui["hover"],
        "button_background_active": ui["list_active"],
        "icons": ui["icon"],
        "icons_attention": ui["accent"],
        "popup": ui["bg_float"],
        "popup_text": ui["fg"],
        "popup_border": ui["border"],
        "popup_highlight": ui["list_focus"],
        "popup_highlight_text": ui["fg_bright"],
        "sidebar": ui["bg_dark"],
        "sidebar_text": ui["fg_sidebar"],
        "sidebar_border": ui["border"],
        "sidebar_highlight": ui["list_active"],
        "sidebar_highlight_text": ui["fg"],
        "ntp_background": ui["bg"],
        "ntp_card_background": ui["bg_float"],
        "ntp_text": ui["fg"],
    }


def render(palette):
    files = {}
    for name, variant in palette["variants"].items():
        manifest = {
            "manifest_version": 2,
            "name": title(name),
            "version": "1.0.0",
            "description": f"{variant['description']} Colors from Dekirisu's Rust Themes for VS Code.",
            "browser_specific_settings": {
                "gecko": {
                    "id": f"gloaming-{name}@gloaming",
                    "data_collection_permissions": {"required": ["none"]},
                },
            },
            "theme": {
                "colors": theme_colors(variant["ui"]),
                "properties": {
                    "color_scheme": variant["appearance"],
                    "content_color_scheme": variant["appearance"],
                },
            },
        }
        files[f"themes/gloaming-{name}/manifest.json"] = json.dumps(manifest, indent=2) + "\n"
    return files
