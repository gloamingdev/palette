# gloaming palette

The source of truth for every gloaming port. All colors live in [`palette.json`](palette.json), and `tools/gen.py` generates each port's theme files from it.

gloaming is a colorscheme with three variants, each in dark and light, ported from [Dekirisu's Rust Themes](https://github.com/dekirisu/vscode-rust-themes) for VS Code and extended from Rust to other languages.

The upstream themes give each kind of Rust item its own color, and make `unsafe` code, `async` code and macros stand out. Mutable bindings are underlined and references are italic. gloaming keeps those colors and maps the same roles onto tree-sitter captures and LSP semantic tokens, so TypeScript, Python, C, Lua, Go, Markdown and HTML get them too.

## Variants

| Name | Accent | Description |
|---|---|---|
| `dawn` | `#DDB177` | Default. Gold keywords, cyan structs and enums, blue functions, bold definitions. |
| `rainbow` | `#5AD8B2` | Separate colors for variables, fields and parameters. Teal keywords, purple types. |
| `entropy` | `#37C0F7` | Blue keywords, pink brackets and operators, red types, italic functions. No bold. |

All three use upstream's surfaces unchanged: editor `#101316`, panels `#0F1215`, sidebars and status line `#0C0F11`, borders `#040506`. Comments are `#5A5B5E` in every variant, as upstream has them, so they recede further than most themes make them.

### Light variants

Upstream is dark only. `dawn-light`, `rainbow-light` and `entropy-light` are computed from the dark variants by `tools/light.py`, so each keeps its hues and its order of emphasis:

- The editor is `#F3F7FC`, upstream's cool grey at light lightness. Sidebars and the status line sit a step darker (`#EDF1F6`), popups are white, and borders are `#DBE0E4`.
- Selections, hovers and guides keep their hue: dawn selects in tan, rainbow in mint, entropy in sky blue.
- Each text color keeps its hue and is darkened until its contrast on the light editor matches its dark contrast, raised and spread out a little, since dark-mode contrast does not carry over one to one. Text is `#3D3F44`, comments stay quiet at `#A8A9AD`, and the brightest upstream colors, such as dawn's async green, turn deep rather than black.

## Ports

Each port has its own repository with installation instructions.

| Where | Repository |
|---|---|
| Neovim | [gloamingdev/nvim](https://github.com/gloamingdev/nvim) |
| Firefox | [gloamingdev/firefox](https://github.com/gloamingdev/firefox) |
| Zen Browser | [gloamingdev/zen](https://github.com/gloamingdev/zen) |
| T3 Code | [gloamingdev/t3code](https://github.com/gloamingdev/t3code) |
| Ghostty | [gloamingdev/extras](https://github.com/gloamingdev/extras) |

## How the themes are made

`palette.json` is the only place colors are defined. Every port's theme is generated from it, and nothing generated is edited by hand.

```
palette.json            variants → ui, syntax roles, terminal colors
tools/palette.py        loads and validates palette.json
tools/light.py          dark variants → "<variant>-light" variants in palette.json
tools/targets/nvim.py   palette.json → lua/gloaming/palette.lua in nvim
tools/targets/*.py      palette.json → theme files in firefox, zen, t3code and extras
tools/gen.py            runs the targets
tools/extract.py        one-time import from the upstream VS Code themes
```

`tools/gen.py` writes into checkouts of the port repositories. By default it looks for them next to this one:

```sh
mkdir gloaming && cd gloaming
for repo in palette nvim firefox zen t3code extras; do
	git clone https://github.com/gloamingdev/$repo
done
cd palette
```

Pass `--root DIR` to use checkouts in another folder.

After editing `palette.json`:

```sh
python3 tools/light.py          # only after changing a dark variant: re-derive the light ones
python3 tools/gen.py            # rewrite every generated file in the port checkouts
python3 tools/gen.py --check    # exit 1 if a generated file is out of date
```

Then commit the changed files in each port repository.

`tools/light.py` overwrites the light variants, so make changes that should survive it in the dark variant, or in the constants at the top of `tools/light.py`: editor lightness, overlay strength, and the contrast floor, gain and ceiling for text. Edits made directly to a light variant last until the next run.

To add an app, write `tools/targets/<app>.py` with a `render(palette)` function that returns `{path in the port's repository: file text}`, and register it with its repository in `tools/targets/__init__.py`. The roles in `palette.json` are named after what they mean (`interface`, `unsafe`, `bg_float`), not after any app's scopes, so each target only maps roles to its own names.

### Importing from upstream

`tools/extract.py` wrote `palette.json` from the upstream theme files at the commit recorded in its `upstream` field. It resolves each role the way VS Code does, semantic token rules first and TextMate scopes second, and blends colors that have an alpha channel onto the surface VS Code draws them on. Besides the editor colors, it reads the workbench colors that browsers and app chrome need: buttons, list selection, inputs, focus and hover. The cursor line comes from upstream's screenshots instead, because VS Code's renderer rounds that blend differently. It then runs `tools/light.py`. Running it again overwrites `palette.json`:

```sh
git clone https://github.com/dekirisu/vscode-rust-themes /tmp/vscode-rust-themes
python3 tools/extract.py /tmp/vscode-rust-themes
python3 tools/gen.py
```

### Previewing

`preview/` has sample files for Rust (a Cargo project, so rust-analyzer can attach), TypeScript, Python, Go, C, Lua, Markdown and HTML.

## Credits

The colors come from [vscode-rust-themes](https://github.com/dekirisu/vscode-rust-themes) by Dekirisu, released under the MIT license. Its Dawn, Rainbow and Entropy themes are the variants of the same names here.
