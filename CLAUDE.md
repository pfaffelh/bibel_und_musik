# Notizen für Claude: Musik und Bibel

Statische Suchseite für die Citavi-Datenbank „Musik und Bibel“ von Prof. Dr. Werner Berg (Bochum):
etwa 9100 Werke mit biblischen Stoffen, vor allem Oratorien, Passionen, Kantaten und Opern.

## Rechte (wichtig)

- Werner Berg ist **alleiniger Autor**. Vermerk überall: „© Werner Berg. Alle Rechte vorbehalten.“
- Zustimmung (mündlich, 2026-11-02): Peter darf eine Webseite machen, **damit ein Kollege von Berg sie ansehen kann**.
  Eine allgemeine Veröffentlichung oder offene Lizenz ist damit **nicht** freigegeben.
- Daraus folgt: kein CSV-Download auf der Seite, keine Lizenzdatei für die Daten, Suchmaschinen ausgesperrt,
  GitHub-Repo bleibt **privat**. Änderungen daran nur nach ausdrücklicher Rücksprache mit Peter.

## Hosting

- Repo: https://github.com/pfaffelh/bibel_und_musik (privat)
- Seite: https://bibelundmusik.netlify.app/ (Netlify, an das Repo gekoppelt; jeder Push auf `main` veröffentlicht neu)
- `netlify.toml`: veröffentlicht `docs/`, kein Build, Header `X-Robots-Tag: noindex, nofollow, noarchive`.
  Zusätzlich `docs/robots.txt` (alles gesperrt) und `<meta name="robots">` in `index.html`.
- GitHub Pages geht nicht: Peters Konto hat kein Pro (Pages aus privatem Repo abgelehnt, HTTP 422).
  GitHub Education wäre der Weg dorthin.
- Netlify hatte anfangs „Visitor access: team members only“ aktiv (HTTP 401); Peter hat das auf öffentlich gestellt.
  Passwortschutz kostet bei Netlify Geld.

## Aufbau und Ablauf

- `data/musik_und_bibel.csv`: Export aus Citavi (UTF-8 mit BOM). Spalten siehe README bzw. Exportskript.
- `scripts/export_citavi_csv.py <datei.ctv5> data/musik_und_bibel.csv`: liest das Citavi-5-SQLite nur lesend.
  Die Citavi-Datei liegt **nicht** im Repo, sondern in `~/bwSyncShare/Bibel und Musik/musik und  bibel 140216 (Kopie)/`
  (zwei Leerzeichen im Ordnernamen).
- `scripts/build_web.py` (im Repo-Hauptordner ausführen) erzeugt `docs/daten.js` (`window.META`, `window.DATEN`).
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
