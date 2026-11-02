"""Erzeugt web/daten.js aus musik_und_bibel.csv.
Aufruf (im Repo-Hauptordner): python3 scripts/build_web.py [data/musik_und_bibel.csv] [docs/daten.js]"""
import csv, json, re, sys, os

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "musik_und_bibel.csv")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join("docs", "daten.js")

AT = ("Gen Ex Lev Num Dtn Jos Ri Rut 1Sam 2Sam 1Kön 2Kön 1Chr 2Chr Esr Neh Tob Jdt Est 1Makk 2Makk "
      "Ijob Ps Spr Koh Hld Weish Sir Jes Jer Klgl Bar Ez Dan Hos Joel Am Obd Jona Mi Nah Hab Zef Hag Sach Mal").split()
NT = ("Mt Mk Lk Joh Apg Röm 1Kor 2Kor Gal Eph Phil Kol 1Thess 2Thess 1Tim 2Tim Tit Phlm Hebr Jak "
      "1Petr 2Petr 1Joh 2Joh 3Joh Jud Offb").split()
BOOKS = [re.sub(r"^(\d)", r"\1 ", b) for b in AT + NT]   # "1 Sam"
BOOKRE = re.compile(r"(?<![A-Za-zäöüÄÖÜ])([1-4]\s?)?([A-ZÄÖÜ][a-zäöü]{1,5})(?=\s?\d)")

GATTUNGEN = [("Passion", r"passion"), ("Oratorium", r"orator"), ("Oper", r"\boper|opera|musikdrama|dramma"),
             ("Kantate", r"kantat|cantat"), ("Singspiel", r"singspiel"), ("Ballett", r"ballett|ballet"),
             ("Dialog", r"dialog"), ("Motette", r"motet"), ("Lied", r"\blied")]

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

F = ["Titel", "Untertitel", "Komponist", "Urauffuehrung", "Gattung_Besetzung", "Librettist_Textdichter",
     "Quellen_Ueberlieferung", "Druck_Ausgabe", "Literatur", "Weitere_Beteiligte", "Bibelstellen",
     "Schlagwoerter", "Abstract"]
recs, unknown = [], set()
with open(src, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        st = [x for x in r["Bibelstellen"].split("; ") if x]
        bk = books(st)
        unknown.update(b for b in bk if b not in BOOKS)
        g = [name for name, pat in GATTUNGEN if re.search(pat, r["Gattung_Besetzung"], re.I)]
        recs.append({"id": r["ID"][:8], **{k: r[k] for k in F if r[k]}, "b": bk, "g": g, "j": year(r["Urauffuehrung"])})

meta = {"buecherAT": [b for b in BOOKS[:len(AT)]], "buecherNT": BOOKS[len(AT):],
        "sonstige": sorted(unknown), "gattungen": [n for n, _ in GATTUNGEN], "anzahl": len(recs)}
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    f.write("window.META=" + json.dumps(meta, ensure_ascii=False) + ";\n")
    f.write("window.DATEN=" + json.dumps(recs, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(f"{len(recs)} Einträge -> {out}; Bücher ohne Zuordnung: {sorted(unknown)}")
