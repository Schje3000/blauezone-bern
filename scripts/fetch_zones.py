"""Wertet die Parkkartenzonen von Bern, Luzern und Genf (Macaron-Zonen) aus und schreibt data/zones.json.

Pro Zone: Zahl der blauen (Bern zusätzlich weissen) Parkfelder, Quartiere, Nachbarzonen,
Mittelpunkt, Ausdehnung und die nächsten Parkhäuser. Quelle sind die offenen Geodaten
der Städte. Die Zahlen ergeben sich so: Ein Feld zählt zu der Zone, in der sein
Mittelpunkt liegt. Läuft monatlich über GitHub Actions. Die Datei wird nur neu
geschrieben, wenn sich der Inhalt geändert hat (das Datum allein zählt nicht).
"""
import datetime, json, math, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "zones.json"
BE = "https://map.bern.ch/arcgis/rest/services/Geoportal/"
LU = "https://map.stadtluzern.ch/server/rest/services/OGD/"
GE = "https://vector.sitg.ge.ch/arcgis/rest/services/"

CITIES = {
    "bern": {
        "lat": 46.95, "nd": 30,
        "zones": {"url": BE + "Parkkartenzonen/MapServer/1", "where": "1=1", "fields": "PKZ_name,Info_beschrieb",
                  "name": lambda p: p.get("PKZ_name"), "sunday": lambda p: p.get("Info_beschrieb") == "Auch Sonntags"},
        "q": {"url": BE + "Statistische_Bezirke/MapServer/0", "field": "Name"},
        "layers": [
            {"key": "blau", "url": BE + "Parkplaetze_oeffentlich/MapServer/12", "where": "1=1", "fields": "Objectid,Anzahl_parkfelder", "n": "Anzahl_parkfelder"},
            {"key": "weiss", "url": BE + "Parkplaetze_oeffentlich/MapServer/13", "where": "1=1", "fields": "Objectid,Anzahl_parkfelder", "n": "Anzahl_parkfelder"},
        ],
        "gar": {"url": BE + "Parkhaeuser/MapServer/0", "fields": "Punktname,Divattr2", "name": "Punktname",
                "cap": lambda p: int(p["Divattr2"]) if str(p.get("Divattr2") or "").isdigit() else None},
    },
    "luzern": {
        "lat": 47.05, "nd": 30,
        "zones": {"url": LU + "parkkartenzone/MapServer/14", "where": "PP_TYP_TEXT LIKE '%blau%'", "fields": "NAME,PP_TYP_TEXT",
                  "name": lambda p: str(p.get("NAME") or "").replace("Zone ", "", 1).strip() or None, "sunday": lambda p: False},
        "q": {"url": LU + "statistische_quartiere_stadtkreise/MapServer/12", "field": "NAME"},
        "layers": [
            {"key": "blau", "url": LU + "oeffentlicher_parkplatz/MapServer/13", "where": "PP_TYP_TEXT LIKE 'blau%'", "fields": "OBJECTID,PP_ZAHL", "n": "PP_ZAHL"},
        ],
        "gar": {"url": LU + "oeffentliches_parkhaus/MapServer/0", "fields": "NAME,PP_ZAHL", "name": "NAME",
                "cap": lambda p: p.get("PP_ZAHL")},
    },
    "lausanne": {
        # Lausanne hat keinen Kartendienst, nur einen Download. scripts/fetch_lausanne.py legt die Daten vorher in data/ ab.
        "lat": 46.52, "nd": 30, "min": 3000,
        "zones": {"file": "lausanne-zonen.geojson", "name": lambda p: p.get("z"), "sunday": lambda p: False,
                  "quarters": lambda p: [x.strip() for x in str(p.get("nom") or "").split(" - ") if x.strip() and x.strip() != p.get("z")]},
        "q": None,
        "layers": [{"key": "blau", "file": "lausanne.geojson", "match": lambda p: p.get("k") == "blau", "n": "n"}],
        "gar": {"file": "lausanne-parkings.geojson", "name": "n", "cap": lambda p: p.get("cap")},
    },
    "geneve": {
        "lat": 46.2, "nd": 30, "min": 15000,
        "zones": {"url": GE + "OTC_MACARON/FeatureServer/0", "where": "1=1", "fields": "ZONE_MACARON,NOM_SECTEUR",
                  "name": lambda p: str(p.get("ZONE_MACARON") or "").strip() or None, "sunday": lambda p: False},
        "q": {"url": GE + "OCS_SOUS_SECTEURS_STATISTIQUES/FeatureServer/0", "field": "NOM_SOUS_SECTEUR"},
        "layers": [
            {"key": "blau", "url": GE + "OTC_STATIONNEMENT_V_PUBLIQUE/FeatureServer/0", "where": "TYPE_STATIONNEMENT = 'Gratuit 60 min'",
             "fields": "OBJECTID,NOMBRE_PLACES", "n": "NOMBRE_PLACES"},
        ],
        "gar": {"url": GE + "OTC_PARKING/FeatureServer/0", "fields": "NOM,NB_PL_PUBLIQUES", "name": "NOM",
                "where": "(VOCATION LIKE '%ublic%' AND INT_EXT <> 'Extérieur') OR VOCATION LIKE '%relais%' OR VOCATION LIKE 'CFF%'",
                "cap": lambda p: p.get("NB_PL_PUBLIQUES") or None},
    },
}


def get(url):
    """Mit drei Versuchen, weil einzelne Dienste Anfragen von GitHub zeitweise abweisen (403, 429, 5xx)."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; blauezonen.ch Datenabgleich; +https://blauezonen.ch)"})
    for i in range(3):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8"))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            if i == 2:
                raise RuntimeError(f"{e} bei {url.split('?')[0]}") from e
            time.sleep(20 * (i + 1))


def query(url, where, fields):
    """GeoJSON in WGS84, mit Paging, falls der Dienst nicht alles auf einmal liefert."""
    base = f"{url}/query?" + urllib.parse.urlencode({"where": where, "outFields": fields, "returnGeometry": "true", "outSR": 4326, "f": "geojson"})
    j = get(base)
    feats = j.get("features") or []
    more = lambda k: k.get("exceededTransferLimit") or (k.get("properties") or {}).get("exceededTransferLimit")
    if more(j):
        # Ungeordnete erste Seite verwerfen und sortiert von vorne laden, sonst drohen Lücken oder Doppelte
        feats, off = [], 0
        while True:
            k = get(base + f"&resultOffset={off}&resultRecordCount=1000&orderByFields=OBJECTID")
            f = k.get("features") or []
            if not f:
                break
            feats += f
            off += len(f)
            if not more(k):
                break
    return feats


def feats(spec, where="1=1", fields="*"):
    """Features eines Dienstes oder, bei "file", aus einer lokalen Datei in data/."""
    if spec.get("file"):
        fs = json.loads((OUT.parent / spec["file"]).read_text(encoding="utf-8"))["features"]
        return [f for f in fs if not spec.get("match") or spec["match"](f.get("properties") or {})]
    return query(spec["url"], where, fields)


def pip_ring(p, r):
    c = False
    j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i][0], r[i][1]
        xj, yj = r[j][0], r[j][1]
        if (yi > p[1]) != (yj > p[1]) and p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def pip_poly(p, rings):
    return pip_ring(p, rings[0]) and not any(pip_ring(p, h) for h in rings[1:])


def in_geom(p, g):
    if g["type"] == "Polygon":
        return pip_poly(p, g["coordinates"])
    if g["type"] == "MultiPolygon":
        return any(pip_poly(p, r) for r in g["coordinates"])
    return False


def rings(g):
    if g["type"] == "Polygon":
        return g["coordinates"]
    if g["type"] == "MultiPolygon":
        return [r for poly in g["coordinates"] for r in poly]
    return []


def rep(g):
    """Repräsentativer Punkt eines Felds (wie auf der Karte)."""
    c, t = g["coordinates"], g["type"]
    if t == "Point":
        return c
    if t == "MultiPoint":
        return c[0]
    if t == "LineString":
        return c[len(c) // 2]
    if t == "MultiLineString":
        return c[0][len(c[0]) // 2]
    r = c[0] if t == "Polygon" else c[0][0] if t == "MultiPolygon" else None
    if r:
        return [sum(q[0] for q in r) / len(r), sum(q[1] for q in r) / len(r)]
    return None


def stats(cfg):
    zf = []
    zc = cfg["zones"]
    for f in feats(zc, zc.get("where", "1=1"), zc.get("fields", "*")):
        p = f.get("properties") or {}
        name = zc["name"](p)
        if name and f.get("geometry"):
            zf.append({"name": name, "sunday": zc["sunday"](p), "g": f["geometry"], "qn": zc["quarters"](p) if zc.get("quarters") else []})
    qf = [{"n": str(f["properties"][cfg["q"]["field"]]).strip(), "g": f["geometry"]} for f in query(cfg["q"]["url"], "1=1", cfg["q"]["field"]) if f.get("geometry") and f["properties"].get(cfg["q"]["field"])] if cfg["q"] else []
    res, order = {}, []
    for z in zf:
        if z["name"] not in res:
            res[z["name"]] = {"sunday": False, "counts": {}, "quarters": {}, "pts": [], "geoms": []}
            order.append(z["name"])
        r = res[z["name"]]
        r["sunday"] = r["sunday"] or z["sunday"]
        r["geoms"].append(z["g"])
        for q in z["qn"]:  # Quartiernamen aus dem Zonennamen (Lausanne)
            r["quarters"].setdefault(q, 0)
    meta = {}
    for lay in cfg["layers"]:
        lf = feats(lay, lay.get("where", "1=1"), lay.get("fields", "*"))
        tot = inz = 0
        for f in lf:
            if not f.get("geometry"):
                continue
            p = rep(f["geometry"])
            if not p:
                continue
            n = int((f.get("properties") or {}).get(lay["n"]) or 0)
            tot += n
            z = next((z for z in zf if in_geom(p, z["g"])), None)
            if not z:
                continue
            inz += n
            r = res[z["name"]]
            r["counts"][lay["key"]] = r["counts"].get(lay["key"], 0) + n
            if lay["key"] == "blau":
                r["pts"].append((p, n))
            q = next((q for q in qf if in_geom(p, q["g"])), None)
            if q:
                r["quarters"][q["n"]] = r["quarters"].get(q["n"], 0) + n
        meta[lay["key"]] = {"tot": tot, "inz": inz, "features": len(lf)}
    # Nachbarzonen: Grenzen näher als cfg["nd"] Meter
    M = (111320 * math.cos(cfg["lat"] * math.pi / 180), 110540)

    def seg_d(p, a, b):
        ax, ay = (a[0] - p[0]) * M[0], (a[1] - p[1]) * M[1]
        bx, by = (b[0] - p[0]) * M[0], (b[1] - p[1]) * M[1]
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = max(0, min(1, -(ax * dx + ay * dy) / L)) if L else 0
        return math.hypot(ax + t * dx, ay + t * dy)

    for k in order:
        xs = [pt for g in res[k]["geoms"] for r in rings(g) for pt in r]
        res[k]["bb"] = [min(x[0] for x in xs), min(x[1] for x in xs), max(x[0] for x in xs), max(x[1] for x in xs)]

    def near(A, B):
        rb = [r for g in B["geoms"] for r in rings(g)]
        for g in A["geoms"]:
            for r in rings(g):
                for p in r:
                    for s in rb:
                        for j in range(1, len(s)):
                            if seg_d(p, s[j - 1], s[j]) < cfg["nd"]:
                                return True
        return False

    e = 0.0006
    for a in order:
        A = res[a]
        A["nb"] = []
        for b in order:
            if a == b:
                continue
            B = res[b]
            if A["bb"][0] - e > B["bb"][2] or B["bb"][0] - e > A["bb"][2] or A["bb"][1] - e > B["bb"][3] or B["bb"][1] - e > A["bb"][3]:
                continue
            if near(A, B):
                A["nb"].append(b)
    gs = []
    for f in feats(cfg["gar"], cfg["gar"].get("where", "1=1"), cfg["gar"].get("fields", "*")):
        p = f.get("properties") or {}
        if p.get(cfg["gar"]["name"]) and f.get("geometry"):
            gs.append({"n": str(p[cfg["gar"]["name"]]).strip(), "cap": cfg["gar"]["cap"](p), "ll": f["geometry"]["coordinates"]})
    out = []
    for k in order:
        r = res[k]
        w = sum(n for _, n in r["pts"]) or 1
        if r["pts"]:
            c = [sum(p[0] * n for p, n in r["pts"]) / w, sum(p[1] * n for p, n in r["pts"]) / w]
        else:
            c = [(r["bb"][0] + r["bb"][2]) / 2, (r["bb"][1] + r["bb"][3]) / 2]
        g3 = sorted(({"n": g["n"], "cap": g["cap"], "d": int(round(math.hypot((g["ll"][0] - c[0]) * M[0], (g["ll"][1] - c[1]) * M[1]) / 50) * 50)} for g in gs), key=lambda g: g["d"])
        g3 = [g for g in g3[:3] if g["d"] <= 2500]
        out.append({"name": k, "sunday": r["sunday"], "counts": r["counts"],
                    "quarters": sorted(([q, n] for q, n in r["quarters"].items()), key=lambda x: -x[1]),
                    "nb": sorted(r["nb"]), "center": [round(c[1], 5), round(c[0], 5)],
                    "bounds": [[round(r["bb"][1], 5), round(r["bb"][0], 5)], [round(r["bb"][3], 5), round(r["bb"][2], 5)]],
                    "garages": g3})
    return {"meta": meta, "zones": out}


def main():
    """Fällt eine Stadt aus, bleiben ihre bisherigen Daten stehen. Der Lauf schlägt nur fehl, wenn alle ausfallen."""
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    new, failed = {}, []
    for k, cfg in CITIES.items():
        try:
            v = stats(cfg)
            if not v["zones"] or v["meta"]["blau"]["tot"] < cfg.get("min", 5000 if k == "bern" else 800):
                raise RuntimeError(f"zu wenige Daten ({v['meta']})")
            new[k] = v
        except Exception as e:
            failed.append(k)
            print(f"::warning::Zonen {k}: {e}. Bisherige Daten bleiben stehen.")
            if k in old:
                new[k] = old[k]
    if len(failed) == len(CITIES):
        sys.exit("Alle Städte ausgefallen, nichts geschrieben.")
    if all(old.get(k) == v for k, v in new.items()):
        print("Zonendaten unverändert.")
        return
    data = {**{k: v for k, v in old.items() if k not in CITIES and k != "stand"}, "stand": datetime.date.today().isoformat(), **new}
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for k, v in new.items():
        print(k, len(v["zones"]), "Zonen,", v["meta"])


if __name__ == "__main__":
    main()
