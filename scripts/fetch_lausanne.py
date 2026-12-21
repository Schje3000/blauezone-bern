"""Holt die Parkierungsdaten der Stadt Lausanne und speichert sie als WGS84-GeoJSON.

Quelle: Ville de Lausanne, Service de la mobilité et de l'aménagement des espaces publics,
Datensatz "Stationnement" (viageo.ch, opendata.swiss). Nutzung frei mit Quellenangabe,
kommerzielle Nutzung erlaubt. Die Stadt bietet keinen Kartendienst an, nur ein ZIP mit CSV
und Shapefiles. Läuft wöchentlich über GitHub Actions.

Schreibt (jeweils nur bei Änderung):
  data/lausanne.geojson           Parkfelder (blaue Zone, gebührenpflichtig, weiss, P+R und Langzeit)
  data/lausanne-zonen.geojson     Umrisse der Macaron-Zonen
  data/lausanne-parkings.geojson  P+R und Langzeitparkplätze als Punkte (für die Parkhaus-Ebene)
"""
import csv, io, json, pathlib, re, sys, time, urllib.request, zipfile

URL = "https://viageo.ch/donnee/telecharger/200838"
DATA = pathlib.Path(__file__).resolve().parent.parent / "data"

# Typen der Stadt (Spalte "type") und ihre Ebene auf der Karte
KIND = {"1": "blau", "3": "paid", "4": "paid", "5": "weiss", "8": "lang", "9": "lang", "10": "lang"}


def lv95_to_wgs84(e, n):
    """Näherungsformel von swisstopo (Genauigkeit etwa 1 m)."""
    y = (e - 2600000) / 1e6
    x = (n - 1200000) / 1e6
    lam = 2.6779094 + 4.728982 * y + 0.791484 * y * x + 0.1306 * y * x * x - 0.0436 * y ** 3
    phi = 16.9023892 + 3.238272 * x - 0.270978 * y * y - 0.002528 * x * x - 0.0447 * y * y * x - 0.0140 * x ** 3
    return [round(lam * 100 / 36, 6), round(phi * 100 / 36, 6)]


def ring(txt):
    pts = []
    for pair in txt.split(","):
        v = pair.split()
        if len(v) >= 2:
            p = lv95_to_wgs84(float(v[0]), float(v[1]))
            if not pts or pts[-1] != p:
                pts.append(p)
    return pts


def wkt(s):
    """POINT, POLYGON und MULTIPOLYGON aus WKT in GeoJSON (WGS84)."""
    s = (s or "").strip()
    t = s.split("(", 1)[0].strip().upper()
    if t == "POINT":
        v = re.findall(r"[-\d.]+", s)
        return {"type": "Point", "coordinates": lv95_to_wgs84(float(v[0]), float(v[1]))}
    if t in ("POLYGON", "MULTIPOLYGON"):
        polys = []
        for poly in re.findall(r"\(\s*(\([^()]*\)(?:\s*,\s*\([^()]*\))*)\s*\)", s):
            rs = [ring(r) for r in re.findall(r"\(([^()]*)\)", poly)]
            rs = [r for r in rs if len(r) >= 4]
            if rs:
                polys.append(rs)
        if not polys:
            return None
        return {"type": "Polygon", "coordinates": polys[0]} if len(polys) == 1 else {"type": "MultiPolygon", "coordinates": polys}
    return None


def rows(z, name):
    with z.open(name) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";"))


def mins(d):
    """"3h" -> 180, "30 min" -> 30, "1 jour" -> 1440, sonst None."""
    d = (d or "").strip().lower()
    m = re.match(r"(\d+)\s*(h|min|jour)", d)
    if not m:
        return None
    return int(m.group(1)) * {"h": 60, "min": 1, "jour": 1440}[m.group(2)]


def centroid(g):
    pts = [p for r in (g["coordinates"] if g["type"] == "Polygon" else [r for poly in g["coordinates"] for r in poly][:1]) for p in r]
    return [sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)]


def save(name, obj):
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    out = DATA / name
    if out.exists() and out.read_text(encoding="utf-8") == text:
        print(f"{name}: keine Änderung.")
        return
    DATA.mkdir(exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"{name}: gespeichert ({len(obj['features'])} Features)")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; blauezonen.ch Datenabgleich; +https://blauezonen.ch)"})
    for i in range(3):
        try:
            raw = urllib.request.urlopen(req, timeout=180).read()
            break
        except Exception as e:
            if i == 2:
                sys.exit(f"Download fehlgeschlagen: {e}")
            time.sleep(20 * (i + 1))
    z = zipfile.ZipFile(io.BytesIO(raw))

    feats, lang = [], {}
    for r in rows(z, "stationnement_parking.csv"):
        k = KIND.get((r.get("type") or "").strip())
        g = wkt(r.get("geometry"))
        if not k or not g:
            continue
        n = int(float(r.get("nb_places") or 0) or 0) or 1
        p = {"k": k, "n": n}
        d = mins(r.get("duree_max"))
        if d and k in ("paid", "weiss"):
            p["d"] = d
        if r.get("type") == "3":
            p["m"] = 1  # gebührenpflichtig, mit Macaron der Zone befreit
        if k == "lang":
            nom = re.sub(r"\s+", " ", (r.get("nom") or "")).strip()
            p["t"] = "P+R" if r.get("type") == "8" else "Langzeit"
            if nom:
                p["nom"] = nom
                key = re.sub(r"^(P\+R|PLD)\s+(du\s+)?", "", nom)  # "PLD Vélodrome" und "PLD du Vélodrome" sind derselbe Platz
                a = lang.setdefault((p["t"], key), {"cap": 0, "pts": [], "t": p["t"], "n": key})
                a["cap"] += n
                a["pts"].append(centroid(g))
        feats.append({"type": "Feature", "geometry": g, "properties": p})

    blue = sum(f["properties"]["n"] for f in feats if f["properties"]["k"] == "blau")
    if blue < 3000:
        sys.exit(f"Nur {blue} blaue Plätze, Dateien bleiben unverändert.")
    feats.sort(key=lambda f: json.dumps(f["geometry"]["coordinates"])[:40])

    zones = []
    for r in rows(z, "stationnement_macaron.csv"):
        if "rim" not in (r.get("type_txt") or ""):  # nur "Périmètre des zones"
            continue
        g = wkt(r.get("geometry"))
        if g and r.get("macaron"):
            zones.append({"type": "Feature", "geometry": g, "properties": {"z": r["macaron"].strip(), "nom": (r.get("nom") or "").strip()}})
    if len(zones) < 10:
        sys.exit(f"Nur {len(zones)} Macaron-Zonen, Dateien bleiben unverändert.")
    zones.sort(key=lambda f: f["properties"]["z"])

    parks = []
    for _, a in sorted(lang.items()):
        if a["cap"] < 20:  # kleine Restflächen gehören nicht in die Parkhaus-Ebene
            continue
        c = [round(sum(p[0] for p in a["pts"]) / len(a["pts"]), 6), round(sum(p[1] for p in a["pts"]) / len(a["pts"]), 6)]
        name = ("P+R " if a["t"] == "P+R" else "") + a["n"][0].upper() + a["n"][1:]  # P+R und Langzeitplatz tragen teils denselben Namen
        parks.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": c},
                      "properties": {"n": name, "cap": a["cap"], "kind": "P+R" if a["t"] == "P+R" else "Langzeitparkplatz"}})

    save("lausanne.geojson", {"type": "FeatureCollection", "features": feats})
    save("lausanne-zonen.geojson", {"type": "FeatureCollection", "features": zones})
    save("lausanne-parkings.geojson", {"type": "FeatureCollection", "features": parks})
    agg = {}
    for f in feats:
        agg[f["properties"]["k"]] = agg.get(f["properties"]["k"], 0) + f["properties"]["n"]
    print("Plätze je Ebene:", agg, "| Zonen:", len(zones), "| P+R und Langzeit:", len(parks))


if __name__ == "__main__":
    main()
