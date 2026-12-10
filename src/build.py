# Erzeugt die statischen Seiten aus den Vorlagen in src/.
# Aufruf im Repo-Ordner: python3 src/build.py
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE_URL = "https://blauezonen.ch"

# Reihenfolge nach Suchvolumen (Seobility, google.ch)
# Live-Städte zuerst, danach Städte mit offenen Felddaten in Vorbereitung.
# Städte ohne offene Felddaten (Basel, Winterthur) bleiben weg, bis es Daten gibt.
CITIES = [
    {"key": "bern", "name": "Bern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [46.948, 7.447]},
    {"key": "luzern", "name": "Luzern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [47.0502, 8.3093]},
    {"key": "zuerich", "name": "Zürich", "live": False, "short": "Demnächst", "note": "In Vorbereitung", "center": [47.3769, 8.5417]},
    {"key": "stgallen", "name": "St. Gallen", "live": False, "short": "Demnächst", "note": "In Vorbereitung", "center": [47.4245, 9.3767]},
    {"key": "biel", "name": "Biel/Bienne", "live": False, "short": "Demnächst", "note": "In Vorbereitung", "center": [47.1368, 7.2468]},
]

CITY_CONF = {
    "bern": {
        "key": "bern", "name": "Bern", "center": [46.948, 7.447], "zoom": 15,
        "source": "Geodaten Stadt Bern",
        "order": {"url": "https://www.bern.ch/politik-und-verwaltung/stadtverwaltung/sue/polizeiinspektorat/orts-und-gewerbepolizei/parkkarten", "by": "Polizeiinspektorat Stadt Bern"},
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
        "order": {"url": "https://www.stadtluzern.ch/dienstleistungeninformation/27083", "by": "Stadt Luzern, Parkbewilligung"},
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


INFO = {
    "bern": {
        "felder": "rund 11 100", "zonen": "31", "zonen_txt": "Parkkartenzonen",
        "zones": ["3000", "3003", "3004", "3004/1", "3004/2", "3004/3", "3005", "3006", "3006/1", "3006/2", "3006/3", "3006/4", "3006/5", "3006/6", "3007/1", "3007/2", "3007/3", "3007/4", "3008/1", "3008/2", "3008/3", "3011", "3012", "3013", "3014", "3014/1", "3018", "3018/11", "3027", "3027/2", "3027/3"],
        "zone_intro": "Die Berner Parkkartenzonen sind nach Postleitzahl benannt. In den Geodaten der Stadt gibt es diese Zonen:",
        "sunday": "In den Daten der Stadt Bern tragen einzelne Parkkartenzonen den Vermerk „auch sonntags“. Die Karte zeigt ihn im Popup an. Was genau gilt, steht auf der Zusatztafel vor Ort.",
        "karten": '<p>Wer in einer Berner Parkkartenzone wohnt, kann bei der Stadt eine Parkkarte für Anwohnende beantragen. Für Besuch gibt die Stadt Parkkarten für Besucherinnen und Besucher ab. Mit einer gültigen Karte darfst du in der entsprechenden Zone länger als eine Stunde parkieren. Bedingungen und Preise legt die Stadt fest:</p>\n<ul><li><a href="https://www.bern.ch/themen/mobilitat-und-verkehr/motorrad-und-auto/parkieren/parkkartenzonen" target="_blank" rel="noopener">Parkkarten Quartiere (Stadt Bern)</a></li><li><a href="https://www.bern.ch/themen/mobilitat-und-verkehr/motorrad-und-auto/parkieren/parkkarten-fuer-besucherinnen-und-besucher" target="_blank" rel="noopener">Parkkarten für Besucherinnen und Besucher (Stadt Bern)</a></li></ul>',
        "laenger": "Mit einer Parkkarte der Stadt Bern, die für deine Zone gilt, zum Beispiel als Anwohnerin oder Anwohner oder mit einer Parkkarte für Besucherinnen und Besucher. Ohne Karte bleiben weiss markierte, gebührenpflichtige Felder oder ein Parkhaus.",
    },
    "luzern": {
        "felder": "rund 1 600", "zonen": "15", "zonen_txt": "Parkkartenzonen (A bis U und Z)",
        "zones": ["A", "B", "C", "D", "E", "F", "H", "K", "M", "N", "R", "S", "T", "U", "Z"],
        "zone_intro": "Die Stadt Luzern teilt den Parkraum in Zonen mit Buchstaben ein. In den Geodaten der Stadt gibt es diese Zonen:",
        "sunday": "",
        "karten": '<p>Laut Stadt Luzern darfst du in den meisten Zonen A bis U auf blau markierten Feldern eine Stunde mit der Parkscheibe parkieren. Parkkarten für Anwohnende und ansässige Geschäftsbetriebe gelten nur auf blauen Feldern, ausser in den Zonen A und D. In der Zone Z, weiter vom Zentrum entfernt, parkierst du auf weiss markierten Feldern in der Regel drei oder fünf Stunden mit der Parkscheibe. Dauerparkkarten gibt es digital über die Parkingpay-App.</p>\n<ul><li><a href="https://www.stadtluzern.ch/dienstleistungeninformation/42" target="_blank" rel="noopener">Öffentliche Parkplätze (Stadt Luzern)</a></li><li><a href="https://www.stadtluzern.ch/dienstleistungeninformation/27083" target="_blank" rel="noopener">Parkbewilligung (Stadt Luzern)</a></li></ul>',
        "laenger": "Mit einer Parkkarte der Stadt Luzern, die für deine Zone gilt. In der Zone Z sind auf weiss markierten Feldern mit Parkscheibe meist drei oder fünf Stunden erlaubt. Sonst bleiben Felder mit Parkuhr oder ein Parkhaus.",
    },
}


def faq(key):
    n = CITY_CONF[key]["name"]; i = INFO[key]
    so = "An Sonntagen und allgemeinen Feiertagen gilt die Beschränkung der blauen Zone nicht, ausser eine Zusatztafel sagt etwas anderes."
    if i["sunday"]:
        so += " " + i["sunday"]
    return [
        (f"Wie lange darf ich in der blauen Zone in {n} parkieren?", "An Werktagen von 8.00 bis 19.00 Uhr eine Stunde. Du stellst die Parkscheibe auf den nächsten Halbstunden-Strich nach deiner Ankunft, ab dort zählt die Stunde. Je nach Ankunft sind das 61 bis 90 Minuten."),
        ("Brauche ich am Samstag eine Parkscheibe?", "Ja. Der Samstag gilt als Werktag. Die Parkscheibe ist also auch samstags von 8.00 bis 19.00 Uhr nötig."),
        ("Und am Sonntag und an Feiertagen?", so),
        ("Was gilt über Mittag?", "Wer zwischen 11.30 und 13.29 Uhr ankommt, darf bis 14.30 Uhr bleiben."),
        ("Was gilt am Abend und in der Nacht?", "Wer zwischen 18.00 und 7.59 Uhr ankommt, darf bis 9.00 Uhr am Morgen des nächsten Werktags bleiben. Zwischen 19.00 und 8.00 Uhr brauchst du keine Parkscheibe, wenn du vor 8.00 Uhr wegfährst."),
        ("Wie kann ich länger als eine Stunde parkieren?", i["laenger"]),
    ]


def info_html(key):
    import html as H
    c = CITY_CONF[key]; n = c["name"]; i = INFO[key]
    qa = faq(key)
    others = "".join(f'<li><a href="/{x["key"]}/">Blaue Zone {H.escape(x["name"])}</a></li>' for x in CITIES if x["live"] and x["key"] != key)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return f"""<section class="info" id="info" aria-labelledby="infoH1">
<div class="in">
<button class="sheethead" id="sheetHead" type="button" aria-controls="info" aria-expanded="false"><span class="bar" aria-hidden="true"></span><span class="lbl"><span id="shTxt" data-closed="Infos zur blauen Zone in {n}">Infos zur blauen Zone in {n}</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg></span></button>
<h1 id="infoH1">Blaue Zone {n}: Karte aller blauen Parkfelder</h1>
<p class="lead2">Die Karte oben zeigt alle blau markierten Parkfelder der Stadt {n}, live aus den Geodaten der Stadt. Tippe auf ein Feld für Adresse, Parkkartenzone und Route. Mit „Wie lange darf ich parkieren?“ rechnest du aus, bis wann deine Parkscheibe gilt.</p>
<div class="stats">
<div><b>{i["felder"]}</b><span>blaue Parkfelder</span></div>
<div><b>{i["zonen"]}</b><span>{i["zonen_txt"]}</span></div>
<div><b>1 Std.</b><span>mit Parkscheibe, werktags</span></div>
</div>
<p class="srcnote" style="margin-top:4px!important">Zahlen: {c["source"]}, Stand Dezember 2026.</p>

<h2>Die Regeln der blauen Zone</h2>
<p>An Werktagen, also Montag bis Samstag, brauchst du von 8.00 bis 19.00 Uhr eine Parkscheibe. Du stellst sie nicht auf die genaue Ankunftszeit, sondern auf den nächsten Halbstunden-Strich. Ab dort darfst du eine Stunde bleiben.</p>
<table class="rtab">
<thead><tr><th>Ankunft</th><th>Scheibe auf</th><th>Wegfahren bis</th></tr></thead>
<tbody>
<tr><td>9.05 Uhr</td><td>9.30 Uhr</td><td>10.30 Uhr</td></tr>
<tr><td>11.40 Uhr</td><td>12.00 Uhr</td><td>14.30 Uhr (Mittagsregel)</td></tr>
<tr><td>17.45 Uhr</td><td>18.00 Uhr</td><td>19.00 Uhr</td></tr>
<tr><td>18.15 Uhr</td><td>18.30 Uhr</td><td>9.00 Uhr am nächsten Werktag</td></tr>
</tbody>
</table>

<h2>Samstag, Sonntag und Feiertage</h2>
<p>Der Samstag ist ein Werktag, die Parkscheibe gilt also auch dann. An Sonntagen und allgemeinen Feiertagen gilt die Beschränkung nicht, ausser eine Zusatztafel sagt etwas anderes.{(" " + i["sunday"]) if i["sunday"] else ""}</p>

<h2>Parkkarten in {n}</h2>
{i["karten"]}

<h2>Parkkartenzonen in {n}</h2>
<p>{i["zone_intro"]}</p>
<ul class="zchips">{"".join(f'<li><button type="button" data-zone="{H.escape(z)}" aria-label="Zone {H.escape(z)} auf der Karte zeigen">{H.escape(z)}</button></li>' for z in i["zones"])}</ul>
<p>Tippe auf eine Zone, um sie auf der Karte zu sehen. Unter „Karte und Ebenen“ blendest du alle Zonen ein, und bei einer Adresssuche zeigt die Karte, in welcher Zone der Ort liegt.</p>

<h2>Häufige Fragen</h2>
<div class="faq">
{"".join(f"<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>" for q, a in qa)}
</div>

<h2>Weitere Städte</h2>
<ul class="links">{others}<li><a class="alt" href="/">Alle Städte</a></li></ul>

<p class="srcnote">Quellen: {c["source"]} (live abgefragt), Signalisationsverordnung (SSV) Art. 48 und Anhang 3. Alle Angaben ohne Gewähr, massgebend ist die Signalisation vor Ort. Blaue Zone ist kein Angebot der Stadt {n}.</p>
<div class="sheetfoot"><button type="button" data-legal="impressum">Impressum</button><button type="button" data-legal="datenschutz">Datenschutz</button><button type="button" data-legal="haftung">Haftung und Quellen</button><span>Kein Angebot der Stadt {n}</span></div>
</div>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</section>"""


def city_page(key):
    c = CITY_CONF[key]
    conf = {k: c[k] for k in ("key", "name", "center", "zoom", "source", "src", "zones", "order")}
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
        "{{INFO}}": info_html(key), "{{NAME}}": c["name"], "{{SOURCE}}": c["source"], "{{LEGAL}}": LEGAL,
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
