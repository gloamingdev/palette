"""Load and validate palette.json, the only source of gloaming's colors.

Every variant has the same three sections:
  ui        surface and interface colors, as "#RRGGBB"
  syntax    roles such as "keyword" or "unsafe", each {"fg", "bold", "italic", "underline"}
            (modifier roles such as "mutable" carry only a style)
  terminal  the 16 ANSI colors
"""

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEX = re.compile(r"^#[0-9A-F]{6}$")
STYLES = ("bold", "italic", "underline")


def load(path=ROOT / "palette.json"):
    palette = json.loads(path.read_text())
    errors = check(palette)
    if errors:
        raise SystemExit("palette.json is invalid:\n  " + "\n  ".join(errors))
    return palette


def check(palette):
    errors = []
    variants = palette.get("variants") or {}
    if not variants:
        return ["no variants"]

    # Every variant must define the same roles, so a target never meets a missing one.
    for section in ("ui", "syntax"):
        roles = set().union(*(v[section] for v in variants.values()))
        for name, variant in variants.items():
            errors += [f"{name}.{section}.{r} is missing" for r in sorted(roles - set(variant[section]))]

    for name, variant in variants.items():
        for role, color in variant["ui"].items():
            if not HEX.match(color):
                errors.append(f"{name}.ui.{role} = {color!r} is not #RRGGBB")
        for role, spec in variant["syntax"].items():
            if "fg" in spec and not HEX.match(spec["fg"]):
                errors.append(f"{name}.syntax.{role}.fg = {spec['fg']!r} is not #RRGGBB")
            errors += [f"{name}.syntax.{role}.{k} is not a known key"
                       for k in sorted(set(spec) - {"fg", *STYLES})]
            errors += [f"{name}.syntax.{role}.{k} must be true or false"
                       for k in STYLES if k in spec and not isinstance(spec[k], bool)]
        terminal = variant["terminal"]
        if len(terminal) != 16 or not all(HEX.match(c) for c in terminal):
            errors.append(f"{name}.terminal needs 16 #RRGGBB colors")
    return errors


def mix(color, base, weight):
    """`weight` of `color` over `base`, in sRGB, like CSS color-mix(in srgb, color weight, base)."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * weight + y * (1 - weight)):02X}" for x, y in zip(a, b))


def title(variant):
    """Display name of a variant, such as "Gloaming Dawn" or "Gloaming Dawn Light"."""
    return "Gloaming " + " ".join(part.capitalize() for part in variant.split("-"))


def dark_variants(palette):
    """{name: (dark variant, its light variant or None)}, in palette order."""
    variants = palette["variants"]
    return {name: (v, variants.get(f"{name}-light"))
            for name, v in variants.items() if v["appearance"] == "dark"}
