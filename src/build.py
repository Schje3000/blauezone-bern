# Erzeugt die statischen Seiten aus den Vorlagen in src/.
# Aufruf im Repo-Ordner: python3 src/build.py
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from i18n import LANGS, PREFIX, HTMLLANG, OGLOCALE, LANGNAME, CITYNAME, APP, HOME, U
from i18n_cities import CONF_TR, CITY_NOTE, CITY_BADGE, INFO_TR, MAP_TERMS
from i18n_legal import legal
from garages import garages_conf
from i18n_zones import Z, ZCITY
from i18n_guide import G, SLUG as GSLUG

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE_URL = "https://blauezonen.ch"

# Reihenfolge nach Suchvolumen (Seobility, google.ch)
# Live-Städte zuerst, danach Städte mit offenen Felddaten in Vorbereitung.
# Städte ohne offene Felddaten (Basel, Winterthur) bleiben weg, bis es Daten gibt.
CITIES = [
    {"key": "bern", "name": "Bern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [46.948, 7.447], "r": 6.5},
    {"key": "luzern", "name": "Luzern", "live": True, "short": "Live", "note": "Blaue Felder und Parkkartenzonen", "center": [47.0502, 8.3093], "r": 4.5},
    {"key": "zuerich", "name": "Zürich", "live": True, "short": "Live", "note": "Blaue Felder und Parkstreifen", "center": [47.3769, 8.5417], "r": 7.5},
    {"key": "stgallen", "name": "St. Gallen", "live": True, "short": "Live", "note": "Erweiterte Blaue Zone", "badge": "Daten 2023", "center": [47.4245, 9.3767], "r": 5},
    {"key": "biel", "name": "Biel/Bienne", "live": True, "short": "Live", "note": "Blaue Felder, monatlich aktualisiert", "badge": "Monatlich", "center": [47.1368, 7.2468], "r": 4},
    {"key": "geneve", "name": "Genf", "live": True, "short": "Live", "note": "Blaue Felder und Macaron-Zonen", "center": [46.2017, 6.1466], "r": 9},
    {"key": "lausanne", "name": "Lausanne", "live": True, "short": "Live", "note": "Blaue Felder und Macaron-Zonen", "badge": "Wöchentlich", "center": [46.5197, 6.6323], "r": 5.5},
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
        "title": "Blaue Zone und Parkkarte Bern: Karte aller blauen Parkfelder",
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

CITY_CONF["stgallen"] = {
    "key": "stgallen", "name": "St. Gallen", "center": [47.4245, 9.3767], "zoom": 15,
    "source": "Daten Stadt St.Gallen",
    "stand": "5.7.2023",
    "order": {"url": "https://www.stadt.sg.ch/home/mobilitaet-verkehr/parkieren/parkzonen.html", "by": "Stadt St.Gallen", "label": "EBZ-Bewilligung ↗"},
    "blueSub": "Mo bis Sa, 8 bis 19 Uhr · über Nacht ohne Bewilligung nur 1× pro Woche",
    "night": "In der Erweiterten Blauen Zone von St. Gallen darfst du ohne Bewilligung nur einmal pro Kalenderwoche über Nacht (19 bis 8 Uhr) parkieren.",
    "src": {"type": "ods", "url": "https://daten.stadt.sg.ch/api/explore/v2.1/catalog/datasets/ppv-parkflaeche"},
    "zones": None,
    "layers": [
        {"key": "blau", "name": "Erweiterte Blaue Zone", "color": "#0a7cff", "on": True, "where": 'markierungsart="Erweiterte Blaue Zone"'},
        {"key": "weiss", "name": "Weisse Zone", "color": "#8a97a6", "on": False, "where": 'markierungsart="Weisse Zone (nicht bewirtschaftet)"'},
        {"key": "paid", "name": "Weiss mit Parkuhr", "color": "#e07a1f", "on": False, "where": 'markierungsart="Weiss (bewirtschaftet)"'},
    ],
    "title": "Blaue Zone St. Gallen: Karte aller blauen Parkfelder",
    "desc": "Interaktive Karte aller Parkfelder der Erweiterten Blauen Zone in St. Gallen, mit Adresssuche, Nachtregel und Parkscheiben-Rechner. Offene Daten der Stadt St.Gallen.",
    "ogdesc": "Wo darf ich in St. Gallen mit Parkscheibe parkieren und wie lange? Karte der Erweiterten Blauen Zone mit Parkscheiben-Rechner.",
}

CITY_CONF["zuerich"] = {
    "key": "zuerich", "name": "Zürich", "center": [47.3769, 8.5417], "zoom": 15,
    "source": "Geodaten Stadt Zürich",
    "order": {"url": "https://www.stadt-zuerich.ch/de/mobilitaet/parkieren/parkbewilligungen/anwohnerparkkarte.html", "by": "Stadt Zürich, Dienstabteilung Verkehr", "label": "Anwohnerparkkarte ↗"},
    "blueSub": "Mo bis Sa, 8 bis 19 Uhr · mit Anwohnerparkkarte des Postleitzahlkreises länger",
    "src": {"type": "wfs", "url": "https://www.ogd.stadt-zuerich.ch/wfs/geoportal/oeffentlich_zugaengliche_Parkplaetze_DAV"},
    "zones": None,
    "layers": [
        {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "parts": [
            {"typename": "oeff_strassenparkierung_dav_p", "prop": "art", "vals": ["Blaue Zone"]},
            {"typename": "oeff_strassenparkierung_dav_l", "prop": "typ", "vals": ["Blaue Zone"]}]},
        {"key": "weiss", "name": "Weiss mit Parkscheibe", "color": "#8a97a6", "on": False, "parts": [
            {"typename": "oeff_strassenparkierung_dav_p", "prop": "art", "vals": ["Parkscheibe"]},
            {"typename": "oeff_strassenparkierung_dav_l", "prop": "typ", "vals": ["Parkscheibe"]}]},
        {"key": "paid", "name": "Gebührenpflichtig", "color": "#e07a1f", "on": False, "parts": [
            {"typename": "oeff_strassenparkierung_dav_p", "prop": "art", "vals": ["Standard"], "where": {"gebpflicht": "1"}}]},
    ],
    "title": "Blaue Zone Zürich: Karte aller blauen Parkfelder",
    "desc": "Interaktive Karte der blauen Zone in der Stadt Zürich, mit blauen Feldern und Parkstreifen, Adresssuche und Parkscheiben-Rechner. Live-Daten der Stadt Zürich.",
    "ogdesc": "Wo darf ich in Zürich mit Parkscheibe parkieren und wie lange? Karte der blauen Zone mit Parkscheiben-Rechner.",
}

CITY_CONF["biel"] = {
    "key": "biel", "name": "Biel/Bienne", "center": [47.1368, 7.2468], "zoom": 15,
    "source": "Geodaten Stadt Biel",
    "blueSub": "Mo bis Sa, 8 bis 19 Uhr · mit Sektorkarte der Stadt länger",
    "src": {"type": "geojson", "url": "/data/biel.geojson"},
    "zones": None,
    "layers": [
        {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "filter": {"prop": "farbe", "vals": ["blau"]}},
        {"key": "weiss", "name": "Weiss markiert", "color": "#8a97a6", "on": False, "filter": {"prop": "farbe", "vals": ["weiss"]}},
    ],
    "title": "Blaue Zone Biel/Bienne: Karte aller blauen Parkfelder",
    "desc": "Interaktive Karte aller blauen Parkfelder in Biel/Bienne, mit Adresssuche und Parkscheiben-Rechner. Daten der Stadt Biel, monatlich aktualisiert.",
    "ogdesc": "Wo darf ich in Biel/Bienne mit Parkscheibe parkieren und wie lange? Karte aller blauen Parkfelder mit Parkscheiben-Rechner.",
}
CITY_CONF["geneve"] = {
    "key": "geneve", "name": "Genf", "center": [46.2017, 6.1466], "zoom": 15,
    "source": "Geodaten Kanton Genf (SITG)",
    "liveTxt": "live vom Kanton Genf (SITG)",
    "order": {"url": "https://www.geneve-parking.ch", "by": "Fondation des Parkings, Genf"},
    "src": {"url": "https://vector.sitg.ge.ch/arcgis/rest/services/OTC_STATIONNEMENT_V_PUBLIQUE/FeatureServer/0",
            "fields": "OBJECTID,TYPE_STATIONNEMENT,NOMBRE_PLACES", "oid": "OBJECTID"},
    "zones": {"url": "https://vector.sitg.ge.ch/arcgis/rest/services/OTC_MACARON/FeatureServer/0",
              "fields": "ZONE_MACARON,NOM_SECTEUR", "oid": "SITG_ADM.OTC_MACARON.FID"},
    "layers": [
        {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "where": "TYPE_STATIONNEMENT = 'Gratuit 60 min'"},
        {"key": "kurz", "name": "Gratis mit anderer Höchstdauer", "color": "#7a5bc7", "on": False,
         "where": "TYPE_STATIONNEMENT IN ('Gratuit 30 min','Gratuit 120 min','Gratuit 180 min','Gratuit 240 min','Gratuit 8 heures','Gratuit 15 heures')"},
        {"key": "frei", "name": "Gratis ohne Zeitlimit", "color": "#2a9d5c", "on": False, "where": "TYPE_STATIONNEMENT = 'Gratuit illimité'"},
        {"key": "paid", "name": "Gebührenpflichtig", "color": "#e07a1f", "on": False, "where": "TYPE_STATIONNEMENT LIKE 'Payant%'"},
    ],
    "title": "Blaue Zone Genf: Karte aller blauen Parkfelder und Macaron-Zonen",
    "desc": "Interaktive Karte aller blauen Parkfelder in Genf und den umliegenden Gemeinden, mit Macaron-Zonen, Adresssuche und Parkscheiben-Rechner. Live-Daten des Kantons Genf.",
    "ogdesc": "Wo darf ich in Genf mit Parkscheibe parkieren und wie lange? Karte aller blauen Parkfelder mit Macaron-Zonen und Parkscheiben-Rechner.",
}

CITY_CONF["lausanne"] = {
    "key": "lausanne", "name": "Lausanne", "center": [46.5197, 6.6323], "zoom": 15,
    "source": "Geodaten Stadt Lausanne",
    "liveTxt": "wöchentlich abgeglichen mit den Daten der Stadt Lausanne",
    "order": {"url": "https://www.lausanne.ch/macarons-stationnement", "by": "Office de la circulation et du stationnement, Lausanne"},
    "src": {"type": "geojson", "url": "/data/lausanne.geojson"},
    "zones": {"type": "geojson", "url": "/data/lausanne-zonen.geojson"},
    "layers": [
        {"key": "blau", "name": "Blaue Zone", "color": "#0a7cff", "on": True, "filter": {"prop": "k", "vals": ["blau"]}},
        {"key": "paid", "name": "Gebührenpflichtig", "color": "#e07a1f", "on": False, "filter": {"prop": "k", "vals": ["paid"]}},
        {"key": "weiss", "name": "Weiss markiert", "color": "#8a97a6", "on": False, "filter": {"prop": "k", "vals": ["weiss"]}},
        {"key": "lang", "name": "P+R und Langzeitparkplätze", "color": "#1b8a8a", "on": False, "filter": {"prop": "k", "vals": ["lang"]}},
    ],
    "title": "Blaue Zone Lausanne: Karte aller blauen Parkfelder und Macaron-Zonen",
    "desc": "Interaktive Karte aller blauen Parkfelder in Lausanne, mit Macaron-Zonen, gebührenpflichtigen Feldern, P+R, Adresssuche und Parkscheiben-Rechner. Daten der Stadt Lausanne.",
    "ogdesc": "Wo darf ich in Lausanne mit Parkscheibe parkieren und wie lange? Karte aller blauen Parkfelder mit Macaron-Zonen und Parkscheiben-Rechner.",
}


# Bezahlen per App an Parkuhren, Stand Dezember 2026 (Quellen: Städte, Medienmitteilungen)
TWINT = ["TWINT", ""]  # eigene App jeder Bank, darum ohne Link
PPAY = ["Parkingpay", "https://parkingpay.ch/"]
EPARK = ["EasyPark", "https://easyparkswitzerland.ch/"]
PAY = {
    "bern": {"apps": [TWINT, PPAY, EPARK]},
    "zuerich": {"apps": [TWINT, PPAY, EPARK], "url": "https://www.stadt-zuerich.ch/de/mobilitaet/parkieren/parkplaetze/oeffentliche-private-parkplaetze/parking-app.html"},
    "luzern": {"apps": [TWINT, PPAY, EPARK]},
    "stgallen": {"apps": [TWINT, PPAY, EPARK], "url": "https://www.stadt.sg.ch/home/mobilitaet-verkehr/parkieren/parkplaetze-mit-parkuhren.html"},
    "biel": {"apps": [TWINT, PPAY, EPARK], "url": "https://www.biel-bienne.ch/de/parkplaetze.html/3840"},
    "geneve": {"apps": [TWINT, ["PayByPhone", ""], EPARK, ["Prestopark", ""], ["Allpark", ""], ["TCS Park & Pay", "https://www.tcs.ch/fr/tools/app-tcs/park-and-pay/"]], "url": "https://gepark.ch/"},
    "lausanne": {"apps": [TWINT, ["PayByPhone", ""], ["Presto Park", ""], ["allPark", ""], ["TCS Park & Pay", "https://www.tcs.ch/fr/tools/app-tcs/park-and-pay/"]], "url": "https://www.lausanne.ch/applications/actualites/?actu_id=69830"},
}
# Einheitstarif gebührenpflichtige Felder (Stadt Bern, Volksabstimmung 18.6.2023)
CITY_CONF["bern"]["tariff"] = "3.30"
for _k, _v in PAY.items():
    CITY_CONF[_k]["pay"] = _v


# Kurzerklärung je Ebene in der Liste «Weitere Parkmöglichkeiten» (Text in app.html, Schlüssel sprachneutral)
LDESC = {
    "Blaue Zone": "blau", "Erweiterte Blaue Zone": "blau",
    "Weiss mit Anwohnerkarte": "anw", "Weiss mit Parkscheibe": "scheibe",
    "Weisse Zone": "tafel", "Weiss markiert": "tafel",
    "Weiss Kurzzeit": "kurz", "Gratis mit anderer Höchstdauer": "kurz",
    "Gratis ohne Zeitlimit": "frei",
    "Gebührenpflichtig": "paid", "Weiss mit Parkuhr": "paid",
    "P+R und Langzeitparkplätze": "lang",
}

INFO = {
    "bern": {
        "felder": "rund 11’000", "zonen": "31", "zonen_txt": "Parkkartenzonen",
        "zones": ["3000", "3003", "3004", "3004/1", "3004/2", "3004/3", "3005", "3006", "3006/1", "3006/2", "3006/3", "3006/4", "3006/5", "3006/6", "3007/1", "3007/2", "3007/3", "3007/4", "3008/1", "3008/2", "3008/3", "3011", "3012", "3013", "3014", "3014/1", "3018", "3018/11", "3027", "3027/2", "3027/3"],
        "zone_intro": "Die Berner Parkkartenzonen sind nach Postleitzahl benannt. In den Geodaten der Stadt gibt es diese Zonen:",
        "sunday": "In den Daten der Stadt Bern tragen einzelne Parkkartenzonen den Vermerk „auch sonntags“. Die Karte zeigt ihn im Popup an. Was genau gilt, steht auf der Zusatztafel vor Ort.",
        "karten": '<p>Wer in einer Berner Parkkartenzone wohnt, kann bei der Stadt eine Parkkarte für Anwohnende beantragen. Für Besuch gibt die Stadt Parkkarten für Besucherinnen und Besucher ab. Mit einer gültigen Karte darfst du in der entsprechenden Zone länger als eine Stunde parkieren. Bedingungen und Preise legt die Stadt fest:</p>\n<ul><li><a href="https://www.bern.ch/themen/mobilitat-und-verkehr/motorrad-und-auto/parkieren/parkkartenzonen" target="_blank" rel="noopener">Parkkarten Quartiere (Stadt Bern)</a></li><li><a href="https://www.bern.ch/themen/mobilitat-und-verkehr/motorrad-und-auto/parkieren/parkkarten-fuer-besucherinnen-und-besucher" target="_blank" rel="noopener">Parkkarten für Besucherinnen und Besucher (Stadt Bern)</a></li></ul>',
        "laenger": "Mit einer Parkkarte der Stadt Bern, die für deine Zone gilt, zum Beispiel als Anwohnerin oder Anwohner oder mit einer Parkkarte für Besucherinnen und Besucher. Ohne Karte bleiben weiss markierte, gebührenpflichtige Felder oder ein Parkhaus.",
    },
    "luzern": {
        "felder": "rund 1’600", "zonen": "15", "zonen_txt": "Parkkartenzonen (A bis U und Z)",
        "zones": ["A", "B", "C", "D", "E", "F", "H", "K", "M", "N", "R", "S", "T", "U", "Z"],
        "zone_intro": "Die Stadt Luzern teilt den Parkraum in Zonen mit Buchstaben ein. In den Geodaten der Stadt gibt es diese Zonen:",
        "sunday": "",
        "karten": '<p>Laut Stadt Luzern darfst du in den meisten Zonen A bis U auf blau markierten Feldern eine Stunde mit der Parkscheibe parkieren. Parkkarten für Anwohnende und ansässige Geschäftsbetriebe gelten nur auf blauen Feldern, ausser in den Zonen A und D. In der Zone Z, weiter vom Zentrum entfernt, parkierst du auf weiss markierten Feldern in der Regel drei oder fünf Stunden mit der Parkscheibe. Dauerparkkarten gibt es digital über die Parkingpay-App.</p>\n<ul><li><a href="https://www.stadtluzern.ch/dienstleistungeninformation/42" target="_blank" rel="noopener">Öffentliche Parkplätze (Stadt Luzern)</a></li><li><a href="https://www.stadtluzern.ch/dienstleistungeninformation/27083" target="_blank" rel="noopener">Parkbewilligung (Stadt Luzern)</a></li></ul>',
        "laenger": "Mit einer Parkkarte der Stadt Luzern, die für deine Zone gilt. In der Zone Z sind auf weiss markierten Feldern mit Parkscheibe meist drei oder fünf Stunden erlaubt. Sonst bleiben Felder mit Parkuhr oder ein Parkhaus.",
    },
}

INFO["stgallen"] = {
    "felder": "rund 6’300", "zonen": "1×", "zonen_txt": "pro Woche über Nacht ohne Bewilligung",
    "zones": [], "zone_intro": "", "sunday": "Laut Stadt St.Gallen brauchst du in der Erweiterten Blauen Zone an Sonn- und Feiertagen von 8 bis 19 Uhr keine Bewilligung.",
    "stand_txt": "Juli 2023", "live_txt": "aus den offenen Daten der Stadt (Stand Juli 2023)",
    "night": "Tagsüber gilt die normale Regel: werktags von 8 bis 19 Uhr eine Stunde mit Parkscheibe. Über Nacht, von 19 bis 8 Uhr, darfst du in der Erweiterten Blauen Zone laut Stadt St.Gallen nur einmal pro Kalenderwoche ohne Bewilligung parkieren. Wer öfter über Nacht parkiert, braucht eine Nachtparkbewilligung.",
    "extra": '<h2>Erweiterte Blaue Zone in St. Gallen</h2>\n<p>In St. Gallen heissen die blauen Felder Erweiterte Blaue Zone (EBZ). Mit der Parkscheibe gilt tagsüber die Regel der blauen Zone. Länger parkieren darfst du nur mit einer Bewilligung der Stadt, zum Beispiel als Anwohnerin oder Anwohner in deinem Sektor, als Pendlerin oder Pendler oder mit einer Tagesbewilligung. Über Nacht darfst du ohne Bewilligung nur einmal pro Kalenderwoche parkieren. Bewilligungen gibt es bei der Stadtpolizei und über Parkingpay. Preise und Bedingungen legt die Stadt fest:</p>\n<ul><li><a href="https://www.stadt.sg.ch/home/mobilitaet-verkehr/parkieren/parkzonen.html" target="_blank" rel="noopener">Erweiterte Blaue Zone, Stadt St.Gallen</a></li></ul>\n<p>Die offenen Daten der Stadt St.Gallen zu den Parkfeldern stammen vom Juli 2023. Neuere Änderungen fehlen auf der Karte. Massgebend ist die Signalisation vor Ort.</p>',
    "karten": "",
    "laenger": "Mit einer Bewilligung für die Erweiterte Blaue Zone der Stadt St.Gallen, etwa für Anwohnende, Pendelnde oder als Tagesbewilligung. Sonst bleiben Felder mit Parkuhr oder ein Parkhaus.",
}

INFO["zuerich"] = {
    "felder": "rund 32’000", "zonen": "PLZ", "zonen_txt": "Anwohnerparkkarte gilt im eigenen Postleitzahlkreis",
    "zones": [], "zone_intro": "", "sunday": "",
    "live_txt": "live aus den Geodaten der Stadt",
    "extra": '<h2>Anwohnerparkkarten in Zürich</h2>\n<p>Mit einer Anwohnerparkkarte der Stadt Zürich darfst du in der blauen Zone deines Postleitzahlkreises unbeschränkt parkieren. Eine Karte gibt keinen Anspruch auf einen Parkplatz. Ab Januar 2027 gelten neue Preise und Regeln. Bedingungen und Preise legt die Stadt fest:</p>\n<ul><li><a href="https://www.stadt-zuerich.ch/de/mobilitaet/parkieren/parkbewilligungen/anwohnerparkkarte.html" target="_blank" rel="noopener">Anwohnerparkkarte, Stadt Zürich</a></li></ul>\n<p>Die Karte zeigt einzeln markierte Felder als Punkt und lange blaue Parkstreifen als Linie, weil die Stadt sie so erfasst. Massgebend ist die Signalisation vor Ort.</p>',
    "karten": "",
    "laenger": "Mit einer Anwohnerparkkarte der Stadt Zürich für deinen Postleitzahlkreis oder mit einer Tagesbewilligung der Stadt. Sonst bleiben gebührenpflichtige Felder oder ein Parkhaus.",
}

INFO["biel"] = {
    "felder": "rund 4’300", "zonen": "Mo bis Sa", "zonen_txt": "8 bis 19 Uhr gilt die blaue Zone",
    "zones": [], "zone_intro": "", "sunday": "",
    "live_txt": "aus den Geodaten der Stadt, monatlich aktualisiert",
    "extra": '<h2>Sektorkarten in Biel/Bienne</h2>\n<p>Die blaue Zone in Biel/Bienne gilt laut Parkierungsverordnung der Stadt von Montag bis Samstag, 8 bis 19 Uhr. Wer im Quartier wohnt, kann mit der Sektorkarte der Stadt länger parkieren. Bedingungen und Preise legt die Stadt fest.</p>\n<p>Die Karte übernimmt die Daten der Stadt einmal pro Monat. Neuere Änderungen fehlen bis zur nächsten Aktualisierung. Massgebend ist die Signalisation vor Ort.</p>',
    "karten": "",
    "laenger": "Mit einer Sektorkarte der Stadt Biel für dein Quartier. Sonst bleiben gebührenpflichtige Felder oder ein Parkhaus.",
}


INFO["geneve"] = {
    "felder": "rund 27’000", "zonen": "53", "zonen_txt": "Macaron-Zonen",
    "zones": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "2", "5", "8", "12", "13", "14", "16", "17", "18A", "18B", "19", "22B", "23A", "25", "26", "28A", "28B", "30A", "30B", "30C", "31A", "33A", "34", "36", "40A", "40B", "40C", "40D", "41", "43A", "43B", "43C", "44A", "44B", "44C", "45"],
    "zone_intro": "In der Stadt Genf tragen die Macaron-Zonen Buchstaben von A bis Q, in den Gemeinden Zahlen, zum Beispiel 8 für Carouge. In den Geodaten des Kantons gibt es diese Zonen:",
    "sunday": "",
    "live_txt": "live aus den Geodaten des Kantons Genf (SITG), für die Stadt Genf und die umliegenden Gemeinden",
    "karten": '<p>Wer in einer Genfer Macaron-Zone wohnt oder dort ein Geschäft hat, kann bei der Fondation des Parkings einen Macaron kaufen. Damit darfst du auf den blauen Feldern deiner Zone ohne Zeitlimit parkieren. Für einen halben oder ganzen Tag gibt es zusätzlich Tages-Macarons für alle, digital über Multipark. In der Altstadt gelten sie nicht. Bedingungen und Preise legt der Kanton fest:</p>\n<ul><li><a href="https://www.geneve-parking.ch" target="_blank" rel="noopener">Fondation des Parkings (auf Französisch)</a></li><li><a href="https://www.multipark.ch" target="_blank" rel="noopener">Multipark, Tages-Macarons (auf Französisch)</a></li></ul>',
    "laenger": "Mit einem Macaron der Fondation des Parkings für deine Zone oder mit einem Tages-Macaron über Multipark. Sonst bleiben gebührenpflichtige Felder oder ein Parkhaus.",
    "extra": '<h2>Blaue Zone in Genf</h2>\n<p>In Genf gilt die blaue Zone wie in der übrigen Schweiz: werktags von 8 bis 19 Uhr eine Stunde mit Parkscheibe. Die Karte zeigt neben der Stadt Genf auch die umliegenden Gemeinden, für die der Kanton Daten erfasst. Einzelne Zonen ausserhalb der Stadt sind weiss statt blau markiert oder erlauben mit Parkscheibe drei Stunden oder länger. Diese Felder findest du unter „Weitere Parkmöglichkeiten“. Massgebend ist die Signalisation vor Ort.</p>',
}

INFO["lausanne"] = {
    "felder": "rund 5’600", "zonen": "16", "zonen_txt": "Macaron-Zonen",
    "zones": ["A", "B", "C", "D", "E", "F", "G", "H", "J", "K", "L", "M", "N", "O", "Nord", "Sud"],
    "zone_intro": "Die Stadt Lausanne teilt ihr Gebiet in Macaron-Zonen mit Buchstaben von A bis O ein, dazu kommen die Randzonen Nord und Sud. In den Daten der Stadt gibt es diese Zonen:",
    "sunday": "",
    "live_txt": "aus den offenen Daten der Stadt Lausanne, wöchentlich abgeglichen",
    "karten": '<p>Wer in Lausanne mit Hauptwohnsitz in einer Macaron-Zone gemeldet ist, kann bei der Stadt einen Macaron für diese Zone beantragen, online oder beim Office de la circulation et du stationnement. Damit darfst du auf den dafür signalisierten Feldern deiner Zone ohne Unterbruch parkieren, solange keine Einschränkung angezeigt ist. Für Besuch und Handwerker verkauft die Stadt Tageskarten zum Rubbeln. Bedingungen und Preise legt die Stadt fest:</p>\n<ul><li><a href="https://www.lausanne.ch/macarons-stationnement" target="_blank" rel="noopener">Macarons für Anwohnende (auf Französisch)</a></li><li><a href="https://www.lausanne.ch/cartes-a-gratter" target="_blank" rel="noopener">Tageskarten zum Rubbeln (auf Französisch)</a></li></ul>',
    "laenger": "Mit einem Macaron der Stadt Lausanne für deine Zone oder mit einer Tageskarte zum Rubbeln. Sonst bleiben gebührenpflichtige Felder, ein P+R oder ein Parkhaus.",
    "extra": '<h2>Blaue Zone in Lausanne</h2>\n<p>In Lausanne gilt die blaue Zone wie in der übrigen Schweiz: werktags von 8 bis 19 Uhr eine Stunde mit Parkscheibe. Daneben gibt es viele gebührenpflichtige Felder, auf denen du höchstens drei Stunden stehen darfst, und am Stadtrand P+R und Langzeitparkplätze. Diese findest du unter „Weitere Parkmöglichkeiten“. Die Stadt stellt ihre Daten nur als Datei bereit. Die Karte gleicht sie einmal pro Woche ab, neuere Änderungen fehlen bis dahin. Massgebend ist die Signalisation vor Ort.</p>',
}


FBL = {"de": "Feedback", "fr": "Votre avis", "en": "Feedback", "it": "Feedback"}
TWINT = "https://go.twint.ch/1/e/tw?tw=acq.L-D5huybTzm77ZlL1L5ARNwBBlBwxHg5FnlmqmmItSwzSD7Ncv8zBHC5sJGxWAUM."
HEART = '<svg width="24" height="24" viewBox="0 0 24 24"><path d="M12 20.5s-7.5-4.6-9.2-9.3C1.6 7.9 3.7 4.5 7.2 4.5c2 0 3.6 1.1 4.8 2.8 1.2-1.7 2.8-2.8 4.8-2.8 3.5 0 5.6 3.4 4.4 6.7-1.7 4.7-9.2 9.3-9.2 9.3Z" fill="#e5383b"/></svg>'


def cname(key, lang):
    return CITYNAME[key][lang]


def page_url(key, lang):
    return f"{BASE_URL}{PREFIX[lang]}/" + (f"{key}/" if key else "")


def conf_l(key, lang):
    """Stadtkonfiguration in der gewünschten Sprache."""
    c = json.loads(json.dumps(CITY_CONF[key]))
    if lang != "de":
        tr = CONF_TR[key][lang]
        for k in ("source", "title", "desc", "ogdesc", "blueSub", "night", "liveTxt"):
            if k in tr:
                c[k] = tr[k]
        for l, nm in zip(c["layers"], tr["layers"]):
            l["name"] = nm
        if c.get("order"):
            if "order_by" in tr:
                c["order"]["by"] = tr["order_by"]
            if "order_label" in tr:
                c["order"]["label"] = tr["order_label"]
    c["qname"] = CITY_CONF[key]["name"]
    c["name"] = cname(key, lang)
    return c


def info_l(key, lang):
    i = dict(INFO[key])
    if lang != "de":
        i.update(INFO_TR[key][lang])
        i.setdefault("sunday", "")
        if not i.get("stand_txt") or "stand_txt" not in INFO_TR[key][lang]:
            i.pop("stand_txt", None)
        if "live_txt" not in INFO_TR[key][lang]:
            i.pop("live_txt", None)
        if "night" not in INFO_TR[key][lang]:
            i.pop("night", None)
        if "zonen" not in INFO_TR[key][lang]:
            i["zonen"] = INFO[key]["zonen"]
    return i


def cities_l(lang):
    out = []
    for x in CITIES:
        d = dict(x)
        d["name"] = cname(x["key"], lang)
        if lang != "de":
            if x["key"] in CITY_NOTE:
                d["note"] = CITY_NOTE[x["key"]][lang]
            if x.get("badge"):
                d["badge"] = CITY_BADGE[x["key"]][lang]
        out.append(d)
    return out


def faq(key, lang):
    n = cname(key, lang); i = info_l(key, lang); u = U[lang]
    qa = []
    for q, a in u["faq"]:
        q = q.format(n=n)
        if a is None:
            a = i["laenger"]
        qa.append((q, a))
    if i["sunday"]:
        qa[2] = (qa[2][0], qa[2][1] + " " + i["sunday"])
    if i.get("night"):
        qa[4] = (qa[4][0], i["night"])
    return qa


def zone_html(key, lang):
    import html as H
    n = cname(key, lang); i = info_l(key, lang); u = U[lang]
    if not i["zones"]:
        return ""
    pages = set(zone_names(key))
    chips = "".join((f'<li><a href="{PREFIX[lang]}/{key}/{zslug(z)}/">{H.escape(z)}</a></li>' if z in pages else f'<li><button type="button" data-zone="{H.escape(z)}" aria-label="{H.escape(u["zone_aria"].format(z=z))}">{H.escape(z)}</button></li>') for z in i["zones"])
    return f"""<h2>{u["cards_h"].format(n=n)}</h2>
{i["karten"]}

<h2>{u["zones_h"].format(n=n)}</h2>
<p>{i["zone_intro"]}</p>
<ul class="zchips">{chips}</ul>
<p>{u["zones_tip2"] if pages else u["zones_tip"]}</p>"""


def info_html(key, lang):
    import html as H
    c = conf_l(key, lang); n = c["name"]; i = info_l(key, lang); u = U[lang]; lp = PREFIX[lang]
    qa = faq(key, lang)
    others = "".join(f'<li><a href="{lp}/{x["key"]}/">{u["brand"]} {H.escape(cname(x["key"], lang))}</a></li>' for x in CITIES if x["live"] and x["key"] != key)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": HTMLLANG[lang], "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in u["rows"])
    sat = u["sat_p"] + ((" " + i["sunday"]) if i["sunday"] else "")
    lead = u["lead"].format(n=n, live=i.get("live_txt", u["live"]), what=u["what_zone"] if i["zones"] else u["what_rule"])
    return f"""<section class="info" id="info" aria-labelledby="infoH1">
<div class="in">
<button class="sheethead" id="sheetHead" type="button"><span class="bar" aria-hidden="true"></span><span class="lbl"><span id="shTxt">{u["back"]}</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></span></button>
<h1 id="infoH1"><span class="eyebrow">{u["brand"]} {n}</span> {u["h1"]}</h1>
<p class="lead2">{lead}</p>
<div class="stats">
<div><b>{i["felder"]}</b><span>{u["stat_blue"]}</span></div>
<div><b>{i["zonen"]}</b><span>{i["zonen_txt"]}</span></div>
<div><b>{u["stat_hour"]}</b><span>{u["stat_hour_txt"]}</span></div>
</div>
<p class="srcnote" style="margin-top:4px!important">{u["numbers"].format(src=c["source"], stand=i.get("stand_txt", u["stand_default"]))}</p>

<h2>{u["rules_h"]}</h2>
<p>{u["rules_p"]}</p>
<table class="rtab">
<thead><tr><th>{u["th"][0]}</th><th>{u["th"][1]}</th><th>{u["th"][2]}</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>

<h2>{u["sat_h"]}</h2>
<p>{sat}</p>
<p><a href="{guide_link(lang)}">{G[lang]["link_txt"]} ›</a></p>

{i.get("extra", "")}
{zone_html(key, lang)}

<h2>{u["faq_h"]}</h2>
<div class="faq">
{"".join(f"<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>" for q, a in qa)}
</div>

<h2>{u["more_h"]}</h2>
<ul class="links">{others}<li><a class="alt" href="{lp}/">{u["all"]}</a></li></ul>

<p class="srcnote">{u["src"].format(src=c["source"], n=n)}</p>
<div class="kafibox"><span class="kh" aria-hidden="true">{HEART}</span><div><h2>{u["kafi_h"]}</h2><p>{u["kafi_p"]}</p><div class="kb"><a class="paybtn twint" href="{TWINT}" target="_blank" rel="noopener">{u["twint"]}</a><a class="paybtn card2" href="https://buymeacoffee.com/itsshroomie" target="_blank" rel="noopener">{u["card"]}</a></div></div></div>
<div class="sheetfoot"><button type="button" data-legal="impressum">{u["imp"]}</button><button type="button" data-legal="datenschutz">{u["ds"]}</button><button type="button" data-legal="haftung">{u["haft"]}</button><a href="mailto:help@blauezonen.ch?subject=Feedback%20blauezonen.ch">{FBL[lang]}</a><span>{u["nooffer"].format(n=n)}</span></div>
</div>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</section>"""


def translate(t, table, lang):
    if lang == "de":
        return t
    idx = LANGS.index(lang)
    missing = [r[0] for r in table if r[0] not in t]
    if missing:
        raise SystemExit("Übersetzung findet keinen Text:\n" + "\n".join(repr(m[:90]) for m in missing))
    for row in sorted(table, key=lambda r: -len(r[0])):
        t = t.replace(row[0], row[idx])
    return t


def alt_links(key):
    links = "".join(f'<link rel="alternate" hreflang="{HTMLLANG[l]}" href="{page_url(key, l)}">\n' for l in LANGS)
    return links + f'<link rel="alternate" hreflang="x-default" href="{page_url(key, "de")}">'


def lang_switch(key, lang):
    items = "".join(f'<li><a href="{PREFIX[l]}/{(key + "/") if key else ""}" hreflang="{HTMLLANG[l]}" lang="{HTMLLANG[l]}"{" aria-current=\"true\"" if l == lang else ""}><b>{l.upper()}</b> {LANGNAME[l]}</a></li>' for l in LANGS)
    return f'<details class="langsw" id="langSw"><summary aria-label="{U[lang]["langsw"]}: {LANGNAME[lang]}">{lang.upper()}<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary><ul>{items}</ul></details>'


def og_img(page, lang):
    """Vorschaubild pro Sprache und Stadt (erzeugt mit scripts/make_og.py)."""
    f = ROOT / "og" / f"{lang}-{page}.png"
    return f"{BASE_URL}/og/{lang}-{page}.png" if f.exists() else f"{BASE_URL}/og.png"


def common_rep(t, key, lang):
    rep = {
        "{{LANG}}": HTMLLANG[lang], "{{OGLOCALE}}": OGLOCALE[lang], "{{LP}}": PREFIX[lang],
        "{{HREFLANG}}": alt_links(key), "{{LANGSW}}": lang_switch(key, lang), "{{LEGAL}}": legal(lang),
        "{{CITIES_JSON}}": json.dumps(cities_l(lang), ensure_ascii=False),
        "{{OGIMG}}": og_img(key.split("/")[0] if key else "home", lang),
    }
    for a, b in rep.items():
        t = t.replace(a, b)
    return t


def city_page(key, lang):
    c = conf_l(key, lang)
    conf = {k: c.get(k) for k in ("key", "name", "qname", "center", "zoom", "source", "src", "zones", "order", "stand", "blueSub", "night", "liveTxt", "pay", "tariff")}
    layers = []
    for l, lde in zip(c["layers"], CITY_CONF[key]["layers"]):
        d = {k: l[k] for k in ("key", "name", "color", "on")}
        d["d"] = LDESC.get(lde["name"], "")
        d["where"] = l.get("where", "1=1")
        if "filter" in l:
            d["filter"] = l["filter"]
        if "parts" in l:
            d["parts"] = l["parts"]
        layers.append(d)
    conf["layers"] = layers
    conf["garages"] = garages_conf(key, lang)
    conf["zonePages"] = {n: zslug(n) for n in zone_names(key)}
    if key == "bern":  # Bern hat je Art einen eigenen Layer
        conf["src"] = dict(c["src"])
        conf["src"]["url"] = conf["src"]["url"].rsplit("/", 1)[0]
        for l, src in zip(conf["layers"], c["layers"]):
            l["url"] = conf["src"]["url"] + "/" + str(src["layer"])
    t = translate((SRC / "app.html").read_text(encoding="utf-8"), APP, lang)
    url = page_url(key, lang)
    t = common_rep(t, key, lang)
    rep = {
        "{{TITLE}}": c["title"], "{{DESC}}": c["desc"], "{{OGDESC}}": c["ogdesc"], "{{URL}}": url,
        "{{INFO}}": info_html(key, lang), "{{NAME}}": c["name"], "{{SOURCE}}": c["source"],
        "{{CITY_JSON}}": json.dumps(conf, ensure_ascii=False),
        "{{NOTICE}}": (f'<p class="cnotice" role="note"><span class="ex" aria-hidden="true">!</span><span>{c["notice"]}</span></p>' if c.get("notice") else ""),
    }
    for a, b in rep.items():
        t = t.replace(a, b)
    assert "{{" not in t, "Platzhalter übrig"
    for x, y in MAP_TERMS.get(key, {}).get(lang, []):
        if x not in t:
            raise SystemExit(f"Begriff für {key}/{lang} nicht gefunden: {x[:70]}")
        t = t.replace(x, y)
    if c.get("hidden"):
        t = t.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    out = ROOT / PREFIX[lang].strip("/") / key / "index.html" if lang != "de" else ROOT / key / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    return url


# ---------- Zonenseiten (/bern/zone-3012/) ----------
ZDATA = json.loads((ROOT / "data" / "zones.json").read_text(encoding="utf-8"))
GAR_LIVE = {"bern": "https://map.bern.ch/arcgis/rest/services/Geoportal/Parkhaeuser/MapServer/0"}


def zslug(name):
    return "zone-" + name.lower().replace("/", "-").replace(" ", "-")


def zone_names(key):
    import re
    nat = lambda n: [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.findall(r"\d+|\D+", n)]
    # Zonen ohne Felder in den Daten bekommen keine eigene Seite
    return sorted((z["name"] for z in ZDATA.get(key, {}).get("zones", []) if any(z["counts"].values())), key=nat)


def nfmt(n, lang):
    s = f"{n:,}"
    return s.replace(",", " ") if lang == "fr" else s if lang == "en" else s.replace(",", "’")


def zstand(lang):
    y, m, d = ZDATA["stand"].split("-")
    return f"{int(d)}.{int(m)}.{y}" if lang != "en" else f"{int(d)}.{int(m)}.{y}"


def join_l(items, lang):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {Z[lang]['and']} " + items[-1]


def zone_page(key, lang, z):
    import html as H
    from urllib.parse import quote
    t = Z[lang]; u = U[lang]; c = conf_l(key, lang); i = info_l(key, lang); zc = ZCITY[key][lang]
    if zc.get("repl"):  # eigene Begriffe je Stadt, z.B. Macaron in Genf
        t = dict(t)
        for k, v in t.items():
            if isinstance(v, str):
                for x, y in zc["repl"]:
                    v = v.replace(x, y)
                t[k] = v
    n = c["name"]; lp = PREFIX[lang]; name = z["name"]; slug = zslug(name)
    pkey = f"{key}/{slug}"
    url = page_url(pkey, lang)
    blau = z["counts"].get("blau", 0); weiss = z["counts"].get("weiss", 0)
    qs = [q for q, _ in z["quarters"]]
    f = dict(z=name, n=n, src=zc["src"], stand=zstand(lang), blau=nfmt(blau, lang), weiss=nfmt(weiss, lang),
             q=join_l(qs, lang), q2=join_l(qs[:2], lang), order=zc["order"])
    title = (t["title_blue"] if blau else t["title_white"]).format(**f)
    desc = (t["desc_blue"] if blau else t["desc_white"]).format(**f)
    mapurl = f"{lp}/{key}/#zone={quote(name)}"
    lead = t["lead_blue"].format(wpart=t["wpart"].format(**f) if weiss else "", **f) if blau else t["lead_white"].format(**f)
    st = [(f["blau"], t["st_blue"])] if blau else []
    if weiss:
        st.append((f["weiss"], t["st_white"]))
    if blau:
        st.append((t["st_hour"], t["st_hour_txt"]))
    if len(st) < 3 and qs:
        st.append((str(len(qs)), t["st_q"] if len(qs) > 1 else t["st_q1"]))
    stats = "".join(f"<div><b>{H.escape(a)}</b><span>{H.escape(b)}</span></div>" for a, b in st)
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in u["rows"])
    names = set(zone_names(key))
    chip = lambda x: (f'<li><span aria-current="page">{H.escape(x)}</span></li>' if x == name else f'<li><a href="{lp}/{key}/{zslug(x)}/">{H.escape(x)}</a></li>')
    nb = [x for x in z["nb"] if x in names]
    gars = [g for g in z["garages"] if g.get("n") and g["d"] <= 1500]
    live = key in GAR_LIVE
    gl = "".join(f'<li><span class="p" aria-hidden="true">P</span><div><b>{H.escape(g["n"])}</b><span>{" · ".join(x for x in [t["gar_cap"].format(cap=nfmt(g["cap"], lang)) if g.get("cap") else "", t["gar_d"].format(d=nfmt(g["d"], lang))] if x)}{f"<span data-g=\"{H.escape(g["n"])}\" hidden></span>" if live else ""}</span></div></li>' for g in gars)
    qa = []
    if blau:
        qa.append((t["q_how"].format(**f), t["a_how"].format(**f)))
    qa.append((t["q_cnt"].format(**f), (t["a_cnt"] if blau else t["a_cnt0"]).format(**f)))
    if qs:
        qa.append((t["q_q"].format(**f), t["a_q"].format(**f)))
    qa.append((t["q_card"].format(**f), t["a_card"].format(**f)))
    body = f"""<nav aria-label="Breadcrumb"><ol class="crumbs"><li><a href="{lp}/">{u["brand"]}</a></li><li><a href="{lp}/{key}/">{H.escape(n)}</a></li><li aria-current="page">{H.escape(t["crumb_zone"].format(**f))}</li></ol></nav>
<h1><span class="eyebrow">{u["brand"]} {H.escape(n)}</span> {H.escape(t["h1"].format(**f))}</h1>
<p class="lead2">{H.escape(lead)}</p>
<div class="stats">{stats}</div>
<p><a class="cta" href="{mapurl}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21.5s-6.5-6.2-6.5-11.3A6.5 6.5 0 0 1 18.5 10.2c0 5.1-6.5 11.3-6.5 11.3Z"/><circle cx="12" cy="10.2" r="2.4"/></svg>{H.escape(t["map_btn"].format(**f))}</a></p>
{f'<h2>{H.escape(t["where_h"].format(**f))}</h2>{chr(10)}<p>{H.escape(t["where_p"].format(**f))}</p>' if qs else ""}
{f'<h2>{t["rules_h"]}</h2>{chr(10)}<p>{u["rules_p"]}</p>{chr(10)}<table class="rtab"><thead><tr><th>{u["th"][0]}</th><th>{u["th"][1]}</th><th>{u["th"][2]}</th></tr></thead><tbody>{rows}</tbody></table>{chr(10)}<p>{u["sat_p"]}</p>{chr(10)}<p><a href="{guide_link(lang)}">{G[lang]["link_txt"]} ›</a></p>' if blau else ""}
{f'<p>{H.escape(t["sunday"].format(**f))}</p>' if z.get("sunday") else ""}
<h2>{H.escape(t["card_h"].format(**f))}</h2>
{i["karten"]}
{f'<h2>{t["gar_h"]}</h2>{chr(10)}<p>{t["gar_p"]}</p>{chr(10)}<ul class="gars">{gl}</ul>' if gars else ""}
{f'<h2>{t["nb_h"]}</h2>{chr(10)}<ul class="zchips">{"".join(chip(x) for x in nb)}</ul>' if nb else ""}
<h2>{H.escape(t["faq_h"].format(**f))}</h2>
<div class="faq">
{"".join(f"<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>" for q, a in qa)}
</div>
<h2>{H.escape(t["all_h"].format(**f))}</h2>
<ul class="zchips">{"".join(chip(x) for x in zone_names(key))}</ul>
<p class="srcnote">{H.escape(t["src_note"].format(**f))}</p>
<div class="kafibox"><span class="kh" aria-hidden="true">{HEART}</span><div><h2>{u["kafi_h"]}</h2><p>{u["kafi_p"]}</p><div class="kb"><a class="paybtn twint" href="{TWINT}" target="_blank" rel="noopener">{u["twint"]}</a><a class="paybtn card2" href="https://buymeacoffee.com/itsshroomie" target="_blank" rel="noopener">{u["card"]}</a></div></div></div>
<div class="sheetfoot"><button type="button" data-legal="impressum">{u["imp"]}</button><button type="button" data-legal="datenschutz">{u["ds"]}</button><button type="button" data-legal="haftung">{u["haft"]}</button><a href="mailto:help@blauezonen.ch?subject=Feedback%20blauezonen.ch">{FBL[lang]}</a><span>{u["nooffer"].format(n=n)}</span></div>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["brand"], "item": page_url("", lang)},
            {"@type": "ListItem", "position": 2, "name": n, "item": page_url(key, lang)},
            {"@type": "ListItem", "position": 3, "name": t["crumb_zone"].format(**f), "item": url}]},
        {"@type": "FAQPage", "inLanguage": HTMLLANG[lang], "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}]}
    tpl = (SRC / "zone.html").read_text(encoding="utf-8")
    tpl = common_rep(tpl, pkey, lang)
    rep = {"{{TITLE}}": H.escape(title), "{{DESC}}": H.escape(desc), "{{URL}}": url, "{{BODY}}": body,
           "{{LD}}": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), "{{BRAND}}": u["brand"],
           "{{MAPURL}}": mapurl, "{{BACK}}": H.escape(t["back"].format(**f)),
           "{{GARLIVE}}": json.dumps(GAR_LIVE.get(key)), "{{FREETXT}}": json.dumps(t["gar_free"], ensure_ascii=False)}
    for a, b in rep.items():
        tpl = tpl.replace(a, b)
    assert "{{" not in tpl, "Platzhalter übrig in Zonenseite"
    out = (ROOT / PREFIX[lang].strip("/") if lang != "de" else ROOT) / key / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tpl, encoding="utf-8")
    return url


# ---------- Ratgeberseite (/blaue-zone/, /fr/zone-bleue/ ...) ----------
def guide_url(lang):
    return f"{BASE_URL}{PREFIX[lang]}/{GSLUG[lang]}/"


def guide_link(lang):
    return f"{PREFIX[lang]}/{GSLUG[lang]}/"


def guide_page(lang):
    import html as H
    g = G[lang]; u = U[lang]; lp = PREFIX[lang]
    url = guide_url(lang)
    alts = "".join(f'<link rel="alternate" hreflang="{HTMLLANG[l]}" href="{guide_url(l)}">\n' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{guide_url("de")}">'
    items = "".join(f'<li><a href="{guide_link(l)}" hreflang="{HTMLLANG[l]}" lang="{HTMLLANG[l]}"{" aria-current=\"true\"" if l == lang else ""}><b>{l.upper()}</b> {LANGNAME[l]}</a></li>' for l in LANGS)
    langsw = f'<details class="langsw" id="langSw"><summary aria-label="{u["langsw"]}: {LANGNAME[lang]}">{lang.upper()}<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary><ul>{items}</ul></details>'
    live = [x for x in CITIES if x["live"]]
    cities = "".join(f'<li><a href="{lp}/{x["key"]}/">{u["brand"]} {H.escape(cname(x["key"], lang))}</a></li>' for x in live)
    stand = zstand(lang)
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in g["rows"])
    fines = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in g["fines"])
    stats = "".join(f"<div><b>{H.escape(a)}</b><span>{H.escape(b)}</span></div>" for a, b in g["stats"])
    srcl = " · ".join(f'<a href="{h}" target="_blank" rel="noopener">{t}</a>' for t, h in g["src_links"])
    body = f"""<nav aria-label="Breadcrumb"><ol class="crumbs"><li><a href="{lp}/">{u["brand"]}</a></li><li aria-current="page">{H.escape(g["crumb"])}</li></ol></nav>
<h1><span class="eyebrow">{H.escape(g["eyebrow"])}</span> {H.escape(g["h1"])}</h1>
<p class="lead2">{H.escape(g["lead"])}</p>
<div class="stats">{stats}</div>
<h2>{H.escape(g["cities_h"])}</h2>
<p>{H.escape(g["cities_p"])}</p>
<ul class="zchips">{cities}</ul>
<h2>{H.escape(g["when_h"])}</h2>
<p>{H.escape(g["when_p"])}</p>
<h2>{H.escape(g["disc_h"])}</h2>
<p>{H.escape(g["disc_p"])}</p>
<table class="rtab"><thead><tr><th>{g["th"][0]}</th><th>{g["th"][1]}</th><th>{g["th"][2]}</th></tr></thead><tbody>{rows}</tbody></table>
<p>{H.escape(g["disc_note"])}</p>
<h2>{H.escape(g["fine_h"])}</h2>
<p>{H.escape(g["fine_p"])}</p>
<table class="rtab"><tbody>{fines}</tbody></table>
<h2>{H.escape(g["card_h"])}</h2>
<p>{H.escape(g["card_p"])}</p>
<ul class="zchips">{cities}</ul>
<h2>{H.escape(g["veh_h"])}</h2>
<p>{H.escape(g["veh_p"])}</p>
<h2>{H.escape(g["faq_h"])}</h2>
<div class="faq">
{"".join(f"<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>" for q, a in g["faq"])}
</div>
<p class="srcnote">{H.escape(g["src"].format(stand=stand))} {srcl}</p>
<div class="kafibox"><span class="kh" aria-hidden="true">{HEART}</span><div><h2>{u["kafi_h"]}</h2><p>{u["kafi_p"]}</p><div class="kb"><a class="paybtn twint" href="{TWINT}" target="_blank" rel="noopener">{u["twint"]}</a><a class="paybtn card2" href="https://buymeacoffee.com/itsshroomie" target="_blank" rel="noopener">{u["card"]}</a></div></div></div>
<div class="sheetfoot"><button type="button" data-legal="impressum">{u["imp"]}</button><button type="button" data-legal="datenschutz">{u["ds"]}</button><button type="button" data-legal="haftung">{u["haft"]}</button></div>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["brand"], "item": page_url("", lang)},
            {"@type": "ListItem", "position": 2, "name": g["crumb"], "item": url}]},
        {"@type": "FAQPage", "inLanguage": HTMLLANG[lang], "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faq"]]}]}
    tpl = (SRC / "zone.html").read_text(encoding="utf-8")
    rep = {"{{LANG}}": HTMLLANG[lang], "{{OGLOCALE}}": OGLOCALE[lang], "{{LP}}": lp, "{{HREFLANG}}": alts, "{{LANGSW}}": langsw,
           "{{LEGAL}}": legal(lang), "{{TITLE}}": H.escape(g["title"]), "{{DESC}}": H.escape(g["desc"]), "{{URL}}": url, "{{BODY}}": body,
           "{{LD}}": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), "{{BRAND}}": u["brand"],
           "{{MAPURL}}": f"{lp}/", "{{BACK}}": H.escape(g["open_map"]), "{{OGIMG}}": og_img("home", lang), "{{GARLIVE}}": "null", "{{FREETXT}}": '""'}
    for a, b in rep.items():
        tpl = tpl.replace(a, b)
    assert "{{" not in tpl, "Platzhalter übrig in Ratgeber"
    out = (ROOT / PREFIX[lang].strip("/") if lang != "de" else ROOT) / GSLUG[lang] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tpl, encoding="utf-8")
    return url


def home(lang):
    t = translate((SRC / "home.html").read_text(encoding="utf-8"), HOME, lang)
    t = common_rep(t, "", lang).replace("{{URL}}", page_url("", lang))
    assert "{{" not in t, "Platzhalter übrig"
    out = (ROOT / PREFIX[lang].strip("/") / "index.html") if lang != "de" else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t, encoding="utf-8")
    return page_url("", lang)


def seo(urls):
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    items = "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}</urlset>\n', encoding="utf-8")


if __name__ == "__main__":
    urls = []
    for lang in LANGS:
        urls.append(home(lang))
        urls.append(guide_page(lang))
        for k in CITY_CONF:
            u = city_page(k, lang)
            if not CITY_CONF[k].get("hidden"):
                urls.append(u)
            names = set(zone_names(k))
            for z in ZDATA.get(k, {}).get("zones", []):
                if z["name"] in names:
                    urls.append(zone_page(k, lang, z))
    seo(urls)
    print("gebaut:", len(urls), "Seiten in", ", ".join(LANGS))
