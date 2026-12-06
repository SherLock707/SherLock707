"""Palette and SVG helpers shared by the generators: Catppuccin Mocha, Latte when the viewer is in light mode."""
import os
import re

MOCHA = {"base": "#1e1e2e", "mantle": "#181825", "crust": "#11111b", "surface0": "#313244", "surface1": "#45475a",
         "surface2": "#585b70", "overlay0": "#6c7086", "overlay1": "#7f849c", "subtext0": "#a6adc8", "text": "#cdd6f4",
         "mauve": "#cba6f7", "lavender": "#b4befe", "blue": "#89b4fa", "sapphire": "#74c7ec", "teal": "#94e2d5",
         "green": "#a6e3a1", "yellow": "#f9e2af", "peach": "#fab387", "red": "#f38ba8", "pink": "#f5c2e7"}
LATTE = {"base": "#eff1f5", "mantle": "#e6e9ef", "crust": "#dce0e8", "surface0": "#ccd0da", "surface1": "#bcc0cc",
         "surface2": "#acb0be", "overlay0": "#9ca0b0", "overlay1": "#8c8fa1", "subtext0": "#6c6f85", "text": "#4c4f69",
         "mauve": "#8839ef", "lavender": "#7287fd", "blue": "#1e66f5", "sapphire": "#209fb5", "teal": "#179299",
         "green": "#40a02b", "yellow": "#df8e1d", "peach": "#fe640b", "red": "#d20f39", "pink": "#ea76cb"}
FONT = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', ui-monospace, Menlo, Consolas, monospace"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def palette_css(rules):
    """CSS where colours are written as $name: once with Mocha, and again with Latte for light mode."""
    dark = re.sub(r"\$(\w+)", lambda m: MOCHA[m.group(1)], rules)
    light = re.sub(r"\$(\w+)", lambda m: LATTE[m.group(1)], rules)
    return f"{dark}\n@media (prefers-color-scheme: light) {{\n{light}\n}}"


def anim(attr, keys, dur, extra=""):
    """A looping SMIL animation from (seconds, value) pairs over a cycle of `dur` seconds."""
    keys = sorted(keys)
    if keys[0][0] > 0:
        keys.insert(0, (0, keys[0][1]))
    if keys[-1][0] < dur:
        keys.append((dur, keys[-1][1]))
    times = ";".join(f"{min(1, t / dur):.4f}" for t, _ in keys)
    values = ";".join(str(v) for _, v in keys)
    return (f'<animate attributeName="{attr}" values="{values}" keyTimes="{times}" dur="{dur}s" '
            f'repeatCount="indefinite"{extra}/>')


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(name, svg):
    path = os.path.join(ROOT, "assets", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(svg)
    return path
