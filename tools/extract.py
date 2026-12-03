#!/usr/bin/env python3
"""Import the colors of dekirisu/vscode-rust-themes into palette.json.

Usage: python3 tools/extract.py path/to/vscode-rust-themes [--out palette.json]

Each syntax role is resolved the way VS Code resolves a token with
rust-analyzer: semantic token rules first, TextMate scope rules as the
fallback, merged property by property. Colors with an alpha channel are
blended onto the surface VS Code draws them on, because most apps have no alpha.

This is a one-time importer. After it runs, palette.json is the source of truth
and tools/gen.py builds every app's theme from it. It also runs tools/light.py,
which adds a light variant for each dark one.
"""

import argparse
import json
import pathlib
import re
import subprocess

import light

VARIANTS = [
    ("dawn", "dekirisu-theme-dawn.json",
     "Gold accent, cyan structs and enums, blue functions, bold definitions."),
    ("rainbow", "dekirisu-theme-rainbow.json",
     "Mint accent, separate colors for variables, fields and parameters."),
    ("entropy", "dekirisu-theme-entropy.json",
     "Sky-blue accent and keywords, pink brackets, red types, italic functions, no bold."),
]

# Colors measured from upstream's own screenshots, used where blending an alpha
# color does not round the way VS Code's renderer does.
MEASURED = {
    "cursorline": "#121621",  # editor.lineHighlightBackground #4447E60D over #101316
}

# role: (VS Code color key, surface it is drawn on, alpha override)
UI = {
    "bg": ("editor.background", None, None),
    "bg_dark": ("sideBar.background", None, None),
    "bg_panel": ("panel.background", None, None),
    "bg_float": ("editorWidget.background", None, None),
    "border": ("editorGroup.border", None, None),
    "fold": ("editor.foldBackground", None, None),
    "cursorline": ("editor.lineHighlightBackground", "bg", None),
    "colorcolumn": ("editorRuler.foreground", "bg", None),
    "selection": ("editor.selectionBackground", "bg", None),
    "search": ("editor.findMatchHighlightBackground", "bg", None),
    "cur_search": ("editor.findMatchBackground", "bg", 0x60),
    "word": ("editor.wordHighlightBackground", "bg", None),
    "word_strong": ("editor.wordHighlightStrongBackground", "bg", None),
    "match_paren": ("editorBracketMatch.background", "bg", None),
    "menu_sel": ("editorSuggestWidget.selectedBackground", "bg_float", None),
    "scrollbar": ("scrollbarSlider.hoverBackground", "bg_float", None),
    "fg": ("editor.foreground", None, None),
    "fg_dim": ("editorSuggestWidget.foreground", None, None),
    "fg_ui": ("statusBar.foreground", "bg_dark", None),
    "fg_bright": ("tab.activeForeground", None, None),
    "fg_menu": ("menu.foreground", None, None),
    "line_nr": ("editorLineNumber.foreground", "bg", None),
    "line_nr_active": ("editorLineNumber.activeForeground", None, None),
    "whitespace": ("editorWhitespace.foreground", "bg", None),
    "indent": ("editorIndentGuide.background1", "bg", None),
    "indent_active": ("editorIndentGuide.activeBackground1", "bg", None),
    "inlay_bg": ("editorInlayHint.background", "bg", None),
    "inlay": ("editorInlayHint.foreground", "inlay_bg", None),
    "inlay_type_bg": ("editorInlayHint.typeBackground", "bg", None),
    "inlay_type": ("editorInlayHint.typeForeground", "inlay_type_bg", None),
    "ghost": ("editorGhostText.foreground", "bg", None),
    "code_lens": ("editorCodeLens.foreground", "bg", None),
    "accent": ("editorCursor.foreground", None, None),
    "accent2": ("badge.background", None, None),
    "link": ("textLink.foreground", None, None),
    "error": ("editorError.foreground", None, None),
    "warning": ("editorWarning.foreground", None, None),
    "info": ("notificationsInfoIcon.foreground", None, None),
    "hint": ("charts.purple", None, None),
    "ok": ("charts.green", None, None),
    "diff_add": ("diffEditor.insertedLineBackground", "bg", None),
    "diff_delete": ("diffEditor.removedLineBackground", "bg", None),
    "diff_change": ("editorGutter.modifiedBackground", "bg", 0x20),
    "diff_text": ("editorGutter.modifiedBackground", "bg", 0x40),
    "git_add": ("editorGutter.addedBackground", "bg", None),
    "git_change": ("editorGutter.modifiedBackground", "bg", None),
    "git_delete": ("editorGutter.deletedBackground", "bg", None),
    # Workbench colors, for apps with tabs, lists, buttons and inputs
    "fg_sidebar": ("sideBar.foreground", "bg_dark", None),
    "fg_inactive": ("tab.inactiveForeground", None, None),
    "fg_desc": ("descriptionForeground", "bg", None),
    "icon": ("icon.foreground", "bg", None),
    "placeholder": ("input.placeholderForeground", "bg", None),
    "input_border": ("input.border", "bg", None),
    "focus": ("focusBorder", "bg", None),
    "button": ("button.background", "bg", None),
    "button_hover": ("button.hoverBackground", "bg", None),
    "button_secondary": ("button.secondaryBackground", "bg", None),
    "button_secondary_hover": ("button.secondaryHoverBackground", "bg", None),
    "list_active": ("list.activeSelectionBackground", "bg_dark", None),
    "list_inactive": ("list.inactiveSelectionBackground", "bg_dark", None),
    "list_hover": ("list.hoverBackground", "bg_dark", None),
    "list_focus": ("quickInputList.focusBackground", "bg_float", None),
    "hover": ("toolbar.hoverBackground", "bg_dark", None),
    "activity_active": ("activityBar.activeBackground", None, None),
    "quote": ("textBlockQuote.border", "bg", None),
    **{f"rainbow{i}": (f"editorBracketHighlight.foreground{i}", None, None) for i in range(1, 7)},
}

TERMINAL = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]

# role: (rust-analyzer semantic token as (type, modifiers), TextMate scope of the same token)
RS = "source.rust"
SYNTAX = {
    "comment": (("comment", []), "comment.line.double-slash.rust"),
    "doc_comment": (("comment", ["documentation"]), "comment.line.documentation.rust"),
    "punct": (("comma", []), "punctuation.comma.rust"),
    "bracket": (("brace", []), "punctuation.brackets.curly.rust"),
    "namespace": (("namespace", []), "entity.name.namespace.rust"),
    "keyword": (("keyword", []), "keyword.other.rust"),
    "keyword_type": (("keyword", []), "keyword.declaration.struct.rust"),
    "keyword_function": (("keyword", []), "keyword.other.fn.rust"),
    "control": (("keyword", ["controlFlow"]), "keyword.control.rust"),
    "operator": (("arithmetic", []), "keyword.operator.math.rust"),
    "logical": (("logical", []), "keyword.operator.logical.rust"),
    "borrow": (("operator", []), "keyword.operator.borrow.rust"),
    "number": (("number", []), "constant.numeric.decimal.rust"),
    "boolean": (("boolean", []), "constant.language.bool.rust"),
    "constant": (("variable", ["constant"]), "constant.other.caps.rust"),
    "static": (("variable", ["static"]), "variable.other.rust"),
    "type_builtin": (("builtinType", []), "entity.name.type.primitive.rust"),
    "lifetime": (("lifetime", []), "entity.name.type.lifetime.rust"),
    "macro": (("macro", []), "entity.name.function.macro.rust"),
    "type_param": (("typeParameter", []), "entity.name.type.rust"),
    "variable": (("variable", []), "variable.other.rust"),
    "parameter": (("parameter", []), "variable.other.rust"),
    "property": (("property", []), "variable.other.property.rust"),
    "struct": (("struct", []), "entity.name.type.struct.rust"),
    "type_alias": (("typeAlias", []), "entity.name.type.declaration.rust"),
    "enum": (("enum", []), "entity.name.type.enum.rust"),
    "enum_member": (("enumMember", []), "variable.other.enummember.rust"),
    "interface": (("interface", []), "entity.name.type.trait.rust"),
    "self": (("selfKeyword", []), "variable.language.self.rust"),
    "fun": (("function", []), "entity.name.function.rust"),
    "method": (("method", []), "entity.name.function.rust"),
    "async": (("function", ["async"]), "entity.name.function.rust"),
    "unsafe": (("function", ["unsafe"]), "entity.name.function.rust"),
    "attribute": (("builtinAttribute", ["attribute"]), "meta.attribute.rust"),
    "string": (("string", []), "string.quoted.double.rust"),
}

# Roles that only carry a style, read from a modifier rule.
MODIFIERS = {"mutable": "*.mutable", "reference": "*.reference", "documentation": "*.documentation"}

STYLE_KEYS = ("bold", "italic", "underline")


def strip_jsonc(text):
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("//", i):
            i = text.find("\n", i)
            i = n if i < 0 else i
        elif text.startswith("/*", i):
            i = text.index("*/", i) + 2
        else:
            out.append(ch)
            i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def hex_rgba(value):
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    rgb = tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    alpha = int(value[6:8], 16) if len(value) == 8 else 255
    return rgb, alpha


def blend(fg, bg, alpha):
    (fr, fg_, fb), _ = hex_rgba(fg)
    (br, bg_, bb), _ = hex_rgba(bg)
    a = alpha / 255
    mix = (round(f * a + b * (1 - a)) for f, b in ((fr, br), (fg_, bg_), (fb, bb)))
    return "#" + "".join(f"{c:02X}" for c in mix)


def opaque(value, surface=None, alpha=None):
    (r, g, b), own_alpha = hex_rgba(value)
    solid = f"#{r:02X}{g:02X}{b:02X}"
    alpha = own_alpha if alpha is None else alpha
    if alpha == 255:
        return solid
    if surface is None:
        raise ValueError(f"{value} has alpha but no surface to blend onto")
    return blend(solid, surface, alpha)


def semantic_style(rule):
    if isinstance(rule, str):
        return {"fg": rule}
    style = {k: rule[k] for k in STYLE_KEYS if k in rule}
    if "foreground" in rule:
        style["fg"] = rule["foreground"]
    return style


def textmate_style(settings):
    style = {}
    if "foreground" in settings:
        style["fg"] = settings["foreground"]
    if "fontStyle" in settings:
        words = settings["fontStyle"].split()
        style.update({k: k in words for k in STYLE_KEYS})
    return style


def resolve_semantic(rules, token_type, modifiers):
    """Merge every matching semantic rule, higher VS Code score winning per property."""
    best = {}
    for selector, rule in rules.items():
        sel_type, *sel_mods = selector.split(".")
        if sel_type not in ("*", token_type) or not set(sel_mods) <= set(modifiers):
            continue
        score = len(sel_mods) * 100 + (sel_type != "*")
        for key, value in semantic_style(rule).items():
            if key not in best or score >= best[key][0]:
                best[key] = (score, value)
    return {k: v for k, (_, v) in best.items()}


def resolve_textmate(rules, stack):
    """Innermost scope first; within a scope the longest matching selector wins, later rules on ties."""
    found = {}
    for scope in reversed(stack):
        for key in ("fg", *STYLE_KEYS):
            if key in found:
                continue
            best = None
            for selectors, style in rules:
                if key not in style:
                    continue
                for sel in selectors:
                    if scope == sel or scope.startswith(sel + "."):
                        if best is None or len(sel) >= best[0]:
                            best = (len(sel), style[key])
            if best:
                found[key] = best[1]
    return found


def load_variant(path):
    theme = json.loads(strip_jsonc(path.read_text()))
    tm_rules = []
    for rule in theme["tokenColors"]:
        scopes = rule["scope"] if isinstance(rule["scope"], list) else [rule["scope"]]
        tm_rules.append(([s.strip() for s in scopes], textmate_style(rule["settings"])))
    return theme["colors"], theme["semanticTokenColors"], tm_rules


def extract(path):
    colors, semantic, textmate = load_variant(path)

    ui = {}
    for role, (key, surface, alpha) in UI.items():
        ui[role] = opaque(colors[key], ui.get(surface), alpha)
    ui.update(MEASURED)

    syntax = {}
    for role, ((token_type, mods), scope) in SYNTAX.items():
        style = resolve_textmate(textmate, [RS, scope])
        style.update(resolve_semantic(semantic, token_type, mods))
        style.setdefault("fg", colors["editor.foreground"])
        entry = {"fg": opaque(style["fg"])}
        entry.update({k: True for k in STYLE_KEYS if style.get(k)})
        syntax[role] = entry
    for role, selector in MODIFIERS.items():
        rule = semantic_style(semantic.get(selector, {}))
        syntax[role] = {k: True for k in STYLE_KEYS if rule.get(k)}

    terminal = [opaque(colors[f"terminal.ansi{bright}{name}"])
                for bright in ("", "Bright") for name in TERMINAL]
    return ui, syntax, terminal


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("upstream", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parent.parent / "palette.json")
    args = parser.parse_args()

    revision = subprocess.run(["git", "-C", str(args.upstream), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip() or None
    palette = {
        "name": "gloaming",
        "upstream": {"repository": "https://github.com/dekirisu/vscode-rust-themes", "revision": revision},
        "variants": {},
    }
    for name, filename, description in VARIANTS:
        ui, syntax, terminal = extract(args.upstream / "themes" / filename)
        palette["variants"][name] = {
            "appearance": "dark",
            "description": description,
            "ui": ui,
            "syntax": syntax,
            "terminal": terminal,
        }
    light.add_light_variants(palette)
    args.out.write_text(json.dumps(palette, indent=2) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
