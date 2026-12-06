"""assets/net.svg: a tiny CNN classifying what I work on. Four inputs in turn: a kernel scans each one, its feature
maps (real edge and blur filters of the input) light up and pool, pulses run through the dense layers, and the
softmax settles on a class."""
import random

from common import FONT, anim, esc, palette_css, write

ICONS = {
    "computer vision": """
............
............
....####....
..##....##..
.#...##...#.
#...####...#
#...####...#
.#...##...#.
..##....##..
....####....
............
............""",
    "generative models": """
.....#......
.....#......
....###.....
...#####....
###########.
...#####....
....###...#.
.....#...###
.....#....#.
............
............
............""",
    "agents": """
.....##.....
......#.....
..########..
..#......#..
..#.#..#.#..
..#......#..
..#.####.#..
..########..
....#..#....
..########..
..#......#..
..#......#..""",
    "linux / hyprland": """
############
#..........#
#.#........#
#..#.......#
#...#......#
#..#.......#
#.#..####..#
#..........#
#..........#
#..........#
############
............""",
}
CLASSES = list(ICONS)
SEG = 6.0
T = SEG * len(CLASSES)
W, H = 900, 330
IN_X, IN_Y, PX = 36, 62, 10
C1_X, C1_Y, C1_PX = 214, 70, 5
P_X, P_Y, P_PX = 334, 88, 6
D1_X, D2_X, OUT_X = 462, 576, 684
ROWS_Y = [74, 126, 178, 230]


def bitmap(name):
    return [[1.0 if ch == "#" else 0.0 for ch in row] for row in ICONS[name].split()]


def at(m, x, y):
    return m[y][x] if 0 <= y < len(m) and 0 <= x < len(m[0]) else 0.0


def features(b):
    n = len(b)
    hor = [[abs(at(b, x + 1, y) - at(b, x - 1, y)) / 1.0 for x in range(n)] for y in range(n)]
    ver = [[abs(at(b, x, y + 1) - at(b, x, y - 1)) / 1.0 for x in range(n)] for y in range(n)]
    blur = [[sum(at(b, x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9 for x in range(n)] for y in range(n)]
    pool = [[[max(m[2 * y + j][2 * x + i] for i in (0, 1) for j in (0, 1)) for x in range(n // 2)] for y in range(n // 2)]
            for m in (hor, ver, blur)]
    return [hor, ver, blur], pool


def window(s, a, b, fade=0.3):
    """Keys showing something during [a, b] of segment s, fading in and out."""
    s0 = s * SEG
    return [(s0 + a - 0.001, 0), (s0 + a + fade, 1), (s0 + b, 1), (s0 + min(b + fade, SEG - 0.01), 0)]


def shown(keys):
    return anim("opacity", [(0, 0)] + keys, T)


def grid_rects(m, x0, y0, px, cls):
    out = []
    for y, row in enumerate(m):
        for x, v in enumerate(row):
            if v > 0.05:
                out.append(f'<rect x="{x0 + x * px}" y="{y0 + y * px}" width="{px - 1}" height="{px - 1}" rx="1" '
                           f'class="{cls}" fill-opacity="{min(1, v):.2f}"/>')
    return "".join(out)


def curve(a, b):
    mx = (a[0] + b[0]) / 2
    return f"M{a[0]:.1f} {a[1]:.1f} C{mx:.1f} {a[1]:.1f} {mx:.1f} {b[1]:.1f} {b[0]:.1f} {b[1]:.1f}"


def build():
    rnd = random.Random(707)
    out = []
    d1 = [(D1_X, 52 + i * 26) for i in range(8)]
    d2 = [(D2_X, 78 + i * 26) for i in range(6)]
    outs = [(OUT_X, y + 6) for y in ROWS_Y]
    pool_out = [(P_X + 6 * P_PX + 4 + i * 10, P_Y + 18 + i * 10) for i in range(3)]

    paths, layers = [], []
    for src, dst in ((pool_out, d1), (d1, d2), (d2, outs)):
        ids = []
        for a in src:
            for b in dst:
                ids.append(len(paths))
                paths.append(curve(a, b))
        layers.append(ids)
    out.append('<g class="conn">' + "".join(f'<path id="p{i}" d="{d}"/>' for i, d in enumerate(paths)) + "</g>")

    out.append(f'<rect x="{IN_X - 6}" y="{IN_Y - 6}" width="{12 * PX + 11}" height="{12 * PX + 11}" rx="8" class="frame"/>')
    stacks = {i: [] for i in range(3)}

    lit = {n: [] for n in d1 + d2 + outs}
    for s, name in enumerate(CLASSES):
        b = bitmap(name)
        maps, pools = features(b)
        out.append(f'<g opacity="0">{shown(window(s, 0.0, 5.4))}{grid_rects(b, IN_X, IN_Y, PX, "px")}</g>')
        steps = [(x, y) for y in range(0, 10, 3) for x in range(0, 10, 3)]
        s0 = s * SEG
        times = [s0 + 0.3 + k * 1.5 / len(steps) for k in range(len(steps))]
        kx = anim("x", [(tt, IN_X + x * PX - 1) for tt, (x, _) in zip(times, steps)], T, ' calcMode="discrete"')
        ky = anim("y", [(tt, IN_Y + y * PX - 1) for tt, (_, y) in zip(times, steps)], T, ' calcMode="discrete"')
        out.append(f'<rect width="{3 * PX + 1}" height="{3 * PX + 1}" rx="3" class="kernel" opacity="0">'
                   f'{shown(window(s, 0.3, 1.8, 0.1))}{kx}{ky}</rect>')
        for i, (m, p) in enumerate(zip(maps, pools)):
            o = i * 10
            stacks[i].append((f'<g opacity="0">{shown(window(s, 1.0 + i * 0.15, 5.4))}'
                              f'{grid_rects(m, C1_X + o, C1_Y + o, C1_PX, "fm")}</g>',
                              f'<g opacity="0">{shown(window(s, 1.9 + i * 0.1, 5.4))}'
                              f'{grid_rects(p, P_X + o, P_Y + o, P_PX, "fm")}</g>'))

        win = s
        for li, (ids, t0) in enumerate(zip(layers, (2.4, 2.85, 3.3))):
            pick = rnd.sample(ids, 9) if li < 2 else [i for i in ids if paths[i].endswith(f"{outs[win][1]:.1f}")]
            for i in pick:
                out.append(f'<circle r="2.6" class="pulse" opacity="0">{shown(window(s, t0, t0 + 0.45, 0.05))}'
                           f'<animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" '
                           f'keyTimes="0;{(s0 + t0) / T:.4f};{(s0 + t0 + 0.45) / T:.4f};1" calcMode="linear">'
                           f'<mpath href="#p{i}"/></animateMotion></circle>')
        for n in rnd.sample(d1, 5):
            lit[n] += window(s, 2.85, 5.4, 0.15)
        for n in rnd.sample(d2, 3):
            lit[n] += window(s, 3.3, 5.4, 0.15)
        lit[outs[win]] += window(s, 3.75, 5.4, 0.15)

    for i in range(3):
        o = i * 10
        out.append(f'<rect x="{C1_X + o - 4}" y="{C1_Y + o - 4}" width="{12 * C1_PX + 7}" height="{12 * C1_PX + 7}" '
                   f'rx="6" class="map"/>' + "".join(c for c, _ in stacks[i]))
        out.append(f'<rect x="{P_X + o - 4}" y="{P_Y + o - 4}" width="{6 * P_PX + 7}" height="{6 * P_PX + 7}" '
                   f'rx="5" class="map"/>' + "".join(p for _, p in stacks[i]))

    for n in d1 + d2 + outs:
        out.append(f'<circle cx="{n[0]}" cy="{n[1]}" r="5" class="node"/>')
        if lit[n]:
            out.append(f'<circle cx="{n[0]}" cy="{n[1]}" r="5" class="lit" opacity="0">{shown(lit[n])}</circle>')
            out.append(f'<circle cx="{n[0]}" cy="{n[1]}" r="10" class="halo" opacity="0">{shown(lit[n])}</circle>')

    bar_x, bar_w = OUT_X + 18, W - OUT_X - 18 - 44
    for r, (name, y) in enumerate(zip(CLASSES, ROWS_Y)):
        win_keys = [k for s in range(len(CLASSES)) if s == r for k in window(s, 3.75, 5.4)]
        out.append(f'<text x="{bar_x}" y="{y}" class="cls">{esc(name)}</text>')
        out.append(f'<text x="{bar_x}" y="{y}" class="cls-on" opacity="0">{shown(win_keys)}{esc(name)}</text>')
        out.append(f'<rect x="{bar_x}" y="{y + 8}" width="{bar_w}" height="7" rx="3.5" class="track"/>')
        wkeys, pkeys, texts = [(0, 0)], [(0, 0)], []
        for s in range(len(CLASSES)):
            p = rnd.uniform(0.86, 0.95) if s == r else rnd.uniform(0.01, 0.06)
            w = round(bar_w * p, 1)
            s0 = s * SEG
            keys = [(s0 + 3.75, 0), (s0 + 4.5, w), (s0 + 5.4, w), (s0 + 5.75, 0)]
            (wkeys if s == r else pkeys).extend(keys)
            texts.append(f'<text x="{bar_x + bar_w + 26}" y="{y + 15}" class="prob" text-anchor="end" opacity="0">'
                         f'{shown(window(s, 3.9, 5.4))}{p:.2f}</text>')
        out.append(f'<rect x="{bar_x}" y="{y + 8}" height="7" rx="3.5" class="bar-on" width="0">'
                   f'{anim("width", wkeys, T)}</rect>')
        out.append(f'<rect x="{bar_x}" y="{y + 8}" height="7" rx="3.5" class="bar-off" width="0">'
                   f'{anim("width", pkeys, T)}</rect>')
        out.extend(texts)

    stages = [(IN_X + 60, "input", "12×12"), (C1_X + 40, "conv", "3×3 · 3 maps"), (P_X + 26, "pool", "2×2 max"),
              (D1_X, "dense", "8"), (D2_X, "dense", "6"), (OUT_X + 95, "softmax", "what I work on")]
    for x, a, b in stages:
        out.append(f'<text x="{x}" y="{H - 26}" class="stage" text-anchor="middle">{a}</text>'
                   f'<text x="{x}" y="{H - 11}" class="sub" text-anchor="middle">{esc(b)}</text>')

    css = palette_css("""
.conn path{fill:none;stroke:$surface1;stroke-width:1;stroke-opacity:.55;}
.frame{fill:$mantle;stroke:$surface1;} .map{fill:$mantle;stroke:$surface1;}
.px{fill:$text;} .fm{fill:$sapphire;} .kernel{fill:$peach;fill-opacity:.15;stroke:$peach;stroke-width:1.5;}
.pulse{fill:$mauve;} .node{fill:$surface1;} .lit{fill:$mauve;} .halo{fill:$mauve;fill-opacity:.18;}
.cls{fill:$overlay1;font-size:12px;} .cls-on{fill:$mauve;font-size:12px;font-weight:700;}
.track{fill:$surface0;} .bar-on{fill:$mauve;} .bar-off{fill:$overlay0;} .prob{fill:$subtext0;font-size:11px;}
.stage{fill:$subtext0;font-size:12px;font-weight:700;} .sub{fill:$overlay0;font-size:10px;}
""")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" role="img" aria-label="A small convolutional network classifying what I work on">'
            f'<style>{css}</style>{"".join(out)}</svg>')


if __name__ == "__main__":
    print(write("net.svg", build()))
