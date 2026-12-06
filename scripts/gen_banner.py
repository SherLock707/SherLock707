"""assets/banner.svg: my name in big pixel letters. The pixels drop in, then a slow shimmer runs across them."""
from common import palette_css, write

TEXT = "KIRAN GEORGE"
GLYPHS = {
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#...#", "#...#"],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}
PX, GAP, W, H = 11, 2, 900, 116


def build():
    cols, x = [], 0
    for ch in TEXT:
        g = GLYPHS[ch]
        cols.append((x, g))
        x += len(g[0]) + 1
    width = (x - 1) * PX
    ox, oy = (W - width) / 2, (H - 7 * PX) / 2
    pixels = []
    for gx, g in cols:
        for r, row in enumerate(g):
            for c, on in enumerate(row):
                if on != "#":
                    continue
                px, py = ox + (gx + c) * PX, oy + r * PX
                delay = 0.2 + (gx + c) * 0.018 + r * 0.03
                pixels.append(f'<rect x="{px:.0f}" y="{py:.0f}" width="{PX - GAP}" height="{PX - GAP}" rx="2.5" opacity="0">'
                              f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.3s" fill="freeze"/>'
                              f'<animateTransform attributeName="transform" type="translate" from="0 -14" to="0 0" '
                              f'begin="{delay:.2f}s" dur="0.45s" fill="freeze" calcMode="spline" keySplines="0.2 0.9 0.3 1" '
                              f'keyTimes="0;1"/></rect>')
    css = palette_css(".s0{stop-color:$mauve;} .s1{stop-color:$sapphire;} .s2{stop-color:$pink;}")
    defs = ('<defs><linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="900" y2="0" '
            'spreadMethod="reflect">'
            '<stop offset="0" class="s0"/><stop offset="0.5" class="s1"/><stop offset="1" class="s2"/>'
            '<animateTransform attributeName="gradientTransform" type="translate" values="0 0;900 0" dur="9s" '
            'repeatCount="indefinite"/></linearGradient></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Kiran George"><style>{css}</style>{defs}<g fill="url(#ink)">{"".join(pixels)}</g></svg>')


if __name__ == "__main__":
    print(write("banner.svg", build()))
