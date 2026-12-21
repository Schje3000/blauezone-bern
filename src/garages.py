# Parkhäuser je Stadt.
# Bern, St. Gallen und Luzern lädt die Karte direkt von der Stadt.
# Zürich: Live-Belegung aus dem Parkleitsystem (pls-zh.ch), der Feed hat aber keine
#   Koordinaten. Die Standorte stammen einmalig aus der Adresssuche von geo.admin.ch
#   (Stand 14.12.2026).
# Genf: Parkings des Kantons (SITG, OTC_PARKING), öffentliche Parkhäuser und P+R, ohne Belegung.
# Biel: Datensatz "Parkings" (A421) der Stadt Biel, Stand 12.05.2025, ohne Belegung.

ZUERICH = [
    # pid, Name, Adresse, lat, lng
    ("accu", "Parkhaus Accu", "Otto-Schütz-Weg", 47.414852, 8.541325),
    ("albisriederplatz", "Parkhaus Albisriederplatz", "Badenerstrasse 380", 47.379395, 8.508221),
    ("bleicherweg", "Parkhaus Bleicherweg", "Beethovenstrasse 35", 47.36739, 8.535603),
    ("center_11", "Parkhaus Center Eleven", "Sophie-Täuber-Strasse 4", 47.412914, 8.540405),
    ("cp", "Parkhaus City Parking", "Gessnerallee 14", 47.375748, 8.535445),
    ("cityport", "Parkhaus Cityport", "Affolternstrasse 56", 47.410698, 8.540192),
    ("crowne_plaza", "Parkhaus Crowne Plaza", "Badenerstrasse 420", 47.380165, 8.506609),
    ("dorflinde", "Parkhaus Dorflinde", "Schwamendingenstrasse 31", 47.407829, 8.548875),
    ("feldegg", "Parkhaus Feldegg", "Riesbachstrasse 7", 47.360348, 8.553735),
    ("globus", "Parkhaus Globus", "Löwenstrasse 50", 47.375866, 8.53765),
    ("hafen_enge", "Parkhaus Hafen Enge", "Mythenquai 21", 47.361229, 8.535693),
    ("hardau", "Parkhaus Hardau II", "Bullingerstrasse 73", 47.381313, 8.510098),
    ("hb", "Parkhaus Hauptbahnhof", "Sihlquai 41", 47.381435, 8.537751),
    ("helvetia", "Parkhaus Helvetiaplatz", "Molkenstrasse 5/9", 47.376225, 8.527336),
    ("promenade", "Parkhaus Hohe Promenade", "Rämistrasse 22a", 47.368828, 8.547803),
    ("jelmoli", "Parkhaus Jelmoli", "Steinmühleplatz 1", 47.373672, 8.536343),
    ("jungholz", "Parkhaus Jungholz", "Jungholzstrasse 19", 47.412987, 8.543809),
    ("max_bill_platz", "Parkhaus Max-Bill-Platz", "Armin-Bollinger-Weg", 47.414188, 8.538691),
    ("messe", "Parkhaus Messe Zürich", "Andreasstrasse 65", 47.413376, 8.553406),
    ("nordhaus", "Parkhaus Nordhaus", "Siewerdtstrasse 8", 47.412052, 8.547334),
    ("octavo", "Parkhaus Octavo", "Brown-Boveri-Strasse 2", 47.413216, 8.537264),
    ("opera", "Parkhaus Opéra", "Schillerstrasse 5", 47.365158, 8.547135),
    ("p_west", "Parkhaus P West", "Förrlibuckstrasse 151", 47.391739, 8.51138),
    ("park_hyatt", "Parkhaus Park Hyatt", "Beethovenstrasse 21", 47.366409, 8.536277),
    ("parkside", "Parkhaus Parkside", "Sophie-Täuber-Strasse 10", 47.412651, 8.539393),
    ("pfingstweid", "Parkhaus Pfingstweid", "Pfingstweidstrasse 1", 47.387455, 8.518168),
    ("stampfenbach", "Parkhaus Stampfenbach", "Niklausstrasse 1", 47.386311, 8.538467),
    ("talgarten", "Parkhaus Talgarten", "Nüschelerstrasse 31", 47.372307, 8.53581),
    ("unispital_nord", "Parkhaus USZ Nord", "Frauenklinikstrasse", 47.378452, 8.550888),
    ("uni_irchel", "Parkhaus Uni Irchel", "Winterthurerstrasse 181", 47.39827, 8.546259),
    ("urania", "Parkhaus Urania", "Uraniastrasse 3", 47.374157, 8.541003),
    ("utoquai", "Parkhaus Utoquai", "Färberstrasse 6", 47.361679, 8.548536),
    ("zueri11", "Parkhaus Züri 11 Shopping", "Nansenstrasse 5/7", 47.410873, 8.545321),
    ("zuerichhorn", "Parkhaus Zürichhorn", "Dufourstrasse 142", 47.356007, 8.553594),
    ("theater_11", "Parkplatz Theater 11", "Thurgauerstrasse", 47.410019, 8.550507),
    ("unispital_sued", "Parkplatz USZ Süd", "Gloriastrasse", 47.375179, 8.550692),
    ("puls5", "Puls 5 Parkgarage", "Giessereistrasse 18", 47.390182, 8.517569),
]

BIEL = [
    # Name DE, Name FR, Adresse DE, Adresse FR, Plätze, Lage, lat, lng
    ("Parkplatz Gymnasium Strandboden", "Parking Gymnase Prés-de-la-Rive", "Ländtestrasse 12", "Rue du Débarcadère 12", 55, "Aussenparkplatz", 47.133448, 7.236973),
    ("Kongresshausparking", "Parking du Palais des Congrès", "Silbergasse 39a", "Rue de l’Argent 39a", 496, "Einstellhalle", 47.135579, 7.249964),
    ("Parkhaus Migros Madretsch", "Parking Migros Madretsch", "Brüggstrasse 5", "Route de Brügg 5", 142, "Einstellhalle", 47.131753, 7.253278),
    ("Parkhaus Klinik Linde", "Parking Clinique des Tilleuls", "Blumenrain 105", "Crêt-des-Fleurs 105", 100, "Einstellhalle", 47.132733, 7.263218),
    ("Parkhaus Coop Mett", "Parking Coop Mâche", "Mettstrasse 139", "Rue de Mâche 139", 49, "Einstellhalle", 47.143517, 7.272829),
    ("Altstadtparking", "Parking de la Vieille Ville", "Freiestrasse 13", "Rue Franche 13", 298, "Einstellhalle", 47.141931, 7.248543),
    ("Parkhaus Spitalzentrum", "Parking Centre hospitalier", "Vogelsang 103", "Chante-Merle 103", 261, "Einstellhalle", 47.14842, 7.244896),
    ("Parkhaus Otto’s", "Parking Otto’s", "Georg-Friedrich-Heilmann-Strasse 39", "Rue Georg-Friedrich-Heilmann 39", 41, "Einstellhalle", 47.145084, 7.251847),
    ("Parkhaus Aldi Bahnhofplatz", "Parking Aldi Place de la Gare", "Aarbergstrasse 84", "Rue d’Aarberg 84", 26, "Einstellhalle", 47.133609, 7.240855),
    ("Parkhaus Centre Bahnhof", "Parking Centre Bahnhof", "Salzhausstrasse 31", "Rue de la Gabelle 31", 468, "Einstellhalle", 47.130361, 7.242079),
    ("Parkhaus Migros Bözingen", "Parking Migros Boujean", "Schlösslistrasse 5", "Rue du Châtelet 5", 43, "Einstellhalle", 47.151809, 7.267208),
    ("Parkhaus Denner Mett", "Parking Denner Mâche", "Poststrasse 17a", "Rue de la Poste 17a", 72, "Einstellhalle", 47.146093, 7.27224),
    ("Parkhaus Centre Boujean", "Parking Centre Boujean", "Zürichstrasse 24d", "Rue de Zurich 24d", 539, "Einstellhalle", 47.161418, 7.291932),
    ("Cityparking Coop Nidaugasse", "Cityparking Coop Rue de Nidau", "Nidaugasse 35", "Rue de Nidau 35", 130, "Einstellhalle", 47.138952, 7.247347),
    ("Parkhaus MZB", "Parking CMB", "Eisengasse 11", "Rue du Fer 11", 43, "Einstellhalle", 47.139352, 7.245378),
    ("Parkplatz Coop Bözingen", "Parking Coop Boujean", "Eisfeldstrasse 27", "Rue de la Patinoire 27", 50, "Aussenparkplatz", 47.154523, 7.276536),
    ("Parkplatz Tissot Arena Nord", "Parking Tissot Arena Nord", "Roger-Federer-Allee 21", "Allée Roger-Federer 21", 170, "Aussenparkplatz", 47.157038, 7.280725),
    ("P+R SBB", "P+R CFF", "Bahnhofplatz 6", "Place de la Gare 6", 136, "Aussenparkplatz", 47.132309, 7.245448),
    ("Parkplatz Friedhof", "Parking du Cimetière", "Brüggstrasse 133", "Route de Brügg 133", 104, "Aussenparkplatz", 47.128376, 7.262339),
    ("Bahnhofparking", "Parking de la Gare", "Murtenstrasse 60", "Rue de Morat 60", 308, "Einstellhalle", 47.132142, 7.24584),
    ("Parkhaus Rüschli", "Parking du Rüschli", "Rüschlistrasse 14", "Rue du Rüschli 14", 82, "Einstellhalle", 47.139254, 7.243131),
    ("Parkhaus Manor", "Parking Manor", "Zentralstrasse 40", "Rue Centrale 40", 205, "Einstellhalle", 47.137344, 7.245153),
    ("Parkhaus Tissot Arena", "Parking Tissot Arena", "Boulevard des Sports 20", "Boulevard des Sports 20", 750, "Einstellhalle", 47.155152, 7.281425),
    ("Parkhaus Lidl Madretsch", "Parking Lidl Madretsch", "Friedweg 8", "Chemin de la Paix 8", 95, "Einstellhalle", 47.131561, 7.253354),
    ("Parkplatz Strandboden", "Parking Prés-de-la-Rive", "Seevorstadt 2", "Faubourg du Lac 2", 160, "Aussenparkplatz", 47.135403, 7.235642),
    ("Parkplatz Wildermethmatte", "Parking Wildermethmatte", "Bubenberg-Strasse 7", "Rue Bubenberg 7", 70, "Aussenparkplatz", 47.143772, 7.249848),
    ("Parkplatz Tissot Arena Süd", "Parking Tissot Arena Sud", "Längfeldweg 93", "Chemin du Long-Champ 93", 205, "Aussenparkplatz", 47.153104, 7.279563),
]


def garages_conf(key, lang):
    """Konfiguration der Parkhaus-Ebene für die Kartenseite."""
    if key == "bern":
        return {"type": "bern", "live": True,
                "url": "https://map.bern.ch/arcgis/rest/services/Geoportal/Parkhaeuser/MapServer/0"}
    if key == "luzern":
        return {"type": "luzern", "live": False,
                "url": "https://map.stadtluzern.ch/server/rest/services/OGD/oeffentliches_parkhaus/MapServer/0"}
    if key == "stgallen":
        return {"type": "stgallen", "live": True,
                "url": "https://daten.stadt.sg.ch/api/explore/v2.1/catalog/datasets/freie-parkplatze-in-der-stadt-stgallen-pls/records?limit=100"}
    if key == "zuerich":
        return {"type": "zuerich", "live": True, "url": "https://www.pls-zh.ch/plsFeed/rss",
                "list": [{"id": p, "n": n, "a": a, "ll": [la, lo]} for p, n, a, la, lo in ZUERICH]}
    if key == "biel":
        fr = lang == "fr"
        return {"type": "static", "live": False, "stand": "12.05.2025",
                "list": [{"n": nf if fr else n, "a": af if fr else a, "cap": cap,
                          "out": lage == "Aussenparkplatz", "ll": [la, lo]}
                         for n, nf, a, af, cap, lage, la, lo in BIEL]}
    if key == "lausanne":
        return {"type": "geojson", "live": False, "url": "/data/lausanne-parkings.geojson"}
    if key == "geneve":
        return {"type": "geneve", "live": False,
                "url": "https://vector.sitg.ge.ch/arcgis/rest/services/OTC_PARKING/FeatureServer/0",
                "where": "(VOCATION LIKE '%ublic%' AND INT_EXT <> 'Extérieur') OR VOCATION LIKE '%relais%' OR VOCATION LIKE 'CFF%'"}
    return None
