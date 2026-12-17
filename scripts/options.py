"""Generate the SVG assets for design options A (terminal), B (dashboard), C (architecture).

Every asset is written in a light and a dark variant (README swaps them with <picture>).

Variables:
  OUT      - output folder (assets/)
  MONTHLY  - (month label, contributions) for the activity charts; the live version is
             filled by scripts/update_stats.py once an option is chosen
  INFO     - (key, value) rows for the neofetch-style terminal (option A)
  PROJECTS - (name, description, tags, accent) for project cards and diagram rows
"""
from pathlib import Path
from svglib import THEMES, svg, text, runs, width

OUT = Path(__file__).resolve().parent.parent / "assets"
MONTHLY = [("J", 40), ("F", 62), ("M", 38), ("A", 18), ("M", 40), ("J", 16),
           ("J", 17), ("A", 15), ("S", 0), ("O", 64), ("N", 200), ("D", 17)]
INFO = [("role", "AI/ML Engineer"), ("location", "Tirana, Albania"),
        ("focus", "NLP · RAG · credit-risk ML"), ("data", "Python · PostgreSQL · pgvector"),
        ("ml", "CatBoost · XGBoost · SHAP · YOLO"), ("cloud", "AWS · Docker"),
        ("speaks", "sq · en · it"), ("studied", "Computer Eng. @ ITU"),
        ("activity", "527 contributions / yr")]
PROJECTS = [
    ("BoABot", "Albanian-language banking assistant; answers only from retrieved, sentence-checked evidence.",
     ["RAG", "pgvector", "bge-m3"], "green", "Albanian regulations", "RAG · bge-m3"),
    ("Credit Risk Platform", "Default and NPL early-warning scoring with SHAP explanations and drift monitoring.",
     ["CatBoost", "XGBoost", "SHAP"], "blue", "loan & customer data", "CatBoost · SHAP"),
    ("jagent", "Collects job postings, ranks them against a profile and explains a shortlist.",
     ["pgvector", "LLM", "ranking"], "purple", "job postings", "embeddings · ranking"),
    ("GreenTrack", "Electricity consumption forecasting on AWS; team project, I built the ML & GenAI part.",
     ["AWS", "forecasting", "GenAI"], "orange", "smart-meter readings", "forecasting · GenAI"),
]
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}"


def wrap(s, font, size, maxw):
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if width(t, font, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


# ---------------- Option A: neofetch terminal ----------------
LETTERS = {
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
}


def option_a(t):
    W, H, b = 780, 450, []
    b.append(f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
             f'<stop offset="0" stop-color="{t["green"]}"/><stop offset=".55" stop-color="{t["blue"]}"/>'
             f'<stop offset="1" stop-color="{t["purple"]}"/></linearGradient>'
             f'<clipPath id="type"><rect x="0" y="0" width="0" height="{H}" class="typing"/></clipPath></defs>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{t["term"]}" stroke="{t["border"]}"/>')
    b.append(f'<path d="M.5 36 H{W-.5}" stroke="{t["border"]}"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        b.append(f'<circle cx="{20+i*20}" cy="18" r="6" fill="{c}"/>')
    b.append(text("egi@tirana: ~", W / 2, 23, "mono", 13, t["muted"], "middle")[0])
    # typed command
    p, x = runs([("egi@tirana", t["green"]), (":", t["muted"]), ("~", t["blue"]), ("$ ", t["muted"])], 24, 68, "mono", 15)
    b.append(p)
    b.append(f'<g clip-path="url(#type)">{text("neofetch", x, 68, "mono", 15, t["termfg"])[0]}</g>')
    # block letters EGI with gradient
    cell, gap, x0, y0 = 13, 2, 34, 104
    cx = x0
    for ch in "EGI":
        rows = LETTERS[ch]
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                if v == "1":
                    b.append(f'<rect class="fade" style="animation-delay:{1.1+0.02*r}s" x="{cx+c*(cell+gap)}" y="{y0+r*(cell+gap)}" '
                             f'width="{cell}" height="{cell}" rx="2" fill="url(#g)"/>')
        cx += len(rows[0]) * (cell + gap) + 12
    # activity bars under the letters
    top = max(v for _, v in MONTHLY)
    bx, by = x0, 290
    for i, (m, v) in enumerate(MONTHLY):
        h = 6 + 54 * (v / top) ** 0.5 if v else 3
        b.append(f'<rect class="grow" style="animation-delay:{1.6+i*0.05}s" x="{bx+i*19}" y="{by+60-h:.1f}" width="13" height="{h:.1f}" rx="2" '
                 f'fill="{t["green"] if v == top else t["green2"]}" opacity="{1 if v == top else .55}"/>')
        b.append(text(m, bx + i * 19 + 6.5, by + 78, "mono", 11, t["muted"], "middle")[0])
    b.append(text("activity · last 12 months", bx, by + 100, "mono", 12, t["muted"])[0])
    # info column
    ix, iy = 316, 104
    p, _ = runs([("egi", t["green"]), ("@", t["muted"]), ("tirana", t["green"])], ix, iy, "mono", 15)
    b.append(f'<g class="fade" style="animation-delay:1.1s">{p}'
             f'<path d="M{ix} {iy+10} H{ix+width("egi@tirana", "mono", 15)}" stroke="{t["muted"]}" stroke-dasharray="2 3"/></g>')
    for i, (k, v) in enumerate(INFO):
        y = iy + 34 + i * 25
        kp = text(k, ix, y, "mono", 15, t["blue"])[0]
        vp = text(v, ix + 104, y, "mono", 15, t["termfg"])[0]
        b.append(f'<g class="fade" style="animation-delay:{1.2+i*0.07}s">{kp}{vp}</g>')
    for i, c in enumerate(["fg", "muted", "green", "green2", "blue", "purple", "orange", "border"]):
        b.append(f'<rect class="fade" style="animation-delay:2s" x="{ix+i*26}" y="{iy+270}" width="22" height="14" rx="2" fill="{t[c]}"/>')
    # final prompt with cursor
    p, x = runs([("egi@tirana", t["green"]), (":", t["muted"]), ("~", t["blue"]), ("$ ", t["muted"])], 24, H - 22, "mono", 15)
    b.append(f'<g class="fade" style="animation-delay:2.2s">{p}<rect class="cur" x="{x+2:.1f}" y="{H-36}" width="9" height="17" fill="{t["green"]}"/></g>')
    style = (".typing{animation:ty .9s steps(8) .2s forwards}@keyframes ty{to{width:780px}}"
             ".fade{opacity:0;animation:fd .35s ease-out forwards}@keyframes fd{to{opacity:1}}"
             ".grow{opacity:0;animation:fd .4s ease-out forwards}"
             ".cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}" + REDUCED)
    return svg(W, H, "".join(b), style)


# ---------------- Option B: data dashboard ----------------
def option_b_hero(t):
    W, H, b = 780, 250, []
    b.append(f'<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["green2"]}" stop-opacity=".35"/>'
             f'<stop offset="1" stop-color="{t["green2"]}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="6"/></clipPath></defs>')
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="6" fill="{t["canvas"]}" stroke="{t["border"]}"/>')
    # area chart of monthly activity (sqrt scale), across the lower half
    top = max(v for _, v in MONTHLY)
    pts = [(i * (W / (len(MONTHLY) - 1)), H - 34 - 110 * (v / top) ** 0.5) for i, (_, v) in enumerate(MONTHLY)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        mx = (x1 + x2) / 2
        d += f" C{mx:.1f} {y1:.1f} {mx:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"
    b.append(f'<g clip-path="url(#c)"><path d="{d} L{W} {H} L0 {H} Z" fill="url(#a)"/>'
             f'<path class="draw" d="{d}" fill="none" stroke="{t["green2"]}" stroke-width="2.2"/></g>')
    for i, (m, _) in enumerate(MONTHLY[1:-1], 1):
        b.append(text(m, pts[i][0], H - 12, "mono", 11, t["muted"], "middle")[0])
    # identity
    b.append(text("Egi", 32, 74, "sans6", 46, t["fg"])[0])
    b.append(text("AI/ML Engineer · Tirana, Albania", 34, 106, "sans", 18, t["muted"])[0])
    x = 34
    for chip, col in [("NLP", "green"), ("RAG", "blue"), ("credit-risk ML", "purple"), ("AWS", "orange")]:
        w = width(chip, "mono", 13) + 22
        b.append(f'<rect x="{x}" y="122" width="{w:.1f}" height="26" rx="13" fill="none" stroke="{t[col]}"/>')
        b.append(text(chip, x + 11, 140, "mono", 13, t[col])[0])
        x += w + 8
    # headline stat
    b.append(text("527", W - 32, 78, "sans6", 46, t["fg"], "end")[0])
    b.append(text("contributions · last 12 months", W - 32, 102, "mono", 12, t["muted"], "end")[0])
    style = (".draw{stroke-dasharray:1400;stroke-dashoffset:1400;animation:dr 1.8s ease-out .2s forwards}"
             "@keyframes dr{to{stroke-dashoffset:0}}" + REDUCED)
    return svg(W, H, "".join(b), style)


BOOK = ("M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7"
        ".75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25"
        ".25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z")


def option_b_card(t, name, desc, tags, accent):
    W, H, b = 380, 150, []
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="6" fill="{t["canvas"]}" stroke="{t["border"]}"/>')
    b.append(f'<path transform="translate(18 20)" fill="{t["muted"]}" d="{BOOK}"/>')
    p, x = text(name, 42, 34, "sans6", 17, t["blue"])
    b.append(p)
    w = width("Public", "sans5", 11) + 14
    b.append(f'<rect x="{x+10:.1f}" y="21" width="{w:.1f}" height="19" rx="9.5" fill="none" stroke="{t["border"]}"/>')
    b.append(text("Public", x + 17, 34.5, "sans5", 11, t["muted"])[0])
    for i, line in enumerate(wrap(desc, "sans", 14.5, W - 36)[:3]):
        b.append(text(line, 18, 64 + i * 21, "sans", 14.5, t["muted"])[0])
    b.append(f'<circle cx="24" cy="{H-21}" r="6" fill="{t[accent]}"/>')
    b.append(text("  ·  ".join(tags), 38, H - 16, "sans", 13, t["muted"])[0])
    return svg(W, H, "".join(b))


# ---------------- Option C: system architecture ----------------
def node(t, x, y, w, h, label, col, sub=None, strong=False):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{t["subtle"]}" stroke="{t[col]}" stroke-width="{1.6 if strong else 1.2}"/>']
    if sub:
        out.append(text(label, x + w / 2, y + h / 2 - 3, "sans6" if strong else "sans5", 15, t["fg"], "middle")[0])
        out.append(text(sub, x + w / 2, y + h / 2 + 15, "mono", 11.5, t["muted"], "middle")[0])
    else:
        out.append(text(label, x + w / 2, y + h / 2 + 5, "sans6" if strong else "sans5", 14.5, t["fg"], "middle")[0])
    return "".join(out)


def option_c(t):
    W, H, b = 780, 470, []
    b.append(text("Egi", 0, 40, "sans6", 34, t["fg"])[0])
    b.append(text("AI/ML engineer · Tirana, Albania", width("Egi", "sans6", 34) + 14, 40, "sans", 18, t["muted"])[0])
    b.append(text("$ cat architecture.svg  # how my work fits together", 0, 66, "mono", 12.5, t["muted"])[0])
    cols = [(0, "DATA"), (290, "MODELS"), (580, "PRODUCTS")]
    for x, lab in cols:
        b.append(text(lab, x + 100, 104, "mono", 12, t["muted"], "middle")[0])
    for i, (name, _, _, col, src, model) in enumerate(PROJECTS):
        y = 118 + i * 66
        b.append(node(t, 0, y, 200, 48, src, "border"))
        b.append(node(t, 290, y, 200, 48, model.split(" · ")[0], col, model.split(" · ")[1] if " · " in model else None))
        b.append(node(t, 580, y, 200, 48, name, col, strong=True))
        for x1, x2 in [(200, 290), (490, 580)]:
            b.append(f'<path class="flow" d="M{x1} {y+24} H{x2-6}" stroke="{t[col]}" stroke-width="1.6" stroke-dasharray="4 5"/>')
            b.append(f'<path d="M{x2-7} {y+19} L{x2} {y+24} L{x2-7} {y+29}" fill="none" stroke="{t[col]}" stroke-width="1.6"/>')
    # infrastructure bar
    y = 118 + 4 * 66 + 10
    b.append(f'<rect x="0" y="{y}" width="{W}" height="56" rx="8" fill="none" stroke="{t["border"]}" stroke-dasharray="5 4"/>')
    cx, cy = 34, y + 28
    b.append(f'<path fill="none" stroke="{t["orange"]}" stroke-width="1.6" stroke-linejoin="round" '
             f'd="M{cx-18} {cy+9} H{cx+18} A8 8 0 0 0 {cx+16} {cy-7} A10.5 10.5 0 0 0 {cx-3} {cy-10} A8 8 0 0 0 {cx-18} {cy-1} A5 5 0 0 0 {cx-18} {cy+9} Z"/>')
    b.append(text("INFRA", 66, cy + 4, "mono", 12, t["muted"])[0])
    x = 124
    for chip in ["AWS", "Docker", "PostgreSQL", "pgvector", "Python", "Power BI"]:
        w = width(chip, "mono", 13) + 22
        b.append(f'<rect x="{x}" y="{cy-13}" width="{w:.1f}" height="26" rx="13" fill="{t["subtle"]}" stroke="{t["border"]}"/>')
        b.append(text(chip, x + 11, cy + 5, "mono", 13, t["fg"])[0])
        x += w + 8
    style = (".flow{animation:fl 1.2s linear infinite}@keyframes fl{to{stroke-dashoffset:-18}}" + REDUCED)
    return svg(W + 2, H + 2, f'<g transform="translate(1 1)">{"".join(b)}</g>', style)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for th, t in THEMES.items():
        (OUT / f"a-terminal-{th}.svg").write_text(option_a(t))
        (OUT / f"b-hero-{th}.svg").write_text(option_b_hero(t))
        for name, desc, tags, accent, *_ in PROJECTS:
            slug = name.lower().replace(" ", "-")
            (OUT / f"b-card-{slug}-{th}.svg").write_text(option_b_card(t, name, desc, tags, accent))
        (OUT / f"c-arch-{th}.svg").write_text(option_c(t))
    print(sorted(p.name for p in OUT.glob("[abc]-*")))
