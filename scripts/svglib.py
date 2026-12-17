"""Shared helpers for the profile SVGs: text-as-paths and GitHub Primer colours.

Variables:
  FONTS  - font key -> fontTools TTFont (Mona Sans / Monaspace Neon, from npm @fontsource)
  THEMES - theme name -> colour tokens taken from GitHub's Primer light/dark palettes
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

F = Path(__file__).resolve().parent / "fonts"
FONTS = {
    "sans": TTFont(F / "mona-sans-latin-400-normal.woff2"),
    "sans5": TTFont(F / "mona-sans-latin-500-normal.woff2"),
    "sans6": TTFont(F / "mona-sans-latin-600-normal.woff2"),
    "mono": TTFont(F / "monaspace-neon-latin-400-normal.woff2"),
    "serif_i": TTFont(F / "instrument-serif-latin-400-italic.woff2"),
}
THEMES = {
    "light": dict(fg="#1f2328", muted="#59636e", border="#d1d9e0", canvas="#ffffff", subtle="#f6f8fa",
                  green="#1a7f37", green2="#2da44e", blue="#0969da", purple="#8250df", orange="#bc4c00",
                  term="#f6f8fa", termfg="#1f2328", teal="#0b8a83", card="#ffffff", dots=0.8,
                  heat=["#eff2f5", "#aceebb", "#4ac26b", "#2da44e", "#116329"]),
    "dark": dict(fg="#f0f6fc", muted="#9198a1", border="#3d444d", canvas="#0d1117", subtle="#151b23",
                 green="#3fb950", green2="#2ea043", blue="#4493f8", purple="#ab7df8", orange="#f0883e",
                 term="#010409", termfg="#e6edf3", teal="#3dd6c6", card="#0d1117", dots=1.0,
                 heat=["#151b23", "#033a16", "#196c2e", "#2ea043", "#56d364"]),
}


def _num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def width(s, font, size):
    """Advance width of s in px."""
    f = FONTS[font]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in s) * size / f["head"].unitsPerEm


def text(s, x, y, font, size, fill, anchor="start", extra=""):
    """SVG <path> for s, baseline at y; anchor start|middle|end. Returns (svg, end_x)."""
    if anchor != "start":
        x -= width(s, font, size) / (2 if anchor == "middle" else 1)
    f = FONTS[font]
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=_num)
    cx = x
    for c in s:
        g = cmap.get(ord(c), cmap[32])
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[g][0] * k
    return f'<path {extra} fill="{fill}" d="{pen.getCommands()}"/>', cx


def runs(parts, x, y, font, size):
    """Draw consecutive (text, colour) runs on one baseline. Returns (svg, end_x)."""
    out = []
    for s, col in parts:
        p, x = text(s, x, y, font, size, col)
        out.append(p)
    return "".join(out), x


def svg(w, h, body, style=""):
    st = f"<style>{style}</style>" if style else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{st}{body}</svg>'
