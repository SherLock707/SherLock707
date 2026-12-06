"""assets/route.svg: A* threading my busiest days, in order, across my contribution graph.

Busy days are cheap to step on and empty ones are dear, so each leg bends through the weeks I worked. Every leg is
drawn as it ran: cells ring when discovered and tint when settled, the search folds into its route, the next starts.
"""
import heapq
from datetime import date

from common import FONT, anim, esc, palette_css, write

CELL, GAP = 13, 3
PITCH = CELL + GAP
LEFT, TOP = 34, 26
STOPS = 8
WEIGHT = 1.5
SEARCH_RATE, DRAW_RATE = 0.017, 0.045
HOLD, FADE = 3.0, 1.0


def grid(days):
    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7
    return {((i + offset) // 7, (i + offset) % 7): (d, c) for i, (d, c) in enumerate(days)}


def levels(counts):
    nz = sorted(c for c in counts if c)
    if not nz:
        return lambda c: 0
    q = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)]
    return lambda c: 0 if c == 0 else 1 + sum(c > x for x in q)


def astar(cells, start, goal):
    def h(n):
        return WEIGHT * (abs(n[0] - goal[0]) + abs(n[1] - goal[1]))

    g, prev, pushed, popped = {start: 0}, {}, {start: 0}, []
    pq, seen = [(h(start), 0, start)], set()
    while pq:
        _, gc, u = heapq.heappop(pq)
        if u in seen:
            continue
        seen.add(u)
        popped.append(u)
        if u == goal:
            break
        for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            v = (u[0] + dx, u[1] + dy)
            if v not in cells:
                continue
            ng = gc + 1 + 8 / (1 + cells[v][1])
            if ng < g.get(v, 1e18):
                g[v], prev[v] = ng, u
                pushed.setdefault(v, len(popped))
                heapq.heappush(pq, (ng + h(v), ng, v))
    path, n = [goal], goal
    while n in prev:
        n = prev[n]
        path.append(n)
    return popped, pushed, path[::-1]


def build(d):
    cells = grid(d["days"])
    lvl = levels([c for _, c in cells.values()])
    order = sorted(cells)
    busy = sorted(sorted(cells, key=lambda n: -cells[n][1])[:STOPS])
    stops = [order[0]] + [b for b in busy if b not in (order[0], order[-1])] + [order[-1]]
    cols = max(x for x, _ in cells) + 1
    W = LEFT + cols * PITCH + 8
    H = TOP + 7 * PITCH + 40

    def xy(n):
        return LEFT + n[0] * PITCH, TOP + n[1] * PITCH

    def box(n, cls, inner="", inset=0.0):
        x, y = xy(n)
        hidden = ' opacity="0"' if inner else ""
        return (f'<rect class="{cls}" x="{x + inset}" y="{y + inset}" width="{CELL - 2 * inset}" '
                f'height="{CELL - 2 * inset}" rx="{3 - inset / 2}"{hidden}>{inner}</rect>')

    legs, t = [], 0.6
    for a, b in zip(stops, stops[1:]):
        popped, pushed, path = astar(cells, a, b)
        search = len(popped) * SEARCH_RATE
        draw = len(path) * DRAW_RATE
        legs.append((popped, pushed, path, t, t + search, t + search + draw))
        t += search + draw + 0.25
    fade_at = t + HOLD
    T = round(fade_at + FADE + 0.4, 1)

    out = [box(n, f"c{lvl(cells[n][1])}") for n in order]
    tints, rings, lines, ons, heads = [], [], [], [], []
    for popped, pushed, path, t0, t1, t2 in legs:
        tp = {n: t0 + (t1 - t0) * i / max(1, len(popped)) for i, n in enumerate(popped)}
        for n in popped:
            q = tp[n]
            p = t0 + (t1 - t0) * max(0, pushed.get(n, 0) - 1) / max(1, len(popped))
            tints.append(box(n, f"seen{min(lvl(cells[n][1]), 4)}",
                             anim("opacity", [(q, 0), (min(q + 0.15, t1), 1), (t1, 1), (t2, 0)], T)))
            if q - p > 0.05:
                rings.append(box(n, "ring", anim("opacity", [(p, 0), (p + 0.05, 1), (q, 1), (q + 0.05, 0)], T), 0.75))
        pts = [(xy(n)[0] + CELL / 2, xy(n)[1] + CELL / 2) for n in path]
        dpath = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        length = round(sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pts, pts[1:]))) or 1
        draw = anim("stroke-dashoffset", [(t1, length), (t2, 0)], T)
        show = anim("opacity", [(t1 - 0.01, 0), (t1, 1), (fade_at, 1), (fade_at + FADE, 0)], T)
        dash = f'stroke-dasharray="{length}" stroke-dashoffset="{length}"'
        lines.append(f'<path d="{dpath}" class="glow" {dash} opacity="0">{draw}{show}</path>'
                     f'<path id="leg{len(lines)}" d="{dpath}" class="line" {dash} opacity="0">{draw}{show}</path>')
        for i, n in enumerate(path):
            at = t1 + (t2 - t1) * i / max(1, len(path) - 1)
            ons.append(box(n, "on", anim("opacity", [(at, 0), (at + 0.12, 1), (fade_at, 1), (fade_at + FADE, 0)], T)))
        heads.append(f'<circle r="4" class="head" opacity="0">'
                     f'{anim("opacity", [(t1 - 0.01, 0), (t1, 1), (t2, 1), (t2 + 0.2, 0)], T)}'
                     f'<animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" '
                     f'keyTimes="0;{t1 / T:.4f};{t2 / T:.4f};1" calcMode="linear"><mpath href="#leg{len(lines) - 1}"/>'
                     f'</animateMotion></circle>')
    out += ["<g>" + "".join(tints) + "</g>", "<g>" + "".join(rings) + "</g>", "<g>" + "".join(ons) + "</g>",
            "".join(lines), "".join(heads)]

    reached = {stops[0]: 0.0}
    reached.update({leg[2][-1]: leg[5] for leg in legs})
    for i, n in enumerate(stops):
        cls = "start" if i == 0 else "goal" if i == len(stops) - 1 else "stop"
        x, y = xy(n)
        at = reached[n]
        out.append(box(n, cls))
        out.append(f'<rect class="{cls}-ring" x="{x - 3}" y="{y - 3}" width="{CELL + 6}" height="{CELL + 6}" rx="5" '
                   f'fill="none" stroke-width="1.5" opacity="0.35">'
                   f'{anim("opacity", [(at, 0.35), (at + 0.1, 1), (at + 0.6, 0.35)], T)}</rect>')

    last = None
    for x in range(cols):
        first_day = min(cells[(x, y)][0] for y in range(7) if (x, y) in cells)
        dd = date.fromisoformat(first_day)
        if dd.strftime("%b") != last and (x == 0 or dd.day <= 7) and x < cols - 2:
            out.append(f'<text x="{LEFT + x * PITCH}" y="{TOP - 8}" class="lbl">{dd.strftime("%b")}</text>')
        last = dd.strftime("%b")
    for y, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="{LEFT - 6}" y="{TOP + y * PITCH + CELL - 2}" class="lbl" text-anchor="end">{name}</text>')

    total = sum(c for _, c in cells.values())
    x = LEFT
    for cls, text in (("start", "first day"), ("stop", "busiest days"), ("goal", "today"), ("on", "route"),
                      (None, f"{total:,} contributions in the last year")):
        if cls:
            out.append(f'<rect x="{x}" y="{H - 21}" width="10" height="10" rx="2.5" class="{cls}"/>')
            x += 15
        out.append(f'<text x="{x}" y="{H - 12}" class="cap">{esc(text)}</text>')
        x += len(text) * 6.7 + 18

    css = palette_css("""
.c0{fill:$surface0;} .c1{fill:$surface2;} .c2{fill:$overlay0;} .c3{fill:$overlay1;} .c4{fill:$subtext0;}
.seen0{fill:$sapphire;fill-opacity:.14;} .seen1{fill:$sapphire;fill-opacity:.32;} .seen2{fill:$sapphire;fill-opacity:.5;}
.seen3{fill:$sapphire;fill-opacity:.68;} .seen4{fill:$sapphire;fill-opacity:.86;}
.ring{fill:none;stroke:$peach;stroke-width:1.5;} .on{fill:$mauve;fill-opacity:.85;}
.line{fill:none;stroke:$mauve;stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round;}
.glow{fill:none;stroke:$mauve;stroke-width:8;stroke-opacity:.35;stroke-linecap:round;stroke-linejoin:round;filter:url(#blur);}
.head{fill:$text;} .start{fill:$green;} .goal{fill:$red;} .stop{fill:$yellow;}
.start-ring{stroke:$green;} .goal-ring{stroke:$red;} .stop-ring{stroke:$yellow;}
.lbl{fill:$overlay1;font-size:11px;} .cap{fill:$overlay1;font-size:11px;}
""")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" role="img" aria-label="A* pathfinding through my busiest days on my GitHub contribution graph">'
            f'<style>{css}</style><defs><filter id="blur" x="-5%" y="-30%" width="110%" height="160%">'
            f'<feGaussianBlur stdDeviation="2.5"/></filter></defs>{"".join(out)}</svg>')


if __name__ == "__main__":
    import json
    import sys
    from data import load
    d = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else load()
    print(write("route.svg", build(d)))
