# Websites Voorwaarts (NL) en NineBlock Consulting™ (VS)

Twee sites in dezelfde nieuwe stijl:
- **`voorwaarts/`** — nieuwe Nederlandse site van Voorwaarts, onder leiding van Ruben Eisinga. Bouwen: `python3 tools/build_nl.py`.
- **`public/`** — Engelstalige site van NineBlock Consulting™ (VS), onder leiding van Ewout van Oosten. Bouwen: `python3 tools/build.py`.

## Voorwaarts: nog in te vullen vóór livegang
- [ ] **Ruben Eisinga**: foto, functietitel en korte bio (nu initialen en een algemene tekst). Klopt "neemt het stokje over"?
- [ ] **Teus en Dick**: staan als medeoprichters; checken of dat zo vermeld moet worden.
- [x] **Blog**: alle 20 berichten van voorwaarts.org/blog overgenomen (tekst, afbeeldingen, video's), zonder publicatiedata.
- [ ] **Blog nalopen**: oude contactverwijzingen in berichten (o.a. dick@ en marco@voorwaarts.org, events met een datum in de tekst)
      staan er letterlijk in zoals op de oude site. Beslissen of Ruben ze wil bijwerken.
- [ ] **Referentielogo's**: klantlogo's zijn niet overgezet; nu sectoren uit de pitchdeck.
- [ ] **Boek en poster**: de knoppen openen een mail naar info@voorwaarts.org (was een mail naar Dick).
- [ ] **Contactformulier**: opent het mailprogramma; koppelen aan formulierdienst of CRM.
- [ ] **Overzetten van Wix**: oude URL's doorverwijzen naar de nieuwe pagina's: `/strategie` → `strategie.html` enz.,
      en `/post/<oude-slug>` → `blog-<slug>.html` (koppeling staat per bericht als `wix_slug` in `tools/data/blog_nl.json`).

# NineBlock Consulting™ — website (US)

Nieuwe Engelstalige website voor de Amerikaanse tak van Voorwaarts, onder de naam **NineBlock Consulting™**,
met het model **NineBlocks™** (de Groeipiramide©).

Bouwen: `python3 tools/build.py` → statische site in `public/`. Zie `CLAUDE.md` voor details.

## Nog in te vullen vóór livegang
- [ ] **E-mailadres en domein**: nu tijdelijk `hello@nineblockconsulting.com` (`CONTACT_EMAIL` in `tools/build.py`).
- [ ] **Contactformulier**: opent nu het mailprogramma van de bezoeker (mailto). Koppelen aan een formulierdienst of CRM.
- [ ] **Ewout van Oosten**: foto, functietitel en korte bio (nu een algemene tekst en initialen).
- [ ] **Adres/telefoon VS**: het Nederlandse adres is bewust weggelaten.
- [ ] **Boek/download**: de NL-site biedt het boek aan; er is nog geen Engelse versie, dus de site verwijst naar de scan.
- [ ] **Referenties**: klantlogo's van de NL-site zijn niet overgenomen; alleen sectoren uit de pitchdeck.
- [ ] **Merkrecht**: ™ gebruikt; ® pas na registratie.
- [ ] Juridisch: privacy statement en cookiebeleid (VS).

## Online tools (`tools.html`)
Drie tools die volledig in de browser draaien; er wordt niets verstuurd of opgeslagen buiten de browser van de bezoeker.
- **Growth Scan**: 18 stellingen (2 per bouwsteen, schaal 1-5). Score per blok 0-100. Het laagste blok is het focusblok.
  De groeipijn volgt uit het model: de sterkste lens valt af, de twee zwakste lenzen bepalen het resultaatgebied
  (Strategy+People = Fierce competition → Distinctiveness; People+Organization = Diluted identity → Stronger identity;
  Strategy+Organization = Chaos → Sharp focus). Indicatief, geen diagnose.
- **Project Map Builder**: projectkaart met groeipijn, focusblok, max. 3 blokkers en 3 versnellers, groeiwinst en doorlooptijd.
- **Engagement Configurator**: vier trajectvormen met indicatieve fases en weken, zonder prijzen.
Vragen, trajectvormen en weken staan in `QUESTIONS`, `PAINS` en `ENGAGEMENTS` in `tools/build.py`; de logica in `public/assets/tools.js`.
**Laat de vragen en doorlooptijden nog checken door Ewout/Teus/Dick** — ze zijn door mij opgesteld op basis van het model.

## Foto's
Alle foto's komen van Unsplash (Unsplash-licentie: gratis te gebruiken, ook commercieel, naamsvermelding niet verplicht).
Ze staan lokaal in `public/assets/img/` (1600 px breed). Bron per bestand:

| Bestand | Unsplash-foto |
|---|---|
| summit.jpg | photo-1506905925346-21bda4d32df4 |
| alps.jpg | photo-1464822759023-fed622ff2c3b |
| strategy.jpg | photo-1486406146926-c627a92ad1ab |
| organization.jpg | photo-1552664730-d307ca884978 |
| people.jpg | photo-1515169067868-5387ec356754 |
| boardroom.jpg | photo-1517048676732-d65bc937f952 |
| planning.jpg | photo-1454165804606-c3d57bc86b40 |
| writing.jpg | photo-1434030216411-0b793f4b4173 |
| team.jpg | photo-1521737604893-d14cc237f11d |
| together.jpg | photo-1529156069898-49953e39b3ac |
| skyline.jpg | photo-1477959858617-67f85cf4f1df |
| apex.jpg | photo-1496307653780-42ee777d4833 |
| voorwaarts/…/groeipiramide.jpg | Canva: Pitchdeck Voorwaarts 2025 (DAGzrgUkEes), pagina 15 — originele modelplaat |
| voorwaarts/…/veld.jpg | photo-1500382017468-9049fed747ef |
| voorwaarts/…/weg.jpg | photo-1470071459604-3b5ec3a7fe05 |

URL: `https://images.unsplash.com/<id>`. Vervang ze later bij voorkeur door eigen beeld (Ewout, echte sessies).
