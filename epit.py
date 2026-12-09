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


# megjelenési sorrend a Facebook-oldalon (a bejegyzésazonosítók sorrendje), legújabb elöl
SORREND = ["05", "10", "09", "08", "01", "02", "03", "04", "07", "06"]
tortenetek.sort(key=lambda t: SORREND.index(f"{t['id']:02d}") if f"{t['id']:02d}" in SORREND else 99)

adat = json.dumps(tortenetek, ensure_ascii=False).replace("</", "<\\/")
html = (ALAP / "sablon.html").read_text(encoding="utf-8").replace("/*ADAT*/[]", adat).replace("/*MINTA*/", minta_svg())
(ALAP / "index.html").write_text(html, encoding="utf-8")
print("kesz:", ALAP / "index.html", len(html), "bajt;", [(t["cim"], len(t["p"]), t["perc"]) for t in tortenetek])
