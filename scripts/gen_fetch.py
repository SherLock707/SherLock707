"""assets/fetch.svg: a terminal running a fetch of me. Types the command, draws the logo, prints the lines, then idles."""
from datetime import date

from common import FONT, esc, palette_css, write

LOGO = """
.......#+.......
.......##.......
.......+#.......
......+++-......
......-+++......
.....---++-.....
.....----++.....
....-#######....
....###..###....
...####..####...
..####....####..
..####....####..
.####......####.
.#...........##.
#..............#
""".split()
LANG_TONES = ["mauve", "sapphire", "green", "peach", "pink", "yellow", "teal", "lavender"]
W, PAD, CHAR, FS = 900, 28, 9, 15
TYPE_AT, CHAR_T = 0.5, 0.045


def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    for c in reversed(counts[:-1] if counts and not counts[-1] else counts):
        if not c:
            break
        current += 1
    return current, longest


def once(attr, frm, to, begin, dur=0.35, extra=""):
    return (f'<animate attributeName="{attr}" from="{frm}" to="{to}" begin="{begin:.2f}s" dur="{dur}s" '
            f'fill="freeze" calcMode="spline" keySplines="0.2 0 0 1" keyTimes="0;1"{extra}/>')


def typed(x, y, parts, begin, cls_id):
    """A line typed one character at a time: coloured parts revealed by a clip that widens in steps."""
    text = "".join(t for t, _ in parts)
    n = len(text)
    steps = ";".join(str(i * CHAR) for i in range(n + 1))
    spans = "".join(f'<tspan class="{c}">{esc(t)}</tspan>' for t, c in parts)
    return (f'<clipPath id="{cls_id}"><rect x="{x}" y="{y - FS}" height="{FS + 6}" width="0">'
            f'<animate attributeName="width" values="{steps}" begin="{begin:.2f}s" dur="{n * CHAR_T:.2f}s" '
            f'calcMode="discrete" fill="freeze"/></rect></clipPath>'
            f'<text x="{x}" y="{y}" clip-path="url(#{cls_id})" textLength="{n * CHAR}" lengthAdjust="spacingAndGlyphs">'
            f'{spans}</text>'), begin + n * CHAR_T


def build(d):
    today = date.fromisoformat(d["today"])
    created = date.fromisoformat(d["created"])
    years = today.year - created.year - ((today.month, today.day) < (created.month, created.day))
    total = sum(c for _, c in d["days"])
    current, longest = streaks(d["days"])
    peak_day, peak = max(d["days"], key=lambda x: x[1])
    peak_date = date.fromisoformat(peak_day).strftime("%-d %b %Y")
    langs = sorted(d["languages"].items(), key=lambda x: -x[1])
    lang_total = sum(v for _, v in langs) or 1
    top = [(n, v / lang_total) for n, v in langs[:6]]
    rest = 1 - sum(f for _, f in top)
    if rest > 0.005:
        top.append(("other", rest))

    who = [("name", "Kiran George"), ("role", "AI & CV Engineer"), ("os", "Arch Linux · Hyprland"),
           ("focus", "vision · generative · agents"), ("stack", "Python · C++ · PyTorch · OpenCV"),
           ("theme", "Catppuccin Mocha")]
    stats = [("github", f"since {created.year} · {years} yrs"), ("repos", f"{d['repos']} own · {d['stars']}★"),
             ("people", f"{d['followers']} followers"), ("year", f"{total:,} contributions"),
             ("streak", f"{current}d now · {longest}d best"), ("peak", f"{peak} on {peak_date}")]

    out = []
    y = 74
    line, t = typed(PAD, y, [("kiran@arch", "ok"), (" ", "fg"), ("~", "path"), (" ❯ ", "acc"),
                              ("fastfetch --github", "fg")], TYPE_AT, "c1")
    out.append(line)
    reveal = t + 0.25

    px, lx, ly = 11, PAD + 2, 104
    pixels, sheen = [], []
    for r, row in enumerate(LOGO):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            tone = {"#": "l1", "+": "l2", "-": "l3"}[ch]
            x, yy = lx + c * px, ly + r * px
            delay = reveal + (r + c) * 0.025
            pixels.append(f'<rect class="{tone}" x="{x}" y="{yy}" width="{px - 1}" height="{px - 1}" rx="2" opacity="0">'
                          f'{once("opacity", 0, 1, delay, 0.3)}</rect>')
            sheen.append(f'<rect x="{x}" y="{yy}" width="{px - 1}" height="{px - 1}" rx="2"/>')
    out.append(f'<g>{"".join(pixels)}</g>')
    out.append(f'<g fill="url(#sheen)" opacity="0">{once("opacity", 0, 1, reveal + 1.2, 0.5)}{"".join(sheen)}</g>')

    col_a, col_b, key_w = 240, 616, 72
    row_y0, row_h = 108, 26
    head_t = reveal + 0.2
    out.append(f'<text x="{col_a}" y="{row_y0 - 6}" class="head" opacity="0">{once("opacity", 0, 1, head_t)}'
               f'kiran<tspan class="dim">@</tspan>SherLock707</text>')
    out.append(f'<rect x="{col_a}" y="{row_y0 + 2}" height="2" rx="1" class="rule" width="0">'
               f'{once("width", 0, W - PAD - col_a, head_t + 0.1, 0.6)}</rect>')
    for col, rows, base in ((col_a, who, head_t + 0.3), (col_b, stats, head_t + 0.45)):
        for i, (k, v) in enumerate(rows):
            yy = row_y0 + 30 + i * row_h
            at = base + i * 0.12
            out.append(f'<g opacity="0">{once("opacity", 0, 1, at)}'
                       f'<animateTransform attributeName="transform" type="translate" from="-8 0" to="0 0" begin="{at:.2f}s" '
                       f'dur="0.35s" fill="freeze" calcMode="spline" keySplines="0.2 0 0 1" keyTimes="0;1"/>'
                       f'<text x="{col}" y="{yy}" class="key">{esc(k)}</text>'
                       f'<text x="{col + key_w}" y="{yy}" class="fg">{esc(v)}</text></g>')
    rows_end = head_t + 0.45 + len(stats) * 0.12

    sw_y = row_y0 + 30 + len(who) * row_h - 4
    for i, tone in enumerate(["red", "peach", "yellow", "green", "teal", "sapphire", "mauve", "pink"]):
        at = rows_end + i * 0.05
        out.append(f'<rect x="{col_a + i * 26}" y="{sw_y}" width="20" height="12" rx="3" class="s-{tone}" opacity="0">'
                   f'{once("opacity", 0, 1, at)}</rect>')

    bar_y, bar_x, bar_w = sw_y + 36, PAD, W - 2 * PAD
    bar_t = rows_end + 0.3
    out.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5" class="track"/>')
    out.append(f'<clipPath id="barclip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5"/></clipPath>')
    segs, legend, x, lx2 = [], [], bar_x, bar_x
    for i, (name, frac) in enumerate(top):
        w = bar_w * frac
        tone = LANG_TONES[i % len(LANG_TONES)] if name != "other" else "dimfill"
        cls = f"s-{tone}" if name != "other" else "dimfill"
        segs.append(f'<rect x="{x:.1f}" y="{bar_y}" height="10" class="{cls}" width="0">'
                    f'{once("width", 0, f"{max(0, w - 2):.1f}", bar_t + i * 0.15, 0.5)}</rect>')
        label = f"{name} {round(frac * 100)}%"
        legend.append(f'<g opacity="0">{once("opacity", 0, 1, bar_t + i * 0.15 + 0.2)}'
                      f'<circle cx="{lx2 + 4}" cy="{bar_y + 28}" r="4" class="{cls}"/>'
                      f'<text x="{lx2 + 13}" y="{bar_y + 32}" class="small">{esc(label)}</text></g>')
        x += w
        lx2 += 13 + len(label) * 7.2 + 18
    out.append(f'<g clip-path="url(#barclip)">{"".join(segs)}</g>')
    out.append("".join(legend))

    end_t = bar_t + len(top) * 0.15 + 0.6
    py = bar_y + 72
    out.append(f'<g opacity="0">{once("opacity", 0, 1, end_t, 0.2)}'
               f'<text x="{PAD}" y="{py}" textLength="{15 * CHAR}" lengthAdjust="spacingAndGlyphs">'
               f'<tspan class="ok">kiran@arch</tspan><tspan class="fg"> </tspan><tspan class="path">~</tspan>'
               f'<tspan class="acc"> ❯ </tspan></text>'
               f'<rect x="{PAD + 15 * CHAR + 2}" y="{py - FS + 2}" width="{CHAR}" height="{FS + 2}" class="cursor">'
               f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" '
               f'repeatCount="indefinite"/></rect></g>')
    # the first prompt's cursor, shown while typing and gone once the output starts
    cur_x = PAD + len("kiran@arch ~ ❯ fastfetch --github") * CHAR + 2
    out.insert(1, f'<rect x="{PAD}" y="{y - FS + 2}" width="{CHAR}" height="{FS + 2}" class="cursor">'
                  f'<animate attributeName="x" values="{";".join(str(PAD + i * CHAR) for i in range(35))}" '
                  f'begin="{TYPE_AT}s" dur="{34 * CHAR_T:.2f}s" calcMode="discrete" fill="freeze"/>'
                  f'<set attributeName="x" to="{cur_x}" begin="{t:.2f}s"/>'
                  f'<set attributeName="opacity" to="0" begin="{reveal:.2f}s"/></rect>')

    H = py + 30
    css = palette_css("""
.win{fill:$base;stroke:$surface1;} .bar{fill:$mantle;} .title{fill:$overlay1;font-size:13px;}
.fg{fill:$text;} .dim{fill:$overlay0;} .ok{fill:$green;font-weight:700;} .path{fill:$blue;font-weight:700;}
.acc{fill:$mauve;font-weight:700;} .key{fill:$mauve;font-weight:700;} .head{fill:$text;font-weight:700;font-size:17px;}
.rule{fill:$surface1;} .track{fill:$surface0;} .small{fill:$subtext0;font-size:12px;} .cursor{fill:$mauve;}
.l1{fill:$blue;} .l2{fill:$sapphire;} .l3{fill:$teal;} .dimfill{fill:$overlay0;}
.d-red{fill:$red;} .d-yellow{fill:$yellow;} .d-green{fill:$green;}
""" + "".join(f".s-{t}{{fill:${t};}}" for t in ["red", "peach", "yellow", "green", "teal", "sapphire", "mauve", "pink",
                                                 "lavender"]))
    defs = ('<defs><linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0.6">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.45" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.5" stop-color="#fff" stop-opacity="0.55"/><stop offset="0.55" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0;1 0" keyTimes="0;0.35;1" '
            'dur="6s" repeatCount="indefinite"/></linearGradient></defs>')
    chrome = (f'<rect class="win" x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14"/>'
              f'<path class="bar" d="M14.5 0.5h{W - 29}a14 14 0 0 1 14 14v21h-{W - 1}v-21a14 14 0 0 1 14-14z"/>'
              f'<circle cx="24" cy="18" r="6" class="d-red"/><circle cx="44" cy="18" r="6" class="d-yellow"/>'
              f'<circle cx="64" cy="18" r="6" class="d-green"/>'
              f'<text x="{W / 2}" y="23" text-anchor="middle" class="title">kiran@arch: ~</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'font-family="{FONT}" font-size="{FS}" role="img" aria-label="Terminal: a fetch of Kiran George (SherLock707)">'
            f'<style>{css}</style>{defs}{chrome}{"".join(out)}</svg>')


if __name__ == "__main__":
    import json
    import sys
    from data import load
    d = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else load()
    print(write("fetch.svg", build(d)))
