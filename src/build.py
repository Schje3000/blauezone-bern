# Erzeugt die statischen Seiten aus den Vorlagen in src/.
# Aufruf im Repo-Ordner: python3 src/build.py
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE_URL = "https://blauezone-bern.netlify.app"

# Reihenfolge nach Suchvolumen (Seobility, google.ch)
CITIES = [
    {"key": "zuerich", "name": "Zürich", "live": False, "short": "Bald", "note": "Daten werden geprüft", "center": [47.3769, 8.5417]},
    {"key": "bern", "name": "Bern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [46.948, 7.447]},
    {"key": "basel", "name": "Basel", "live": False, "short": "Keine Lagedaten", "note": "Noch keine offenen Lagedaten", "center": [47.5596, 7.5886]},
    {"key": "stgallen", "name": "St. Gallen", "live": False, "short": "Bald", "note": "Daten werden geprüft", "center": [47.4245, 9.3767]},
    {"key": "winterthur", "name": "Winterthur", "live": False, "short": "Keine Felddaten", "note": "Noch keine offenen Felddaten", "center": [47.4988, 8.7237]},
    {"key": "luzern", "name": "Luzern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [47.0502, 8.3093]},
    {"key": "biel", "name": "Biel/Bienne", "live": False, "short": "Bald", "note": "Daten werden geprüft", "center": [47.1368, 7.2468]},
]

CITY_CONF = {
    "bern": {
        "key": "bern", "name": "Bern", "center": [46.948, 7.447], "zoom": 15,
        "source": "Geodaten Stadt Bern",
        "src": {"url": "https://map.bern.ch/arcgis/rest/services/Geoportal/Parkplaetze_oeffentlich/MapServer/12",
                "fields": "Objectid,Art_beschrieb,Anzahl_parkfelder,Lage_beschrieb,Bemerkung,Letzte_Aenderung", "oid": "Objectid"},
        "zones": {"url": "https://map.bern.ch/arcgis/rest/services/Geoportal/Parkkartenzonen/MapServer/1",
                  "fields": "Objectid,PKZ_name,Info_beschrieb", "oid": "Objectid"},
        "layers": [
            {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "layer": 12},
            {"key": "weiss", "name": "Weiss mit Anwohnerkarte", "color": "#8a97a6", "on": False, "layer": 13},
            {"key": "kurz", "name": "Weiss Kurzzeit", "color": "#7a5bc7", "on": False, "layer": 14},
            {"key": "paid", "name": "Gebührenpflichtig", "color": "#e07a1f", "on": False, "layer": 11},
        ],
        "title": "Blaue Zone Bern: Karte aller blauen Parkfelder",
        "desc": "Interaktive Karte aller blauen Parkfelder in der Stadt Bern, mit Parkkartenzonen, Adresssuche und Parkscheiben-Rechner. Live-Daten der Stadt Bern.",
        "ogdesc": "Wo darf ich in Bern mit Parkscheibe parkieren und wie lange? Karte aller blauen Parkfelder mit Parkscheiben-Rechner.",
    },
    "luzern": {
        "key": "luzern", "name": "Luzern", "center": [47.0502, 8.3093], "zoom": 15,
        "source": "Geodaten Stadt Luzern",
        "src": {"url": "https://map.stadtluzern.ch/server/rest/services/OGD/oeffentlicher_parkplatz/MapServer/13",
                "fields": "OBJECTID,PP_TYP_TEXT,PP_ZAHL,BETRIEBSKONZEPT_TEXT,GEBUEHR_TEXT,BEMERKUNG", "oid": "OBJECTID"},
        "zones": {"url": "https://map.stadtluzern.ch/server/rest/services/OGD/parkkartenzone/MapServer/14",
                  "fields": "OBJECTID,NAME,PP_TYP_TEXT", "oid": "OBJECTID"},
        "layers": [
            {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "where": "PP_TYP_TEXT LIKE 'blau%'"},
            {"key": "weiss", "name": "Weiss mit Parkscheibe", "color": "#8a97a6", "on": False, "where": "PP_TYP_TEXT LIKE 'weiss%Parkscheibe%'"},
            {"key": "paid", "name": "Weiss mit Parkuhr", "color": "#e07a1f", "on": False, "where": "PP_TYP_TEXT LIKE 'weiss%Parkuhr%'"},
        ],
        "title": "Blaue Zone Luzern: Karte aller blauen Parkfelder",
        "desc": "Interaktive Karte aller blauen Parkfelder in der Stadt Luzern, mit Parkkartenzonen, Adresssuche und Parkscheiben-Rechner. Live-Daten der Stadt Luzern.",
        "ogdesc": "Wo darf ich in Luzern mit Parkscheibe parkieren und wie lange? Karte aller blauen Parkfelder mit Parkscheiben-Rechner.",
    },
}

LEGAL = """<div class="modal" id="legalModal">
  <div class="dialog" role="dialog" aria-modal="true" aria-label="Impressum und Datenschutz">
    <div class="cardhead" style="align-items:center">
      <div class="tabs" role="tablist">
        <button role="tab" data-tab="impressum">Impressum</button>
        <button role="tab" data-tab="datenschutz">Datenschutz</button>
        <button role="tab" data-tab="haftung">Haftung<span class="hidem"> und Quellen</span></button>
      </div>
      <button class="x" data-close aria-label="Schliessen" style="width:40px;height:40px">×</button>
    </div>
    <div class="tabpane" data-pane="impressum">
      <h2>Impressum</h2>
      <p><b>Verantwortlich für den Inhalt</b><br>Jeremie Schmid<br>Eigerstrasse 6<br>3007 Bern, Schweiz<br>E-Mail: <a href="mailto:jeremie.schmid@gmail.com">jeremie.schmid@gmail.com</a></p>
      <p>Blaue Zone ist ein privates, nicht kommerzielles Projekt. Es ist kein Angebot der Städte Bern und Luzern und steht in keiner Verbindung zu ihnen.</p>
      <p>Freiwillige Unterstützung über TWINT oder Buy Me a Coffee ist eine Spende ohne Gegenleistung.</p>
    </div>
    <div class="tabpane" data-pane="datenschutz">
      <h2>Datenschutz</h2>
      <p>Diese Seite setzt keine Cookies, hat kein Tracking und speichert selbst keine Personendaten. Nur deine gewählte Hintergrundkarte und die zuletzt angesehene Stadt bleiben in deinem Browser gespeichert (localStorage).</p>
      <p><b>Hosting:</b> Die Seite liegt bei Netlify, Inc. in den USA. Netlify protokolliert technische Zugriffsdaten wie IP-Adresse, Zeitpunkt und Browser, um die Seite auszuliefern und zu schützen. Netlify ist nach eigenen Angaben unter dem Swiss-U.S. Data Privacy Framework zertifiziert. Für zertifizierte US-Unternehmen anerkennt der Bundesrat seit dem 15. September 2024 ein angemessenes Datenschutzniveau.</p>
      <p><b>Karten und Daten:</b> Beim Laden ruft dein Browser die Parkfelder direkt bei der jeweiligen Stadt ab (map.bern.ch oder map.stadtluzern.ch) und die Hintergrundkarten bei swisstopo (wmts.geo.admin.ch). Für die Adresssuche und die Adresse im Popup geht deine Eingabe beziehungsweise der angeklickte Punkt an geo.admin.ch, die Geodateninfrastruktur des Bundes. Diese Stellen in der Schweiz sehen dabei deine IP-Adresse.</p>
      <p><b>Weiterleitungen:</b> Erst wenn du darauf tippst, öffnet sich Google Maps (Route) oder die Spendenseite von TWINT oder Buy Me a Coffee. Dort gelten deren Datenschutzbestimmungen.</p>
      <p>Dein Standort wird nur in deinem Browser verwendet und nicht übertragen. Fragen: <a href="mailto:jeremie.schmid@gmail.com">jeremie.schmid@gmail.com</a></p>
    </div>
    <div class="tabpane" data-pane="haftung">
      <h2>Haftung und Quellen</h2>
      <p>Alle Angaben ohne Gewähr. Massgebend ist immer die Signalisation vor Ort. Für Bussen wird keine Haftung übernommen.</p>
      <p><b>Bern:</b> Geodaten Stadt Bern (Parkplätze öffentlich, Parkkartenzonen), bei jedem Aufruf live abgefragt<span id="standTxt-bern"></span>. Die Stadt Bern übernimmt keine Gewähr für diese Daten; rechtsverbindliche Auskünfte erteilen die Behörden.</p>
      <p><b>Luzern:</b> Geodaten Stadt Luzern, Geoinformationszentrum (Öffentlicher Parkplatz, Parkkartenzonen), bei jedem Aufruf live abgefragt.</p>
      <p><b>Adressen:</b> Gebäude- und Wohnungsregister und amtliches Strassenverzeichnis über geo.admin.ch. <b>Karten:</b> © swisstopo (Luftbild, Landeskarte). <b>Regeln:</b> Signalisationsverordnung (SSV), Art. 48 und Anhang 3.</p>
      <p>Schrift: Barlow (SIL Open Font License). Kartenbibliothek: Leaflet (BSD-Lizenz).</p>
    </div>
  </div>
</div>"""


def city_page(key):
    c = CITY_CONF[key]
    conf = {k: c[k] for k in ("key", "name", "center", "zoom", "source", "src", "zones")}
    layers = []
    for l in c["layers"]:
        d = {k: l[k] for k in ("key", "name", "color", "on")}
        d["where"] = l.get("where", "1=1")
        layers.append(d)
    conf["layers"] = layers
    if key == "bern":  # Bern hat je Art einen eigenen Layer
        conf["src"] = dict(c["src"])
        conf["src"]["url"] = conf["src"]["url"].rsplit("/", 1)[0]
        for l, src in zip(conf["layers"], c["layers"]):
            l["url"] = conf["src"]["url"] + "/" + str(src["layer"])
    t = (SRC / "app.html").read_text(encoding="utf-8")
    url = f"{BASE_URL}/{key}/"
    rep = {
        "{{TITLE}}": c["title"], "{{DESC}}": c["desc"], "{{OGDESC}}": c["ogdesc"], "{{URL}}": url,
        "{{NAME}}": c["name"], "{{SOURCE}}": c["source"], "{{LEGAL}}": LEGAL,
        "{{CITY_JSON}}": json.dumps(conf, ensure_ascii=False),
        "{{CITIES_JSON}}": json.dumps(CITIES, ensure_ascii=False),
    }
    for a, b in rep.items():
        t = t.replace(a, b)
    assert "{{" not in t, "Platzhalter übrig"
    out = ROOT / key / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(t, encoding="utf-8")
    return url


def home():
    t = (SRC / "home.html").read_text(encoding="utf-8")
    t = t.replace("{{LEGAL}}", LEGAL).replace("{{CITIES_JSON}}", json.dumps(CITIES, ensure_ascii=False)).replace("{{URL}}", BASE_URL + "/")
    assert "{{" not in t, "Platzhalter übrig"
    (ROOT / "index.html").write_text(t, encoding="utf-8")


def seo(urls):
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    items = "".join(f"  <url><loc>{u}</loc></url>\n" for u in [BASE_URL + "/"] + urls)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}</urlset>\n', encoding="utf-8")


if __name__ == "__main__":
    urls = [city_page(k) for k in CITY_CONF]
    home()
    seo(urls)
    print("gebaut:", ", ".join(["/"] + [u.replace(BASE_URL, "") for u in urls]))
