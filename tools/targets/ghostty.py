"""Ghostty: one theme file per variant in ghostty/ of gloamingdev/extras.

The background is the editor's, not upstream's terminal panel (one step darker),
so Neovim running in Ghostty fills the window padding with the same color.
"""

from palette import title


def render(palette):
    files = {}
    for name, variant in palette["variants"].items():
        ui = variant["ui"]
        lines = [
            f"# {title(name)} for Ghostty. {variant['description']}",
            "# Generated from gloamingdev/palette. Do not edit by hand.",
            "",
            *(f"palette = {i}={color}" for i, color in enumerate(variant["terminal"])),
            f"background = {ui['bg']}",
            f"foreground = {ui['fg']}",
            f"cursor-color = {ui['accent']}",
            f"cursor-text = {ui['bg']}",
            f"selection-background = {ui['selection']}",
            f"selection-foreground = {ui['fg']}",
            f"search-background = {ui['search']}",
            f"search-foreground = {ui['fg']}",
            f"search-selected-background = {ui['cur_search']}",
            f"search-selected-foreground = {ui['fg_bright']}",
            f"split-divider-color = {ui['border']}",
        ]
        files[f"ghostty/gloaming-{name}"] = "\n".join(lines) + "\n"
    return files
