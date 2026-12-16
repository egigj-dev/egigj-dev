"""Generate the profile header SVG in light and dark variants.

Text is converted to vector paths so it renders in GitHub's own typefaces
(Mona Sans, Monaspace Neon) even though GitHub's image proxy blocks web fonts.
The background is transparent; colours are GitHub's Primer light/dark tokens,
so the header sits on the page instead of in a box.

Variables:
  FONTS  - font key -> fontTools TTFont (from the @fontsource npm packages)
  THEMES - theme name -> colour tokens (fg, muted, border, green)
  W, H   - header size in px
  OUT    - output folder (assets/)
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

F = Path("/home/claude/fonts")
FONTS = {
    "sans": TTFont(F / "fontsource-mona-sans-5.3.1/files/mona-sans-latin-400-normal.woff2"),
    "sans6": TTFont(F / "fontsource-mona-sans-5.3.1/files/mona-sans-latin-600-normal.woff2"),
    "mono": TTFont(F / "fontsource-monaspace-neon-5.3.1/files/monaspace-neon-latin-400-normal.woff2"),
}
THEMES = {
    "light": dict(fg="#1f2328", muted="#59636e", border="#d1d9e0", green="#1a7f37"),
    "dark": dict(fg="#f0f6fc", muted="#9198a1", border="#3d444d", green="#3fb950"),
}
W, H = 630, 150
OUT = Path(__file__).resolve().parent.parent / "assets"


def width(s, font, size):
    """Advance width of s in px."""
    f = FONTS[font]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s) * size / f["head"].unitsPerEm


def text(s, x, y, font, size, fill, cls=""):
    """SVG <path> for s with baseline at (x, y); returns (svg, end_x)."""
    f = FONTS[font]
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = x
    for c in s:
        g = cmap.get(ord(c), cmap[32])
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[g][0] * k
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" d="{pen.getCommands()}"/>', cx


def header(t):
    b = []
    # row 1: terminal prompt
    p, x = text("egi@tirana:~", 1, 24, "mono", 14, t["muted"])
    b.append(p)
    p, x = text("$ ", x, 24, "mono", 14, t["green"])
    b.append(p)
    b.append(text("whoami", x, 24, "mono", 14, t["fg"])[0])
    # row 2: name + role
    p, x = text("Egi", 0, 72, "sans6", 38, t["fg"])
    b.append(p)
    b.append(text("AI/ML engineer", x + 12, 72, "sans", 38, t["muted"])[0])
    # row 3: description
    b.append(text("Language, retrieval and risk models, and the cloud that runs them.",
                  1, 106, "sans", 16, t["muted"])[0])
    # row 4: tags + blinking cursor
    p, x = text("nlp · rag · credit-risk ml · aws · tirana", 1, 138, "mono", 13, t["muted"])
    b.append(p)
    b.append(f'<rect class="cur" x="{x+5:.1f}" y="127" width="7" height="14" fill="{t["green"]}"/>')

    # data -> model -> cloud pipeline, top right
    s, g, cy = t["muted"], t["green"], 52
    dx, mx, cx = 456, 532, 606
    b.append(f'<g fill="none" stroke="{s}" stroke-width="1.4">'
             f'<ellipse cx="{dx}" cy="{cy-13}" rx="14" ry="5"/>'
             f'<path d="M{dx-14} {cy-13} V{cy+13} A14 5 0 0 0 {dx+14} {cy+13} V{cy-13}"/>'
             f'<path d="M{dx-14} {cy} A14 5 0 0 0 {dx+14} {cy}" opacity=".6"/></g>')
    for i, n in enumerate([2, 3, 2]):
        for j in range(n):
            yy = cy + (j - (n - 1) / 2) * 12
            b.append(f'<circle cx="{mx-12+i*12}" cy="{yy}" r="2.8" fill="none" stroke="{s}" stroke-width="1.4"/>')
    b.append(f'<path fill="none" stroke="{g}" stroke-width="1.5" stroke-linejoin="round" '
             f'd="M{cx-18} {cy+9} H{cx+18} A8 8 0 0 0 {cx+16} {cy-7} A10.5 10.5 0 0 0 {cx-3} {cy-10} '
             f'A8 8 0 0 0 {cx-18} {cy-1} A5 5 0 0 0 {cx-18} {cy+9} Z"/>')
    for x1, x2 in [(dx + 20, mx - 20), (mx + 20, cx - 24)]:
        b.append(f'<line class="flow" x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" stroke="{g}" stroke-width="1.4" stroke-dasharray="3 4"/>')
    for lx, lab in [(dx, "data"), (mx, "model"), (cx, "cloud")]:
        b.append(text(lab, lx - width(lab, "mono", 11) / 2, cy + 34, "mono", 11, s)[0])

    style = ("<style>.cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}"
             ".flow{animation:f 1.4s linear infinite}@keyframes f{to{stroke-dashoffset:-14}}"
             "@media (prefers-reduced-motion:reduce){.cur,.flow{animation:none}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{style}{"".join(b)}</svg>')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(t))
    print(sorted(p.name for p in OUT.iterdir()))
