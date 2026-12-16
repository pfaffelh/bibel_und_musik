# Notizen für Claude: Musik und Bibel

Statische Suchseite für die Citavi-Datenbank „Musik und Bibel“ von Prof. Dr. Werner Berg (Bochum):
etwa 9100 Werke mit biblischen Stoffen, vor allem Oratorien, Passionen, Kantaten und Opern.

## Rechte

- Werner Berg ist **alleiniger Autor**. Die Daten stehen unter **CC BY 4.0** (Entscheidung Dezember 2026,
  wie bei Forschungsdaten üblich). Vermerk: „© Werner Berg. Lizenz: CC BY 4.0.“, Volltext in `LICENSE`.
- Die CSV wird auf der Seite zum Download angeboten; das Repo darf öffentlich sein.

## Hosting

- Repo: https://github.com/pfaffelh/bibel_und_musik
- Ziel: https://musikundbibel.de über GitHub Pages (Branch `main`, Ordner `/docs`, `docs/CNAME`),
  Domain bei INWX wie bei hybridcal (A-Records auf 185.199.108–111.153).
- Netlify (https://bibelundmusik.netlify.app/) wurde bis Dezember 2026 genutzt; `netlify.toml` ist entfernt.
- Impressum und Datenschutz erzeugt `build_web.py` (`BETREIBER`, `HOSTER`).
- `docs/googledf6e9127de3bf9da.html` ist die Bestätigung für die Google Search Console (URL-Präfix-Property). Nicht löschen.

## Aufbau und Ablauf

- `data/musik_und_bibel.csv`: Export aus Citavi (UTF-8 mit BOM). Spalten siehe README bzw. Exportskript.
- `scripts/export_citavi_csv.py <datei.ctv5> data/musik_und_bibel.csv`: liest das Citavi-5-SQLite nur lesend.
  Die Citavi-Datei liegt **nicht** im Repo, sondern in `~/bwSyncShare/Bibel und Musik/musik und  bibel 140216 (Kopie)/`
  (zwei Leerzeichen im Ordnernamen).
- `scripts/build_web.py` (im Repo-Hauptordner ausführen) erzeugt alles in `docs/` außer `index.html` und `stil.css`:
  `daten.js` (`window.META`, `window.DATEN`), Werk-/Buch-/Komponistenseiten, Übersichten, Impressum, Datenschutz,
  `sitemap.xml`, `robots.txt`, `CNAME` und eine Kopie der CSV. Schalter oben im Skript (`DOMAIN`, `INDEXIEREN`, `HOSTER`).
  Pro Eintrag zusätzlich: `b` = biblische Bücher (aus `Bibelstellen`), `g` = Gattungskategorien
  (Regex auf `Gattung_Besetzung`), `j` = erstes Jahr in `Urauffuehrung`, `id` = erste 8 Zeichen der Citavi-GUID.
- `docs/index.html`: eine Datei, kein Framework, keine externen Ressourcen. Funktioniert auch per `file://`.
  Suche über alle Felder (akzent- und groß/klein-unabhängig, alle Wörter müssen vorkommen), Filter Buch/Gattung/
  Jahrhundert, Sortierung, Zustand im URL-Hash (`q`, `b`, `g`, `c`, `s`), 50 Treffer pro Seite.
- Testen: `google-chrome --headless=new --screenshot=... --window-size=1000,1400 "file://.../docs/index.html#q=Isaak"`
  bzw. `--dump-dom` und nach `id="count"` greifen.

## Bekannte Datenprobleme

- Ein Buchkürzel „2 Am“ passt zu keinem biblischen Buch (landet unter „Sonstige“).
- Wenige Jahre im 11.–13. Jh. sind vermutlich Fehlinterpretationen von `Urauffuehrung`.
- Etwa 1780 Einträge passen in keine Gattungskategorie.
- Schlagwörter uneinheitlich („Judit“/„Jdt“), kaputte Umlaute („èbertr.“), unsaubere Bibelstellen in `Schlagwoerter`.

## Weitere Notizen

Projekthintergrund, Ansprechpartner, Fragen an Werner Berg und offene Schritte:
`~/bwSyncShare/Bibel und Musik/NOTIZEN.md`
