# Musik und Bibel

Werkverzeichnis biblischer Stoffe in der Musik.

**Autor:** Prof. Dr. Werner Berg (Bochum)

Rund 9100 Werke, vor allem Oratorien, Passionen, Kantaten und Opern des 17. und 18. Jahrhunderts,
erschlossen nach Bibelstellen, biblischen Personen und Themen.

## Rechte

© Werner Berg. Alle Rechte vorbehalten.

Die Daten sind nur zur Ansicht freigegeben. Ohne ausdrückliche Zustimmung des Autors dürfen sie
weder vervielfältigt noch weitergegeben oder an anderer Stelle veröffentlicht werden.

## Aufbau

- `data/musik_und_bibel.csv`: die Daten (UTF-8, eine Zeile pro Werk)
- `scripts/export_citavi_csv.py`: Export aus dem Citavi-5-Projekt, Aufruf `python3 scripts/export_citavi_csv.py <datei.ctv5> data/musik_und_bibel.csv`
- `scripts/build_web.py`: erzeugt aus der CSV die Seite in `docs/`: `daten.js` für die Suche, eine Seite pro Werk
  (`werk/`), pro biblischem Buch (`buch/`) und pro Komponist mit mindestens zwei Werken (`komponist/`), die Übersichten
  `buecher.html` und `komponisten.html` sowie `sitemap.xml`. Aufruf `python3 scripts/build_web.py`.
  Oben im Skript: `SITE_URL` (Domain) und `INDEXIEREN` (Suchmaschinen erlauben, derzeit aus).
- `docs/`: statische Suchseite (GitHub Pages, Quelle: Branch `main`, Ordner `/docs`)
