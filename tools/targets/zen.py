"""Zen Browser: one userChrome.css stylesheet per variant in themes/ of gloamingdev/zen.

Zen derives most of its colors from the workspace gradient and the accent pref
in JavaScript, and writes them as inline styles, so every override is !important.
The vertical tab list follows VS Code's sidebar: tabs sit on the sidebar color
and the selected tab takes the list selection color.
"""

from palette import dark_variants, title

# Zen and Firefox variables, each set to a palette ui role.
ROOT = {
    "--zen-primary-color": "accent",
    "--zen-branding-bg": "bg_dark",
    "--zen-branding-bg-reverse": "fg",
    "--zen-colors-primary": "button_secondary_hover",
    "--zen-colors-secondary": "button_secondary",
    "--zen-colors-tertiary": "bg",
    "--zen-colors-hover-bg": "hover",
    "--zen-colors-primary-foreground": "fg",
    "--zen-colors-border": "input_border",
    "--zen-colors-border-contrast": "input_border",
    "--zen-colors-input-bg": "bg_dark",
    "--zen-input-border-color": "input_border",
    "--zen-dialog-background": "bg_float",
    "--zen-urlbar-background": "bg_float",
    "--zen-sidebar-notification-bg": "bg_float",
    "--zen-toolbar-element-bg": "bg_float",
    "--zen-toolbar-element-bg-hover": "hover",
    "--toolbox-textcolor": "fg",
    "--toolbox-textcolor-inactive": "fg_inactive",
    "--toolbar-color": "fg",
    "--toolbar-text-color": "fg",
    "--toolbar-field-background-color": "bg_dark",
    "--toolbar-field-focus-background-color": "bg_float",
    "--toolbar-field-color": "fg",
    "--toolbar-field-focus-color": "fg",
    "--toolbarbutton-background-color-hover": "hover",
    "--toolbarbutton-background-color-active": "list_active",
    "--toolbarbutton-icon-fill": "icon",
    "--toolbarbutton-icon-fill-attention": "accent",
    "--arrowpanel-background": "bg_float",
    "--arrowpanel-color": "fg",
    "--arrowpanel-border-color": "border",
    "--panel-separator-color": "input_border",
    "--menu-background-color": "bg_float",
    "--menu-color": "fg",
    "--menu-border-color": "border",
    "--menuitem-hover-background-color": "list_focus",
    "--tab-background-color-hover": "list_hover",
    "--tab-text-color-selected": "fg_bright",
    "--tab-loading-fill": "accent",
    "--attention-dot-color": "accent",
    "--focus-outline-color": "accent",
    "--link-color": "link",
    "--link-color-hover": "link",
    "--in-content-page-background": "bg",
    "--in-content-accent-color": "accent",
    "--in-content-primary-button-background": "button",
    "--in-content-primary-button-background-hover": "button_hover",
    "--in-content-primary-button-background-active": "button_hover",
    "--in-content-primary-button-text-color": "fg",
}


def declarations(mapping, indent="  ", important=True):
    suffix = " !important" if important else ""
    return "\n".join(f"{indent}{var}: var(--gloaming-{role}){suffix};" for var, role in mapping.items())


ROOT_VARS = {var: role.replace("_", "-") for var, role in ROOT.items()}

# Everything but the colors, shared by every stylesheet.
RULES = """\
:root {
  --toolbar-color-scheme: var(--gloaming-scheme) !important;
  &, & #browser, & panel, & menupopup, & .zen-browser-generic-background,
  & #urlbar[breakout-extend], & #zen-toast-container {
    color-scheme: var(--gloaming-scheme) !important;
  }
}

:root {
""" + declarations(ROOT_VARS) + """
}

/* Selected tab. Zen sets this on each workspace with !important. */
#main-window zen-workspace,
#main-window .zen-browser-generic-background,
#main-window #zen-essentials {
  --tab-background-color-selected: var(--gloaming-list-active) !important;
  --tab-box-shadow-selected: none !important;
}

/* URL bar and its results */
#main-window #urlbar .urlbar-background {
  --zen-urlbar-background-base: var(--gloaming-bg-float) !important;
  --zen-urlbar-background-transparent: var(--gloaming-bg-float) !important;
  outline-color: var(--gloaming-input-border) !important;
}
#main-window #urlbar {
  --urlbarView-highlight-background: var(--gloaming-list-focus);
  --urlbarView-highlight-color: var(--gloaming-fg-bright);
  --urlbarView-hover-background: var(--gloaming-hover);
  --urlbarView-separator-color: var(--gloaming-input-border);
  --urlbarView-action-color: var(--gloaming-fg-ui);
  --urlbarView-url-color: var(--gloaming-link);
  --zen-urlbar-view-url-color: var(--gloaming-link);
}
#main-window .urlbarView-title-separator::before,
#main-window .urlbarView-secondary {
  color: var(--gloaming-fg-ui) !important;
}

::selection {
  background-color: var(--gloaming-selection);
  color: var(--gloaming-fg);
}

/* Window background. Zen paints each workspace's gradient from JavaScript;
   this replaces it with the sidebar color unless gloaming.keep-gradient is true. */
@media not -moz-pref("gloaming.keep-gradient") {
  #main-window #zen-browser-background,
  #main-window #zen-toolbar-background {
    --zen-main-browser-background: var(--gloaming-bg-dark) !important;
    --zen-main-browser-background-toolbar: var(--gloaming-bg-dark) !important;
    --zen-main-browser-background-old: var(--gloaming-bg-dark) !important;
    --zen-main-browser-background-toolbar-old: var(--gloaming-bg-dark) !important;
  }

  #main-window .zen-browser-grain {
    display: none !important;
  }
}
"""

USAGE = """\
   Import it from userChrome.css. To keep Zen's workspace gradients and use only
   the rest of the theme, create the boolean pref gloaming.keep-gradient in
   about:config and set it to true. */"""


def tokens(variant, indent="  "):
    lines = [f"{indent}--gloaming-scheme: {variant['appearance']};"]
    lines += [f"{indent}--gloaming-{role.replace('_', '-')}: {color};" for role, color in variant["ui"].items()]
    return "\n".join(lines)


def header(heading):
    return f"/* {heading}\n   Generated from gloamingdev/palette. Do not edit by hand.\n\n{USAGE}\n\n"


def render(palette):
    files = {}
    for name, variant in palette["variants"].items():
        css = header(f"{title(name)} for Zen Browser. {variant['description']}")
        css += f":root {{\n{tokens(variant)}\n}}\n\n" + RULES
        files[f"themes/gloaming-{name}.css"] = css

    # One stylesheet per variant that follows Zen's light or dark appearance.
    for name, (dark, light) in dark_variants(palette).items():
        if light is None:
            continue
        css = header(f"{title(name)} for Zen Browser, light or dark to match Zen's appearance.")
        for scheme, variant in (("dark", dark), ("light", light)):
            css += f"@media (prefers-color-scheme: {scheme}) {{\n  :root {{\n{tokens(variant, '    ')}\n  }}\n}}\n\n"
        files[f"themes/gloaming-{name}-auto.css"] = css + RULES
    return files
