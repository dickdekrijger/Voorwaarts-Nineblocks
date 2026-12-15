#!/usr/bin/env python3
"""Bouwt de statische site van NineBlock Consulting in public/.

Gebruik:  python3 tools/build.py
Alle teksten staan in dit bestand; pas ze hier aan en draai het script opnieuw.
"""
import json
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "public"

# ---------------------------------------------------------------- instellingen
# LET OP: tijdelijke waarden. Vervangen zodra domein en adres vastliggen (zie README).
CONTACT_EMAIL = "hello@nineblockconsulting.com"
SITE_NAME = "NineBlock Consulting"
TM = "&trade;"

# ---------------------------------------------------------------- inhoud model
LENSES = {
    "people": {
        "name": "People", "href": "people.html", "cls": "people",
        "q": "Do your people have the trust, capacity and leadership they need to grow with the business?",
        "tag": "Unlock human potential",
    },
    "strategy": {
        "name": "Strategy", "href": "strategy.html", "cls": "strategy",
        "q": "Are you clear about where to compete, what makes you different, and where to invest next?",
        "tag": "Choose your course, smartly",
    },
    "org": {
        "name": "Organization", "href": "organization.html", "cls": "org",
        "q": "Can the way your business is structured and managed support the growth you want?",
        "tag": "Work together toward results",
    },
}

BLOCKS = {
    # lens: [(naam, korte omschrijving, subthema's, tools)]
    "strategy": [
        ("Business Strategy", "Set a smart course, then execute with excellence.",
         ["Business model", "Business environment", "Direction"],
         "Business Model Canvas, Value Proposition Canvas, Business Environment Scan, 5 Bold Steps, Four Actions Framework"),
        ("Brand Strategy", "Stand apart from the inside out: distinction rooted in identity.",
         ["Brand core", "Brand identity", "Marketing"],
         "Four Positioning Strategies, Brand Architecture, 9P Marketing Mix, Strategic Marketing Canvas"),
        ("Innovation", "Create new value: creative and consistent at the same time.",
         ["Explore", "Validate", "Accelerate"],
         "Innovation Framework, Design Thinking, Prototyping, Innovation Structure, Portfolio Management"),
    ],
    "org": [
        ("Management", "Create the conditions in which people can execute.",
         ["Management skills", "Conditions", "Execution"],
         "Management Canvas, Organizational Structure, 4DX, Flow, PDCA"),
        ("Processes", "Build a context that helps instead of hinders.",
         ["Value chain", "Leaks", "Flow"],
         "Process Canvas, Lean Value Stream, Spaghetti Diagram"),
        ("Resources", "Deploy talent, time and money where they earn the most.",
         ["Allocation", "Return", "Dashboards"],
         "Resources Canvas, ROI & performance, Now / Next / Later KPIs"),
    ],
    "people": [
        ("Leadership", "Own your actions. Every lasting change starts with self-leadership.",
         ["Self-awareness", "Self-leadership", "Leading others"],
         "Leadership Canvas, Integrated Leadership, Circle of Influence, Situational & Servant Leadership"),
        ("Collaboration", "Shape reality together, in real connection with others.",
         ["Patterns", "Positions", "Synergy"],
         "Collaboration Canvas, Sociogram, Scale of Collaboration, Five Dysfunctions, Team Contract & Core Values"),
        ("Inspiration", "Move from an inspired life, and inspire others along the way.",
         ["Reflection", "Purpose", "Momentum"],
         "Inspiration Canvas, Enneagram, The Ideal Team Player, Personal Mission, Personal Strategy & Planning"),
    ],
}

# ---------------------------------------------------------------- data voor de online tools
QUESTIONS = {
    "Business Strategy": ["We have a clear, shared view of where we compete &mdash; and where we don&rsquo;t.",
                          "Our business model is still the right one for the next three years."],
    "Brand Strategy": ["Customers can say in one sentence what makes us different.",
                       "What our brand promises and how we actually behave are the same thing."],
    "Innovation": ["We test new ideas with customers before we scale them.",
                   "We have a clear way to start, fund and stop new initiatives."],
    "Management": ["Our meetings lead to decisions, and decisions lead to follow-through.",
                   "Our managers have the skills and the room to lead execution."],
    "Processes": ["Work flows from sale to delivery without constant firefighting.",
                  "Our structure on paper matches how work really gets done."],
    "Resources": ["Talent, time and money go where they create the most value.",
                  "We steer on a small set of KPIs that everyone understands."],
    "Leadership": ["Our leaders take ownership of their own actions and impact.",
                   "Our leaders grow as fast as the company does."],
    "Collaboration": ["Teams work across boundaries without politics getting in the way.",
                      "Tension is addressed openly and constructively."],
    "Inspiration": ["People here know why their work matters.",
                    "We make time to step back, reflect and recharge."],
}

# Groeipijn/groeifijn per resultaatgebied; 'lenses' = de twee lenzen die dat resultaat raken.
PAINS = [
    {"pain": "Fierce competition", "painText": "You blend in; standing out the unhealthy way.",
     "gain": "Distinctiveness", "gainText": "Stand out, in a healthy way.", "lenses": ["strategy", "people"]},
    {"pain": "Diluted identity", "painText": "Who are we, really? An unhealthy culture.",
     "gain": "Stronger identity", "gainText": "A healthy culture people want to belong to.", "lenses": ["people", "org"]},
    {"pain": "Chaos", "painText": "Busy everywhere, results nowhere.",
     "gain": "Sharp focus", "gainText": "Healthy, sustainable performance.", "lenses": ["strategy", "org"]},
]

# Indicatieve trajectvormen voor de configurator (geen prijzen).
ENGAGEMENTS = {
    "scan": {"title": "Growth scan", "desc": "Map the real growing pain and the block with the biggest potential gain.",
             "phases": [{"name": "Intake & interviews", "weeks": 2, "d": "Conversations with leadership and key people; first data."},
                        {"name": "Analysis", "weeks": 1, "d": "We score all nine blocks and connect symptoms to causes."},
                        {"name": "Results session & Project Map", "weeks": 1, "d": "Shared conclusions, focus block and a first Project Map."}]},
    "block": {"title": "One-block program", "desc": "Go deep on the one building block that matters most right now.",
              "phases": [{"name": "Growth scan", "weeks": 3, "d": "Confirm the growing pain and the focus block."},
                         {"name": "Zoom in", "weeks": 6, "d": "What is it? Analyse how the block works today."},
                         {"name": "Zoom out", "weeks": 6, "d": "Opportunities: trends, options and first quick wins."},
                         {"name": "Forward", "weeks": 9, "d": "Targeted action: choose, plan and start executing."}]},
    "two": {"title": "Two-block program", "desc": "Work two connected blocks, for example strategy plus management rhythm.",
            "phases": [{"name": "Growth scan", "weeks": 3, "d": "Confirm the growing pain and both focus blocks."},
                       {"name": "Block A: zoom in & out", "weeks": 10, "d": "Analysis and opportunities for the first block."},
                       {"name": "Block B: zoom in & out", "weeks": 10, "d": "Analysis and opportunities for the second block."},
                       {"name": "Forward: one integrated plan", "weeks": 10, "d": "One plan, clear owners, first results secured."}]},
    "team": {"title": "Leadership team program", "desc": "Take your leadership team to the next level across the People blocks.",
             "phases": [{"name": "Growth scan", "weeks": 3, "d": "Team scan: leadership, collaboration and inspiration."},
                        {"name": "Leadership & collaboration modules", "weeks": 12, "d": "Monthly sessions with practice in between."},
                        {"name": "Management rhythm", "weeks": 8, "d": "Meetings, decisions and follow-through that work."},
                        {"name": "Embed", "weeks": 4, "d": "Make it stick: rituals, ownership and a look back."}]},
}


# ---------------------------------------------------------------- iconen (eigen lijn-iconen, 24x24)
ICONS = {
    "Business Strategy": '<circle cx="12" cy="12" r="9"/><polygon points="16,8 13.6,13.6 8,16 10.4,10.4"/>',
    "Brand Strategy": '<path d="M6 3h12l4 6-10 12L2 9z"/><path d="M2 9h20M12 21 8.5 9 12 3l3.5 6z"/>',
    "Innovation": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/>',
    "Management": '<path d="M4 6h9M19 6h1M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="16" cy="6" r="2.2"/><circle cx="9" cy="12" r="2.2"/><circle cx="17" cy="18" r="2.2"/>',
    "Processes": '<circle cx="6" cy="5.5" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M6 8v3a3 3 0 0 0 3 3h6a3 3 0 0 1 3 3v-1"/><path d="M15 5.5h4M17 3.5l2 2-2 2"/>',
    "Resources": '<path d="M3 21h18"/><rect x="5" y="12" width="3.2" height="9" rx="1"/><rect x="10.4" y="6" width="3.2" height="15" rx="1"/><rect x="15.8" y="9" width="3.2" height="12" rx="1"/>',
    "Leadership": '<path d="M5 21V4"/><path d="M5 4h12l-2.5 4.5L17 13H5"/>',
    "Collaboration": '<circle cx="9" cy="8" r="3.2"/><circle cx="17" cy="9" r="2.6"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M15.5 14.3c3 .2 5.5 2.4 5.5 5.7"/>',
    "Inspiration": '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    "people": '<circle cx="9" cy="8" r="3.2"/><circle cx="17" cy="9" r="2.6"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M15.5 14.3c3 .2 5.5 2.4 5.5 5.7"/>',
    "strategy": '<circle cx="12" cy="12" r="9"/><polygon points="16,8 13.6,13.6 8,16 10.4,10.4"/>',
    "org": '<path d="M3 21h18M5 21V8l7-5 7 5v13"/><path d="M9.5 21v-5h5v5M9 10.5h.01M15 10.5h.01"/>',
    "competition": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
    "identity": '<path d="M12 3a7 7 0 0 0-7 7c0 2 .4 3.8 1.2 5.4M12 3a7 7 0 0 1 7 7v1M12 7a3 3 0 0 0-3 3c0 3 .8 6 2.3 8.5M15 10c0 3-.5 5.5-1.6 8M12 11v1.5"/>',
    "chaos": '<path d="M3 12c2-6 4 6 6 0s4 6 6 0 4 6 6 0"/><path d="M3 18c3-2 5 2 8 0M14 6c3-2 5 2 7 0"/>',
    "distinct": '<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.5 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "focus": '<path d="M3 8V5a2 2 0 0 1 2-2h3M16 3h3a2 2 0 0 1 2 2v3M21 16v3a2 2 0 0 1-2 2h-3M8 21H5a2 2 0 0 1-2-2v-3"/><circle cx="12" cy="12" r="3"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "target": '<circle cx="12" cy="12" r="8"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5"/>',
    "arrow": '<path d="M7 17L17 7M8 7h9v9"/>',
    "heart": '<path d="M12 20s-7.5-4.4-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10z"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "balance": '<path d="M12 3v18M7 21h10M5 7h14"/><path d="M5 7l-3 6a3 3 0 0 0 6 0zM19 7l-3 6a3 3 0 0 0 6 0z"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14L7 21l5-3 5 3-1.5-7"/>',
    "hand": '<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V11M11 10V4.5a1.5 1.5 0 0 1 3 0V11M14 10.5V6a1.5 1.5 0 0 1 3 0v7c0 4.4-2.6 8-7 8-2.6 0-4-1.3-5.5-3.5L3 15a1.6 1.6 0 0 1 2.6-1.8L8 16"/>',
    "map": '<path d="M9 4L3 6.5v13.5l6-2.5 6 2.5 6-2.5V4l-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
    "mountain": '<path d="M2 20l7-12 4 6 3-4 6 10z"/><path d="M7.5 10.5l1.5 1.5 1.5-1.5"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
}


def icon(key, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[key]}</svg>'


def ibox(key):
    return f'<div class="ibox">{icon(key)}</div>'


def photo(name, alt, cls="wide", lens="", caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    lc = f" {LENSES[lens]['cls']}" if lens else ""
    return (f'<figure class="photo {cls}{lc} rv"><img src="assets/img/{name}.jpg" alt="{alt}" '
            f'loading="lazy" decoding="async" width="1600" height="1067">{cap}</figure>')


def ticker():
    items = []
    for lens in ["people", "strategy", "org"]:
        for b in BLOCKS[lens]:
            items.append(f'<span class="{LENSES[lens]["cls"]}"><i></i>{b[0]}</span>')
    row = "".join(items)
    return (f'<div class="ticker" aria-label="The nine building blocks"><div class="ticker-track">'
            f'<div class="tk">{row}</div><div class="tk dup" aria-hidden="true">{row}</div></div></div>')


# ---------------------------------------------------------------- piramide (SVG)
def pyramid_svg(size_id="p", labels=True, highlight=None, blocks=None, lenses=None,
                core=("CORE", "PRINCIPLES"), aria="The NineBlocks model: nine building blocks in three lenses, with principles at the core",
                icon_of=None):
    """Piramide in de opbouw van de originele Groeipiramide-plaat (Canva):
    drie werkgebieden als losse driehoeken (mens boven, strategie linksonder, organisatie rechtsonder),
    elk met drie bouwstenen en de naam van het werkgebied in de omgekeerde middendriehoek,
    met de principes in het hart."""
    blocks = blocks or BLOCKS
    lenses = lenses or LENSES
    icon_of = icon_of or {}
    # positie per bouwsteen binnen zijn werkgebied, zoals op de plaat: (boven, linksonder, rechtsonder) = index in BLOCKS
    POS = {"people": (2, 1, 0), "strategy": (1, 0, 2), "org": (0, 1, 2)}
    s, gap = 300.0, 18.0                 # zijde van een werkgebied-driehoek, ruimte ertussen
    H = s * math.sqrt(3) / 2
    W = 2 * s + gap + 40
    cx, top = W / 2, 20.0
    apex = {"people": (cx, top),
            "strategy": (cx - s / 2 - gap / 2, top + H + gap * 0.87),
            "org": (cx + s / 2 + gap / 2, top + H + gap * 0.87)}
    Ht = top + 2 * H + gap + 20
    pad = 5.0                            # witruimte tussen de kleine driehoeken

    def shrink(pts, d=pad):
        gx = sum(p[0] for p in pts) / 3
        gy = sum(p[1] for p in pts) / 3
        out = []
        for x, y in pts:
            dx, dy = x - gx, y - gy
            L = math.hypot(dx, dy)
            k = (L - d * 2) / L
            out.append((gx + dx * k, gy + dy * k))
        return out

    def pstr(pts):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    hl = " hl" if highlight else ""
    parts = [f'<svg class="pyr{hl}" viewBox="0 0 {W:.0f} {Ht:.0f}" role="img" aria-label="{aria}">']
    for lens, (ax, ay) in apex.items():
        L = lenses[lens]
        on = " on" if highlight == lens else ""
        m = (ax, ay)
        a = (ax - s / 4, ay + H / 2)
        b = (ax + s / 4, ay + H / 2)
        bl, br, bm = (ax - s / 2, ay + H), (ax + s / 2, ay + H), (ax, ay + H)
        subs = {"top": [m, b, a], "bl": [a, bm, bl], "br": [b, br, bm]}
        mid = [a, b, bm]
        # omgekeerde middendriehoek met de naam van het werkgebied
        parts.append(f'<polygon class="c {L["cls"]}{on}" points="{pstr(shrink(mid, pad))}"/>')
        parts.append(f'<text class="lens-t" x="{ax:.1f}" y="{ay + H / 2 + 30:.1f}">{L["name"]}</text>')
        for slot, idx in zip(("top", "bl", "br"), POS[lens]):
            name, desc = blocks[lens][idx][0], blocks[lens][idx][1]
            pts = shrink(subs[slot])
            parts.append(
                f'<polygon class="t {L["cls"]}{on}" points="{pstr(pts)}" tabindex="0" '
                f'data-name="{name}" data-lens="{L["name"]}" data-desc="{desc}" '
                f'data-href="{L["href"]}"><title>{name}</title></polygon>')
            if labels:
                tx = sum(p[0] for p in pts) / 3
                by = max(p[1] for p in pts)
                ico = icon_of.get(name, name)
                if ico in ICONS:
                    sz = 26
                    iy = by - 62
                    parts.append(f'<g class="pi" transform="translate({tx - sz / 2:.1f},{iy:.1f}) scale({sz / 24:.3f})">{ICONS[ico]}</g>')
                parts.append(f'<text x="{tx:.1f}" y="{by - 12:.1f}">{name}</text>')
    # hart: principes
    ccx, ccy = cx, top + H + gap + H / 3 + 4
    parts.append(f'<circle class="core" cx="{ccx:.1f}" cy="{ccy:.1f}" r="40"/>')
    parts.append(f'<text class="core-t" x="{ccx:.1f}" y="{ccy - 2:.1f}">{core[0]}</text>')
    parts.append(f'<text class="core-t" x="{ccx:.1f}" y="{ccy + 11:.1f}">{core[1]}</text>')
    parts.append("</svg>")
    return "".join(parts)


def mini_tri(fill="currentColor"):
    return (f'<svg width="30" height="26" viewBox="0 0 30 26" aria-hidden="true">'
            f'<polygon points="15,1 29,25 1,25" fill="none" stroke="{fill}" stroke-width="2"/>'
            f'<polygon points="15,1 22,13 8,13" fill="#9A5CA0"/>'
            f'<polygon points="8,13 15,25 1,25" fill="#2F6FD6"/>'
            f'<polygon points="22,13 29,25 15,25" fill="#E08A2C"/></svg>')


# ---------------------------------------------------------------- layout
NAV = [("nineblocks.html", "The Model"), ("strategy.html", "Strategy"),
       ("organization.html", "Organization"), ("people.html", "People"),
       ("methodology.html", "Methodology"), ("tools.html", "Tools"),
       ("experiences.html", "Experiences"), ("about.html", "About")]


def page(fname, title, desc, body):
    links = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a></li>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Marketing website for NineBlock Consulting, a strategy and organizational development consultancy. Visitors explore the NineBlocks model, a triangle of nine colored building blocks across strategy, organization and people, and can request a growth scan. Light cream, high-end editorial design with bold sans headlines.">
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#F7F3EC">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700;800&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="{SITE_NAME} home">{mini_tri()}<span>NineBlock<sup>TM</sup><small>Consulting</small></span></a>
    <button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <ul class="menu">{links}<li><a class="btn ghost" href="contact.html">Book a scan</a></li></ul>
  </div>
</header>
<main id="main">
{body}
</main>
<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <a class="brand" href="index.html">{mini_tri("#fff")}<span>NineBlock<sup>TM</sup><small style="color:#7F978D">Consulting</small></span></a>
        <p style="margin-top:22px;max-width:34ch">Strategy &amp; organizational development for ambitious, mid-sized companies that want to grow in a healthy way.</p>
      </div>
      <div><h5>The model</h5><ul><li><a href="nineblocks.html">NineBlocks{TM}</a></li><li><a href="strategy.html">Strategy</a></li><li><a href="organization.html">Organization</a></li><li><a href="people.html">People</a></li></ul></div>
      <div><h5>Company</h5><ul><li><a href="methodology.html">Methodology</a></li><li><a href="tools.html">Online tools</a></li><li><a href="experiences.html">Experiences</a></li><li><a href="about.html">About &amp; leadership</a></li></ul></div>
      <div><h5>Contact</h5><ul><li><a href="contact.html">Book a growth scan</a></li><li><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></li></ul></div>
    </div>
    <div class="legal">
      <span>&copy; 2026 {SITE_NAME}{TM}. NineBlock Consulting{TM} and NineBlocks{TM} are trademarks of {SITE_NAME}.</span>
      <span>The NineBlocks{TM} model builds on the Groeipiramide&copy; by Voorwaarts (the Netherlands).</span>
    </div>
  </div>
</footer>
<script src="assets/site.js" defer></script>
</body>
</html>
"""


def cta(title="Find your growing pain. Fix the right block.",
        text="Every engagement starts with a growth scan: we map your real growing pain, the building block with the biggest upside, and what a practical improvement plan looks like."):
    return f"""<section><div class="wrap"><div class="cta rv">
  <svg class="cta-tri" viewBox="0 0 100 87"><polygon points="50,0 100,87 0,87" fill="#fff"/></svg>
  <div><span class="eyebrow">Start with a scan</span><h2 style="margin-top:18px">{title}</h2><p>{text}</p></div>
  <div class="row-btns"><a class="btn light" href="contact.html">Book a growth scan <span class="arr">&rarr;</span></a></div>
</div></div></section>"""


def lens_cards(link=True):
    out = []
    order = ["people", "strategy", "org"]
    for i, key in enumerate(order):
        L = LENSES[key]
        names = " &middot; ".join(b[0] for b in BLOCKS[key])
        tag = "a" if link else "div"
        href = f' href="{L["href"]}"' if link else ""
        out.append(f'<{tag} class="lens {L["cls"]} rv d{i+1}"{href}><div class="lens-top"><div class="ibox">{icon(key)}</div><div class="num">0{i+1}</div></div>'
                   f'<h3>{L["name"]}</h3><p>{L["q"]}</p><div class="blocks">{names}</div></{tag}>')
    return '<div class="lenses">' + "".join(out) + "</div>"


PAIN_GAIN = f"""<div class="pg rv">
  <div class="pg-col"><h4>Growing pains</h4>
    <div class="pg-item">{icon("competition")}<div><b>Fierce competition</b><span>You blend in &mdash; standing out the unhealthy way</span></div></div>
    <div class="pg-item">{icon("identity")}<div><b>Diluted identity</b><span>Who are we, really? An unhealthy culture</span></div></div>
    <div class="pg-item">{icon("chaos")}<div><b>Chaos</b><span>Busy everywhere, results nowhere &mdash; unhealthy performance</span></div></div>
  </div>
  <div class="pg-mid" aria-hidden="true"><span>&rarr;</span></div>
  <div class="pg-col gain"><h4>Growth gains</h4>
    <div class="pg-item">{icon("distinct")}<div><b>Distinctiveness</b><span>Stand out &mdash; in a healthy way</span></div></div>
    <div class="pg-item">{icon("shield")}<div><b>Stronger identity</b><span>A healthy culture people want to belong to</span></div></div>
    <div class="pg-item">{icon("focus")}<div><b>Sharp focus</b><span>Healthy, sustainable performance</span></div></div>
  </div>
</div>"""

APPROACH = f"""<div class="steps">
  <div class="step rv">{ibox("search")}<div class="n">STEP 01</div><h3>Identify the pain</h3><p>Fierce competition, a diluted identity or plain chaos. We start with a growth scan to name the real growing pain &mdash; not the symptom.</p></div>
  <div class="step rv d1">{ibox("target")}<div class="n">STEP 02</div><h3>Choose the focus</h3><p>Which of the nine building blocks will move the needle most? We pick one, at most two. &ldquo;A little bit of everything&rdquo; never delivers.</p></div>
  <div class="step rv d2">{ibox("arrow")}<div class="n">STEP 03</div><h3>Deliver the gain</h3><p>Zoom in, zoom out, move forward. We work the block through in three phases while removing blockers and using accelerators from the other blocks.</p></div>
</div>"""

PILLARS = f"""<div class="grid3">
  <div class="pillar rv">{ibox("heart")}<h3>From the heart</h3><p>From what perspective do you run your business? Which principles drive your choices? Healthy growth starts at the foundation. Is your core in order before you scale?</p></div>
  <div class="pillar rv d1">{ibox("layers")}<h3>Strategy &times; development</h3><p>For truly lasting results, a one-dimensional approach falls short. NineBlocks{TM} looks at every challenge through strategy, organization <em>and</em> people.</p></div>
  <div class="pillar rv d2">{ibox("balance")}<h3>Balanced growth</h3><p>Healthy growth always delivers three results: healthy performance, healthy distinctiveness and a healthy culture. You work toward all three &mdash; consciously, and step by step.</p></div>
</div>"""


def blocks_section(lens):
    cards = []
    for i, (name, desc, subs, tools) in enumerate(BLOCKS[lens]):
        lis = "".join(f"<li>{s}</li>" for s in subs)
        cards.append(f'<div class="bcard {LENSES[lens]["cls"]} rv d{i+1}">{ibox(name)}<span class="tag">Block 0{i+1}</span>'
                     f'<h3>{name}</h3><p>{desc}</p><ul>{lis}</ul>'
                     f'<div class="tools"><b>Tools we use:</b> {tools}</div></div>')
    return '<div class="blocks3">' + "".join(cards) + "</div>"


# ---------------------------------------------------------------- pagina's
def home():
    body = f"""
<section class="hero photo-hero"><img src="assets/img/skyline.jpg" alt="City skyline at sunset along the lake" decoding="async" fetchpriority="high"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow rv">Strategy &amp; organizational development</span>
    <h1 class="rv d1" style="margin-top:26px">Healthy growth,<br><em class="s">block by block.</em></h1>
    <p class="lead rv d2">NineBlock Consulting{TM} helps ambitious companies grow in a structured, well-founded way &mdash; with NineBlocks{TM}, a proven model that looks at every growth challenge through strategy, organization and people.</p>
    <div class="row-btns rv d3"><a class="btn solid" href="contact.html">Book a growth scan <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html#scan">Take the free scan</a></div>
    <div class="hero-chips rv d3"><a href="tools.html#scan">{icon("search")}Growth Scan</a><a href="tools.html#map">{icon("map")}Project Map Builder</a><a href="tools.html#configure">{icon("layers")}Configurator</a></div>
  </div>
  <div class="pyr-wrap glass rv d2"><div class="float">{pyramid_svg()}</div>
    <div class="pyr-tip"><b>Nine building blocks</b><span>Hover or tap a block to see what it covers.</span></div></div>
</div></section>
{ticker()}
<section class="paper"><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">The NineBlocks{TM} model</span><h2>Three lenses.<br>Nine building blocks.</h2></div>
    <p class="lead">A growth problem can show up in one part of the business and start in another. NineBlocks{TM} helps your team connect what you&rsquo;re seeing to what needs attention first.</p>
  </div>
  {lens_cards()}
</div></section>

<section><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">Why it works</span><h2>From growing pains <em class="s">to growth gains.</em></h2></div>
    <p class="lead">Why are complex organizational issues so rarely solved &mdash; and why do they come back just as fast? Because the pain is treated where it shows, not where it starts.</p>
  </div>
  {PAIN_GAIN}
</div></section>

<section class="cine"><img src="assets/img/summit.jpg" alt="Mountain peaks rising above a sea of clouds at dawn" loading="lazy" decoding="async">
  <div class="wrap"><span class="eyebrow">Above the noise</span><h2 style="margin-top:18px">See the whole picture before you climb.</h2>
  <p class="lead">Most growth problems look different from above. We help leadership teams step back, see how strategy, organization and people connect &mdash; and then move forward together.</p>
  <div class="row-btns"><a class="btn light" href="experiences.html">Explore our experiences <span class="arr">&rarr;</span></a></div></div></section>

<section class="dark wm"><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">Our approach</span><h2>Three steps.<br>No shortcuts.</h2></div>
    <p class="lead">Structured and well-founded: every engagement follows the same clear process, so you always know where you are and why.</p>
  </div>
  {APPROACH}
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">What we believe</span><h2>Built on three pillars.</h2></div>
  <p class="lead">Work and organizations matter more than ever. We partner closely with ambitious leaders to build growth that lasts.</p></div>
  {PILLARS}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Online tools</span><h2>Try the model <em class="s">yourself.</em></h2></div>
  <p class="lead">Three free tools to put NineBlocks{TM} to work today: find your focus block, sketch a Project Map, and configure the engagement that fits.</p></div>
  {tools_teaser()}
</div></section>

<section><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">Leadership</span><h2 style="margin-top:18px">Led in the US by Ewout van Oosten.</h2>
    <p class="lead" style="margin-top:24px">NineBlock Consulting{TM} brings a methodology refined over more than fifteen years of strategy and organizational development work in Europe to American companies. Ewout van Oosten leads the US practice.</p>
    <div class="row-btns"><a class="btn ghost" href="about.html">Meet the team <span class="arr">&rarr;</span></a></div></div>
  <div class="qphoto rv d1"><img src="assets/img/boardroom.jpg" alt="Leadership team in discussion around a table" loading="lazy" decoding="async"><div><p class="quote">&ldquo;Investing in improvement now means reaping return, structure and balance later &mdash; right when change hits.&rdquo;</p><p class="quote-by">The NineBlocks{TM} philosophy</p></div></div>
</div></section>
{cta()}
"""
    return page("index.html", f"{SITE_NAME}™ — Healthy growth, block by block",
                "NineBlock Consulting helps ambitious companies grow in a structured, well-founded way with NineBlocks, a model of nine building blocks across strategy, organization and people.",
                body)


def model():
    body = f"""
<section class="phero lattice"><div class="wrap grid2" style="align-items:center">
  <div><div class="bar"></div><span class="eyebrow">The model</span><h1 style="margin-top:22px">NineBlocks<sup style="font-size:.3em">TM</sup></h1>
  <p class="lead">A toolkit for founders, executives and managers who are serious about healthy business growth. Principles at the core, nine building blocks in three lenses, and three results on the outside.</p>
  <div class="row-btns"><a class="btn solid" href="contact.html">Book a growth scan <span class="arr">&rarr;</span></a></div></div>
  <div class="pyr-wrap">{pyramid_svg()}<div class="pyr-tip"><b>Click a block</b><span>to go to its lens.</span></div></div>
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">How it works</span><h2>Built on three pillars.</h2></div>
  <p class="lead">NineBlocks{TM} maps which building blocks in your organization need extra attention. Its strength lies in three points.</p></div>
  {PILLARS}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Focus area</span><h2>Nine blocks you can actually influence.</h2></div>
  <p class="lead">The nine building blocks form the focus area: competencies within your circle of influence, where you can build real knowledge and skill. Each block has three sub-areas &mdash; 27 in total.</p></div>
  {lens_cards()}
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Result area</span><h2>Three results. <em class="s">Always in balance.</em></h2></div>
  <p class="lead">Pulling directly on results often leads to unhealthy growth. Only by working the focus areas &mdash; where you do have influence &mdash; do you get results that last.</p></div>
  {PAIN_GAIN}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">What it is not</span><h2>Three traps we help you avoid.</h2></div>
  <p class="lead">NineBlocks{TM} is not a silver bullet. Organizational development remains people work. The model gives you a shared language and a way to choose.</p></div>
  <div class="grid3">
    <div class="pillar rv"><div class="k">01</div><h3>The donut</h3><p>Beautiful on the outside, empty on the inside. Without healthy principles at the core, you won&rsquo;t create lasting value.</p></div>
    <div class="pillar rv d1"><div class="k">02</div><h3>The one-sided fix</h3><p>A simple answer to a complex problem. Miss the underlying dynamics and you get little or no result &mdash; and the problem comes back.</p></div>
    <div class="pillar rv d2"><div class="k">03</div><h3>Unbalanced growth</h3><p>Pushing straight on revenue or growth targets. Real, healthy growth comes through the focus areas, not around them.</p></div>
  </div>
</div></section>

<section class="photo-band" style="padding-top:110px"><div class="wrap split">
  {photo("planning", "Two people planning together over notes and a laptop", "std")}
  <div class="rv d1">{ibox("map")}<span class="eyebrow">From model to plan</span><h2 style="margin-top:18px">A shared language for the whole team.</h2>
  <p class="lead" style="margin-top:22px">NineBlocks{TM} is deliberately visual. Leadership teams use it to name what they see, agree on where to start, and keep each other honest along the way.</p></div>
</div></section>
<section style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Scope: the Project Map</span><h2>One visual. The whole engagement.</h2></div>
  <p class="lead">Once the focus is clear, the Project Map captures the scope in a single picture: growing pain, building block, blockers, accelerators and growth gain &mdash; plus the plan.</p></div>
  <div class="pmap">
    <div class="rv"><h4>Blockers</h4><p>Identify and remove blockers coming from other building blocks &mdash; for example, a management rhythm that keeps strategy from landing.</p></div>
    <div class="center rv d1"><span class="eyebrow">Focus block</span><h3 style="margin:14px 0 10px;color:#fff">Go deep on one block</h3><p>Explore its three underlying sub-areas, in three phases.</p>
      <div class="phases"><span>ZOOM IN &middot; what is it?</span><span>ZOOM OUT &middot; opportunities</span><span>FORWARD &middot; targeted action</span></div></div>
    <div class="rv d2"><h4>Accelerators</h4><p>Use strengths from other building blocks to boost the project &mdash; for example, an inspired team that speeds up a new strategy.</p></div>
  </div>
  <p class="muted" style="margin-top:22px;font-size:14px">The Project Map is a blueprint, not a fixed schedule: it is allowed to change as the engagement unfolds.</p>
</div></section>
{cta()}
"""
    return page("nineblocks.html", f"The NineBlocks™ model — {SITE_NAME}",
                "NineBlocks: principles at the core, nine building blocks across strategy, organization and people, and three balanced results.",
                body)


LADDER = [
    ("0", "Business model design", "Maximum focus on product–market fit and lift-off.", "Lean Startup / IDEO"),
    ("1", "Business model optimization", "Incrementally improving existing models.", "Strategyzer: BMC / VPD"),
    ("2", "Strategic positioning", "Looking outward: how do we take a smart position?", "Porter"),
    ("3", "Good-to-great strategy", "Growing up: a complete strategy.", "Design a Better Business"),
    ("4", "Three-year strategic narrative", "From complete to extensive over time.", "Balanced Scorecard"),
    ("5", "Integrated portfolio strategy", "Complete, extensive and multi-company.", "Strategyzer: The Invincible Company"),
]


LENS_PHOTO = {
    "strategy": ("strategy", "Glass office towers seen from below against the sky", "Where will you compete next?"),
    "org": ("organization", "Team mapping a process with sticky notes on a whiteboard", "Structure that helps, not hinders"),
    "people": ("people", "Colleagues in warm conversation after work", "Potential, unlocked"),
}


def lens_page(lens, fname, h1, lead, why_h, why, extra=""):
    L = LENSES[lens]
    body = f"""
<section class="phero lattice {L['cls']}"><div class="wrap grid2" style="align-items:center">
  <div><div class="bar"></div><span class="eyebrow">Lens &middot; {L['name']}</span><h1 style="margin-top:22px">{h1}</h1><p class="lead">{lead}</p>
  <div class="row-btns"><a class="btn solid" href="contact.html">Plan a kick-off <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html#scan">Take the scan</a></div></div>
  <div class="pyr-wrap">{pyramid_svg(highlight=lens)}<div class="pyr-tip"><b>{L['name']}</b><span>{L['q']}</span></div></div>
</div></section>
<section style="padding-bottom:0"><div class="wrap">{photo(LENS_PHOTO[lens][0], LENS_PHOTO[lens][1], "wide", lens, LENS_PHOTO[lens][2])}</div></section>
<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Three building blocks</span><h2>{why_h}</h2></div><div class="lead">{why}</div></div>
  {blocks_section(lens)}
</div></section>
{extra}
{cta()}
"""
    return page(fname, f"{L['name']} — {SITE_NAME}", f"{L['name']}: " + " , ".join(b[0] for b in BLOCKS[lens]) + f". Part of the NineBlocks model by {SITE_NAME}.", body)


def strategy():
    rows = "".join(f'<div class="lv rv"><span class="l">{n}</span><b>{t}</b><span>{d}</span><small>{m}</small></div>' for n, t, d, m in LADDER)
    extra = f"""
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">What kind of strategy do you need?</span><h2>Six levels of strategic maturity.</h2></div>
  <p class="lead">Not every company needs the same strategy. We first establish where you are, then pick the method that fits &mdash; from first business model to an integrated portfolio.</p></div>
  <div class="ladder">{rows}</div>
</div></section>
<section class="dark wm"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">The process</span><h2>Business strategy in three phases.</h2></div>
  <p class="lead">Know how the business works today, see what&rsquo;s coming, then choose a course &mdash; and get ready to execute it.</p></div>
  <div class="steps">
    <div class="step rv"><div class="n">ZOOM IN &middot; BUSINESS MODEL</div><h3>What is it?</h3><p>We analyze your current business model and economic right to exist. What works? Which combination of blocks makes the difference? Knowing how the business works today is the starting point for every optimization and every strategic course.</p></div>
    <div class="step rv d1"><div class="n">ZOOM OUT &middot; ENVIRONMENT</div><h3>Opportunities</h3><p>Where can we expect tailwinds and headwinds over the next three years? Industry trends, macro-economic forces, competition. We map opportunities and threats &mdash; and often deliver first optimizations along the way.</p></div>
    <div class="step rv d2"><div class="n">FORWARD &middot; DIRECTION</div><h3>Targeted action</h3><p>Based on what is and what we expect, we design at least three viable courses and test them on return, passion and competence. Then we prepare the chosen one for execution with a balanced plan and clear ownership.</p></div>
  </div>
</div></section>"""
    return lens_page("strategy", "strategy.html", "Choose your course, <em class='s'>smartly.</em>",
                     "Business strategy, brand strategy and innovation are the three building blocks of the Strategy lens.",
                     "Stay relevant in a fast-changing economy.",
                     "<p>How do you stay relevant when markets move this fast? Within the Strategy lens we tackle that question with business strategy, brand strategy and innovation &mdash; whichever the situation calls for.</p><p>The goal: sustainable access to your market, so you can honestly speak of a healthy competitive position &mdash; with everything good that follows from it.</p>",
                     extra)


def organization():
    return lens_page("org", "organization.html", "Work together <em class='s'>toward results.</em>",
                     "Management, processes and resources are the three building blocks of the Organization lens.",
                     "Organization is the connector.",
                     "<p>Wherever people work together, friction is guaranteed. At the same time, what you can achieve together always exceeds what you could do alone.</p><p>The organization you lead has likely seen both extremes. As the connecting factor, organization can lift people and strategy to great heights &mdash; or do exactly the opposite.</p>")


def people():
    return lens_page("people", "people.html", "Unlock <em class='s'>human potential.</em>",
                     "Leadership, collaboration and inspiration are the three building blocks of the People lens.",
                     "Strategy without people goes nowhere.",
                     "<p>Strategy and organization are empty without people. And people without strategy and organization lack direction and ways to add value. What a waste when human potential gets lost.</p><p>That makes the people side a real opportunity to make the difference. Perhaps not the most obvious place to invest &mdash; but without exception, worth it. For people <em>and</em> for the organization.</p>")


def methodology():
    body = f"""
<section class="phero lattice"><div class="wrap split"><div><div class="bar"></div><span class="eyebrow">Methodology</span>
  <h1 style="margin-top:22px">Hands-on. Highly visual. <em class="s">Proven.</em></h1>
  <p class="lead">Best-in-class methods for strategy and organizational development, developed in-house over years of practice and research. Highly visual, strong on process, and designed to fit into a normal working week.</p>
  <div class="row-btns"><a class="btn solid" href="contact.html">Book a call <span class="arr">&rarr;</span></a><a class="btn ghost" href="contact.html?topic=advisor">I&rsquo;m an advisor</a></div></div>
  {photo("writing", "Hand writing notes in a notebook next to a coffee cup", "tall")}
</div></section>
<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Our offering</span><h2>For organizations &amp; advisors.</h2></div>
  <p class="lead">NineBlocks{TM} is the foundation of our framework for healthy growth, used with clients in every engagement. The Growth Process and Growth Principles cover the underlying change process and our view on work and principles &mdash; ideal for fellow advisors.</p></div>
  <div class="grid3">
    <div class="tool rv">{ibox("layers")}<span class="for">For ambitious companies</span><h3>NineBlocks{TM}</h3><p>Look at growing pains from more than one angle, every time &mdash; because real development needs strategy, organization and people.</p>
      <dl><dt>For whom</dt><dd>Clients: an overview of the lenses and why we look broadly. Advisors: a framework for knowledge and a tool for the conversation.</dd><dt>Not meant to</dt><dd>Force a quick solution. Analyzing the pain comes first.</dd></dl></div>
    <div class="tool rv d1">{ibox("map")}<span class="for">For clients</span><h3>Project Map</h3><p>The scope of an engagement in one visual: growing pain, building block, blockers, accelerators, growth gain and planning.</p>
      <dl><dt>For whom</dt><dd>Mainly clients: a clear picture of the work and the dynamics we&rsquo;re working on together.</dd><dt>Not meant to</dt><dd>Serve as a fixed schedule. It&rsquo;s a blueprint that evolves.</dd></dl></div>
    <div class="tool rv d2">{ibox("arrow")}<span class="for">For advisors</span><h3>Growth Process</h3><p>Keep the change process sharp. Reflect continuously on phases, thresholds and roles for a better, more fluid intervention strategy.</p>
      <dl><dt>For whom</dt><dd>Mainly advisors: a &lsquo;thermometer&rsquo; for the intervention strategy.</dd><dt>Not meant to</dt><dd>Always share with the client &mdash; resistance plays a real role in reaching the gain.</dd></dl></div>
  </div>
</div></section>
<section class="paper"><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">Growth Process</span><h2 style="margin-top:18px">A change process for advisors who want impact.</h2>
    <p class="lead" style="margin-top:24px">The Growth Process describes the change-management framework underneath NineBlocks{TM}. It brings order to the chaos of change theory and uniquely combines proven content with change processes.</p>
    <div class="steps" style="margin-top:40px;grid-template-columns:1fr">
      <div class="step" style="padding-top:22px"><div class="n">01</div><h3 style="font-size:22px">Understand the growing pain</h3><p>Deep dive into client profile, growing pain and the advisor&rsquo;s role.</p></div>
      <div class="step" style="padding-left:0;border-left:0;border-top:1px solid var(--line);padding-top:22px"><div class="n">02</div><h3 style="font-size:22px">Recognize phases &amp; thresholds</h3><p>A framework for high-impact interventions and project phases.</p></div>
      <div class="step" style="padding-left:0;border-left:0;border-top:1px solid var(--line);padding-top:22px"><div class="n">03</div><h3 style="font-size:22px">Make results stick</h3><p>Deliver excellently &mdash; and build the business case for the advisor.</p></div>
    </div>
    <p class="muted" style="margin-top:20px;font-size:15px">Certification is available through one of our live experiences. Ask us for details.</p></div>
  <div class="rv d1"><span class="eyebrow">Growth Principles</span><h2 style="margin-top:18px">Why principles belong at work.</h2>
    <p class="lead" style="margin-top:24px">Our view on the role and meaning of work and organizations, and an exploration of natural principles as the basis for healthy business growth.</p>
    <div class="steps" style="margin-top:40px;grid-template-columns:1fr">
      <div class="step" style="padding-top:22px"><div class="n">01</div><h3 style="font-size:22px">The meaning of work</h3><p>A theory of work: why it matters more than ever.</p></div>
      <div class="step" style="padding-left:0;border-left:0;border-top:1px solid var(--line);padding-top:22px"><div class="n">02</div><h3 style="font-size:22px">Productive principles: virtues</h3><p>The seven virtues &mdash; and how they look in day-to-day business.</p></div>
      <div class="step" style="padding-left:0;border-left:0;border-top:1px solid var(--line);padding-top:22px"><div class="n">03</div><h3 style="font-size:22px">Counter-productive principles: vices</h3><p>The seven vices &mdash; and how they quietly erode growth.</p></div>
    </div>
    <p class="muted" style="margin-top:20px;font-size:15px">For advisors and business owners alike.</p></div>
</div></section>
{cta("Start with a growth scan.", "Get to know the NineBlocks method and bring your own case. Every engagement begins with a business scan that defines the scope and approach.")}
"""
    return page("methodology.html", f"Methodology — {SITE_NAME}",
                "NineBlocks, the Project Map, the Growth Process and the Growth Principles: hands-on, highly visual methods for strategy and organizational development.", body)


def experiences():
    items = [
        ("Executive Experience", "Unforgettable experiences for leadership and executive teams.", "Off-site, outdoors and hands-on: leadership teams that go through something together come back aligned. Think inspiration treks through the Alps.", "Request info"),
        ("Advisor in a Day", "An MBA in a day &mdash; built for advisors. Including certification.", "A full day on NineBlocks&trade; and the Growth Process for consultants and coaches who want more impact with their clients.", "Request info"),
        ("Mission-driven organizations", "Interactive workshops for nonprofits, NGOs, churches and government.", "Workshops on mission and business that dare to question the sacred cows. Watch out!", "Request info"),
    ]
    rows = "".join(f'<div class="exp rv"><span class="n">0{i+1}</span><h3>{t}</h3><div><p style="font-weight:600;color:var(--ink)">{s}</p><p>{d}</p></div><a class="btn ghost" href="contact.html?topic=experience">{c} <span class="arr">&rarr;</span></a></div>' for i, (t, s, d, c) in enumerate(items))
    body = f"""
<section class="phero cine"><img src="assets/img/alps.jpg" alt="Alpine valley with forest and snow-capped mountains" decoding="async"><div class="wrap"><span class="eyebrow">Live experiences</span>
  <h1 style="margin-top:22px">Change is something <em class="s">you feel.</em></h1>
  <p class="lead" style="color:#D5E0DA">Inspiring sessions, conferences and outdoor experiences with maximum impact. Development can&rsquo;t be learned from a book alone &mdash; you have to feel it and live through it.</p>
</div></section>
<section><div class="wrap">{rows}</div></section>
<section class="paper"><div class="wrap split">
  {photo("together", "A group sitting arm in arm, looking out over the mountains", "tall")}
  <div class="rv d1">{ibox("mountain")}<span class="eyebrow">Why experiences</span><h2 style="margin:18px 0 24px">Feel it. Live it. Then it sticks.</h2><p class="lead">That&rsquo;s why every engagement includes experiential elements and interventions. Next to that, we organize stand-alone experiences that are open to a broader audience: inspiration treks through the Alps, conferences for fellow advisors, and interactive workshops on mission and business.</p>
  <div class="row-btns"><a class="btn solid" href="contact.html?topic=experience">Request an experience <span class="arr">&rarr;</span></a></div></div>
</div></section>
"""
    return page("experiences.html", f"Experiences — {SITE_NAME}",
                "Executive experiences, Advisor in a Day certification and workshops for mission-driven organizations.", body)


def about():
    sectors = ["Business design: nonprofit", "Marketing &amp; organizational development: home improvement retail",
               "Management: guiding transitions", "Marketing &amp; branding: recruitment",
               "Business model: telematics", "Management &amp; leadership: construction",
               "Ad budget &amp; marketing strategy", "Brand strategy: new market entry", "&hellip; and many more"]
    chips = "".join(f"<span>{s}</span>" for s in sectors)
    body = f"""
<section class="phero lattice"><div class="wrap"><div class="bar"></div><span class="eyebrow">About us</span>
  <h1 style="margin-top:22px">Our dream? <em class="s">Healthy growth</em> for people &amp; organizations.</h1>
  <p class="lead">Where strategy, people and organization meet, our engagements create maximum impact. Driven by the conviction that work and organizations matter more than ever, we partner closely with ambitious leaders.</p>
</div></section>
<section style="padding-bottom:0"><div class="wrap">{photo("team", "A team working together around a shared table", "wide", "", "Up close, in the room")}</div></section>
<section><div class="wrap">
  <div class="grid3">
    <div class="pillar rv">{ibox("award")}<h3>Mastery</h3><p>We invest intensively in knowledge and skill &mdash; in our methods, our publications and ourselves.</p></div>
    <div class="pillar rv d1">{ibox("balance")}<h3>Manageable</h3><p>We work in a healthy balance, at a pace your organization can absorb next to day-to-day business.</p></div>
    <div class="pillar rv d2">{ibox("hand")}<h3>Personal</h3><p>We make it personal and work up close. No slideware from a distance &mdash; we&rsquo;re in the room.</p></div>
  </div>
</div></section>
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Leadership</span><h2>The team behind NineBlocks{TM}.</h2></div>
  <p class="lead">NineBlock Consulting{TM} is the US home of a methodology developed and proven in Europe.</p></div>
  <div class="leader rv">
    <div class="avatar" aria-hidden="true">EvO</div>
    <div><h3>Ewout van Oosten</h3><div class="role">Leads NineBlock Consulting&trade; &middot; United States</div>
      <p class="lead" style="max-width:none">Ewout leads the US practice of NineBlock Consulting{TM}, bringing the NineBlocks{TM} model to ambitious American companies that want to grow &mdash; without losing their identity, their people or their focus along the way.</p>
      <div class="row-btns" style="margin-top:26px"><a class="btn solid" href="contact.html">Talk to Ewout <span class="arr">&rarr;</span></a></div></div>
  </div>
  <div class="grid2" style="margin-top:20px">
    <div class="person rv"><div class="avatar sm" aria-hidden="true">TV</div><div><h4>Teus Visser</h4><p class="muted" style="font-size:15px">Co-founder of the methodology &middot; Organization &amp; process</p></div></div>
    <div class="person rv d1"><div class="avatar sm" aria-hidden="true">DdK</div><div><h4>Dick de Krijger</h4><p class="muted" style="font-size:15px">Co-founder of the methodology &middot; Strategy, brand &amp; marketing</p></div></div>
  </div>
</div></section>
<section><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">History &amp; vision</span><h2 style="margin-top:18px">One lens is never enough.</h2></div>
  <div class="rv d1"><p class="lead">With more than fifteen years of experience each and deep training in our fields, we know our craft. Just as important: we&rsquo;ve seen in practice that a one-dimensional view &mdash; strategy, people <em>or</em> organization &mdash; usually falls short.</p>
  <p class="lead">We believe healthy growth and real impact happen when leaders are willing to build competence from a foundation of principles. Our mission is to help them with best-in-class advisory engagements, unique methods and surprising interventions.</p>
  <p class="lead">Real-life proof: we&rsquo;ve built and run businesses of our own, and we have published two books on the method.</p></div>
</div></section>
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Selected work</span><h2>A sample of our cases.</h2></div>
  <p class="lead">From nonprofits to construction, from recruitment to telematics: the model works across industries because growing pains do.</p></div>
  <div class="chips rv">{chips}</div>
</div></section>
{cta()}
"""
    return page("about.html", f"About & leadership — {SITE_NAME}",
                "NineBlock Consulting is led in the US by Ewout van Oosten. Our dream: healthy growth for people and organizations.", body)


def contact():
    body = f"""
<section class="phero lattice"><div class="wrap grid2" style="align-items:start">
  <div><div class="bar"></div><span class="eyebrow">Contact</span><h1 style="margin-top:22px">Let&rsquo;s find your <em class="s">growing pain.</em></h1>
    <p class="lead">Every engagement starts with a growth scan. Using NineBlocks{TM}, we map the real growing pain, the building block with the biggest potential gain, and what an improvement plan looks like in practice.</p>
    <p style="margin-top:36px;display:flex;gap:16px;align-items:center">{ibox("mail")}<span><span class="eyebrow">Email</span><br><a href="mailto:{CONTACT_EMAIL}" style="font-size:20px;font-weight:600">{CONTACT_EMAIL}</a></span></p></div>
  <form id="contact-form" class="form rv" data-to="{CONTACT_EMAIL}" data-subject="NineBlocks inquiry">
    <div class="two"><label>Name<input name="name" required autocomplete="name"></label><label>Company<input name="company" required autocomplete="organization"></label></div>
    <div class="two"><label>Role<input name="role" autocomplete="organization-title"></label>
    <label>I&rsquo;m interested in<select name="topic"><option value="scan">A growth scan</option><option value="configuration">A proposal for an engagement</option><option>Strategy</option><option>Organization</option><option>People</option><option value="experience">Experiences</option><option value="advisor">Advisor certification</option></select></label></div>
    <label>What growing pain are you facing?<textarea name="message" rows="6" placeholder="Tell us briefly what you&rsquo;re seeing in your business."></textarea></label>
    <button class="btn solid" type="submit" style="justify-self:start">Send <span class="arr">&rarr;</span></button>
  </form>
</div></section>
"""
    return page("contact.html", f"Contact — {SITE_NAME}", "Book a growth scan with NineBlock Consulting.", body)


def unescape_all(x):
    """HTML-entiteiten in tooldata omzetten naar tekens (ook nodig voor gekopieerde tekst)."""
    import html
    if isinstance(x, str):
        return html.unescape(x)
    if isinstance(x, list):
        return [unescape_all(i) for i in x]
    if isinstance(x, dict):
        return {k: unescape_all(v) for k, v in x.items()}
    return x


def tools_teaser():
    items = [("tools.html#scan", "search", "Growth Scan", "18 statements, 5 minutes. See which of the nine blocks needs attention first &mdash; and your likely growing pain."),
             ("tools.html#map", "map", "Project Map Builder", "Sketch your own Project Map: pain, focus block, blockers, accelerators and gain. Copy or print it."),
             ("tools.html#configure", "layers", "Engagement Configurator", "Choose your starting point, size and add-ons. Get an indicative path with phases and timeline.")]
    return '<div class="tteaser">' + "".join(
        f'<a href="{h}" class="rv d{i+1}">{ibox(ic)}<h3>{t}</h3><p>{d}</p><span class="go">Open tool &rarr;</span></a>'
        for i, (h, ic, t, d) in enumerate(items)) + "</div>"


def tools():
    nb = {
        "lenses": [{"key": k, "name": LENSES[k]["name"], "cls": LENSES[k]["cls"], "q": LENSES[k]["q"],
                    "blocks": [{"name": n, "desc": d, "subs": s, "questions": QUESTIONS[n]} for n, d, s, _ in BLOCKS[k]]}
                   for k in ["people", "strategy", "org"]],
        "pains": PAINS, "engagements": ENGAGEMENTS, "storeKey": "nb",
        "icons": {k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg>' for k in ["people", "strategy", "org"]},
    }
    data = json.dumps(unescape_all(nb)).replace("</", "<\\/")
    starts = "".join(
        f'<label class="opt"><input type="radio" name="start" value="{k}"><span><b>{v["title"]}</b><small>{v["desc"]}</small></span></label>'
        for k, v in ENGAGEMENTS.items())
    body = f"""
<section class="phero lattice"><div class="wrap split">
  <div><div class="bar"></div><span class="eyebrow">Online tools</span><h1 style="margin-top:22px">Put the model <em class="s">to work.</em></h1>
  <p class="lead">Three free tools built on NineBlocks{TM}. Find your focus, map your project and configure an engagement &mdash; in minutes, right here in your browser. Nothing is sent anywhere unless you choose to.</p></div>
  {photo("apex", "A glass tower narrowing to a single point against a white sky", "std")}
</div></section>

<section class="tools-shell"><div class="wrap">
  <div class="tool-tabs" role="tablist">
    <button class="tool-tab" role="tab" data-for="scan" type="button">{ibox("search")}<span><b>Growth Scan</b><small>Find your focus block</small></span></button>
    <button class="tool-tab" role="tab" data-for="map" type="button">{ibox("map")}<span><b>Project Map Builder</b><small>Sketch your engagement</small></span></button>
    <button class="tool-tab" role="tab" data-for="configure" type="button">{ibox("layers")}<span><b>Configurator</b><small>Shape your program</small></span></button>
  </div>

  <div class="tool-pane" id="scan" role="tabpanel">
    <div class="pane-head"><div><span class="eyebrow">Tool 1 &middot; Growth Scan</span><h2 style="margin-top:14px">Where does it hurt?</h2></div>
    <p class="lead" style="font-size:18px">Rate 18 statements about your company. Be honest: the scan is only as good as your answers. Your answers stay in this browser.</p></div>
    <ol class="scan-steps"><li>People</li><li>Strategy</li><li>Organization</li><li>Results</li></ol>
    <div class="scan-progress"><i></i></div>
    <div class="scan-body"></div>
  </div>

  <div class="tool-pane" id="map" role="tabpanel" hidden>
    <div class="pane-head"><div><span class="eyebrow">Tool 2 &middot; Project Map Builder</span><h2 style="margin-top:14px">Your engagement on one page.</h2></div>
    <p class="lead" style="font-size:18px">Choose a growing pain and one focus block. Add up to three blockers and three accelerators from the other blocks. The map updates as you go.</p></div>
    <div class="builder">
      <form id="map-form" class="form" onsubmit="return false">
        <label>Project or company name<input name="name" placeholder="e.g. Acme Inc. &mdash; strategy 2027" autocomplete="off"></label>
        <div class="two"><label>Growing pain<select name="pain"></select></label><label>Focus block<select name="focus"></select></label></div>
        <label>Blockers <span class="hint">&mdash; what holds the project back? (max 3)</span></label><div class="chips-sel" data-chips="blockers"></div>
        <label>Accelerators <span class="hint">&mdash; what can speed it up? (max 3)</span></label><div class="chips-sel" data-chips="accelerators"></div>
        <label>Growth gain <span class="hint">&mdash; leave empty to use the standard gain</span><input name="gain" placeholder="e.g. A clear three-year course everyone can explain" autocomplete="off"></label>
        <label>Timeline: <span class="weeks-out"></span><input type="range" name="weeks" min="8" max="52" step="2"></label>
        <div class="row-btns" style="margin-top:6px"><button class="btn ghost" type="button" data-act="map-copy">Copy as text</button><button class="btn ghost" type="button" data-act="map-print">Print</button><button class="btn ghost" type="button" data-act="map-reset">Reset</button></div>
      </form>
      <div id="map-out" aria-live="polite"></div>
    </div>
  </div>

  <div class="tool-pane" id="configure" role="tabpanel" hidden>
    <div class="pane-head"><div><span class="eyebrow">Tool 3 &middot; Engagement Configurator</span><h2 style="margin-top:14px">Shape your program.</h2></div>
    <p class="lead" style="font-size:18px">Pick a starting point and your organization&rsquo;s size, then add what you need. You&rsquo;ll see an indicative path with phases and timeline.</p></div>
    <div class="builder">
      <form id="cfg-form" class="form" onsubmit="return false">
        <fieldset><legend>Where do you want to start?</legend><div class="optgrid">{starts}</div></fieldset>
        <fieldset><legend>Size of your organization</legend><div class="optgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <label class="opt"><input type="radio" name="size" value="small"><span><b>&lt; 50</b><small>people</small></span></label>
          <label class="opt"><input type="radio" name="size" value="mid"><span><b>50&ndash;250</b><small>people</small></span></label>
          <label class="opt"><input type="radio" name="size" value="large"><span><b>250+</b><small>people</small></span></label></div></fieldset>
        <fieldset><legend>Add-ons</legend><div class="optgrid">
          <label class="opt"><input type="checkbox" name="lead"><span><b>Leadership team sessions</b><small>Monthly steering with the executive team</small></span></label>
          <label class="opt"><input type="checkbox" name="exp"><span><b>Executive Experience</b><small>Off-site kick-off or accelerator</small></span></label>
          <label class="opt"><input type="checkbox" name="academy"><span><b>Academy track</b><small>Master classes for managers</small></span></label></div></fieldset>
      </form>
      <div id="cfg-out" aria-live="polite"></div>
    </div>
  </div>
</div></section>
<template id="pyr-template">{pyramid_svg()}</template>
<script>window.NB = {data};</script>
<script src="assets/tools.js" defer></script>
"""
    return page("tools.html", f"Online tools — {SITE_NAME}",
                "Free NineBlocks tools: a Growth Scan self-assessment, a Project Map Builder and an Engagement Configurator.", body)


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 26"><polygon points="15,1 22,13 8,13" fill="#9A5CA0"/><polygon points="8,13 15,25 1,25" fill="#2F6FD6"/><polygon points="22,13 29,25 15,25" fill="#E08A2C"/><polygon points="15,1 29,25 1,25" fill="none" stroke="#10251F" stroke-width="2"/></svg>"""


def main():
    pages = {
        "index.html": home(), "nineblocks.html": model(), "strategy.html": strategy(),
        "organization.html": organization(), "people.html": people(),
        "methodology.html": methodology(), "experiences.html": experiences(),
        "about.html": about(), "contact.html": contact(), "tools.html": tools(),
    }
    for name, html in pages.items():
        (OUT / name).write_text(html, encoding="utf-8")
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    print(f"{len(pages)} pagina's geschreven naar {OUT}")


if __name__ == "__main__":
    main()
