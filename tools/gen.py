#!/usr/bin/env python3
"""Build every app's theme from palette.json into the gloamingdev port repositories.

Usage:
  python3 tools/gen.py               write all targets
  python3 tools/gen.py nvim          write only the named targets
  python3 tools/gen.py --check       write nothing; exit 1 if a generated file is stale
  python3 tools/gen.py --root DIR    the folder holding the port checkouts (default: next to this repo)

Each target writes into a checkout of its repository, by default a sibling of this one:

  gloaming/
    palette/    this repository
    nvim/       gloamingdev/nvim
    extras/     gloamingdev/extras
    ...

To add an app, create tools/targets/<app>.py with render(palette) and list it,
with its repository, in tools/targets/__init__.py.
"""

import argparse
import sys
from pathlib import Path

import palette as palette_module
from targets import TARGETS


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("targets", nargs="*", metavar="target",
                        help=f"one of: {', '.join(TARGETS)} (default: all)")
    parser.add_argument("--check", action="store_true", help="fail if generated files are out of date")
    parser.add_argument("--root", type=Path, default=palette_module.ROOT.parent,
                        help="folder holding the port repositories (default: %(default)s)")
    args = parser.parse_args()
    unknown = sorted(set(args.targets) - set(TARGETS))
    if unknown:
        parser.error(f"unknown target {', '.join(unknown)}; choose from {', '.join(TARGETS)}")

    names = args.targets or list(TARGETS)
    missing = sorted({repo for repo, _ in (TARGETS[n] for n in names) if not (args.root / repo).is_dir()})
    if missing:
        clones = "\n  ".join(f"git clone https://github.com/gloamingdev/{r} {args.root / r}" for r in missing)
        print(f"missing port checkouts in {args.root}:\n  {clones}", file=sys.stderr)
        return 1

    palette = palette_module.load()
    stale = []
    for name in names:
        repo, render = TARGETS[name]
        for rel, text in render(palette).items():
            path = args.root / repo / rel
            current = path.read_text() if path.exists() else None
            if current == text:
                continue
            if args.check:
                stale.append(f"{repo}/{rel}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                print(f"wrote {repo}/{rel}")

    if stale:
        print("out of date, run `python3 tools/gen.py`:\n  " + "\n  ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
