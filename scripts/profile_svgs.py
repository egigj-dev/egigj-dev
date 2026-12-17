"""Build the profile SVGs: hero, facts strip, problems -> systems, work cards, links, heatmap.

Each asset is written in a light and a dark variant; the README swaps them with <picture>.

Variables:
  OUT       - output folder (assets/)
  PHOTO     - avatar image (assets/photo); initials are drawn when it is missing
  NAME, ROLE, TAGLINE, CHIPS - hero text
  FACTS     - (icon, line 1, line 2) for the facts strip
  PROJECTS  - (slug, name, problem, one-line problem description, card tags, accent, art)
  LINKS     - (slug, label, icon) for the link buttons
"""
import base64
import datetime as dt
import math
import zlib
import random
from pathlib import Path

from svglib import THEMES, svg, text, width

OUT = Path(__file__).resolve().parent.parent / "assets"
PHOTO = OUT / "photo"  # GitHub avatar, downloaded by update_stats.py (PNG or JPEG bytes)
NAME, ROLE = "Egi Gjineci", "AI / ML Engineer · Tirana, Albania"
TAGLINE = ("I build systems that", "make ", "data useful.")
CHIPS = ["Agentic AI", "ML", "RAG", "Cloud"]
FACTS = [("cap", "Computer Engineering", "ITU · Istanbul"),
         ("pin", "Tirana", "Albania"),
         ("spark", "Agentic AI · ML", "NLP · RAG · risk"),
         ("globe", "sq · en · it · tr", "languages")]
PROJECTS = [
    ("boabot", "BoABot", "Language & Knowledge", "Answering banking regulations in Albanian, with routing and handoff.",
     "RAG · Agentic", "green", "lines"),
    ("credit-risk", "Credit Risk", "Risk & Prediction", "Explainable credit-risk and early-warning scoring.",
     "ML · Explainability", "orange", "contours"),
    ("jagent", "jagent", "Information & Matching", "Turning job listings into a ranked, explained shortlist.",
     "Ranking · LLM", "blue", "network"),
    ("greentrack", "GreenTrack", "Energy & Forecasting", "Forecasting electricity consumption on AWS.",
     "AWS · Forecasting", "teal", "waves"),
]
CARD_TITLES = {"credit-risk": "Credit Risk Platform"}
LINKS = [("website", "Website", "globe"), ("linkedin", "LinkedIn", "in"),
         ("github", "GitHub", "code"), ("blog", "Blog", "book")]
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def accent(t, name):
    return {"teal": t["teal"], "green": t["green"], "orange": t["orange"], "blue": t["blue"], "purple": t["purple"]}[name]


# ---------------- icons (24px line icons) ----------------
def icon(kind, x, y, col, s=1.0):
    g = f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
    p = {
        "cap": '<path d="M2 9 12 4l10 5-10 5Z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/><path d="M22 9v6"/>',
        "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>',
        "spark": '<path d="M13 2 4 14h7l-1 8 9-12h-7Z"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/>',
        "in": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2.5 2.5 0 0 1 5 0v4M12 10v7"/>',
        "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
        "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2Z"/><path d="M4 19V5M8 7h7"/>',
        "arrow": '<path d="M7 17 17 7M8 7h9v9"/>',
    }[kind]
    return g + p + "</g>"


# ---------------- hero ----------------
def particle_wave(t, x0, x1, y0, y1, seed=7):
    """Dotted 3D-ish wave field, fading in from the left (mockup 03)."""
    rnd, out = random.Random(seed), []
    rows, cols = 26, 70
    for r in range(rows):
        depth = r / (rows - 1)
        for c in range(cols):
            u = c / (cols - 1)
            x = x0 + u * (x1 - x0) + depth * 30
            y = (y0 + (y1 - y0) * (0.25 + 0.6 * depth)
                 + 26 * math.sin(u * 5.2 + depth * 2.4) * (0.4 + depth)
                 - 34 * math.exp(-((u - 0.75) ** 2) / 0.03) * (1 - depth))
            fade = min(1, u * 1.6) * (0.35 + 0.65 * depth)
            if rnd.random() > 0.15 + 0.75 * fade:
                continue
            col = t["teal"] if (u + rnd.random() * 0.3) < 0.75 else t["purple"]
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6 + 0.9 * depth:.2f}" fill="{col}" opacity="{0.25 + 0.6 * fade * t["dots"]:.2f}"/>')
    return "".join(out)


def hero(t):
    W, H, b = 780, 300, []
    b.append(f'<defs><linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="{t["teal"]}"/>'
             f'<stop offset="1" stop-color="{t["purple"]}"/></linearGradient>'
             f'<clipPath id="card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/></clipPath>'
             f'<clipPath id="ph"><rect x="38" y="38" width="224" height="224" rx="12"/></clipPath></defs>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>')
    b.append(f'<g clip-path="url(#card)">{particle_wave(t, 360, 800, 10, 300)}</g>')
    # photo or initials
    if PHOTO.exists():
        raw = PHOTO.read_bytes()
        mime = "image/png" if raw[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
        b.append(f'<image clip-path="url(#ph)" x="38" y="38" width="224" height="224" preserveAspectRatio="xMidYMid slice" '
                 f'href="data:{mime};base64,{base64.b64encode(raw).decode()}"/>')
        b.append(f'<rect x="38.5" y="38.5" width="223" height="223" rx="12" fill="none" stroke="{t["border"]}"/>')
    else:
        b.append(f'<rect x="38" y="38" width="224" height="224" rx="12" fill="{t["subtle"]}" stroke="{t["border"]}"/>')
        b.append(text("EG", 150, 172, "sans6", 64, t["muted"], "middle")[0])
    x = 296
    b.append(text(NAME, x, 76, "sans6", 36, t["fg"])[0])
    b.append(text(ROLE, x + 1, 106, "sans", 17.5, t["muted"])[0])
    b.append(text(TAGLINE[0], x, 160, "sans", 30, t["fg"])[0])
    p, x2 = text(TAGLINE[1], x, 198, "sans", 30, t["fg"])
    b.append(p)
    b.append(text(TAGLINE[2], x2, 198, "sans5", 30, "url(#hl)")[0])
    cx = x + 1
    for chip in CHIPS:
        w = width(chip, "sans5", 14) + 26
        b.append(f'<rect x="{cx:.1f}" y="232" width="{w:.1f}" height="30" rx="15" fill="{t["card"]}" stroke="{t["border"]}"/>')
        b.append(text(chip, cx + 13, 252, "sans5", 14, t["fg"])[0])
        cx += w + 8
    return svg(W, H, "".join(b))


# ---------------- facts strip ----------------
def facts(t):
    W, H, b = 780, 96, []
    b.append(f'<path d="M0 .5H{W}M0 {H-.5}H{W}" stroke="{t["border"]}"/>')
    # columns sized to their content, with equal gaps (dividers sit mid-gap)
    widths = [40 + max(width(l1, "sans5", 16.5), width(l2, "sans", 14.5)) for _, l1, l2 in FACTS]
    gap = (W - 16 - sum(widths)) / (len(FACTS) - 1)
    x = 8
    for i, ((ic, l1, l2), w) in enumerate(zip(FACTS, widths)):
        if i:
            b.append(f'<path d="M{x - gap / 2:.1f} 26V70" stroke="{t["border"]}"/>')
        b.append(icon(ic, x, 32, t["muted"], 1.1))
        b.append(text(l1, x + 40, 44, "sans5", 16.5, t["fg"])[0])
        b.append(text(l2, x + 40, 66, "sans", 14.5, t["muted"])[0])
        x += w + gap
    return svg(W, H, "".join(b))


# ---------------- problems -> systems (timeline) ----------------
def problems(t):
    W, H, b = 780, 292, []
    b.append(f'<path d="M14 30V262" stroke="{t["border"]}" stroke-width="1.5"/>')
    for i, (_, name, prob, desc, _, acc, _) in enumerate(PROJECTS):
        y, col = 34 + i * 74, accent(t, acc)
        b.append(f'<circle cx="14" cy="{y}" r="7" fill="{col}" stroke="{t["card"]}" stroke-width="3"/>')
        b.append(text(prob, 44, y + 6, "sans5", 19, t["fg"])[0])
        b.append(text(desc, 44, y + 32, "sans", 16, t["muted"])[0])
        w = width(name, "sans5", 15.5) + 34
        b.append(f'<rect x="{W-2-w:.1f}" y="{y-11}" width="{w:.1f}" height="32" rx="16" fill="none" stroke="{col}" stroke-width="1.4"/>')
        b.append(text(name, W - 2 - w / 2, y + 10.5, "sans5", 15.5, col, "middle")[0])
    return svg(W, H, "".join(b))


# ---------------- work cards with generative thumbnails ----------------
def art(kind, t, col, w, h, seed):
    rnd, o = random.Random(seed), []
    if kind == "lines":  # stacked text-like lines: documents / retrieval
        for i in range(9):
            y = 16 + i * 11
            for j in range(rnd.randint(2, 4)):
                x = 14 + j * 30 + rnd.randint(0, 6)
                o.append(f'<rect x="{x}" y="{y}" width="{rnd.randint(10, 26)}" height="4" rx="2" fill="{col}" opacity="{0.25 + 0.6 * rnd.random():.2f}"/>')
    elif kind == "contours":  # flowing contour lines: risk surfaces
        for i in range(14):
            d = f"M-10 {10 + i * 8}"
            for k in range(1, 7):
                d += f" Q{k * 24 - 12} {10 + i * 8 + rnd.randint(-14, 14)} {k * 24} {10 + i * 8 + rnd.randint(-6, 6)}"
            o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1" opacity="{0.3 + 0.04 * i:.2f}"/>')
    elif kind == "network":  # nodes + edges: matching
        pts = [(rnd.uniform(10, w - 10), rnd.uniform(10, h - 10)) for _ in range(18)]
        for i, (x1, y1) in enumerate(pts):
            for x2, y2 in pts[i + 1:]:
                if math.hypot(x2 - x1, y2 - y1) < 42:
                    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width=".8" opacity=".5"/>')
        o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{col}"/>' for x, y in pts]
    elif kind == "waves":  # load curves: energy
        for i in range(7):
            d = " ".join(f"{'M' if k == 0 else 'L'}{k * 4} {h * 0.75 - 8 * i - 14 * math.sin(k / 5 + i) - 6 * math.sin(k / 2.1):.1f}" for k in range(w // 4 + 1))
            o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.2" opacity="{0.25 + 0.1 * i:.2f}"/>')
    return "".join(o)


def card(t, slug, name, tags, acc, kind):
    W, H, b = 380, 104, []
    col = accent(t, acc)
    title = CARD_TITLES.get(slug, name)
    b.append(f'<defs><clipPath id="th"><rect x="1" y="1" width="110" height="{H-2}" rx="10"/></clipPath></defs>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>')
    b.append(f'<g clip-path="url(#th)"><rect x="0" y="0" width="112" height="{H}" fill="{t["subtle"]}"/>{art(kind, t, col, 112, H, zlib.crc32(slug.encode()))}</g>')
    b.append(f'<path d="M111 1V{H-1}" stroke="{col}" stroke-width="2"/>')
    b.append(text(title, 132, 44, "sans6", 20, t["fg"])[0])
    b.append(text(tags, 132, 72, "sans", 15, t["muted"])[0])
    b.append(icon("arrow", W - 36, H - 34, t["muted"], 0.8))
    return svg(W, H, "".join(b))


# ---------------- link buttons ----------------
def link_button(t, label, ic):
    w = int(width(label, "sans5", 14.5) + 54)
    b = [f'<rect x=".5" y=".5" width="{w-1}" height="31" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>',
         icon(ic, 12, 7, t["muted"], 0.75), text(label, 38, 21.5, "sans5", 14.5, t["fg"])[0]]
    return svg(w, 32, "".join(b))


# ---------------- contribution heatmap (live) ----------------
def levels(counts):
    """Map daily counts to 0..4 like GitHub: 0 = none, then quartiles of non-zero days."""
    nz = sorted(c for c in counts if c)
    if not nz:
        return [0] * len(counts)
    q = [nz[int(len(nz) * f) - 1 if int(len(nz) * f) else 0] for f in (0.25, 0.5, 0.75)]
    return [0 if c == 0 else 1 + sum(c > v for v in q) for c in counts]


def heatmap(t, weeks):
    """weeks: list of weeks, each a list of (YYYY-MM-DD, count) starting on Sunday."""
    cell, gap, x0, y0 = 11, 3, 34, 26
    W, H, b = 780, 152, []
    lv = levels([c for w in weeks for _, c in w])
    k, last_month = 0, None
    for i, wk in enumerate(weeks):
        x = x0 + i * (cell + gap)
        month = wk[0][0][5:7]
        if month != last_month and i < len(weeks) - 2:
            b.append(text("JanFebMarAprMayJunJulAugSepOctNovDec"[(int(month) - 1) * 3:int(month) * 3], x, 16, "sans", 12.5, t["muted"])[0])
            last_month = month
        for date, _ in wk:
            d = (dt.date.fromisoformat(date).weekday() + 1) % 7  # row: Sunday = 0
            b.append(f'<rect x="{x}" y="{y0 + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="{t["heat"][lv[k]]}"/>')
            k += 1
    for d, lab in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        b.append(text(lab, 0, y0 + d * (cell + gap) + 9, "sans", 12, t["muted"])[0])
    lx = W - 4 - 5 * (cell + gap) - width("More", "sans", 12.5)
    b.append(text("Less", lx - 6, H - 6, "sans", 12.5, t["muted"], "end")[0])
    for i in range(5):
        b.append(f'<rect x="{lx + i * (cell + gap)}" y="{H - 16}" width="{cell}" height="{cell}" rx="2" fill="{t["heat"][i]}"/>')
    b.append(text("More", lx + 5 * (cell + gap) + 2, H - 6, "sans", 12.5, t["muted"])[0])
    total = sum(c for w in weeks for _, c in w)
    b.append(text(f"{total} contributions in the last year", 0, H - 6, "sans", 12.5, t["muted"])[0])
    return svg(W, H, "".join(b))


def sample_weeks():
    """Deterministic placeholder calendar for local previews (the Action draws real data)."""
    rnd, start = random.Random(3), dt.date(2025, 12, 14)
    return [[((start + dt.timedelta(w * 7 + d)).isoformat(), rnd.choice([0, 0, 0, 1, 2, 4, 9])) for d in range(7)] for w in range(53)]


def build_live(weeks):
    """Assets redrawn daily: heatmap (activity) and hero (avatar may have changed)."""
    for th, t in THEMES.items():
        (OUT / f"heatmap-{th}.svg").write_text(heatmap(t, weeks))
        (OUT / f"hero-{th}.svg").write_text(hero(t))


def build_static():
    for th, t in THEMES.items():
        (OUT / f"hero-{th}.svg").write_text(hero(t))
        (OUT / f"facts-{th}.svg").write_text(facts(t))
        (OUT / f"problems-{th}.svg").write_text(problems(t))
        for slug, name, _, _, tags, acc, kind in PROJECTS:
            (OUT / f"card-{slug}-{th}.svg").write_text(card(t, slug, name, tags, acc, kind))
        for slug, label, ic in LINKS:
            (OUT / f"link-{slug}-{th}.svg").write_text(link_button(t, label, ic))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    build_static()
    print(sorted(p.name for p in OUT.iterdir()))
