"""Holt die öffentlichen Parkfelder der Stadt Biel/Bienne und speichert sie als WGS84-GeoJSON.

Quelle: Stadt Biel, Infrastruktur und Mobilität, Datensatz E312 Öffentliche Parkfelder
(opendata.swiss, Nutzung mit Quellenangabe). Läuft monatlich über GitHub Actions.
Schreibt data/biel.geojson nur, wenn sich der Inhalt geändert hat.
"""
import json, pathlib, sys, urllib.request

URL = "https://sig.biel-bienne.ch/datastore/E312_Oeffentliche_Parkfelder-Stationnement_publique/e312_oeffentliche_parkfelder.json"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "biel.geojson"


def lv95_to_wgs84(e, n):
    """Näherungsformel von swisstopo (Genauigkeit etwa 1 m)."""
    y = (e - 2600000) / 1e6
    x = (n - 1200000) / 1e6
    lam = 2.6779094 + 4.728982 * y + 0.791484 * y * x + 0.1306 * y * x * x - 0.0436 * y ** 3
    phi = 16.9023892 + 3.238272 * x - 0.270978 * y * y - 0.002528 * x * x - 0.0447 * y * y * x - 0.0140 * x ** 3
    return [round(lam * 100 / 36, 6), round(phi * 100 / 36, 6)]


def conv(c):
    return lv95_to_wgs84(*c[:2]) if isinstance(c[0], (int, float)) else [conv(x) for x in c]


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "blauezonen.ch Datenabgleich"})
    raw = json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8-sig"))
    fc = raw.get("oeffentliche_parkfelder", raw)
    feats = []
    for f in fc["features"]:
        p = f.get("properties") or {}
        farbe = p.get("farbe")
        if farbe not in ("blau", "weiss") or not f.get("geometry"):
            continue
        if farbe == "weiss" and (p.get("parkfelder_nutzung") or "").strip() != "PKW":
            continue
        g = f["geometry"]
        feats.append({"type": "Feature", "geometry": {"type": g["type"], "coordinates": conv(g["coordinates"])},
                      "properties": {"farbe": farbe, "n": p.get("anzahl_parkplaetze") or 1, "stand": p.get("aktualitaet")}})
    if len([f for f in feats if f["properties"]["farbe"] == "blau"]) < 500:
        sys.exit("Zu wenige blaue Felder, Datei bleibt unverändert.")
    feats.sort(key=lambda f: json.dumps(f["geometry"]["coordinates"][0][0]))
    text = json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False, separators=(",", ":"))
    if OUT.exists() and OUT.read_text(encoding="utf-8") == text:
        print("Keine Änderung.")
        return
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"Gespeichert: {len(feats)} Flächen")


if __name__ == "__main__":
    main()
