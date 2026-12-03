"""One module per app. Each exposes render(palette) -> {path in the app's repo: file text}.

TARGETS maps each target to the gloamingdev repository it writes into and its renderer.
"""

from . import firefox, ghostty, nvim, t3code, zen

TARGETS = {
    "nvim": ("nvim", nvim.render),
    "ghostty": ("extras", ghostty.render),
    "firefox": ("firefox", firefox.render),
    "zen": ("zen", zen.render),
    "t3code": ("t3code", t3code.render),
}
