import sqlite3, csv, re, sys, uuid
db, out = sys.argv[1], sys.argv[2]
con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
con.text_factory = lambda b: b.decode('utf-8', 'replace')
def gid(x):
    if isinstance(x, (bytes, bytearray)) and len(x) == 16: return str(uuid.UUID(bytes_le=bytes(x)))
    return str(x)
kw = {}
for rid, name in con.execute("select rk.ReferenceID, k.Name from ReferenceKeyword rk join Keyword k on k.ID=rk.KeywordID"):
    kw.setdefault(rid, []).append(name.strip())
# Bibelstelle: optional Ziffer + Buchkürzel + Kapitelzahl, z.B. "Ri 11", "2 Kön 11", "Joh 18-19", "Mt 26,1-5"
REF = r"([1-4]\s?)?[A-ZÄÖÜ][a-zäöü]{1,5}\.?\s?\d+[\d,.:;()a-f\s\-–]*"
bib = re.compile(rf"^(?:[1-4]\s?[A-ZÄÖÜ][a-zäöü]{{1,5}}|{REF}(?:\s*[-–]\s*{REF})?)$")
cols = ["ID","Titel","Untertitel","Komponist","Urauffuehrung","Gattung_Besetzung","Librettist_Textdichter",
        "Quellen_Ueberlieferung","Druck_Ausgabe","Literatur","Weitere_Beteiligte","Bibelstellen","Schlagwoerter",
        "Abstract","Citavi_Typ","Angelegt","Geaendert"]
rows = con.execute("""select ID, Title, Subtitle, CustomField1, CustomField2, CustomField3, CustomField4, CustomField5,
  CustomField6, CustomField7, CustomField8, Abstract, ReferenceType, CreatedOn, ModifiedOn from Reference""").fetchall()
n = skipped = 0
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(cols)
    data = []
    for r in rows:
        k = sorted(set(kw.get(r[0], [])))
        fields = [(x or "").strip() for x in r[1:12]]
        if not any(fields) and not k: skipped += 1; continue
        bs = [x for x in k if bib.match(x)]; sw = [x for x in k if not bib.match(x)]
        data.append([gid(r[0])] + fields[:10] + ["; ".join(bs), "; ".join(sw), fields[10], r[12], r[13][:10], r[14][:10]])
    data.sort(key=lambda d: (d[3].lower(), d[1].lower()))
    w.writerows(data); n = len(data)
print("geschrieben:", n, "übersprungen (leer):", skipped)
