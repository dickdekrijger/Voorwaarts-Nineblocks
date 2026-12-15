# CLAUDE.md — Voorwaarts (NL) en NineBlock Consulting (VS)

## Werkwijze (afspraken Just.Lead.)
- Voer taken zelfstandig uit: onderzoeken, bouwen, testen, committen, pushen en zelf een pull request openen.
- Vraag alleen bij echte twijfel: meerdere uitleggen waarbij de keuze uitmaakt, allow-lists/budgetten/MCC,
  iets onomkeerbaars (verwijderen, live zetten, iets naar klanten sturen) of iets dat geld kost.
- Kleine onduidelijkheid: kies het meest logische, ga door en meld de keuze achteraf.
- Altijd een eigen branch en pull request, nooit direct op `main`.
- Geen geheimen in code, logs, commits of pull requests.
- Geen echte klantgegevens in tests of voorbeelden; gebruik verzonnen data.
- Uitleg en pull requests in gewone Nederlandse taal. De site zelf is Engelstalig (Amerikaans Engels).

## Over dit project
Deze repo bevat twee sites in dezelfde stijl, met gedeelde CSS, JS, iconen en tools:

| Site | Taal | Bouwscript | Uitvoer | Merk & model | Leiding |
|---|---|---|---|---|---|
| Voorwaarts | Nederlands | `tools/build_nl.py` | `voorwaarts/` | Voorwaarts, Groeipiramide©, Groeiproces©, Groeiprincipes© | **Ruben Eisinga** |
| NineBlock Consulting | Amerikaans Engels | `tools/build.py` | `public/` | NineBlock Consulting™, NineBlocks™ | Ewout van Oosten |

- **Voorwaarts:** géén NineBlocks-namen gebruiken. Bouwstenen 2025: Business strategie, Merkstrategie, Innovatie ·
  Managen, Processen, Middelen · Leiderschap, Samenwerken, Inspiratie. Begrippen: groeipijn → groeifijn, projectkaart,
  blokkers/versnellers, Zoom in / Zoom out / Voorwaarts. Contactgegevens zijn die van voorwaarts.org.

### NineBlock Consulting (VS)
- **Klant/merk:** NineBlock Consulting™, de Amerikaanse tak van Voorwaarts (voorwaarts.org).
  Leiding VS: **Ewout van Oosten**.
- **Model:** NineBlocks™ = de Engelse naam van de Groeipiramide© van Voorwaarts.
  Noem in de footer dat het model daarop gebaseerd is.
- **Namen bouwstenen (versie 2025):**
  Strategy: Business Strategy, Brand Strategy, Innovation ·
  Organization: Management, Processes, Resources ·
  People: Leadership, Collaboration, Inspiration.
- **Vaste begrippen:** growing pains → growth gains (groeipijn → groeifijn), Project Map (projectkaart),
  blockers/accelerators (blokkers/versnellers), Zoom in / Zoom out / Forward, Growth Process, Growth Principles.
- **Kleuren per lens:** People `#9A5CA0`, Strategy `#2F6FD6`, Organization `#E08A2C`; basis crème `#F7F3EC`, inkt `#10251F`.

## Structuur
- Gedeelde bestanden staan in `public/assets/` (style.css, site.js, tools.js, foto's). `build_nl.py` kopieert ze naar
  `voorwaarts/assets/`. **Pas gedeelde CSS/JS dus aan in `public/assets/` en draai daarna beide bouwscripts.**
- `tools.js` is tweetalig: Engelse teksten in `T`, de Nederlandse versie komt uit `T_NL` in `build_nl.py`.
- `tools/build.py` — alle teksten en de paginasjablonen. **Pas teksten hier aan**, niet in `public/*.html`.
- `public/` — gegenereerde statische site (HTML, `assets/style.css`, `assets/site.js`, foto's in `assets/img/`). Wordt gecommit.
- Online tools: `tools.html` + `public/assets/tools.js`; data (vragen, groeipijnen, trajectvormen) in `tools/build.py`.
- **Piramide:** altijd in de opbouw van de originele plaat (Canva, pitchdeck 2025 p. 15): Mens boven (Inspiratie boven,
  Samenwerken linksonder, Leiderschap rechtsonder), Strategie linksonder (Merkstrategie, Business strategie, Innovatie),
  Organisatie rechtsonder (Managen, Processen, Middelen), naam werkgebied in de middendriehoek, principes in het hart.
  Voorwaarts toont op home en Groeipiramide-pagina de originele plaat zelf (`voorwaarts/assets/img/groeipiramide.jpg`).
- **Blog (Voorwaarts):** berichten in `tools/data/blog_nl.json` (blokken: h, p, q, ul/ol, img, video), media in
  `voorwaarts/assets/blog/`. Pagina's: `blog.html` en `blog-<slug>.html`. **Geen publicatiedata tonen.**
- Iconen zijn eigen inline SVG-lijniconen (`ICONS` in `tools/build.py`); merkelementen: drie lens-driehoekjes voor labels, driehoekspatroon in hero's, driehoek-watermerk in donkere vlakken.

## Bouwen en testen
```bash
python3 tools/build.py && python3 tools/build_nl.py   # genereert public/ en voorwaarts/
cd voorwaarts && python3 -m http.server 8766          # Voorwaarts op http://localhost:8766
cd public && python3 -m http.server 8765              # NineBlocks op http://localhost:8765
```
Controleer na elke wijziging met Playwright op 1440 px en 390 px breed: geen console-fouten en geen
horizontale scroll (`document.documentElement.scrollWidth` gelijk aan de viewportbreedte).

## Waar het draait
Nog niet live. Hosting (bijv. Cloudflare Pages) en domein kiest een mens; live zetten gebeurt nooit zonder akkoord.
