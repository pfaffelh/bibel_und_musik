# Musik und Bibel

Werkverzeichnis biblischer Stoffe in der Musik.

**Autor:** Prof. Dr. Werner Berg (Bochum)

Rund 9100 Werke, vor allem Oratorien, Passionen, Kantaten und Opern des 17. und 18. Jahrhunderts,
erschlossen nach Bibelstellen, biblischen Personen und Themen.

## Rechte

© Werner Berg. Die Daten stehen unter der Lizenz
[Creative Commons Namensnennung 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.de),
siehe `LICENSE`. Nutzung frei bei Nennung von Werner Berg als Urheber.

Zitiervorschlag: Berg, Werner: Musik und Bibel. Werkverzeichnis biblischer Stoffe in der Musik.
https://musikundbibel.de (Lizenz: CC BY 4.0)

Webseite: https://musikundbibel.de

## Aufbau

- `data/musik_und_bibel.csv`: die Daten (UTF-8, eine Zeile pro Werk)
- `scripts/export_citavi_csv.py`: Export aus dem Citavi-5-Projekt, Aufruf `python3 scripts/export_citavi_csv.py <datei.ctv5> data/musik_und_bibel.csv`
- `scripts/build_web.py`: erzeugt aus der CSV die Seite in `docs/`: `daten.js` für die Suche, eine Seite pro Werk
  (`werk/`), pro biblischem Buch (`buch/`) und pro Komponist mit mindestens zwei Werken (`komponist/`), die Übersichten
  `buecher.html` und `komponisten.html` sowie `sitemap.xml`. Aufruf `python3 scripts/build_web.py`.
  Oben im Skript: `SITE_URL` (Domain) und `INDEXIEREN` (Suchmaschinen erlauben).
- `docs/`: die fertige Webseite (GitHub Pages, Quelle: Branch `main`, Ordner `/docs`, Domain in `docs/CNAME`)
