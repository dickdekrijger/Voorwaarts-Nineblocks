#!/usr/bin/env python3
"""Bouwt de nieuwe Nederlandse site van Voorwaarts in voorwaarts/.

Gebruik:  python3 tools/build_nl.py
Zelfde stijl, iconen en tools als de NineBlocks-site (tools/build.py); merknaam en
methodiek blijven Voorwaarts: Groeipiramide©, Groeiproces©, Groeiprincipes©.
Gedeelde bestanden (style.css, site.js, tools.js, foto's) worden uit public/assets gekopieerd.
"""
import html
import json
import math
import pathlib
import re
import shutil

from build import FAVICON, ICONS, icon, ibox, mini_tri, pyramid_svg, unescape_all

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "voorwaarts"
SRC_ASSETS = ROOT / "public" / "assets"

# ---------------------------------------------------------------- contact (bestaande gegevens voorwaarts.org)
EMAIL = "info@voorwaarts.org"
PHONE = "0184-764064"
PHONE_LINK = "tel:0184764064"
ADDRESS = "Handelsstraat 4<br>3371 XC Hardinxveld-Giessendam"
CALENDLY = "https://calendly.com/voorwaarts/strategie-sessie"
BOOK_MAIL = f"mailto:{EMAIL}?subject=Graag%20ontvang%20ik%20het%20boek%20Groeipiramide"
C = "&copy;"

# ---------------------------------------------------------------- model
LENSES = {
    "people": {"name": "Mens", "href": "mens.html", "cls": "people",
               "q": "Hebben je mensen het vertrouwen, de capaciteit en het leiderschap om mee te groeien met het bedrijf?"},
    "strategy": {"name": "Strategie", "href": "strategie.html", "cls": "strategy",
                 "q": "Weet je waar je concurreert, wat je onderscheidt en waar je de komende jaren in investeert?"},
    "org": {"name": "Organisatie", "href": "organisatie.html", "cls": "org",
            "q": "Ondersteunt de manier waarop je organisatie is ingericht en wordt aangestuurd de groei die je wilt?"},
}

# (naam, korte omschrijving, drie subgebieden, tools, icoon)
BLOCKS = {
    "strategy": [
        ("Business strategie", "Slim koers bepalen, excellent uitvoeren.",
         ["Businessmodel", "Business-omgeving", "Koers"],
         "Business Model Canvas, Value Proposition Canvas, Business Environment Scan, 5 Bold Steps, 4 Action Framework",
         "Business Strategy"),
        ("Merkstrategie", "Onderscheid vanuit identiteit.",
         ["Merkkern", "Merkidentiteit", "Marketing"],
         "De 4 positioneringsstrategie&euml;n, merkarchitectuur, 9P-marketingmix, Strategisch Marketing Canvas",
         "Brand Strategy"),
        ("Innovatie", "Creatief &eacute;n consistent nieuwe waarde cre&euml;ren.",
         ["Verkennen", "Valideren", "Versnellen"],
         "Innovatieframework, Design Thinking, prototyping, innovatiestructuur, portfoliomanagement",
         "Innovation"),
    ],
    "org": [
        ("Managen", "Condities en randvoorwaarden scheppen om te kunnen uitvoeren.",
         ["Managementskills", "Condities", "Executie"],
         "Management Canvas, organisatiestructuur, 4DX, Flow, PDCA", "Management"),
        ("Processen", "Een constructieve context die helpt in plaats van hindert.",
         ["Waardeketen", "Lek", "Flow"],
         "Proces Canvas, Lean Value Stream, spaghettidiagram", "Processes"),
        ("Middelen", "Passende inzet van talent, tijd en geld.",
         ["Allocatie", "Rendement", "Dashboarding"],
         "Middelen Canvas, ROI &amp; performance, nu-, straks- en later-KPI&rsquo;s", "Resources"),
    ],
    "people": [
        ("Leiderschap", "Verantwoording nemen voor je eigen acties.",
         ["Zelfinzicht", "Zelfleiderschap", "Leiderschap"],
         "Leiderschap Canvas, Integrated Leadership, Cirkel van Invloed, situationeel en dienend leiderschap", "Leadership"),
        ("Samenwerken", "In verbinding met anderen de realiteit vormgeven.",
         ["Patronen", "Posities", "Synergie"],
         "Samenwerkingscanvas, sociogram, schaal van samenwerking, 5 Dysfunctions, teamcontract &amp; kernwaarden", "Collaboration"),
        ("Inspiratie", "Bewegen vanuit een ge&iuml;nspireerd leven.",
         ["Bezinning", "Bezieling", "Beweging"],
         "Inspiratie Canvas, Enneagram, The Ideal Team Player, persoonlijke missie, persoonlijke strategie &amp; planning",
         "Inspiration"),
    ],
}
ICON_OF = {b[0]: b[4] for bl in BLOCKS.values() for b in bl}

QUESTIONS = {
    "Business strategie": ["We weten samen scherp waar we wel &eacute;n niet concurreren.",
                           "Ons businessmodel is ook voor de komende drie jaar het juiste."],
    "Merkstrategie": ["Klanten kunnen in &eacute;&eacute;n zin zeggen wat ons onderscheidt.",
                      "Wat ons merk belooft en hoe we ons gedragen is hetzelfde."],
    "Innovatie": ["We toetsen nieuwe idee&euml;n bij klanten voordat we ze opschalen.",
                  "We hebben een heldere manier om initiatieven te starten, te financieren en te stoppen."],
    "Managen": ["Ons overleg leidt tot besluiten, en besluiten worden uitgevoerd.",
                "Onze leidinggevenden hebben de vaardigheden en de ruimte om de uitvoering te leiden."],
    "Processen": ["Werk loopt van verkoop tot oplevering zonder voortdurend brandjes blussen.",
                  "De structuur op papier klopt met hoe het werk echt loopt."],
    "Middelen": ["Talent, tijd en geld gaan naar waar ze de meeste waarde opleveren.",
                 "We sturen op een paar KPI&rsquo;s die iedereen begrijpt."],
    "Leiderschap": ["Onze leiders nemen verantwoordelijkheid voor hun eigen gedrag en impact.",
                    "Onze leiders groeien net zo hard als het bedrijf."],
    "Samenwerken": ["Teams werken over grenzen heen samen, zonder dat politiek in de weg zit.",
                    "Spanning wordt open en constructief besproken."],
    "Inspiratie": ["Mensen hier weten waarom hun werk ertoe doet.",
                   "We nemen tijd om stil te staan, te reflecteren en op te laden."],
}

PAINS = [
    {"pain": "Sterke concurrentie", "painText": "Je valt niet op, of op de verkeerde manier: ongezond opvallen.",
     "gain": "Onderscheidend vermogen", "gainText": "Gezond opvallen.", "lenses": ["strategy", "people"]},
    {"pain": "Verwatering van identiteit", "painText": "Wie zijn we eigenlijk? Een ongezonde cultuur.",
     "gain": "Versterkte identiteit", "gainText": "Een gezonde cultuur waar mensen bij willen horen.", "lenses": ["people", "org"]},
    {"pain": "Chaos", "painText": "Overal druk, nergens resultaat: ongezond presteren.",
     "gain": "Scherpe focus", "gainText": "Gezond en duurzaam presteren.", "lenses": ["strategy", "org"]},
]

ENGAGEMENTS = {
    "scan": {"title": "Bedrijfsscan", "desc": "Breng de echte groeipijn in kaart en de bouwsteen met de meeste groeifijn.",
             "phases": [{"name": "Intake &amp; gesprekken", "weeks": 2, "d": "Gesprekken met directie en sleutelfiguren; eerste data."},
                        {"name": "Analyse", "weeks": 1, "d": "We scoren alle negen bouwstenen en koppelen symptomen aan oorzaken."},
                        {"name": "Terugkoppeling &amp; projectkaart", "weeks": 1, "d": "Gedeelde conclusies, focusbouwsteen en een eerste projectkaart."}]},
    "block": {"title": "Traject op &eacute;&eacute;n bouwsteen", "desc": "De diepte in op de bouwsteen die nu het meeste verschil maakt.",
              "phases": [{"name": "Bedrijfsscan", "weeks": 3, "d": "Groeipijn en focusbouwsteen bevestigen."},
                         {"name": "Zoom in", "weeks": 6, "d": "Wat is het? Hoe werkt de bouwsteen vandaag?"},
                         {"name": "Zoom out", "weeks": 6, "d": "Kansen: trends, opties en eerste optimalisaties."},
                         {"name": "Voorwaarts", "weeks": 9, "d": "Gerichte actie: kiezen, plannen en uitvoeren."}]},
    "two": {"title": "Traject op twee bouwstenen", "desc": "Twee samenhangende bouwstenen, bijvoorbeeld strategie plus managementritme.",
            "phases": [{"name": "Bedrijfsscan", "weeks": 3, "d": "Groeipijn en beide focusbouwstenen bevestigen."},
                       {"name": "Bouwsteen A: zoom in &amp; out", "weeks": 10, "d": "Analyse en kansen voor de eerste bouwsteen."},
                       {"name": "Bouwsteen B: zoom in &amp; out", "weeks": 10, "d": "Analyse en kansen voor de tweede bouwsteen."},
                       {"name": "Voorwaarts: &eacute;&eacute;n plan", "weeks": 10, "d": "E&eacute;n plan, duidelijke eigenaren, eerste resultaten geborgd."}]},
    "team": {"title": "MT-traject", "desc": "Je managementteam naar een hoger niveau, op de bouwstenen van werkgebied mens.",
             "phases": [{"name": "Bedrijfsscan", "weeks": 3, "d": "Teamscan op leiderschap, samenwerken en inspiratie."},
                        {"name": "Modules leiderschap &amp; samenwerken", "weeks": 12, "d": "Maandelijkse sessies met oefenen in de praktijk."},
                        {"name": "Managementritme", "weeks": 8, "d": "Overleg, besluiten en opvolging die werken."},
                        {"name": "Borgen", "weeks": 4, "d": "Laten beklijven: ritmes, eigenaarschap en terugblik."}]},
}

T_NL = {
    "copied": "Gekopieerd", "copyFailed": "Kopi&euml;ren mislukt", "max3": "Max. 3",
    "scale": ["Helemaal oneens", "Oneens", "Neutraal", "Eens", "Helemaal eens"],
    "back": "Terug", "next": "Volgende", "seeResults": "Bekijk mijn uitslag",
    "legend": "Donkerder = gezonder. Lichtere bouwstenen vragen aandacht.",
    "yourResult": "Jouw uitslag", "startWith": "Begin bij",
    "likelyPain": "Waarschijnlijke groeipijn", "gainAim": "Groeifijn om naar te werken",
    "watchBlockers": "Let op blokkers", "useAcc": "Gebruik als versnellers",
    "restart": "Opnieuw", "copySummary": "Kopieer samenvatting", "toMap": "Maak er een projectkaart van",
    "discuss": "Bespreek met een adviseur",
    "contactScan": "contact.html?onderwerp=scan", "contactCfg": "contact.html?onderwerp=voorstel",
    "disclaimer": "Dit is een indicatieve zelfscan op basis van 18 stellingen, geen diagnose. Een volledige bedrijfsscan met een adviseur voegt gesprekken, cijfers en context toe.",
    "scanTitle": "Groeiscan Voorwaarts — mijn uitslag", "focusBlock": "Focusbouwsteen", "growingPain": "Groeipijn",
    "growthGain": "Groeifijn", "blockers": "Blokkers", "accelerators": "Versnellers",
    "mapLabel": "Projectkaart", "yourProject": "Jouw project", "noneYet": "Nog niets gekozen",
    "focusOf": "Focusbouwsteen", "blockersRemove": "Blokkers om weg te nemen", "accUse": "Versnellers om te benutten",
    "phases": ["Zoom in", "Zoom out", "Voorwaarts"], "phaseQ": ["Wat is het?", "Kansen", "Gerichte actie"],
    "wks": "wk", "weeks": "weken",
    "mapNote": "De projectkaart is een blauwdruk, geen vaste planning: hij mag tijdens het traject veranderen.",
    "timeline": "Doorlooptijd", "defaultFocus": "Business strategie",
    "sizes": {"small": "tot 50 medewerkers", "mid": "50&ndash;250 medewerkers", "large": "meer dan 250 medewerkers"},
    "addLead": ["MT-sessies", "Maandelijks een dagdeel met het managementteam om te sturen, te besluiten en vaart te houden."],
    "addExp": ["Voorwaarts Experience", "Een twee- tot driedaagse belevenis om de verandering te starten of te versnellen."],
    "addAcademy": ["Academy-traject", "Masterclasses op de gekozen bouwsteen voor je tweede managementlaag."],
    "yourCfg": "Jouw configuratie", "indicative": "weken, indicatief", "addons": "Aanvullingen", "copy": "Kopieer",
    "proposal": "Vraag een voorstel aan",
    "cfgNote": "Doorlooptijden zijn indicatief en volgen uit de bedrijfsscan. Geen vaste prijzen online: elk voorstel is maatwerk.",
    "cfgTitle": "Trajectconfiguratie Voorwaarts", "total": "Totaal",
}
# functies in de tekstentabel (JS), los van de JSON
T_NL_JS = """{
 missing: n => `Beantwoord nog ${n} ${n === 1 ? 'stelling' : 'stellingen'} om verder te gaan.`,
 lowest: s => `Deze bouwsteen scoort het laagst van de negen (${s}/100) en is daarmee de meest waarschijnlijke plek om groei te ontgrendelen.`,
 forOrg: s => `Voor een organisatie met ${s}.`
}"""


def pyr(**kw):
    blocks = {k: [(b[0], b[1]) for b in v] for k, v in BLOCKS.items()}
    return pyramid_svg(blocks=blocks, lenses=LENSES, core=("GEZONDE", "PRINCIPES"), icon_of=ICON_OF,
                       aria="De Groeipiramide: negen bouwstenen in drie werkgebieden, met gezonde principes in het hart", **kw)


# Originele modelplaat uit Canva (pitchdeck Voorwaarts 2025, pagina 15), met klikbare werkgebieden.
# Coördinaten in het assenstelsel van de uitsnede (viewBox 644.7 x 609.7; uitsnede x 1392-3326, y 128-1957 van de 3840x2160-export).
CANVA_HOT = {
    "people": "318.7,150.3 416.7,316.3 222.7,316.3",
    "strategy": "224.7,318.3 322.7,482.3 128.7,482.3",
    "org": "414.7,318.3 510.7,482.3 316.7,482.3",
}


def canva_pyr():
    hot = "".join(
        f'<polygon class="hot" points="{pts}" tabindex="0" data-name="{LENSES[k]["name"]}" data-lens="Werkgebied" '
        f'data-desc="{" &middot; ".join(b[0] for b in BLOCKS[k])}" data-href="{LENSES[k]["href"]}"><title>{LENSES[k]["name"]}</title></polygon>'
        for k, pts in CANVA_HOT.items())
    return (f'<div class="canva-pyr"><img src="assets/img/groeipiramide.jpg" width="1400" height="1324" '
            f'alt="De Groeipiramide van Voorwaarts: negen bouwstenen in de werkgebieden mens, strategie en organisatie, '
            f'met gezonde principes en karakter in het hart en de resultaten gezond opvallen, gezonde cultuur en gezond presteren." decoding="async">'
            f'<svg viewBox="0 0 644.7 609.7" aria-hidden="false">{hot}</svg></div>')


def bibox(name):
    return ibox(ICON_OF[name])


def photo(name, alt, cls="wide", lens="", caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    lc = f" {LENSES[lens]['cls']}" if lens else ""
    return (f'<figure class="photo {cls}{lc} rv"><img src="assets/img/{name}.jpg" alt="{alt}" '
            f'loading="lazy" decoding="async" width="1600" height="1067">{cap}</figure>')


# ---------------------------------------------------------------- blog
# Overgenomen van voorwaarts.org/blog (zonder publicatiedata). Bron en media: tools/data/blog_nl.json,
# voorwaarts/assets/blog/. Volgorde = volgorde van de oude blog (nieuwste eerst).
POSTS = json.loads((ROOT / "tools" / "data" / "blog_nl.json").read_text(encoding="utf-8"))
WIX_TO_LOCAL = {p["wix_slug"]: f'blog-{p["slug"]}.html' for p in POSTS}
OLD_PAGES = {"": "index.html", "groeipiramide": "groeipiramide.html", "strategie": "strategie.html", "mens": "mens.html",
             "organisatie": "organisatie.html", "methodiek": "methodiek.html", "groeiproces": "groeiproces.html",
             "groeiprincipes": "groeiprincipes.html", "events": "events.html", "over-ons": "over-ons.html",
             "referenties": "over-ons.html", "werkgebied": "index.html", "blog": "blog.html"}


def local_links(h):
    """Links naar de oude site omzetten naar de nieuwe pagina's; hashtag-links worden gewone tekst."""
    h = re.sub(r'<a href="https?://(?:www\.)?voorwaarts\.org/blog/hashtags/[^"]*">(.*?)</a>', r"\1", h)
    def sub(m):
        path = m.group(2).strip("/").split("?")[0].split("#")[0]
        if path.startswith("post/"):
            return f'href="{WIX_TO_LOCAL.get(path[5:], "blog.html")}"'
        return f'href="{OLD_PAGES.get(path, m.group(0)[6:-1])}"'
    return re.sub(r'href="(https?://(?:www\.)?voorwaarts\.org)?(/[^"]*)"', lambda m: sub(m) if (m.group(1) or m.group(2).startswith("/")) else m.group(0), h)


def av(name):
    ini = {"Dick de Krijger": "DdK", "Teus Visser": "TV", "Marco Heijstek": "MH"}.get(name) or "".join(w[0] for w in name.split()[:2]).upper()
    return f'<span class="av" aria-hidden="true">{ini}</span>'


def read_min(p):
    return max(1, round(p["words"] / 200))


def meta_line(p):
    return f'<div class="bmeta">{av(p["author"])}<span>{p["author"]}</span><span class="dot">&middot;</span><span>{read_min(p)} min lezen</span></div>'


def post_card(p, i=0):
    return (f'<a class="bpost rv d{i % 3 + 1}" href="blog-{p["slug"]}.html"><div class="thumb"><img src="{p["cover"]}" alt="" loading="lazy" decoding="async"></div>'
            f'<div class="bbody">{meta_line(p)}<h3>{html.escape(p["title"])}</h3><p>{html.escape(p["summary"])}</p><span class="bfoot">Lees verder &rarr;</span></div></a>')


def render_blocks(blocks):
    out = []
    for b in blocks:
        t = b["t"]
        if t == "h":
            out.append(f'<h2>{b["html"]}</h2>')
        elif t == "p":
            out.append(f'<p>{local_links(b["html"])}</p>')
        elif t == "q":
            out.append(f'<blockquote>{b["html"]}</blockquote>')
        elif t in ("ul", "ol"):
            out.append(f'<{t}>' + "".join(f"<li>{local_links(i)}</li>" for i in b["items"]) + f'</{t}>')
        elif t == "img":
            out.append(f'<figure><img src="{b["src"]}" alt="{html.escape(b.get("alt", ""))}" width="{b["w"]}" height="{b["h"]}" loading="lazy" decoding="async"></figure>')
        elif t == "video":
            out.append(f'<figure><video controls preload="metadata" playsinline poster="{b["poster"]}" src="{b["src"]}"></video></figure>')
    return "\n".join(out)


# ---------------------------------------------------------------- layout
NAV = [("groeipiramide.html", "Groeipiramide"), ("strategie.html", "Strategie"), ("mens.html", "Mens"),
       ("organisatie.html", "Organisatie"), ("methodiek.html", "Methodiek"), ("tools.html", "Tools"),
       ("events.html", "Events"), ("blog.html", "Blog"), ("over-ons.html", "Over ons")]

BRAND = """<span>voorwaarts<small>strategie &amp; organisatie</small></span>"""


def page(fname, title, desc, body, extra_head=""):
    links = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a></li>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Nieuwe website van Voorwaarts, adviesbureau voor strategie- en organisatieontwikkeling. Bezoekers ontdekken de Groeipiramide met negen gekleurde bouwstenen in een driehoek en kunnen online een groeiscan doen, een projectkaart maken en een traject samenstellen. Licht, hoogwaardig ontwerp met crèmekleurige achtergrond en krachtige koppen.">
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
<style>.brand>span{{font-size:22px;letter-spacing:-.045em}}.brand small{{letter-spacing:.06em;text-transform:none;font-size:11.5px}}</style>
{extra_head}
</head>
<body>
<a class="skip" href="#main">Naar de inhoud</a>
<header class="nav">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Voorwaarts home">{mini_tri()}{BRAND}</a>
    <button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <ul class="menu">{links}<li><a class="btn ghost" href="contact.html">Plan een scan</a></li></ul>
  </div>
</header>
<main id="main">
{body}
</main>
<footer>
  <div class="wrap">
    <div class="fgrid">
      <div>
        <a class="brand" href="index.html">{mini_tri("#fff")}<span>voorwaarts<small style="color:#7F978D">strategie- &amp; organisatieontwikkeling</small></span></a>
        <p style="margin-top:22px;max-width:34ch">Gestructureerd en onderbouwd werken aan gezonde bedrijfsgroei met de Groeipiramide{C}.</p>
        <p style="margin-top:18px">{ADDRESS}<br><a href="{PHONE_LINK}">{PHONE}</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
      <div><h5>Werkgebied</h5><ul><li><a href="strategie.html">Strategie</a></li><li><a href="mens.html">Mens</a></li><li><a href="organisatie.html">Organisatie</a></li><li><a href="tools.html">Online tools</a></li></ul></div>
      <div><h5>Methodiek</h5><ul><li><a href="groeipiramide.html">Groeipiramide{C}</a></li><li><a href="groeiproces.html">Groeiproces{C}</a></li><li><a href="groeiprincipes.html">Groeiprincipes{C}</a></li><li><a href="https://www.groeipiramide.nl">Groeipiramide.nl (voor adviseurs)</a></li></ul></div>
      <div><h5>Voorwaarts</h5><ul><li><a href="over-ons.html">Over ons</a></li><li><a href="events.html">Events</a></li><li><a href="blog.html">Blog</a></li><li><a href="contact.html">Contact</a></li><li><a href="{BOOK_MAIL}">Vraag ons boek aan</a></li></ul></div>
    </div>
    <div class="legal">
      <span>&copy; 2026 Voorwaarts. Groeipiramide{C}, Groeiproces{C} en Groeiprincipes{C} zijn methodieken van Voorwaarts.</span>
      <span><a href="https://www.linkedin.com/company/40886284">LinkedIn</a> &middot; <a href="https://www.instagram.com/voorwaartsorg/">Instagram</a> &middot; <a href="https://www.facebook.com/voorwaarts.org">Facebook</a></span>
    </div>
  </div>
</footer>
<script src="assets/site.js" defer></script>
</body>
</html>
"""


def cta(title="Vind je groeipijn. Werk aan de juiste bouwsteen.",
        text="We starten elk traject met een bedrijfsscan: we brengen de echte groeipijn in kaart, de bouwsteen met de grootste groeifijn en hoe een verbetertraject er praktisch uitziet."):
    return f"""<section><div class="wrap"><div class="cta rv">
  <svg class="cta-tri" viewBox="0 0 100 87"><polygon points="50,0 100,87 0,87" fill="#fff"/></svg>
  <div><span class="eyebrow">Start met een scan</span><h2 style="margin-top:18px">{title}</h2><p>{text}</p></div>
  <div class="row-btns"><a class="btn light" href="contact.html">Plan een bedrijfsscan <span class="arr">&rarr;</span></a><a class="btn light" href="{CALENDLY}">Boek een call</a></div>
</div></div></section>"""


def lens_cards():
    out = []
    for i, key in enumerate(["people", "strategy", "org"]):
        L = LENSES[key]
        names = " &middot; ".join(b[0] for b in BLOCKS[key])
        out.append(f'<a class="lens {L["cls"]} rv d{i+1}" href="{L["href"]}"><div class="lens-top"><div class="ibox">{icon(key)}</div><div class="num">0{i+1}</div></div>'
                   f'<h3>{L["name"]}</h3><p>{L["q"]}</p><div class="blocks">{names}</div></a>')
    return '<div class="lenses">' + "".join(out) + "</div>"


PAIN_GAIN = f"""<div class="pg rv">
  <div class="pg-col"><h4>Groeipijn</h4>
    <div class="pg-item">{icon("competition")}<div><b>Sterke concurrentie</b><span>Ongezond opvallen</span></div></div>
    <div class="pg-item">{icon("identity")}<div><b>Verwatering van identiteit</b><span>Ongezonde cultuur</span></div></div>
    <div class="pg-item">{icon("chaos")}<div><b>Chaos</b><span>Ongezond presteren</span></div></div>
  </div>
  <div class="pg-mid" aria-hidden="true"><span>&rarr;</span></div>
  <div class="pg-col gain"><h4>Groeifijn</h4>
    <div class="pg-item">{icon("distinct")}<div><b>Onderscheidend vermogen</b><span>Gezond opvallen</span></div></div>
    <div class="pg-item">{icon("shield")}<div><b>Versterkte identiteit</b><span>Gezonde cultuur</span></div></div>
    <div class="pg-item">{icon("focus")}<div><b>Scherpe focus</b><span>Gezond presteren</span></div></div>
  </div>
</div>"""

APPROACH = f"""<div class="steps">
  <div class="step rv">{ibox("search")}<div class="n">STAP 01</div><h3>Identificeer de pijn</h3><p>Sterke concurrentie, verwatering van identiteit of chaos? Met een bedrijfsscan benoemen we de echte groeipijn, niet het symptoom.</p></div>
  <div class="step rv d1">{ibox("target")}<div class="n">STAP 02</div><h3>Bepaal de focus</h3><p>Welke bouwsteen in de piramide pakken we aan? E&eacute;n, hooguit twee. &lsquo;Alles een beetje&rsquo; levert geen scherpte op.</p></div>
  <div class="step rv d2">{ibox("arrow")}<div class="n">STAP 03</div><h3>Lever de groeifijn</h3><p>Zoom in, zoom out, voorwaarts. We werken de bouwsteen uit in drie fases en houden blokkers en versnellers uit andere bouwstenen in beeld.</p></div>
</div>"""

PILLARS = f"""<div class="grid3">
  <div class="pillar rv">{ibox("heart")}<h3>Vanuit het hart</h3><p>Vanuit welk perspectief onderneem je? Welke principes spelen mee in je keuzes? Gezond groeien begint bij de basis: is je kern op orde?</p></div>
  <div class="pillar rv d1">{ibox("layers")}<h3>Strategie &times; ontwikkeling</h3><p>Voor duurzame resultaatverbetering schiet een eendimensionale aanpak tekort. De Groeipiramide{C} kijkt vanuit strategie, organisatie &eacute;n mens.</p></div>
  <div class="pillar rv d2">{ibox("balance")}<h3>Gebalanceerde groei</h3><p>Het eindresultaat van gezonde groei bestaat altijd uit drie delen: gezond presteren, gezond opvallen en een gezonde cultuur.</p></div>
</div>"""


def blocks_section(lens):
    cards = []
    for i, (name, desc, subs, tools, _) in enumerate(BLOCKS[lens]):
        lis = "".join(f"<li>{s}</li>" for s in subs)
        cards.append(f'<div class="bcard {LENSES[lens]["cls"]} rv d{i+1}">{bibox(name)}<span class="tag">Bouwsteen 0{i+1}</span>'
                     f'<h3>{name}</h3><p>{desc}</p><ul>{lis}</ul>'
                     f'<div class="tools"><b>Tools die we inzetten:</b> {tools}</div></div>')
    return '<div class="blocks3">' + "".join(cards) + "</div>"


def ticker():
    items = "".join(f'<span class="{LENSES[l]["cls"]}"><i></i>{b[0]}</span>' for l in ["people", "strategy", "org"] for b in BLOCKS[l])
    return (f'<div class="ticker" aria-label="De negen bouwstenen"><div class="ticker-track">'
            f'<div class="tk">{items}</div><div class="tk dup" aria-hidden="true">{items}</div></div></div>')


def tools_teaser():
    items = [("tools.html#scan", "search", "Groeiscan", "18 stellingen, 5 minuten. Zie welke van de negen bouwstenen als eerste aandacht vraagt, en wat je groeipijn is."),
             ("tools.html#map", "map", "Projectkaart maken", "Zet je eigen projectkaart op: groeipijn, focusbouwsteen, blokkers, versnellers en groeifijn. Kopieer of print hem."),
             ("tools.html#configure", "layers", "Trajectconfigurator", "Kies je startpunt, omvang en aanvullingen. Zie een indicatief traject met fases en doorlooptijd.")]
    return '<div class="tteaser">' + "".join(
        f'<a href="{h}" class="rv d{i+1}">{ibox(ic)}<h3>{t}</h3><p>{d}</p><span class="go">Open de tool &rarr;</span></a>'
        for i, (h, ic, t, d) in enumerate(items)) + "</div>"


# ---------------------------------------------------------------- pagina's
def home():
    body = f"""
<section class="hero photo-hero"><img src="assets/img/veld.jpg" alt="Graanveld bij zonsopkomst" decoding="async" fetchpriority="high"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow rv">Adviesbureau voor strategie- &amp; organisatieontwikkeling</span>
    <h1 class="rv d1 compact" style="margin-top:26px">Gezond groeien,<br><em class="s">bouwsteen voor bouwsteen.</em></h1>
    <p class="lead rv d2">Gestructureerd en onderbouwd werken aan gezonde bedrijfsgroei met de Groeipiramide{C}: &eacute;&eacute;n model dat elk groeivraagstuk bekijkt vanuit strategie, organisatie en mens.</p>
    <div class="row-btns rv d3"><a class="btn solid" href="contact.html">Plan een bedrijfsscan <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html#scan">Doe de gratis groeiscan</a></div>
    <div class="hero-chips rv d3"><a href="tools.html#scan">{icon("search")}Groeiscan</a><a href="tools.html#map">{icon("map")}Projectkaart</a><a href="tools.html#configure">{icon("layers")}Trajectconfigurator</a><a href="{BOOK_MAIL}">{icon("award")}Vraag ons boek aan</a></div>
  </div>
  <div class="pyr-wrap glass has-canva rv d2">{canva_pyr()}
    <div class="pyr-tip"><b>De Groeipiramide&copy;</b><span>Klik op een werkgebied om verder te lezen.</span></div></div>
</div></section>
{ticker()}
<section class="paper"><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">Werkgebied</span><h2>Drie werkgebieden.<br>Negen bouwstenen.</h2></div>
    <p class="lead">Waarom worden complexe organisatievraagstukken zelden succesvol opgelost, en komen ze vaak met dezelfde vaart terug? Gezond groeien vraagt altijd om een meervoudige blik.</p>
  </div>
  {lens_cards()}
</div></section>

<section><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">Onze aanpak</span><h2>Van groeipijn <em class="s">naar groeifijn.</em></h2></div>
    <p class="lead">Een groeiprobleem laat zich vaak zien in het ene deel van het bedrijf en begint in een ander. De Groeipiramide{C} helpt je team verbinden wat je ziet met wat als eerste aandacht nodig heeft.</p>
  </div>
  {PAIN_GAIN}
</div></section>

<section class="cine"><img src="assets/img/weg.jpg" alt="Kronkelende weg door een groen dal onder een wolkenlucht" loading="lazy" decoding="async">
  <div class="wrap"><span class="eyebrow">#voorwaarts</span><h2 style="margin-top:18px">Stilstaan, terugkijken, en dan voorwaarts.</h2>
  <p class="lead">Ontwikkeling is niet uit een boekje te leren. Daarom verweven we in onze trajecten altijd ervaringsgerichte elementen, en organiseren we live events met maximale impact.</p>
  <div class="row-btns"><a class="btn light" href="events.html">Bekijk onze events <span class="arr">&rarr;</span></a></div></div></section>

<section class="dark wm"><div class="wrap">
  <div class="sec-head">
    <div><span class="eyebrow">Werkwijze</span><h2>Drie stappen.<br>Geen shortcuts.</h2></div>
    <p class="lead">Elk traject volgt hetzelfde heldere proces, zodat je altijd weet waar je staat en waarom.</p>
  </div>
  {APPROACH}
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Waar we in geloven</span><h2>Gebouwd op drie pijlers.</h2></div>
  <p class="lead">Vanuit de diepe overtuiging dat werk en organisaties er meer dan ooit toe doen, werken we nauw samen met ambitieuze ondernemers aan gezonde groei.</p></div>
  {PILLARS}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Online tools</span><h2>Ga er <em class="s">zelf mee aan de slag.</em></h2></div>
  <p class="lead">Drie gratis tools om de Groeipiramide{C} vandaag nog in te zetten: vind je focusbouwsteen, maak een projectkaart en stel het traject samen dat bij je past.</p></div>
  {tools_teaser()}
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Uit de blog</span><h2>Deepdives, cases <em class="s">en interviews.</em></h2></div>
  <p class="lead">Lees hoe we met de Groeipiramide{C} werken: over methodiek, ervaringen van ondernemers en wat we onderweg leren.</p></div>
  <div class="blog-grid">{"".join(post_card(p, i) for i, p in enumerate(POSTS[:3]))}</div>
  <div class="row-btns"><a class="btn ghost" href="blog.html">Alle blogs <span class="arr">&rarr;</span></a></div>
</div></section>

<section class="paper"><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">Nieuw leiderschap</span><h2 style="margin-top:18px">Ruben Eisinga neemt het stokje over.</h2>
    <p class="lead" style="margin-top:24px">Voorwaarts gaat verder onder leiding van Ruben Eisinga. Met dezelfde methodiek, dezelfde droom van gezonde groei voor mens en organisatie, en een frisse blik op wat ondernemers vandaag nodig hebben.</p>
    <div class="row-btns"><a class="btn ghost" href="over-ons.html">Maak kennis <span class="arr">&rarr;</span></a></div></div>
  <div class="qphoto rv d1"><img src="assets/img/boardroom.jpg" alt="Managementteam in gesprek rond een tafel" loading="lazy" decoding="async"><div><p class="quote">&ldquo;Nu investeren in een verbetertraject betekent straks profiteren van rendement, structuur en balans tijdens een periode van verandering.&rdquo;</p><p class="quote-by">De filosofie van Voorwaarts</p></div></div>
</div></section>
{cta()}
"""
    return page("index.html", "Voorwaarts | Adviesbureau voor strategie- & organisatieontwikkeling",
                "Gestructureerd en onderbouwd werken aan gezonde bedrijfsgroei met de Groeipiramide©. Adviesbureau voor strategie- en organisatieontwikkeling.", body)


def groeipiramide():
    body = f"""
<section class="phero lattice"><div class="wrap grid2" style="align-items:center">
  <div><div class="bar"></div><span class="eyebrow">Methodiek</span><h1 style="margin-top:22px">Groeipiramide<sup style="font-size:.3em">&copy;</sup></h1>
  <p class="lead">Gereedschap voor ondernemers en managers die werk willen maken van gezonde bedrijfsgroei. Principes in het hart, negen bouwstenen in drie werkgebieden en drie resultaten aan de buitenkant.</p>
  <div class="row-btns"><a class="btn solid" href="{BOOK_MAIL}">Vraag het boek aan <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html#scan">Doe de groeiscan</a></div></div>
  <div class="pyr-wrap">{canva_pyr()}<div class="pyr-tip"><b>Klik op een werkgebied</b><span>en lees verder over de drie bouwstenen.</span></div></div>
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Hoe het werkt</span><h2>Gebouwd op drie pijlers.</h2></div>
  <p class="lead">De Groeipiramide{C} brengt in kaart welke bouwstenen in jouw organisatie extra aandacht nodig hebben. De kracht zit in drie punten.</p></div>
  {PILLARS}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Focusgebied</span><h2>Negen bouwstenen waar je invloed op hebt.</h2></div>
  <p class="lead">De negen bouwstenen vormen het focusgebied: competenties binnen je cirkel van invloed, waarin je actief kennis en kunde opbouwt. Elke bouwsteen heeft drie subgebieden, 27 in totaal.</p></div>
  {lens_cards()}
</div></section>

<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Resultaatgebied</span><h2>Drie resultaten. <em class="s">Altijd in balans.</em></h2></div>
  <p class="lead">Direct trekken aan de resultaatgebieden leidt vaak tot ongezonde groei. Alleen via de focusgebieden, waar je w&eacute;l invloed op hebt, komt duurzaam resultaat.</p></div>
  {PAIN_GAIN}
</div></section>

<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Wat het niet is</span><h2>Drie valkuilen.</h2></div>
  <p class="lead">De Groeipiramide{C} is geen wondermiddel: organisatieontwikkeling blijft mensenwerk. Het model geeft je een gedeelde taal en een manier om te kiezen.</p></div>
  <div class="grid3">
    <div class="pillar rv"><div class="k">01</div><h3>De donut</h3><p>Mooi aan de buitenkant, maar leeg van binnen. Zonder gezonde principes in de kern schep je op termijn geen blijvende waarde.</p></div>
    <div class="pillar rv d1"><div class="k">02</div><h3>Eenzijdige aanpak</h3><p>Een te simpele aanpak van een ingewikkeld probleem. Wie de onderliggende dynamiek niet ziet, haalt weinig of geen resultaat.</p></div>
    <div class="pillar rv d2"><div class="k">03</div><h3>Ongebalanceerde groei</h3><p>Direct trekken aan omzet of groeidoelen. Duurzame groei loopt via de focusgebieden, niet eromheen.</p></div>
  </div>
</div></section>

<section class="photo-band" style="padding-top:110px"><div class="wrap split">
  {photo("planning", "Twee mensen plannen samen met notities en een laptop", "std")}
  <div class="rv d1">{ibox("map")}<span class="eyebrow">Projectkaart{C}</span><h2 style="margin-top:18px">Het hele traject op &eacute;&eacute;n kaart.</h2>
  <p class="lead" style="margin-top:22px">Is de scope duidelijk, dan zet de projectkaart het traject in &eacute;&eacute;n beeld: groeipijn, bouwsteen, blokkers, versnellers en groeifijn, plus de planning. Een blauwdruk die tijdens het traject mag veranderen.</p>
  <div class="row-btns"><a class="btn ghost" href="tools.html#map">Maak zelf een projectkaart <span class="arr">&rarr;</span></a></div></div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Lees Groeipiramide{C}</span><h2>Jouw verhaal, van groeipijn naar groeifijn.</h2></div>
  <p class="lead">In het boek Groeipiramide{C} nemen we je mee in een avontuur waarin we van de groeipijn naar groeifijn van de organisatie werken, met een duidelijk proces en scherpe onderbouwing. Het wordt vaak gelezen door directie of MT gedurende het traject.</p></div>
  <div class="row-btns"><a class="btn solid" href="{BOOK_MAIL}">Vraag het boek aan <span class="arr">&rarr;</span></a><a class="btn ghost" href="{BOOK_MAIL.replace('het%20boek%20Groeipiramide', 'de%20poster%20Groeipiramide')}">Vraag de poster aan</a></div>
</div></section>
{cta()}
"""
    return page("groeipiramide.html", "Groeipiramide© | Voorwaarts",
                "De Groeipiramide©: gereedschap voor ondernemers en managers die werk willen maken van gezonde bedrijfsgroei.", body)


LADDER = [
    ("0", "Businessmodel design", "Maximale focus op product-marktfit en lift-off.", "Lean Startup / IDEO"),
    ("1", "Businessmodel optimalisatie", "Incrementeel verbeteren van bestaande modellen.", "Strategyzer: BMC / VPD"),
    ("2", "Strategisch positioneren", "Blik naar buiten: hoe pakken we slim positie?", "Porter"),
    ("3", "Good to great strategy", "Verder volwassen worden: een complete strategie.", "Design a Better Business"),
    ("4", "Strategisch verhaal op 3 jaar", "Van compleet naar uitgebreid in tijd.", "Balanced Scorecard"),
    ("5", "Ge&iuml;ntegreerde portfoliostrategie", "Compleet, uitgebreid &eacute;n meerdere bedrijven.", "Strategyzer: The Invincible Company"),
]

LENS_PHOTO = {
    "strategy": ("strategy", "Glazen kantoortorens van onderaf tegen de lucht", "Waar ga je de komende jaren concurreren?"),
    "org": ("organization", "Team brengt een proces in kaart met post-its op een whiteboard", "Structuur die helpt, niet hindert"),
    "people": ("people", "Collega&rsquo;s in een warm gesprek", "Menselijk potentieel, ontketend"),
}


def lens_page(lens, fname, h1, lead, why_h, why, contact_name, extra=""):
    L = LENSES[lens]
    body = f"""
<section class="phero lattice {L['cls']}"><div class="wrap grid2" style="align-items:center">
  <div><div class="bar"></div><span class="eyebrow">Werkgebied &middot; {L['name']}</span><h1 style="margin-top:22px">{h1}</h1><p class="lead">{lead}</p>
  <div class="row-btns"><a class="btn solid" href="contact.html">Plan een kick-off <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html#scan">Doe de scan</a></div></div>
  <div class="pyr-wrap">{pyr(highlight=lens)}<div class="pyr-tip"><b>{L['name']}</b><span>{L['q']}</span></div></div>
</div></section>
<section style="padding-bottom:0"><div class="wrap">{photo(LENS_PHOTO[lens][0], LENS_PHOTO[lens][1], "wide", lens, LENS_PHOTO[lens][2])}</div></section>
<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Drie bouwstenen</span><h2>{why_h}</h2></div><div class="lead">{why}</div></div>
  {blocks_section(lens)}
</div></section>
{extra}
{cta()}
"""
    return page(fname, f"{L['name']} | Voorwaarts", f"Werkgebied {L['name'].lower()}: " + ", ".join(b[0] for b in BLOCKS[lens]) + ".", body)


def strategie():
    rows = "".join(f'<div class="lv rv"><span class="l">{n}</span><b>{t}</b><span>{d}</span><small>{m}</small></div>' for n, t, d, m in LADDER)
    extra = f"""
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Wat voor strategie zoeken we?</span><h2>Zes niveaus van strategische volwassenheid.</h2></div>
  <p class="lead">Niet elk bedrijf heeft dezelfde strategie nodig. We bepalen eerst waar je staat en kiezen dan de methode die past: van eerste businessmodel tot ge&iuml;ntegreerd portfolio.</p></div>
  <div class="ladder">{rows}</div>
</div></section>
<section class="dark wm"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Het proces</span><h2>Business strategie in drie fases.</h2></div>
  <p class="lead">Weten hoe de business nu werkt, zien wat er op je afkomt, en dan een koers kiezen en klaarmaken voor uitvoering.</p></div>
  <div class="steps">
    <div class="step rv"><div class="n">ZOOM IN &middot; BUSINESSMODEL</div><h3>Wat is het?</h3><p>Analyse van het huidige businessmodel en economisch bestaansrecht. Wat gaat goed? Op welke combinatie van bouwstenen maken we het verschil? Weten hoe de business nu werkt is het vertrekpunt voor elke optimalisatie &eacute;n strategische koers.</p></div>
    <div class="step rv d1"><div class="n">ZOOM OUT &middot; BUSINESS-OMGEVING</div><h3>Kansen</h3><p>Uit welke hoek kunnen we de komende drie jaar wind mee en wind tegen verwachten? Branche-ontwikkelingen, trends, macro-economische krachten. We brengen kansen en bedreigingen in kaart en brengen vaak al eerste optimalisaties aan.</p></div>
    <div class="step rv d2"><div class="n">VOORWAARTS &middot; KOERS</div><h3>Gerichte actie</h3><p>Op basis van wat er is en wat we verwachten ontwerpen we minimaal drie levensvatbare koersen, getoetst op rendement, passie en competenties. Daarna maken we de gekozen koers klaar voor uitvoering met een gebalanceerde planning en taakverdeling.</p></div>
  </div>
</div></section>"""
    return lens_page("strategy", "strategie.html", "Slim <em class='s'>koers kiezen.</em>",
                     "Business strategie, merkstrategie en innovatie vormen de drie bouwstenen van werkgebied strategie.",
                     "Relevant blijven in een snel veranderende economie.",
                     "<p>Hoe blijf je relevant in een snel veranderende economische context? Binnen werkgebied strategie buigen we ons over deze vraag, en zetten we al naargelang de bouwstenen business strategie, merkstrategie en innovatie in.</p><p>De uitdaging: een duurzame marktontsluiting, zodat we oprecht kunnen spreken van een gezonde concurrentiepositie, met alle positieve gevolgen van dien.</p>",
                     "", extra)


def organisatie():
    return lens_page("org", "organisatie.html", "Samen-werken <em class='s'>aan resultaat.</em>",
                     "Managen, processen en middelen vormen de drie bouwstenen van werkgebied organisatie.",
                     "Organisatie is de verbindende factor.",
                     "<p>Waar mensen samenwerken in organisatieverband ontstaat geheid gedoe. Tegelijkertijd: wat je met elkaar kunt bereiken overstijgt altijd je eigen mogelijkheden.</p><p>De organisatie die je leidt of waar je deel van uitmaakt heeft ongetwijfeld ervaringen met beide uitersten. De verbindende factor organisatie kan mens en strategie tot grote hoogten brengen, of precies andersom.</p>", "")


def mens():
    return lens_page("people", "mens.html", "Menselijk potentieel <em class='s'>ontketenen.</em>",
                     "Leiderschap, samenwerken en inspiratie vormen de drie bouwstenen van werkgebied mens.",
                     "Strategie zonder mensen komt nergens.",
                     "<p>Strategie en organisatie staan in hun hemd zonder mensen. En andersom: mensen zonder strategie en organisatie zijn koersloos en missen manieren om waarde toe te voegen. Wat zonde als menselijk potentieel verloren gaat.</p><p>Een prachtige kans dus om juist op de menskant het verschil te maken. Misschien niet het meest voor de hand liggend, maar zonder uitzondering de moeite waard, voor mens &eacute;n organisatie.</p>", "")


def methodiek():
    body = f"""
<section class="phero lattice"><div class="wrap split"><div><div class="bar"></div><span class="eyebrow">Voorwaarts methodiek</span>
  <h1 style="margin-top:22px">Hands-on. Hoog visueel. <em class="s">Bewezen.</em></h1>
  <p class="lead">Top-of-class methodieken voor strategie- en organisatieontwikkeling, in eigen beheer ontwikkeld en het resultaat van jarenlange ervaring en research. Sterk op proces en &lsquo;gewoon onder werktijd&rsquo; te volgen.</p>
  <div class="row-btns"><a class="btn solid" href="{CALENDLY}">Boek een call <span class="arr">&rarr;</span></a><a class="btn ghost" href="https://www.groeipiramide.nl">Ik ben adviseur</a></div></div>
  {photo("writing", "Hand schrijft notities in een notitieboek naast een kop koffie", "tall")}
</div></section>
<section><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Ons aanbod</span><h2>Voor organisaties &amp; adviseurs.</h2></div>
  <p class="lead">Met de Groeipiramide{C} lanceerden we de basis van ons framework voor gezonde groei, vooral voor gebruik met relaties tijdens onze projecten. Groeiproces{C} en Groeiprincipes{C} richten zich op het onderliggende veranderkundige proces en onze visie op werk en principes: geschikte materialen voor collega-adviseurs.</p></div>
  <div class="grid3">
    <a class="tool rv" href="groeipiramide.html" style="text-decoration:none">{ibox("layers")}<span class="for">Voor ambitieuze ondernemers</span><h3>Groeipiramide{C}</h3><p>Steeds meervoudig kijken naar de groeipijn, want echte ontwikkeling vraagt aandacht voor strategie, mens &eacute;n organisatie.</p>
      <dl><dt>Voor wie</dt><dd>Klant: overzicht van de werkgebieden. Adviseurs: kader voor kennis en hulpmiddel voor het gesprek.</dd><dt>Niet bedoeld om</dt><dd>Direct een oplossing te forceren.</dd></dl></a>
    <a class="tool rv d1" href="groeiproces.html" style="text-decoration:none">{ibox("arrow")}<span class="for">Voor adviseurs</span><h3>Groeiproces{C}</h3><p>Het veranderproces scherp houden: steeds reflecteren op fases, drempels en rollen voor een betere, soepelere interventiestrategie.</p>
      <dl><dt>Voor wie</dt><dd>Vooral adviseurs: een &lsquo;thermometer&rsquo; voor de aanpak.</dd><dt>Certificeren</dt><dd>Via een van onze live events.</dd></dl></a>
    <a class="tool rv d2" href="groeiprincipes.html" style="text-decoration:none">{ibox("heart")}<span class="for">Voor organisaties &amp; adviseurs</span><h3>Groeiprincipes{C}</h3><p>Visie op de rol en betekenis van werk, en natuurlijke principes als basis voor gezonde bedrijfsgroei.</p>
      <dl><dt>Voor wie</dt><dd>Collega-adviseurs &eacute;n ondernemers.</dd><dt>Vorm</dt><dd>Boek, events en workshops.</dd></dl></a>
  </div>
</div></section>
<section class="paper"><div class="wrap split">
  {photo("team", "Een team werkt samen aan een gedeelde tafel", "std")}
  <div class="rv d1">{ibox("search")}<span class="eyebrow">Start met een scan</span><h2 style="margin-top:18px">Kennismaken met de methodiek?</h2>
  <p class="lead" style="margin-top:22px">Leg zelf een case voor. We starten onze trajecten met een bedrijfsscan, waarin we aan de hand van de Groeipiramide{C} in kaart brengen wat de scope en aanpak van het adviestraject worden. Natuurlijk ben je ook welkom bij een van onze live events, of vraag ons boek aan.</p>
  <div class="row-btns"><a class="btn solid" href="contact.html">Plan een bedrijfsscan <span class="arr">&rarr;</span></a><a class="btn ghost" href="tools.html">Bekijk de online tools</a></div></div>
</div></section>
"""
    return page("methodiek.html", "Methodiek | Voorwaarts",
                "Groeipiramide©, Groeiproces© en Groeiprincipes©: hands-on, hoog visuele methodieken voor strategie- en organisatieontwikkeling.", body)


def three_page(fname, title, h1, lead, eyebrow, steps, about_h, about, img, alt, desc):
    st = "".join(f'<div class="step rv d{i}"><div class="n">0{i+1}</div><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(steps))
    body = f"""
<section class="phero lattice"><div class="wrap grid2" style="align-items:center">
  <div><div class="bar"></div><span class="eyebrow">{eyebrow}</span><h1 style="margin-top:22px">{h1}</h1><p class="lead">{lead}</p>
  <div class="row-btns"><a class="btn solid" href="events.html">Bezoek een event <span class="arr">&rarr;</span></a><a class="btn ghost" href="contact.html?onderwerp=certificeren">Certificeren</a></div></div>
  {photo(img, alt, "std")}
</div></section>
<section class="paper"><div class="wrap"><div class="steps">{st}</div></div></section>
<section><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">{title}</span><h2 style="margin-top:18px">{about_h}</h2></div>
  <div class="rv d1 lead">{about}</div>
</div></section>
{cta()}
"""
    return page(fname, f"{title} | Voorwaarts", desc, body)


def groeiproces():
    return three_page("groeiproces.html", "Groeiproces&copy;", "Groeiproces<sup style='font-size:.3em'>&copy;</sup>",
                      "Veranderkundig proces voor adviseurs die gaan voor duurzame, gezonde bedrijfsgroei.", "Voor adviseurs",
                      [("Inzicht in de groeipijn", "Deepdive op klantprofiel, groeipijn en adviseursrol."),
                       ("Herkennen van fases &amp; drempels", "Framework voor impactvolle interventies en projectfases."),
                       ("Bestendigen van resultaat", "Uitstekend opleveren en de businesscase van de adviseur.")],
                      "Orde in de chaos van veranderkunde.",
                      "<p>Groeiproces&copy; beschrijft het onderliggende veranderkundige kader waarop de Groeipiramide&copy; is gebaseerd. Een procesaanpak voor de adviseur dus, en speciaal voor de adviseur die op zoek is naar impact, maar door de bomen soms het bos niet meer ziet.</p><p>Met Groeiproces&copy; scheppen we orde in de chaos van veranderkunde en combineren we op unieke wijze (bestaande) inhoud met veranderprocessen. Via een van onze live events kun je je laten certificeren; meer informatie op aanvraag.</p>",
                      "organization", "Team brengt een proces in kaart met post-its",
                      "Groeiproces©: veranderkundig proces voor adviseurs die gaan voor duurzame, gezonde bedrijfsgroei.")


def groeiprincipes():
    return three_page("groeiprincipes.html", "Groeiprincipes&copy;", "Groeiprincipes<sup style='font-size:.3em'>&copy;</sup>",
                      "Visie op de rol en betekenis van werk, en verkenning van natuurlijke principes als basis voor gezonde bedrijfsgroei.", "Visie op werk",
                      [("Betekenis van werk", "Theory of work: waarom werk er meer dan ooit toe doet."),
                       ("Productieve principes: deugden", "De zeven deugden &amp; co in de praktijk van ondernemen."),
                       ("Contraproductieve principes: zonden", "De zeven zonden &amp; co, en hoe ze groei ondermijnen.")],
                      "Principes horen op de werkvloer.",
                      "<p>Groeiprincipes&copy; behandelt de rol en betekenis van werk en organisaties. Waarom is het van belang om waardevolle principes mee te nemen naar de werkvloer?</p><p>Aan de hand van de kardinale deugden en zonden schetsen we een beeld van hoe principieel ondernemen er in de praktijk uit kan zien, in alle weerbarstigheid. Te gebruiken door collega-adviseurs &eacute;n ondernemers.</p>",
                      "summit", "Bergtoppen boven een wolkendek bij zonsopkomst",
                      "Groeiprincipes©: visie op werk en natuurlijke principes als basis voor gezonde bedrijfsgroei.")


def events():
    items = [("Voorwaarts Experience", "Onvergetelijke belevenissen voor directie- en MT-teams.", "Buiten, op locatie en hands-on: teams die samen iets doormaken komen eensgezind terug. Denk aan inspiratietochten dwars door de Alpen.", "Vraag info op", "contact.html?onderwerp=event"),
             ("Adviseur in 1 dag", "MBA in &eacute;&eacute;n dag, maar dan voor adviseurs, inclusief certificering.", "Een volle dag Groeipiramide&copy; en Groeiproces&copy; voor adviseurs en coaches die meer impact willen maken bij hun klanten.", "Vraag info op", "contact.html?onderwerp=certificeren"),
             ("NGO, kerk, non-profit, overheid", "Interactieve workshops rondom heilige huisjes. Kijk uit!", "Workshops over missie en business die durven te schuren, voor organisaties met een maatschappelijke opdracht.", "Vraag info op", "contact.html?onderwerp=event")]
    rows = "".join(f'<div class="exp rv"><span class="n">0{i+1}</span><h3>{t}</h3><div><p style="font-weight:600;color:var(--ink)">{s}</p><p>{d}</p></div><a class="btn ghost" href="{h}">{c} <span class="arr">&rarr;</span></a></div>' for i, (t, s, d, c, h) in enumerate(items))
    body = f"""
<section class="phero cine"><img src="assets/img/alps.jpg" alt="Alpendal met bos en besneeuwde bergtoppen" decoding="async"><div class="wrap"><span class="eyebrow">Voorwaarts live events</span>
  <h1 style="margin-top:22px">Verandering vraagt <em class="s">voelen &amp; beleven.</em></h1>
  <p class="lead" style="color:#D5E0DA">Inspirerende sessies, congressen en outdoor-ervaringen met maximale impact. Ontwikkeling is niet uit een boekje te leren: dat moet je ook voelen en doormaken.</p>
</div></section>
<section><div class="wrap">{rows}</div></section>
<section class="paper"><div class="wrap split">
  {photo("together", "Groep zit arm in arm en kijkt uit over de bergen", "tall")}
  <div class="rv d1">{ibox("mountain")}<span class="eyebrow">Waarom events</span><h2 style="margin:18px 0 24px">Voelen. Doormaken. Dan beklijft het.</h2><p class="lead">Daarom verweven we in onze trajecten altijd ervaringsgerichte elementen en interventies. Daarnaast organiseren we events die voor een breed publiek toegankelijk zijn: inspiratietochten door de Alpen, congressen voor collega-adviseurs en interactieve workshops rondom missie en business.</p>
  <div class="row-btns"><a class="btn solid" href="contact.html?onderwerp=event">Vraag een event aan <span class="arr">&rarr;</span></a></div></div>
</div></section>
"""
    return page("events.html", "Events | Voorwaarts", "Voorwaarts Experience, Adviseur in 1 dag en workshops voor NGO's, kerken, non-profit en overheid.", body)


def over_ons():
    sectors = ["Business design &amp; concept: non-profit", "Marketing &amp; organisatieontwikkeling: doe-het-zelfbranche",
               "Managen: begeleiding transitiefase", "Marketing, advertising, branding: recruitment",
               "Businessmodel: telematica", "Management &amp; leiderschap: bouw",
               "Adbudget-management &amp; marketingstrategie", "Merkstrategie: new market entry", "&hellip; en vele anderen"]
    chips = "".join(f"<span>{s}</span>" for s in sectors)
    body = f"""
<section class="phero lattice"><div class="wrap"><div class="bar"></div><span class="eyebrow">Over ons</span>
  <h1 style="margin-top:22px">Onze droom? <em class="s">Gezonde groei</em> voor mens &amp; organisatie.</h1>
  <p class="lead">Op het snijvlak van strategie, mens en organisatie zorgen we met onze ontwikkeltrajecten voor maximale impact.</p>
</div></section>
<section style="padding-bottom:0"><div class="wrap">{photo("team", "Een team werkt samen aan een gedeelde tafel", "wide", "", "Persoonlijk en dichtbij")}</div></section>
<section><div class="wrap"><div class="grid3">
  <div class="pillar rv">{ibox("award")}<h3>Meesterschap</h3><p>We investeren intensief in kennis en kunde: in onze methodieken, onze publicaties en onszelf.</p></div>
  <div class="pillar rv d1">{ibox("balance")}<h3>Beheersbaar</h3><p>We werken in een gezonde balans, in een tempo dat je organisatie naast de dagelijkse business aankan.</p></div>
  <div class="pillar rv d2">{ibox("hand")}<h3>Persoonlijk</h3><p>We maken het persoonlijk en werken van dichtbij. Kom gerust eens langs in Hardinxveld-Giessendam.</p></div>
</div></div></section>
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Leiderschap</span><h2>Ruben Eisinga leidt Voorwaarts.</h2></div>
  <p class="lead">Voorwaarts gaat verder onder nieuw leiderschap, met de methodiek die in de praktijk is bewezen.</p></div>
  <div class="leader rv">
    <div class="avatar" aria-hidden="true">RE</div>
    <div><h3>Ruben Eisinga</h3><div class="role">Leidt Voorwaarts</div>
      <p class="lead" style="max-width:none">Ruben neemt het stokje over en leidt Voorwaarts. Hij bouwt voort op de Groeipiramide{C} en helpt ambitieuze ondernemers gezond te groeien: zonder hun identiteit, hun mensen of hun focus kwijt te raken.</p>
      <div class="row-btns" style="margin-top:26px"><a class="btn solid" href="contact.html">Maak kennis met Ruben <span class="arr">&rarr;</span></a></div></div>
  </div>
  <div class="grid2" style="margin-top:20px">
    <div class="person rv"><div class="avatar sm" aria-hidden="true">TV</div><div><h4>Teus Visser</h4><p class="muted" style="font-size:15px">Medeoprichter van Voorwaarts en de Groeipiramide{C}</p></div></div>
    <div class="person rv d1"><div class="avatar sm" aria-hidden="true">DdK</div><div><h4>Dick de Krijger</h4><p class="muted" style="font-size:15px">Medeoprichter van Voorwaarts en de Groeipiramide{C}</p></div></div>
  </div>
</div></section>
<section><div class="wrap grid2">
  <div class="rv"><span class="eyebrow">Historie &amp; visie</span><h2 style="margin-top:18px">E&eacute;n blik is nooit genoeg.</h2></div>
  <div class="rv d1"><p class="lead">Met elk meer dan vijftien jaar ervaring en een keur aan opleidingen per vakgebied is het team goed onderlegd. Maar zeker zo belangrijk: we hebben in de praktijk ervaren dat een eendimensionale kijk vanuit strategie, mens of organisatie vaak tekortschiet.</p>
  <p class="lead">Wij geloven dat gezonde groei en impact ontstaan als ondernemers bereid zijn om vanuit principes te werken aan competentieontwikkeling. Het is onze missie om die groep met top-of-class adviestrajecten, unieke methodieken en verrassende interventies verder te helpen.</p>
  <p class="lead">Real-life proof: we hebben zelf ondernemingen opgebouwd en twee boeken uitgebracht, Gezond Groeien en Groeipiramide.</p></div>
</div></section>
<section class="paper"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Referenties</span><h2>Een greep uit de cases.</h2></div>
  <p class="lead">Van non-profit tot bouw, van recruitment tot telematica: het model werkt in elke branche, omdat groeipijn dat ook doet.</p></div>
  <div class="chips rv">{chips}</div>
</div></section>
{cta()}
"""
    return page("over-ons.html", "Over ons | Voorwaarts", "Voorwaarts staat onder leiding van Ruben Eisinga. Onze droom: gezonde groei voor mens en organisatie.", body)


def contact():
    body = f"""
<section class="phero lattice"><div class="wrap grid2" style="align-items:start">
  <div><div class="bar"></div><span class="eyebrow">Contact</span><h1 style="margin-top:22px">Op zoek naar je <em class="s">groeipijn?</em></h1>
    <p class="lead">Elk traject begint met een bedrijfsscan. Met de Groeipiramide{C} brengen we in kaart wat de echte groeipijn is, welke bouwsteen de grootste groeifijn kan opleveren en hoe een verbetertraject er praktisch uitziet.</p>
    <div style="margin-top:36px;display:grid;gap:18px">
      <p style="display:flex;gap:16px;align-items:center">{ibox("mail")}<span><span class="eyebrow">E-mail</span><br><a href="mailto:{EMAIL}" style="font-size:20px;font-weight:600">{EMAIL}</a></span></p>
      <p style="display:flex;gap:16px;align-items:center">{ibox("phone")}<span><span class="eyebrow">Telefoon</span><br><a href="{PHONE_LINK}" style="font-size:20px;font-weight:600">{PHONE}</a></span></p>
      <p style="display:flex;gap:16px;align-items:center">{ibox("map")}<span><span class="eyebrow">Kom langs</span><br>{ADDRESS}</span></p>
    </div>
    <div class="row-btns"><a class="btn ghost" href="{CALENDLY}">Boek direct een strategiesessie <span class="arr">&rarr;</span></a></div></div>
  <form id="contact-form" class="form rv" data-to="{EMAIL}" data-subject="Aanvraag via voorwaarts.org">
    <div class="two"><label>Naam<input name="name" required autocomplete="name"></label><label>Bedrijf<input name="company" required autocomplete="organization"></label></div>
    <div class="two"><label>Functie<input name="role" autocomplete="organization-title"></label>
    <label>Ik heb interesse in<select name="topic"><option value="scan">Een bedrijfsscan</option><option value="voorstel">Een voorstel voor een traject</option><option>Strategie</option><option>Organisatie</option><option>Mens</option><option value="event">Events</option><option value="certificeren">Certificeren als adviseur</option><option value="boek">Het boek Groeipiramide</option></select></label></div>
    <label>Tegen welke groeipijn loop je aan?<textarea name="message" rows="6" placeholder="Vertel kort wat je ziet in je organisatie."></textarea></label>
    <button class="btn solid" type="submit" style="justify-self:start">Verstuur <span class="arr">&rarr;</span></button>
  </form>
</div></section>
"""
    return page("contact.html", "Contact | Voorwaarts", "Plan een bedrijfsscan met Voorwaarts.", body)


def tools():
    nb = {
        "lenses": [{"key": k, "name": LENSES[k]["name"], "cls": LENSES[k]["cls"], "q": LENSES[k]["q"],
                    "blocks": [{"name": n, "desc": d, "subs": s, "questions": QUESTIONS[n]} for n, d, s, _, _ in BLOCKS[k]]}
                   for k in ["people", "strategy", "org"]],
        "pains": PAINS, "engagements": ENGAGEMENTS, "storeKey": "vw", "t": T_NL,
        "icons": {k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg>' for k in ["people", "strategy", "org"]},
    }
    data = json.dumps(unescape_all(nb), ensure_ascii=False).replace("</", "<\\/")
    starts = "".join(
        f'<label class="opt"><input type="radio" name="start" value="{k}"><span><b>{v["title"]}</b><small>{v["desc"]}</small></span></label>'
        for k, v in ENGAGEMENTS.items())
    body = f"""
<section class="phero lattice"><div class="wrap split">
  <div><div class="bar"></div><span class="eyebrow">Online tools</span><h1 style="margin-top:22px">Zet de Groeipiramide <em class="s">aan het werk.</em></h1>
  <p class="lead">Drie gratis tools op basis van de Groeipiramide{C}. Vind je focus, maak je projectkaart en stel een traject samen, in een paar minuten en gewoon in je browser. Er wordt niets verstuurd, tenzij je dat zelf kiest.</p></div>
  {photo("apex", "Glazen toren die smal toeloopt naar &eacute;&eacute;n punt tegen een witte lucht", "std")}
</div></section>

<section class="tools-shell"><div class="wrap">
  <div class="tool-tabs" role="tablist">
    <button class="tool-tab" role="tab" data-for="scan" type="button">{ibox("search")}<span><b>Groeiscan</b><small>Vind je focusbouwsteen</small></span></button>
    <button class="tool-tab" role="tab" data-for="map" type="button">{ibox("map")}<span><b>Projectkaart</b><small>Zet je traject op &eacute;&eacute;n kaart</small></span></button>
    <button class="tool-tab" role="tab" data-for="configure" type="button">{ibox("layers")}<span><b>Trajectconfigurator</b><small>Stel je traject samen</small></span></button>
  </div>

  <div class="tool-pane" id="scan" role="tabpanel">
    <div class="pane-head"><div><span class="eyebrow">Tool 1 &middot; Groeiscan</span><h2 style="margin-top:14px">Waar zit de pijn?</h2></div>
    <p class="lead" style="font-size:18px">Beoordeel 18 stellingen over je bedrijf. Wees eerlijk: de scan is zo goed als je antwoorden. Je antwoorden blijven in deze browser.</p></div>
    <ol class="scan-steps"><li>Mens</li><li>Strategie</li><li>Organisatie</li><li>Uitslag</li></ol>
    <div class="scan-progress"><i></i></div>
    <div class="scan-body"></div>
  </div>

  <div class="tool-pane" id="map" role="tabpanel" hidden>
    <div class="pane-head"><div><span class="eyebrow">Tool 2 &middot; Projectkaart{C}</span><h2 style="margin-top:14px">Je traject op &eacute;&eacute;n kaart.</h2></div>
    <p class="lead" style="font-size:18px">Kies een groeipijn en &eacute;&eacute;n focusbouwsteen. Voeg maximaal drie blokkers en drie versnellers uit de andere bouwstenen toe. De kaart groeit mee.</p></div>
    <div class="builder">
      <form id="map-form" class="form" onsubmit="return false">
        <label>Naam project of bedrijf<input name="name" placeholder="bijv. Bakkerij Jansen &mdash; strategie 2027" autocomplete="off"></label>
        <div class="two"><label>Groeipijn<select name="pain"></select></label><label>Focusbouwsteen<select name="focus"></select></label></div>
        <label>Blokkers <span class="hint">&mdash; wat houdt het project tegen? (max. 3)</span></label><div class="chips-sel" data-chips="blockers"></div>
        <label>Versnellers <span class="hint">&mdash; wat kan het versnellen? (max. 3)</span></label><div class="chips-sel" data-chips="accelerators"></div>
        <label>Groeifijn <span class="hint">&mdash; leeg laten voor de standaard groeifijn</span><input name="gain" placeholder="bijv. Een heldere koers voor drie jaar die iedereen kan uitleggen" autocomplete="off"></label>
        <label>Doorlooptijd: <span class="weeks-out"></span><input type="range" name="weeks" min="8" max="52" step="2"></label>
        <div class="row-btns" style="margin-top:6px"><button class="btn ghost" type="button" data-act="map-copy">Kopieer als tekst</button><button class="btn ghost" type="button" data-act="map-print">Print</button><button class="btn ghost" type="button" data-act="map-reset">Leegmaken</button></div>
      </form>
      <div id="map-out" aria-live="polite"></div>
    </div>
  </div>

  <div class="tool-pane" id="configure" role="tabpanel" hidden>
    <div class="pane-head"><div><span class="eyebrow">Tool 3 &middot; Trajectconfigurator</span><h2 style="margin-top:14px">Stel je traject samen.</h2></div>
    <p class="lead" style="font-size:18px">Kies een startpunt en de omvang van je organisatie, en voeg toe wat je nodig hebt. Je ziet direct een indicatief traject met fases en doorlooptijd.</p></div>
    <div class="builder">
      <form id="cfg-form" class="form" onsubmit="return false">
        <fieldset><legend>Waar wil je beginnen?</legend><div class="optgrid">{starts}</div></fieldset>
        <fieldset><legend>Omvang van je organisatie</legend><div class="optgrid" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <label class="opt"><input type="radio" name="size" value="small"><span><b>&lt; 50</b><small>medewerkers</small></span></label>
          <label class="opt"><input type="radio" name="size" value="mid"><span><b>50&ndash;250</b><small>medewerkers</small></span></label>
          <label class="opt"><input type="radio" name="size" value="large"><span><b>250+</b><small>medewerkers</small></span></label></div></fieldset>
        <fieldset><legend>Aanvullingen</legend><div class="optgrid">
          <label class="opt"><input type="checkbox" name="lead"><span><b>MT-sessies</b><small>Maandelijks sturen met het managementteam</small></span></label>
          <label class="opt"><input type="checkbox" name="exp"><span><b>Voorwaarts Experience</b><small>Kick-off of versneller op locatie</small></span></label>
          <label class="opt"><input type="checkbox" name="academy"><span><b>Academy-traject</b><small>Masterclasses voor leidinggevenden</small></span></label></div></fieldset>
      </form>
      <div id="cfg-out" aria-live="polite"></div>
    </div>
  </div>
</div></section>
<template id="pyr-template">{pyr()}</template>
<script>window.NB = {data}; Object.assign(window.NB.t, {T_NL_JS});</script>
<script src="assets/tools.js" defer></script>
"""
    return page("tools.html", "Online tools | Voorwaarts",
                "Gratis tools op basis van de Groeipiramide©: groeiscan, projectkaart en trajectconfigurator.", body)


def blog():
    f = POSTS[0]
    body = f"""
<section class="phero lattice"><div class="wrap"><div class="bar"></div><span class="eyebrow">Blog</span>
  <h1 style="margin-top:22px">Deepdives op methodiek, <em class="s">cases en events.</em></h1>
  <p class="lead">Lees hier deepdives op methodiek, ervaringen van ondernemers en informatie over events. Allemaal vanuit de Groeipiramide{C}.</p>
</div></section>
<section><div class="wrap">
  <a class="blog-feat rv" href="blog-{f['slug']}.html"><figure class="photo"><img src="{f['cover']}" alt="" decoding="async"></figure>
    <div>{meta_line(f)}<h2>{html.escape(f['title'])}</h2><p class="lead">{html.escape(f['summary'])}</p><div class="row-btns"><span class="btn solid">Lees verder <span class="arr">&rarr;</span></span></div></div></a>
  <div class="blog-grid">{"".join(post_card(p, i) for i, p in enumerate(POSTS[1:]))}</div>
</div></section>
{cta()}
"""
    return page("blog.html", "Blog | Voorwaarts", "Deepdives op methodiek, cases, interviews en events van Voorwaarts.", body)


def post_page(i, p):
    more = [q for q in POSTS if q is not p][:3] if i == 0 else (POSTS[i + 1:] + POSTS[:i])[:3]
    body = f"""
<article>
<header class="art-hero"><div class="wrap"><a href="blog.html" class="eyebrow" style="text-decoration:none">Blog</a>
  <h1>{html.escape(p['title'])}</h1>{meta_line(p)}</div></header>
<div class="art-cover"><img src="{p['cover']}" alt="" decoding="async"></div>
<div class="prose">
{render_blocks(p['blocks'])}
</div>
<div class="art-end">{meta_line(p)}<a class="btn ghost" href="blog.html">&larr; Alle blogs</a></div>
</article>
<section class="paper" style="margin-top:80px"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Verder lezen</span><h2>Meer uit de blog.</h2></div><span></span></div>
  <div class="blog-grid">{"".join(post_card(q, k) for k, q in enumerate(more))}</div>
</div></section>
{cta()}
"""
    desc = p["summary"][:155].rsplit(" ", 1)[0] + "…" if len(p["summary"]) > 155 else p["summary"]
    return page(f"blog-{p['slug']}.html", f"{html.unescape(p['title'])} | Voorwaarts", html.escape(desc), body)


SHARED_IMG = ["summit", "alps", "strategy", "organization", "people", "boardroom", "planning", "writing", "team", "together", "apex"]


def main():
    (OUT / "assets" / "img").mkdir(parents=True, exist_ok=True)
    for f in ["style.css", "site.js", "tools.js"]:
        shutil.copy(SRC_ASSETS / f, OUT / "assets" / f)
    for n in SHARED_IMG:
        shutil.copy(SRC_ASSETS / "img" / f"{n}.jpg", OUT / "assets" / "img" / f"{n}.jpg")
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    pages = {
        "index.html": home(), "groeipiramide.html": groeipiramide(), "strategie.html": strategie(),
        "organisatie.html": organisatie(), "mens.html": mens(), "methodiek.html": methodiek(),
        "groeiproces.html": groeiproces(), "groeiprincipes.html": groeiprincipes(), "tools.html": tools(),
        "events.html": events(), "over-ons.html": over_ons(), "contact.html": contact(), "blog.html": blog(),
    }
    for i, p in enumerate(POSTS):
        pages[f"blog-{p['slug']}.html"] = post_page(i, p)
    for name, html in pages.items():
        (OUT / name).write_text(html, encoding="utf-8")
    print(f"{len(pages)} pagina's geschreven naar {OUT}")


if __name__ == "__main__":
    main()
