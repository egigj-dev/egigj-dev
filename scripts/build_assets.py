"""Generate SVG banner + project cards for the GitHub profile README.

Text is converted to vector paths so it renders in the site's fonts on GitHub
(GitHub's image proxy blocks web fonts inside SVGs).

Variables:
  FONTS   - font name -> fontTools TTFont, loaded from the @fontsource packages
  C       - colour palette copied from egigj-dev.github.io (CSS variables)
  CARDS   - list of project cards: (file, label, title, description, tags, art)
  OUT     - output directory for the generated SVGs
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

F = Path("/home/claude/fonts")
FONTS = {
    "sans": TTFont(F / "fontsource-dm-sans-5.3.1/files/dm-sans-latin-400-normal.woff2"),
    "sans5": TTFont(F / "fontsource-dm-sans-5.3.1/files/dm-sans-latin-500-normal.woff2"),
    "mono": TTFont(F / "fontsource-dm-mono-5.3.1/files/dm-mono-latin-400-normal.woff2"),
    "serif_i": TTFont(F / "fontsource-instrument-serif-5.3.1/files/instrument-serif-latin-400-italic.woff2"),
}
C = dict(ink="#e6eee8", muted="#93aaa0", bg="#101c1b", panel="#172724",
         border="#344a43", accent="#c4ed82", orange="#e3ae83")
OUT = Path("/home/claude/profile/assets")
OUT.mkdir(parents=True, exist_ok=True)


def width(text, font, size):
    """Advance width of text in px."""
    f = FONTS[font]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(ch), cmap[32])][0] for ch in text) * size / upm


def text(s, x, y, font, size, fill, spacing=0.0):
    """Return an SVG <path> drawing string s with baseline at (x, y)."""
    f = FONTS[font]
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    scale = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = x
    for ch in s:
        g = cmap.get(ord(ch), cmap[32])
        gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, cx, y)))
        cx += hmtx[g][0] * scale + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', cx


def wrap(s, font, size, maxw):
    """Greedy word wrap by measured width."""
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if width(t, font, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def arrow(x, y, color):
    """Small north-east arrow (the site's ↗ marker)."""
    return (f'<path d="M{x} {y+14} L{x+14} {y} M{x+4} {y} H{x+14} V{y+10}" '
            f'stroke="{color}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{C["bg"]}" stroke="{C["border"]}"/>'
            f'{body}</svg>')


# ---------- banner ----------
def banner():
    W, H, b = 1200, 440, []
    b.append(text("e. / fieldnotes", 48, 60, "mono", 17, C["ink"])[0])
    s = "AI/ML ENGINEER · NLP · RAG · TIRANA, ALBANIA"
    b.append(text(s, W - 48 - width(s, "mono", 13) - len(s) * 1.2, 60, "mono", 13, C["muted"], 1.2)[0])
    b.append(f'<line x1="48" y1="86" x2="{W-48}" y2="86" stroke="{C["border"]}"/>')
    b.append(text("INDEPENDENT ENGINEERING NOTEBOOK", 48, 142, "mono", 13, C["accent"], 1.5)[0])
    p, x = text("Curious by ", 46, 218, "sans", 66, C["ink"], -1.5)
    b.append(p)
    b.append(text("design.", x, 218, "serif_i", 74, C["accent"])[0])
    b.append(text("Technical by nature.", 46, 292, "sans", 66, C["ink"], -1.5)[0])
    for i, line in enumerate(["I build systems where machine learning meets software engineering:",
                              "language, retrieval, evaluation and the infrastructure that makes",
                              "a model useful beyond a notebook."]):
        b.append(text(line, 48, 346 + i * 28, "sans", 18, C["muted"])[0])
    # retrieval illustration (query -> docs), echoing the site's LAB/001 art
    qx, qy = 930, 250
    b.append(f'<rect x="{qx-60}" y="{qy-20}" width="120" height="40" rx="20" fill="none" stroke="{C["accent"]}" stroke-width="1.5"/>')
    b.append(text("query?", qx - 30, qy + 5, "mono", 15, C["accent"])[0])
    for i, (dx, dy) in enumerate([(130, -110), (150, -40), (120, 40), (150, 110)]):
        x2, y2 = qx + dx, qy + dy
        b.append(f'<path d="M{qx+60} {qy} C{qx+90} {qy} {x2-40} {y2} {x2-8} {y2}" stroke="{C["border"]}" stroke-dasharray="4 5" fill="none"/>')
        b.append(f'<rect x="{x2-8}" y="{y2-16}" width="82" height="32" rx="4" fill="{C["panel"]}" stroke="{C["muted"] if i==1 else C["border"]}"/>')
        b.append(text(f"doc_{i+1}", x2 + 4, y2 + 5, "mono", 13, C["ink"] if i == 1 else C["muted"])[0])
    (OUT / "banner.svg").write_text(svg(W, H, "".join(b)))


# ---------- project cards ----------
def art_chat(x, y):
    return (f'<rect x="{x}" y="{y}" width="120" height="34" rx="8" fill="none" stroke="{C["muted"]}"/>'
            f'<rect x="{x+40}" y="{y+46}" width="120" height="34" rx="8" fill="none" stroke="{C["accent"]}"/>'
            f'<path d="M{x+54} {y+63} l6 6 l12 -12" stroke="{C["accent"]}" stroke-width="2" fill="none"/>'
            f'<line x1="{x+80}" y1="{y+63}" x2="{x+146}" y2="{y+63}" stroke="{C["accent"]}" opacity=".5"/>'
            f'<line x1="{x+14}" y1="{y+17}" x2="{x+104}" y2="{y+17}" stroke="{C["muted"]}" opacity=".5"/>')


def art_bars(x, y):
    hs, out = [22, 38, 30, 56, 74], []
    for i, h in enumerate(hs):
        col = C["orange"] if i == 4 else C["border"]
        out.append(f'<rect x="{x+i*30}" y="{y+80-h}" width="20" height="{h}" fill="{col}"/>')
    out.append(f'<line x1="{x-6}" y1="{y+80}" x2="{x+150}" y2="{y+80}" stroke="{C["muted"]}"/>')
    out.append(f'<line x1="{x-6}" y1="{y+30}" x2="{x+150}" y2="{y+30}" stroke="{C["accent"]}" stroke-dasharray="4 4"/>')
    return "".join(out)


def art_rank(x, y):
    out = []
    for i, w in enumerate([150, 118, 86, 54]):
        col = C["accent"] if i == 0 else C["border"]
        out.append(f'<rect x="{x}" y="{y+i*21}" width="{w}" height="12" rx="2" fill="{col}"/>')
    return "".join(out)


def art_nodes(x, y):
    pts = [(x+20, y+40), (x+80, y+10), (x+80, y+70), (x+145, y+40)]
    out = [f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{C["border"]}" stroke-dasharray="3 4"/>'
           for a, b in [(pts[0], pts[1]), (pts[0], pts[2]), (pts[1], pts[3]), (pts[2], pts[3])]]
    for i, (px, py) in enumerate(pts):
        col = C["accent"] if i in (0, 3) else C["muted"]
        out.append(f'<circle cx="{px}" cy="{py}" r="7" fill="{C["bg"]}" stroke="{col}" stroke-width="1.5"/>')
    return "".join(out)


CARDS = [
    ("card-boabot.svg", "LAB / 001 — RAG", "BoABot",
     "Albanian-language banking assistant that answers only from retrieved evidence and checks every sentence against its sources.",
     ["RAG", "pgvector", "bge-m3"], art_chat),
    ("card-credit-risk.svg", "LAB / 002 — RISK", "Credit Risk Platform",
     "Probability-of-default and NPL early-warning scoring with SHAP explanations, drift monitoring and next-best-offer recommendations.",
     ["CatBoost", "XGBoost", "PostgreSQL"], art_bars),
    ("card-jagent.svg", "LAB / 003 — RANKING", "jagent",
     "Job-search pipeline that collects postings, ranks them against a profile and explains a shortlist in a local dashboard.",
     ["Python", "pgvector", "LLM"], art_rank),
    ("card-tiranatips.svg", "LAB / 004 — RETRIEVAL", "TiranaTips",
     "A multilingual city-guide experiment built around retrieval-augmented generation.",
     ["RAG", "Multilingual", "Python"], art_nodes),
]


ART_W = {"art_chat": 160, "art_bars": 150, "art_rank": 150, "art_nodes": 152}


def card(fname, label, title, desc, tags, art):
    W, H, b = 600, 360, []
    b.append(text(label, 32, 48, "mono", 13, C["accent"], 1.2)[0])
    b.append(arrow(W - 48, 34, C["accent"]))
    b.append(art(W - 48 - ART_W[art.__name__], 82))
    b.append(text(title, 32, 214, "sans", 34, C["ink"], -0.6)[0])
    lines = wrap(desc, "sans", 16, W - 64)
    assert len(lines) <= 2, (title, lines)
    for i, line in enumerate(lines):
        b.append(text(line, 32, 248 + i * 24, "sans", 16, C["muted"])[0])
    x = 32
    for t in tags:
        tw = width(t, "mono", 12) + len(t) * 0.6
        b.append(f'<rect x="{x}" y="{H-48}" width="{tw+20}" height="26" rx="3" fill="{C["panel"]}" stroke="{C["border"]}"/>')
        b.append(text(t, x + 10, H - 30, "mono", 12, C["muted"], 0.6)[0])
        x += tw + 30
    (OUT / fname).write_text(svg(W, H, "".join(b)))


if __name__ == "__main__":
    banner()
    for c in CARDS:
        card(*c)
    print(sorted(p.name for p in OUT.iterdir()))
