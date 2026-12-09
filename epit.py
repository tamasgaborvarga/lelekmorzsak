"""Az olvaso\\index.html osszeallitasa a novellak\\*.txt-bol (a felolvasashoz kiirt alakok visszaallitasaval)."""
import json
import re
from pathlib import Path

ALAP = Path(__file__).resolve().parent
NOVELLAK = ALAP.parent / "novellak"

# cim, alcim, hany bevezeto bekezdest (a felolvasott cimet) hagyunk ki
META = {
    "01": ("A Csukás Kft.", "avagy a hasura „csinálás”", 0),
    "02": ("A bérmálkozás", "", 0),
    "03": ("Ménes, indul!", "Djokó", 0),
    "04": ("Gyere kisjányom, veszek neked bambit!", "A Kaparó Csárda", 1),
    "05": ("A Nagyhét", "", 0),
    "06": ("Ki gépen száll fölébe, annak térkép e táj", "A Hortobágy Kapuja", 0),
    "07": ("Nincs ott sëmmi!", "Ohatpuszta-Kócs", 0),
    "08": ("Dohánytörés", "", 0),
    "09": ("Simi labda és tiki-taki", "", 0),
    "10": ("Disznóvágás Karácsony idején", "", 0),
}

# képaláírás (a Facebook-bejegyzésben megadott fotóadat)
KEPALA = {
    "01": "Fotó: Kapás Józsefné Erika",
    "05": "Kismenyasszony, elsőáldozáskor",
    "06": "Hortobágyi halastó, 2025. február 1.",
}

# a borítóképek leírása (képernyőolvasóknak)
ALT = {
    "01": "Nádkévék és szétterült nád egy hosszú, nyitott fészer előtt a nádtelepen",
    "02": "Sárga falú falusi templom tornya két fenyő között, előtte kőkereszt",
    "03": "Filmjelenet: kalapos, betyárruhás férfi beszél egy fiatal lánnyal",
    "04": "A Kaparó Csárda fehér épülete cégtáblával, előtte faasztalok és padok",
    "05": "Régi fekete-fehér fénykép: kislány fehér ruhában, fátyollal, imára kulcsolt kézzel, elsőáldozáskor",
    "06": "Nádbugák ellenfényben, a nap alacsonyan áll a víz fölött",
    "07": "Naplemente a pusztai halastó fölött, a vízen és az égen madárcsapat",
    "08": "Kendős idős asszony dohányleveleket tör a virágzó dohányföldön",
    "09": "Piros-sárga csíkos vattacukros és popcornos kocsi a búcsúban",
}

# a felolvasashoz fonetikusan kiirt szavak eredeti, olvasasra valo alakja
VISSZA = [
    ("Kapás Káeftének", "Kapás Kft.-nek"),
    ("Csukás Káefté", "Csukás Kft."),
    ("az, hogy káefté,", "az, hogy kft.,"),
    ("Kóka-Kóla", "Coca-Cola"),
    ("Pepszi-kóla", "Pepsi-kóla"),
    ("Szofiáné", "Sophianne"),
    ("Kokosz-tej, táblás csoki kókusztöltelékkel", "Kokos-tej tábla csoki kókusztöltelékkel"),
    ("Dzsoko Rosics", "Dzsoko Roszics"),
]

tortenetek = []
for f in sorted(NOVELLAK.glob("*.txt")):
    szam = f.name[:2]
    cim, alcim, kihagy = META[szam]
    szoveg = f.read_text(encoding="utf-8-sig").split("\n", 1)[1]  # az elso sor a cim
    for mit, mire in VISSZA:
        szoveg = szoveg.replace(mit, mire)
    bekezdesek = [re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n\s*\n", szoveg) if b.strip()]
    bekezdesek = bekezdesek[kihagy:]
    szavak = sum(len(b.split()) for b in bekezdesek)
    kep, w, h = "", 0, 0
    forras_kep = ALAP / "boritok" / f"borito_{szam}.jpg"
    if forras_kep.exists():  # a Facebook-oldal borítóképe, három webes méretben (srcset)
        from PIL import Image
        (ALAP / "kep").mkdir(exist_ok=True)
        eredeti = Image.open(forras_kep).convert("RGB")
        for szel in (320, 640, 1100):
            im = eredeti.copy()
            im.thumbnail((szel, szel * 2))
            im.save(ALAP / "kep" / f"{szam}-{szel}.jpg", quality=80, optimize=True, progressive=True)
            if szel == 1100:
                w, h = im.size
        kep = f"kep/{szam}"
    tortenetek.append({"id": int(szam), "cim": cim, "alcim": alcim, "perc": max(1, round(szavak / 170)),
                       "kep": kep, "w": w, "h": h, "alt": ALT.get(szam, ""), "fel": KEPALA.get(szam, ""),"p": bekezdesek})

def minta_svg():
    """Lótusz-mandala minta (sáfrány a henna alapon), data URI-ként."""
    from urllib.parse import quote
    szirom = "".join(f"<ellipse cx='28' cy='18.6' rx='2.8' ry='7.2' transform='rotate({a} 28 28)'/>" for a in range(0, 360, 45))
    belso = "".join(f"<ellipse cx='28' cy='23.2' rx='1.3' ry='3' transform='rotate({a} 28 28)'/>" for a in range(22, 360, 45))
    pont = "".join(f"<circle cx='28' cy='7' r='1.1' transform='rotate({a} 28 28)'/>" for a in range(22, 360, 45))
    sarok = "".join(f"<ellipse cx='0' cy='-3.6' rx='1.6' ry='3.6' transform='translate({x} {y}) rotate({a})'/>"
                    for x, y in [(0, 0), (56, 0), (0, 56), (56, 56)] for a in (45, 135, 225, 315))
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='56' height='56' viewBox='0 0 56 56'><g fill='#a3431f'>"
           f"<g opacity='.5'>{szirom}</g><g opacity='.75'>{belso}</g><circle cx='28' cy='28' r='1.6'/>"
           f"<g opacity='.55'>{pont}</g><g opacity='.4'>{sarok}</g></g></svg>")
    return "data:image/svg+xml," + quote(svg, safe="=:/' ,.()-")


# megjelenés dátuma a Lélekmorzsák Facebook-oldalon (a bejegyzések akadálymentes időbélyegéből, 2026-12-09)
DATUM = {"05": "2026-06-05", "10": "2025-12-29", "09": "2025-08-24", "08": "2025-05-10", "01": "2025-03-23",
         "02": "2025-02-28", "03": "2025-02-23", "04": "2025-02-14", "07": "2025-02-14", "06": "2025-02-14"}
HONAP = ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"]
for t in tortenetek:
    d = DATUM.get(f"{t['id']:02d}", "")
    t["datum"] = d
    t["dszov"] = f"{d[:4]}. {HONAP[int(d[5:7]) - 1]} {int(d[8:])}." if d else ""

# megjelenési sorrend a Facebook-oldalon (a bejegyzésazonosítók sorrendje), legújabb elöl
SORREND = ["05", "10", "09", "08", "01", "02", "03", "04", "07", "06"]
tortenetek.sort(key=lambda t: SORREND.index(f"{t['id']:02d}") if f"{t['id']:02d}" in SORREND else 99)

adat = json.dumps(tortenetek, ensure_ascii=False).replace("</", "<\\/")
html = (ALAP / "sablon.html").read_text(encoding="utf-8").replace("/*ADAT*/[]", adat).replace("/*MINTA*/", minta_svg())

# ---------- előre legenerált HTML (JavaScript nélkül olvasó programoknak, keresőknek, megosztásnak) ----------
from html import escape as e
WEB = "https://tamasgaborvarga.github.io/lelekmorzsak/"
SZERZO = "Vargáné Balogh Irén"
ALCIM = f"Elbeszélések, novellák {SZERZO} tollából"
FEJ_APP = re.search(r'<div id="app">.*?</div></div>\n', html).group(0)

def kivonat(t, n):
    s = ""
    for p in t["p"]:
        s += (" " if s else "") + p
        if len(s) >= n:
            break
    return s

def kepcimke(t, sizes, alt=""):
    if not t["kep"]:
        return ""
    b = t["kep"]
    return (f'<img src="{b}-640.jpg" srcset="{b}-320.jpg 320w, {b}-640.jpg 640w, {b}-1100.jpg 1100w" sizes="{sizes}" '
            f'width="{t["w"]}" height="{t["h"]}" alt="{e(alt)}" loading="lazy" decoding="async">')

def link(t):
    return f'tortenet/{t["id"]:02d}.html'

def kartya(t, n):
    return (f'<a class="cikk" href="{link(t)}"><span class="kep">{kepcimke(t, "(min-width:700px) 46vw, 88px")}</span>'
            f'<div class="szov"><h3>{e(t["cim"])}</h3>' + (f'<p class="al">{e(t["alcim"])}</p>' if t["alcim"] else "")
            + f'<p class="ki">{e(kivonat(t, n))}</p><p class="sor"><time datetime="{t["datum"]}">{t["dszov"]}</time><span>{t["perc"]} perc olvasás</span></p></div></a>')

LAB = (f'<footer class="lab lap"><div class="vv"></div><div class="labsor"><div><p class="labcim">Lélekmorzsák</p>'
       f'<p>{ALCIM}</p></div><nav class="menu"><a class="link" href="./#tortenetek">Történetek</a>'
       f'<a class="link" href="./#rolam">Rólam</a><a class="link" href="./#kapcsolat">Kapcsolat</a></nav></div></footer>')

def elo_kezdolap():
    elso, kozep, archiv = tortenetek[0], tortenetek[1:5], tortenetek[5:]
    return ('<div id="app"><div class="lap"><header class="fej"><div class="vv"></div><div class="fejsor"><div>'
            f'<h1>Lélekmorzsák</h1><p class="alcim">{ALCIM}</p></div>'
            '<nav class="menu"><a class="link" href="#tortenetek">Történetek</a><a class="link" href="#rolam">Rólam</a>'
            '<a class="link" href="#kapcsolat">Kapcsolat</a></nav></div><div class="fzar"></div></header><main>'
            '<section class="bev"><p class="bevszov">Ezen az oldalon általam írt elbeszéléseket, novellákat olvashattok '
            f'valódi és kitalált személyekkel és helyszínekkel.</p><p class="beval"><span>{SZERZO}</span></p></section>'
            f'<section><h2 class="rovat felirat">Legújabb</h2><ul class="lista"><li class="vezeto">{kartya(elso, 700)}</li></ul></section>'
            '<section><h2 class="rovat felirat">Korábban</h2><ul class="lista racs">'
            + "".join(f"<li>{kartya(t, 260)}</li>" for t in kozep) + '</ul></section>'
            '<section><h2 class="rovat felirat">Archívum</h2><ol class="arch">'
            + "".join(f'<li><a class="asor" href="{link(t)}"><span class="acim"><h3>{e(t["cim"])}</h3>'
                      + (f'<span class="al">{e(t["alcim"])}</span>' if t["alcim"] else "")
                      + f'</span><span class="aki">{e(kivonat(t, 260))}</span><span class="ameta"><time datetime="{t["datum"]}">{t["dszov"]}</time><span>{t["perc"]} perc</span></span></a></li>'
                      for t in archiv) + '</ol></section></main></div>' + LAB + '</div>\n')

def elo_tortenet(t, i):
    elozo = tortenetek[i - 1] if i > 0 else None
    kov = tortenetek[i + 1] if i + 1 < len(tortenetek) else None
    def lp(x, cimke, cls):
        return f'<a class="lp {cls}" href="{link(x)}"><span><span class="felirat">{cimke}</span><b>{e(x["cim"])}</b></span></a>' if x else ""
    bek = "".join(f"<p>{e(p)}</p>" for p in t["p"])
    figura = (f'<figure class="cfoto">{kepcimke(t, "(min-width:1000px) 960px, 100vw", t["alt"])}'
              + (f'<figcaption>{e(t["fel"])}</figcaption>' if t["fel"] else "") + '</figure>') if t["kep"] else ""
    return ('<div id="app"><header class="sav"><div class="savsor"><a class="gomb" href="./">‹ Lélekmorzsák</a></div></header>'
            '<main class="lap"><article class="olv"><header class="cfej">'
            f'<h1>{e(t["cim"])}</h1>' + (f'<p class="al">{e(t["alcim"])}</p>' if t["alcim"] else "")
            + f'<p class="byline"><span>{SZERZO}</span><time datetime="{t["datum"]}">{t["dszov"]}</time><span>{t["perc"]} perc olvasás</span></p></header>{figura}'
            f'<div class="szoveg">{bek}</div></article>'
            f'<nav class="lapoz" aria-label="További történetek">{lp(elozo, "Előző történet", "elozo")}{lp(kov, "Következő történet", "kov")}</nav>'
            '</main>' + LAB + '</div>\n')

def meta_csere(doc, cim, leiras, url, kep):
    doc = re.sub(r"<title>.*?</title>", f"<title>{e(cim)}</title>", doc, count=1)
    doc = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(leiras)}">', doc, count=1)
    doc = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(cim)}">', doc, count=1)
    doc = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(leiras)}">', doc, count=1)
    doc = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{WEB}{kep}">', doc, count=1)
    return doc.replace('<meta property="og:locale"', f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta property="og:locale"', 1)

fo = meta_csere(html.replace(FEJ_APP, elo_kezdolap(), 1), f"Lélekmorzsák – {ALCIM}",
                f"Lélekmorzsák: {ALCIM}. " + ", ".join(t["cim"] for t in tortenetek) + ".", WEB,
                (tortenetek[0]["kep"] or "kep/01") + "-1100.jpg")
(ALAP / "index.html").write_text(fo, encoding="utf-8")

(ALAP / "tortenet").mkdir(exist_ok=True)
for i, t in enumerate(tortenetek):
    url = f"{WEB}{link(t)}"
    lap = html.replace(FEJ_APP, elo_tortenet(t, i), 1)
    lap = lap.replace('<html lang="hu">', f'<html lang="hu" data-tortenet="{t["id"]}">', 1)
    lap = lap.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
    lap = meta_csere(lap, f'{t["cim"]} – Lélekmorzsák', f'{t["cim"]}' + (f' ({t["alcim"]})' if t["alcim"] else "")
                     + f' – {SZERZO} elbeszélése. {kivonat(t, 160)[:200]}…', url, (t["kep"] or "kep/01") + "-1100.jpg")
    lap = lap.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
    (ALAP / link(t)).write_text(lap, encoding="utf-8")

(ALAP / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + f"  <url><loc>{WEB}</loc></url>\n" + "".join(f"  <url><loc>{WEB}{link(t)}</loc></url>\n" for t in tortenetek)
    + "</urlset>\n", encoding="utf-8")
print("kesz:", ALAP / "index.html", len(fo), "bajt;", [(t["cim"], len(t["p"]), t["perc"]) for t in tortenetek])
