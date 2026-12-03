"""Neovim: writes lua/gloaming/palette.lua in gloamingdev/nvim. The highlight groups live in lua/gloaming/groups/ there."""

LUA_KEYWORDS = {
    "and", "break", "do", "else", "elseif", "end", "false", "for", "function", "goto", "if",
    "in", "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while",
}


def lua_key(key):
    return f'["{key}"]' if key in LUA_KEYWORDS or not key.isidentifier() else key


def lua_value(value, depth=0):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return f'"{value}"'
    if isinstance(value, list):
        return "{ " + ", ".join(lua_value(v) for v in value) + " }"
    if not value:
        return "{}"
    if all(not isinstance(v, (dict, list)) for v in value.values()) and len(value) <= 4:
        return "{ " + ", ".join(f"{lua_key(k)} = {lua_value(v)}" for k, v in value.items()) + " }"
    pad = "    " * (depth + 1)
    body = "\n".join(f"{pad}{lua_key(k)} = {lua_value(v, depth + 1)}," for k, v in value.items())
    return "{\n" + body + "\n" + "    " * depth + "}"


def render(palette):
    lines = [
        "-- Generated from gloamingdev/palette. Edit palette.json there, then run",
        "-- `python3 tools/gen.py`.",
        "",
        "---@alias GloamingVariant \"" + "\"|\"".join(palette["variants"]) + "\"",
        "",
        "return {",
    ]
    for name, variant in palette["variants"].items():
        lines.append(f"    -- {variant['description']}")
        body = {k: variant[k] for k in ("appearance", "ui", "syntax", "terminal")}
        lines.append(f"    {lua_key(name)} = {lua_value(body, 1)},")
    lines.append("}")
    return {"lua/gloaming/palette.lua": "\n".join(lines) + "\n"}
