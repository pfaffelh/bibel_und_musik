"""Erzeugt die Webseite in docs/ aus der CSV:
  docs/daten.js           Daten für die Suchseite (window.META, window.DATEN)
  docs/werk/<id>.html     eine Seite pro Werk
  docs/buch/<slug>.html   eine Seite pro biblischem Buch, nach Kapiteln geordnet
  docs/komponist/<slug>.html  eine Seite pro Komponist mit mindestens 2 Werken
  docs/buecher.html, docs/komponisten.html  Übersichten
  docs/sitemap.xml
Aufruf (im Repo-Hauptordner): python3 scripts/build_web.py [data/musik_und_bibel.csv] [docs]"""
import csv, html, json, os, re, shutil, sys, unicodedata
from collections import defaultdict

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "musik_und_bibel.csv")
outdir = sys.argv[2] if len(sys.argv) > 2 else "docs"

# --- Einstellungen ---------------------------------------------------------------
DOMAIN = "musikundbibel.de"
SITE_URL = "https://" + DOMAIN           # für canonical-Links und sitemap.xml
INDEXIEREN = True                        # Suchmaschinen erlaubt (robots.txt, Meta-Tag)
LIZENZ_URL = "https://creativecommons.org/licenses/by/4.0/deed.de"
RECHTE = "© Werner Berg. Lizenz: CC BY 4.0."
CSV = "musik_und_bibel.csv"              # wird nach docs/ kopiert und zum Download angeboten
ZITAT = f"Berg, Werner: Musik und Bibel. Werkverzeichnis biblischer Stoffe in der Musik. {SITE_URL}"
ROBOTS = "index, follow" if INDEXIEREN else "noindex, nofollow, noarchive"
BETREIBER = {"name": "Peter Pfaffelhuber", "strasse": "Schwarzwaldstr. 47c", "ort": "79189 Bad Krozingen",
             "land": "Deutschland", "email": "pfaffelh@gmail.com"}
HOSTER = "github"                        # "github" (GitHub Pages) oder "netlify"
HOSTER_TEXT = {
    "netlify": ("Netlify, Inc., San Francisco (USA)",
                "https://www.netlify.com/privacy/"),
    "github": ("GitHub, Inc., San Francisco (USA), über GitHub Pages",
               "https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement"),
}

# --- Bücher und Gattungen ----------------------------------------------------------
AT = [("Gen", "Genesis"), ("Ex", "Exodus"), ("Lev", "Levitikus"), ("Num", "Numeri"), ("Dtn", "Deuteronomium"),
      ("Jos", "Josua"), ("Ri", "Richter"), ("Rut", "Rut"), ("1Sam", "1. Samuel"), ("2Sam", "2. Samuel"),
      ("1Kön", "1. Könige"), ("2Kön", "2. Könige"), ("1Chr", "1. Chronik"), ("2Chr", "2. Chronik"),
      ("Esr", "Esra"), ("Neh", "Nehemia"), ("Tob", "Tobit"), ("Jdt", "Judit"), ("Est", "Ester"),
      ("1Makk", "1. Makkabäer"), ("2Makk", "2. Makkabäer"), ("Ijob", "Ijob"), ("Ps", "Psalmen"),
      ("Spr", "Sprichwörter"), ("Koh", "Kohelet"), ("Hld", "Hohelied"), ("Weish", "Weisheit"),
      ("Sir", "Jesus Sirach"), ("Jes", "Jesaja"), ("Jer", "Jeremia"), ("Klgl", "Klagelieder"), ("Bar", "Baruch"),
      ("Ez", "Ezechiel"), ("Dan", "Daniel"), ("Hos", "Hosea"), ("Joel", "Joel"), ("Am", "Amos"), ("Obd", "Obadja"),
      ("Jona", "Jona"), ("Mi", "Micha"), ("Nah", "Nahum"), ("Hab", "Habakuk"), ("Zef", "Zefanja"),
      ("Hag", "Haggai"), ("Sach", "Sacharja"), ("Mal", "Maleachi")]
NT = [("Mt", "Matthäus"), ("Mk", "Markus"), ("Lk", "Lukas"), ("Joh", "Johannes"), ("Apg", "Apostelgeschichte"),
      ("Röm", "Römer"), ("1Kor", "1. Korinther"), ("2Kor", "2. Korinther"), ("Gal", "Galater"), ("Eph", "Epheser"),
      ("Phil", "Philipper"), ("Kol", "Kolosser"), ("1Thess", "1. Thessalonicher"), ("2Thess", "2. Thessalonicher"),
      ("1Tim", "1. Timotheus"), ("2Tim", "2. Timotheus"), ("Tit", "Titus"), ("Phlm", "Philemon"),
      ("Hebr", "Hebräer"), ("Jak", "Jakobus"), ("1Petr", "1. Petrus"), ("2Petr", "2. Petrus"),
      ("1Joh", "1. Johannes"), ("2Joh", "2. Johannes"), ("3Joh", "3. Johannes"), ("Jud", "Judas"),
      ("Offb", "Offenbarung")]
sp = lambda b: re.sub(r"^(\d)", r"\1 ", b)           # "1Sam" -> "1 Sam"
BOOKS = [sp(b) for b, _ in AT + NT]
NAME = {sp(b): n for b, n in AT + NT}
BOOKRE = re.compile(r"(?<![A-Za-zäöüÄÖÜ])([1-4]\s?)?([A-ZÄÖÜ][a-zäöü]{1,5})(?=\s?\d)")

GATTUNGEN = [("Passion", r"passion"), ("Oratorium", r"orator"), ("Oper", r"\boper|opera|musikdrama|dramma"),
             ("Kantate", r"kantat|cantat"), ("Singspiel", r"singspiel"), ("Ballett", r"ballett|ballet"),
             ("Dialog", r"dialog"), ("Motette", r"motet"), ("Lied", r"\blied")]

FIELDS = [("Untertitel", "Untertitel"), ("Komponist", "Komponist"), ("Urauffuehrung", "Uraufführung"),
          ("Gattung_Besetzung", "Gattung / Besetzung"), ("Librettist_Textdichter", "Librettist / Textdichter"),
          ("Bibelstellen", "Bibelstellen"), ("Schlagwoerter", "Schlagwörter"),
          ("Quellen_Ueberlieferung", "Quellen / Überlieferung"), ("Druck_Ausgabe", "Druck / Ausgabe"),
          ("Literatur", "Literatur"), ("Weitere_Beteiligte", "Weitere Beteiligte"), ("Abstract", "Bemerkungen")]
F = ["Titel"] + [k for k, _ in FIELDS]


def books(stellen):
    res = []
    for s in stellen:
        for num, name in BOOKRE.findall(s):
            b = (num.strip() + " " + name) if num else name
            if b not in res: res.append(b)
    return res


def year(s):
    m = re.search(r"\b(1[0-9]{3}|20[0-2][0-9])\b", s)
    return int(m.group(1)) if m else None


def slug(s):
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("Ä", "Ae").replace("Ö", "Oe") \
         .replace("Ü", "Ue").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "x"


def komponist_name(k):
    """'Keiser (Keyser, Kaiser), Reinhard (get.1674-1739)' -> 'Keiser, Reinhard'"""
    k = re.sub(r"\((I{1,3}|IV)\)", r"\1", k)    # "Valentini, Giovanni (II)": Zählung behalten
    prev = None
    while prev != k:                       # verschachtelte Klammern von innen nach außen entfernen
        prev, k = k, re.sub(r"\([^()]*\)", "", k)
    k = re.sub(r"\[[^\]]*\]", "", k)
    k = re.sub(r"\s+,", ",", re.sub(r"\s+", " ", k)).strip(" ,;")
    return k or "Unbekannt"


def stelle_key(stelle, buch):
    """Sortierschlüssel (Kapitel, Vers) für die erste Erwähnung von `buch` in `stelle`."""
    num, name = (buch.split(" ") if " " in buch else ("", buch))
    pre = (re.escape(num) + r"\s?") if num else r"(?<![1-4] )(?<![1-4])"
    m = re.search(pre + re.escape(name) + r"\s?(\d+)(?:,(\d+))?", stelle)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


e = lambda s: html.escape(str(s), quote=True)

# --- Daten einlesen ------------------------------------------------------------------
recs, unknown = [], set()
with open(src, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        st = [x for x in r["Bibelstellen"].split("; ") if x]
        bk = books(st)
        unknown.update(b for b in bk if b not in BOOKS)
        g = [name for name, pat in GATTUNGEN if re.search(pat, r["Gattung_Besetzung"], re.I)]
        recs.append({"id": r["ID"][:8], **{k: r[k] for k in F if r[k]}, "b": bk, "g": g,
                     "j": year(r["Urauffuehrung"])})
assert len({r["id"] for r in recs}) == len(recs), "Kurz-IDs nicht eindeutig"

# Komponisten zusammenfassen (Schreibvarianten mit unterschiedlichen Lebensdaten)
komp = defaultdict(list)
for r in recs:
    komp[komponist_name(r.get("Komponist", ""))].append(r)
kslug, used = {}, set()
for name in sorted(komp, key=lambda n: slug(n)):
    s = slug(name)
    while s in used: s += "-2"
    used.add(s); kslug[name] = s
for r in recs:
    r["k"] = kslug[komponist_name(r.get("Komponist", ""))]
KSEITE = {kslug[n] for n, rs in komp.items() if len(rs) >= 2}   # Komponisten mit eigener Seite
bslug = {b: slug(b) for b in BOOKS}

# --- daten.js -----------------------------------------------------------------------
meta = {"buecherAT": BOOKS[:len(AT)], "buecherNT": BOOKS[len(AT):], "sonstige": sorted(unknown),
        "gattungen": [n for n, _ in GATTUNGEN], "anzahl": len(recs)}
with open(os.path.join(outdir, "daten.js"), "w", encoding="utf-8") as f:
    f.write("window.META=" + json.dumps(meta, ensure_ascii=False) + ";\n")
    f.write("window.DATEN=" + json.dumps([{k: v for k, v in r.items() if k != "k"} for r in recs],
                                         ensure_ascii=False, separators=(",", ":")) + ";\n")

# --- HTML-Gerüst ------------------------------------------------------------------------
def seite(pfad, titel, beschreibung, inhalt, tiefe, jsonld=None):
    up = "../" * tiefe
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + \
             json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    doc = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="{ROBOTS}">
<title>{e(titel)}</title>
<meta name="description" content="{e(beschreibung)}">
<link rel="canonical" href="{SITE_URL}/{pfad}">
<link rel="stylesheet" href="{up}stil.css">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{up}favicon.ico" sizes="16x16 32x32 48x48">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
{ld}</head>
<body>
<header class="wrap">
  <a class="home" href="{up}index.html">Musik und Bibel</a>
  <p class="sub">Werkverzeichnis biblischer Stoffe in der Musik · Werner Berg</p>
  <nav class="nav"><a href="{up}index.html">Suche</a> · <a href="{up}buecher.html">Biblische Bücher</a> ·
    <a href="{up}komponisten.html">Komponisten</a></nav>
</header>
<main class="wrap seite">
{inhalt}
</main>
<footer class="wrap">© Werner Berg. Die Daten stehen unter der Lizenz <a href="{LIZENZ_URL}">CC BY 4.0</a>:
freie Nutzung bei Nennung von Werner Berg als Urheber.<br>
<a href="{up}{CSV}">Daten herunterladen (CSV)</a> · <a href="{up}impressum.html#lizenz">Lizenz und Zitierweise</a> ·
<a href="{up}impressum.html">Impressum</a> · <a href="{up}datenschutz.html">Datenschutz</a></footer>
</body>
</html>
"""
    ziel = os.path.join(outdir, pfad)
    os.makedirs(os.path.dirname(ziel) or ".", exist_ok=True)
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(doc)


def komp_link(r, up, text=None):
    name = text or komponist_name(r.get("Komponist", ""))
    if r["k"] in KSEITE:
        return f'<a href="{up}komponist/{r["k"]}.html">{e(name)}</a>'
    return f'<a href="{up}komponisten.html#{r["k"]}">{e(name)}</a>'


def zeile(r, up, stelle=None, mit_komponist=True):
    """Listeneintrag für Buch- und Komponistenseiten."""
    teile = ([komp_link(r, up)] if mit_komponist else []) + \
            [e(x) for x in (r.get("Urauffuehrung"), r.get("Gattung_Besetzung")) if x]
    vor = f'<span class="stelle">{e(stelle)}</span> ' if stelle else ""
    return (f'<li>{vor}<a class="t" href="{up}werk/{r["id"]}.html">{e(r["Titel"])}</a>'
            f'<div class="meta">{" · ".join(teile)}</div></li>')


for d in ("werk", "buch", "komponist"):
    shutil.rmtree(os.path.join(outdir, d), ignore_errors=True)

# --- Werkseiten -------------------------------------------------------------------------
for r in recs:
    name = komponist_name(r.get("Komponist", ""))
    stellen = [x for x in r.get("Bibelstellen", "").split("; ") if x]
    chips = []
    for s in stellen:
        b = books([s])
        href = f"../buch/{bslug[b[0]]}.html" if b and b[0] in bslug else "../index.html#q=" + e(s)
        chips.append(f'<a class="chip b" href="{href}">{e(s)}</a>')
    for s in [x for x in r.get("Schlagwoerter", "").split("; ") if x]:
        chips.append(f'<a class="chip" href="../index.html#q={e(s)}">{e(s)}</a>')
    dl = []
    for k, label in FIELDS:
        if not r.get(k): continue
        wert = komp_link(r, "../", r[k]) if k == "Komponist" else e(r[k])
        dl.append(f"<dt>{label}</dt><dd>{wert}</dd>")
    kopf = " · ".join(e(x) for x in (r.get("Urauffuehrung"), r.get("Gattung_Besetzung")) if x)
    url = f"{SITE_URL}/werk/{r['id']}.html"
    inhalt = f"""<h1 class="t">{e(r["Titel"])}</h1>
<p class="meta">{komp_link(r, "../")}{" · " + kopf if kopf else ""}</p>
{'<div class="chips">' + "".join(chips) + "</div>" if chips else ""}
<dl>{"".join(dl)}</dl>
<p class="zitier">Zitieren: Werner Berg, <i>Musik und Bibel</i>, Eintrag „{e(r["Titel"])}“ ({e(name)}), {e(url)}
(Lizenz: CC BY 4.0)</p>"""
    beschr = f"{r['Titel']}: {r.get('Gattung_Besetzung') or 'Werk'} von {name}" + \
             (f", {r['Urauffuehrung']}" if r.get("Urauffuehrung") else "") + \
             (f". Bibelstellen: {', '.join(stellen)}" if stellen else "") + \
             ". Aus dem Werkverzeichnis „Musik und Bibel“ von Werner Berg."
    ld = {"@context": "https://schema.org", "@type": "MusicComposition", "name": r["Titel"], "url": url,
          "license": "https://creativecommons.org/licenses/by/4.0/",
          "isPartOf": {"@type": "Dataset", "name": "Musik und Bibel", "url": SITE_URL + "/",
                       "creator": {"@type": "Person", "name": "Werner Berg"}}}
    if name not in ("Anonym", "Unbekannt"): ld["composer"] = {"@type": "Person", "name": name}
    if r["g"]: ld["musicCompositionForm"] = r["g"][0]
    if r["j"]: ld["firstPerformance"] = {"@type": "Event", "startDate": str(r["j"])}
    if stellen or r.get("Schlagwoerter"):
        ld["keywords"] = ", ".join(stellen + [x for x in r.get("Schlagwoerter", "").split("; ") if x])
    seite(f"werk/{r['id']}.html", f"{r['Titel']} – {name} | Musik und Bibel", beschr[:300], inhalt, 1, ld)

# --- Buchseiten ---------------------------------------------------------------------------
proBuch = defaultdict(list)
for r in recs:
    stellen = [x for x in r.get("Bibelstellen", "").split("; ") if x]
    for b in r["b"]:
        if b not in bslug: continue
        treffer = [s for s in stellen if b in books([s])]
        keys = [k for k in (stelle_key(s, b) for s in treffer) if k]
        proBuch[b].append((min(keys) if keys else (9999, 0), "; ".join(treffer), r))
for b, liste in proBuch.items():
    liste.sort(key=lambda t: (t[0], slug(komponist_name(t[2].get("Komponist", ""))), t[2]["Titel"]))
    teile, kap = [], None
    for key, stelle, r in liste:
        if key[0] != kap:
            if kap is not None: teile.append("</ol>")
            kap = key[0]
            teile.append(f'<h2 id="k{kap}">{e(b)} {kap}</h2><ol class="liste">' if kap != 9999
                         else '<h2>Ohne Kapitelangabe</h2><ol class="liste">')
        teile.append(zeile(r, "../", stelle))
    teile.append("</ol>")
    kapitel = sorted({k[0] for k, _, _ in liste if k[0] != 9999})
    sprung = " ".join(f'<a href="#k{k}">{k}</a>' for k in kapitel)
    inhalt = (f'<h1>{e(NAME[b])} ({e(b)})</h1><p class="meta">{len(liste)} Werke zu diesem biblischen Buch, '
              f'geordnet nach Kapiteln.</p>' + (f'<p class="sprung">Kapitel: {sprung}</p>' if len(kapitel) > 3 else "")
              + "".join(teile))
    seite(f"buch/{bslug[b]}.html", f"{NAME[b]} ({b}) in der Musik – {len(liste)} Werke | Musik und Bibel",
          f"{len(liste)} musikalische Werke zum biblischen Buch {NAME[b]}: Oratorien, Passionen, Kantaten, Opern. "
          "Aus dem Werkverzeichnis „Musik und Bibel“ von Werner Berg.", inhalt, 1)


def buchliste(paare):
    li = [f'<li><a href="buch/{bslug[sp(b)]}.html">{e(n)}</a> <span class="muted">({e(sp(b))}, '
          f'{len(proBuch[sp(b)])})</span></li>' for b, n in paare if proBuch.get(sp(b))]
    return '<ul class="spalten">' + "".join(li) + "</ul>"

seite("buecher.html", "Biblische Bücher | Musik und Bibel",
      "Musikalische Werke zu biblischen Stoffen, geordnet nach den Büchern des Alten und Neuen Testaments.",
      "<h1>Biblische Bücher</h1><h2>Altes Testament</h2>" + buchliste(AT) + "<h2>Neues Testament</h2>"
      + buchliste(NT), 0)

# --- Komponistenseiten ---------------------------------------------------------------------
for name, rs in komp.items():
    if kslug[name] not in KSEITE: continue
    rs = sorted(rs, key=lambda r: (r["j"] or 9999, r["Titel"]))
    varianten = sorted({r.get("Komponist", "") for r in rs} - {name, ""})
    inhalt = (f"<h1>{e(name)}</h1>" + (f'<p class="muted">Angabe in der Datenbank: {e(" / ".join(varianten))}</p>' if varianten else "")
              + f'<p class="meta">{len(rs)} Werke, nach Jahr geordnet.</p><ol class="liste">'
              + "".join(zeile(r, "../", mit_komponist=False) for r in rs) + "</ol>")
    seite(f"komponist/{kslug[name]}.html", f"{name}: {len(rs)} Werke zu biblischen Stoffen | Musik und Bibel",
          f"{len(rs)} Werke von {name} zu biblischen Stoffen. Aus dem Werkverzeichnis „Musik und Bibel“ "
          "von Werner Berg.", inhalt, 1)

buchst = defaultdict(list)
for name in sorted(komp, key=lambda n: slug(n)):
    c = slug(name)[0].upper()
    buchst[c if c.isalpha() else "#"].append(name)
teile = ['<h1>Komponisten</h1><p class="sprung">' +
         " ".join(f'<a href="#b-{c}">{c}</a>' for c in buchst) + "</p>"]
for c, namen in buchst.items():
    teile.append(f'<h2 id="b-{c}">{c}</h2><ul class="spalten">')
    for n in namen:
        rs = komp[n]
        if kslug[n] in KSEITE:
            teile.append(f'<li id="{kslug[n]}"><a href="komponist/{kslug[n]}.html">{e(n)}</a> '
                         f'<span class="muted">({len(rs)})</span></li>')
        else:
            teile.append(f'<li id="{kslug[n]}">{e(n)}: <a href="werk/{rs[0]["id"]}.html">{e(rs[0]["Titel"])}</a></li>')
    teile.append("</ul>")
seite("komponisten.html", "Komponisten | Musik und Bibel",
      f"{len(komp)} Komponisten musikalischer Werke zu biblischen Stoffen, alphabetisch.", "".join(teile), 0)

# --- Impressum und Datenschutz -------------------------------------------------------------
B = BETREIBER
mail = f'<a href="mailto:{e(B["email"])}">{e(B["email"])}</a>'
seite("impressum.html", "Impressum | Musik und Bibel", "Impressum der Webseite „Musik und Bibel“.", f"""<h1>Impressum</h1>
<p>Angaben gemäß § 5 DDG; verantwortlich für den Inhalt nach § 18 Abs. 2 MStV:</p>
<address>{e(B["name"])}<br>{e(B["strasse"])}<br>{e(B["ort"])}<br>{e(B["land"])}</address>
<p>E-Mail: {mail}</p>
<h2>Urheber der Datenbank</h2>
<p>Das Werkverzeichnis „Musik und Bibel“ hat Prof. Dr. Werner Berg (Bochum) zusammengestellt.
Webseite und technische Umsetzung: {e(B["name"])}.</p>
<h2 id="lizenz">Lizenz, Download und Zitierweise</h2>
<p>© Werner Berg. Die Daten stehen unter der Lizenz
<a href="{LIZENZ_URL}">Creative Commons Namensnennung 4.0 International (CC BY 4.0)</a>.
Sie dürfen die Daten kopieren, weitergeben, bearbeiten und für beliebige Zwecke nutzen, auch kommerziell,
sofern Sie Werner Berg als Urheber nennen, die Lizenz angeben und kenntlich machen, ob Sie Änderungen
vorgenommen haben.</p>
<p>Gesamtdaten: <a href="{CSV}">{CSV}</a> (CSV, UTF-8, eine Zeile pro Werk).</p>
<p>Zitiervorschlag: {e(ZITAT)} (Lizenz: CC BY 4.0). Einzelne Werke haben eine eigene, dauerhafte Adresse,
die auf der jeweiligen Werkseite angegeben ist.</p>
<h2>Richtigkeit der Angaben</h2>
<p>Die Einträge geben die Sammlung von Werner Berg wieder, wie sie in seiner Datenbank vorliegt. Für Richtigkeit und
Vollständigkeit wird keine Gewähr übernommen. Hinweise auf Fehler nehmen wir gern unter {mail} entgegen.</p>
<h2>Haftung für Inhalte</h2>
<p>Als Diensteanbieter sind wir nach § 7 Abs. 1 DDG für eigene Inhalte auf diesen Seiten nach den allgemeinen
Gesetzen verantwortlich. Nach §§ 8 bis 10 DDG sind wir jedoch nicht verpflichtet, übermittelte oder gespeicherte
fremde Informationen zu überwachen. Verpflichtungen zur Entfernung oder Sperrung von Informationen nach den
allgemeinen Gesetzen bleiben unberührt.</p>""", 0)

hname, hurl = HOSTER_TEXT[HOSTER]
seite("datenschutz.html", "Datenschutz | Musik und Bibel", "Datenschutzerklärung der Webseite „Musik und Bibel“.",
      f"""<h1>Datenschutzerklärung</h1>
<p>Diese Webseite ist ein nicht kommerzielles Angebot. Sie setzt keine Cookies, verwendet kein Tracking und keine
Analysedienste und lädt keine Inhalte von fremden Servern (keine Schriften, Skripte oder Karten Dritter).
Die Suche läuft vollständig in Ihrem Browser; Suchbegriffe werden nicht an uns übertragen.</p>
<h2>Verantwortlicher</h2>
<p>Verantwortlich im Sinne der DSGVO ist {e(B["name"])}, {e(B["strasse"])}, {e(B["ort"])}, E-Mail: {mail}.</p>
<h2>Hosting und Server-Logs</h2>
<p>Die Webseite wird bei {e(hname)} gehostet. Bei jedem Aufruf verarbeitet der Hoster technisch notwendige Daten:
IP-Adresse, Datum und Uhrzeit, aufgerufene Adresse, Browser und Betriebssystem. Diese Daten dienen nur dem
technischen Betrieb und der Sicherheit der Webseite und werden nicht mit anderen Daten zusammengeführt.
Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einer sicheren Bereitstellung).
Dabei können Daten in die USA übermittelt werden. Datenschutzhinweise des Hosters:
<a href="{e(hurl)}">{e(hurl)}</a></p>
<h2>Kontakt per E-Mail</h2>
<p>Wenn Sie uns per E-Mail schreiben, verwenden wir Ihre Angaben nur zur Bearbeitung Ihrer Anfrage
(Art. 6 Abs. 1 lit. f DSGVO) und löschen sie, wenn sie dafür nicht mehr gebraucht werden.</p>
<h2>Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der
Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch (Art. 21). Außerdem können Sie sich bei einer
Datenschutz-Aufsichtsbehörde beschweren (Art. 77), etwa beim Landesbeauftragten für den Datenschutz und die
Informationsfreiheit Baden-Württemberg.</p>""", 0)

# --- CSV, robots.txt, CNAME ----------------------------------------------------------------------
shutil.copyfile(src, os.path.join(outdir, CSV))
with open(os.path.join(outdir, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n" if INDEXIEREN
            else "User-agent: *\nDisallow: /\n")
with open(os.path.join(outdir, "CNAME"), "w", encoding="utf-8") as f:   # für GitHub Pages
    f.write(DOMAIN + "\n")

# --- sitemap.xml ------------------------------------------------------------------------------
urls = ["", "buecher.html", "komponisten.html"] + [f"buch/{bslug[b]}.html" for b in BOOKS if b in proBuch] \
       + [f"komponist/{s}.html" for s in sorted(KSEITE)] + [f"werk/{r['id']}.html" for r in recs]
with open(os.path.join(outdir, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    f.writelines(f"  <url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls)
    f.write("</urlset>\n")

print(f"{len(recs)} Werke, {len(proBuch)} Buchseiten, {len(KSEITE)} Komponistenseiten "
      f"({len(komp)} Komponisten), {len(urls)} URLs in sitemap.xml; Bücher ohne Zuordnung: {sorted(unknown)}")
