"""Holt die Autoparkplätze der SBB (P+Rail) aus dem Datensatz "Bike and Car Parking"
von opentransportdata.swiss und schreibt eine kleine Kopie nach data/prail.json.

Die Download-Adresse ändert sich mit jeder Aktualisierung, deshalb wird sie aus der
Datensatzseite gelesen. Nutzungsbedingungen: freie Nutzung mit Quellenangabe.
Die Datei wird nur geschrieben, wenn sich der Inhalt geändert hat.
"""
import datetime, json, pathlib, re, sys, urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "prail.json"
PAGE = "https://data.opentransportdata.swiss/dataset/bike-and-car-parking"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "blauezonen.ch Datenabgleich"})
    return urllib.request.urlopen(req, timeout=180).read()


def main():
    html = get(PAGE).decode("utf-8", "replace")
    m = re.search(r'href="((?:https://data\.opentransportdata\.swiss)?/dataset/[^"]+/download/bike-and-car-parking\.json)"', html)
    if not m:
        sys.exit("Download-Link nicht gefunden, nichts geschrieben.")
    url = m.group(1) if m.group(1).startswith("http") else "https://data.opentransportdata.swiss" + m.group(1)
    data = json.loads(get(url))
    out = []
    for f in data.get("features") or []:
        p = f.get("properties") or {}
        if p.get("parkingFacilityCategory") != "CAR" or p.get("publicAccess") is False:
            continue
        g = f.get("geometry") or {}
        pts = [x for x in (g.get("geometries") or [g]) if x and x.get("type") == "Point"]
        if not pts:
            continue
        lng, lat = pts[0]["coordinates"][:2]
        cap = sum(int(c.get("total") or 0) for c in (p.get("capacities") or []) if c.get("categoryType") in ("STANDARD", "DISABLED_PARKING_SPACE"))
        a = p.get("address") or {}
        day = (p.get("pricingModel") or {}).get("maximumDayPrice")
        out.append([str(p.get("displayName") or "").strip(),
                    " ".join(x for x in [str(a.get("addressLine") or "").strip(), str(a.get("postalCode") or "").strip(), str(a.get("city") or "").strip()] if x),
                    round(lat, 6), round(lng, 6), cap or None,
                    round(day / 100, 2) if isinstance(day, (int, float)) and day > 0 else None,
                    "rail" if p.get("parkingFacilityType") == "PARK_AND_RAIL" else "park"])
    if len(out) < 500:
        sys.exit(f"Nur {len(out)} Parkplätze gefunden, nichts geschrieben.")
    out.sort(key=lambda x: (x[0], x[2]))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if old.get("list") == out:
        print("P+Rail unverändert.")
        return
    OUT.write_text(json.dumps({"stand": datetime.date.today().isoformat(), "list": out}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("P+Rail:", len(out), "Parkplätze")


if __name__ == "__main__":
    main()
