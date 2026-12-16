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
W, H = 900, 200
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
    # terminal prompt
    p, x = text("egi@tirana", 2, 34, "mono", 15, t["muted"])
    b.append(p)
    p, x = text(":~", x, 34, "mono", 15, t["muted"])
    b.append(p)
    p, x = text("$ ", x, 34, "mono", 15, t["green"])
    b.append(p)
    b.append(text("whoami", x, 34, "mono", 15, t["fg"])[0])
    # name + role
    p, x = text("Egi", 0, 96, "sans6", 50, t["fg"])
    b.append(p)
    b.append(text("AI/ML engineer", x + 18, 96, "sans", 50, t["muted"])[0])
    b.append(text("Language, retrieval and risk models, and the cloud that runs them.",
                  2, 134, "sans", 18, t["muted"])[0])
    # tag line with blinking cursor
    p, x = text("nlp · rag · credit-risk ml · aws · tirana, albania", 2, 172, "mono", 13, t["muted"])
    b.append(p)
    b.append(f'<rect class="cur" x="{x+6:.1f}" y="160" width="8" height="15" fill="{t["green"]}"/>')

    # data -> model -> cloud pipeline (right side)
    s, g = t["muted"], t["green"]
    cy = 62
    # data: cylinder
    dx = 650
    b.append(f'<g fill="none" stroke="{s}" stroke-width="1.5">'
             f'<ellipse cx="{dx}" cy="{cy-18}" rx="20" ry="7"/>'
             f'<path d="M{dx-20} {cy-18} V{cy+18} A20 7 0 0 0 {dx+20} {cy+18} V{cy-18}"/>'
             f'<path d="M{dx-20} {cy} A20 7 0 0 0 {dx+20} {cy}" opacity=".6"/></g>')
    # model: 3 small layers of nodes
    mx = 745
    for i, n in enumerate([2, 3, 2]):
        for j in range(n):
            yy = cy + (j - (n - 1) / 2) * 16
            b.append(f'<circle cx="{mx-16+i*16}" cy="{yy}" r="3.5" fill="none" stroke="{s}" stroke-width="1.5"/>')
    # cloud
    cx = 846
    b.append(f'<path fill="none" stroke="{g}" stroke-width="1.6" stroke-linejoin="round" '
             f'd="M{cx-24} {cy+12} H{cx+24} A11 11 0 0 0 {cx+22} {cy-9} A14 14 0 0 0 {cx-4} {cy-14} '
             f'A11 11 0 0 0 {cx-24} {cy-2} A7 7 0 0 0 {cx-24} {cy+12} Z"/>')
    # flowing connectors
    for x1, x2 in [(dx + 28, mx - 26), (mx + 26, cx - 32)]:
        b.append(f'<line class="flow" x1="{x1}" y1="{cy}" x2="{x2}" y2="{cy}" stroke="{g}" stroke-width="1.5" stroke-dasharray="3 5"/>')
    for lx, lab in [(dx, "data"), (mx, "model"), (cx, "cloud")]:
        b.append(text(lab, lx - width(lab, "mono", 12) / 2, cy + 44, "mono", 12, s)[0])

    style = ("<style>.cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}"
             ".flow{animation:f 1.4s linear infinite}@keyframes f{to{stroke-dashoffset:-16}}"
             "@media (prefers-reduced-motion:reduce){.cur,.flow{animation:none}}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{style}{"".join(b)}</svg>')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(t))
    print(sorted(p.name for p in OUT.iterdir()))
