# Rechtstexte je Sprache. Die deutsche Fassung ist massgebend.
MAIL = '<a href="mailto:jeremie.schmid@gmail.com">jeremie.schmid@gmail.com</a>'


def legal(lang):
    t = L[lang]
    return f"""<div class="modal" id="legalModal">
  <div class="dialog" role="dialog" aria-modal="true" aria-label="{t['aria']}">
    <div class="cardhead" style="align-items:center">
      <div class="tabs" role="tablist">
        <button role="tab" data-tab="impressum">{t['imp']}</button>
        <button role="tab" data-tab="datenschutz">{t['ds']}</button>
        <button role="tab" data-tab="haftung">{t['haft1']}<span class="hidem">{t['haft2']}</span></button>
      </div>
      <button class="x" data-close aria-label="{t['close']}" style="width:40px;height:40px">×</button>
    </div>
    <div class="tabpane" data-pane="impressum">
      <p class="lh">{t['imp']}</p>
      {t['imp_body']}
    </div>
    <div class="tabpane" data-pane="datenschutz">
      <p class="lh">{t['ds']}</p>
      {t['ds_body']}
    </div>
    <div class="tabpane" data-pane="haftung">
      <p class="lh">{t['haft1']}{t['haft2']}</p>
      {t['haft_body']}
    </div>
  </div>
</div>"""


L = {
    "de": {
        "aria": "Impressum und Datenschutz", "imp": "Impressum", "ds": "Datenschutz", "haft1": "Haftung", "haft2": " und Quellen", "close": "Schliessen",
        "imp_body": f"""<p><b>Verantwortlich für den Inhalt</b><br>Jeremie Schmid<br>Eigerstrasse 6<br>3007 Bern, Schweiz<br>E-Mail: {MAIL}</p>
      <p>Blaue Zone ist ein privates, nicht kommerzielles Projekt. Es ist kein Angebot der Städte Bern, Luzern, Zürich, St. Gallen, Biel/Bienne, Genf und Lausanne oder des Kantons Genf und steht in keiner Verbindung zu ihnen.</p>
      <p>Freiwillige Unterstützung über TWINT oder Buy Me a Coffee ist eine Spende ohne Gegenleistung.</p>""",
        "ds_body": f"""<p>Diese Seite setzt keine Cookies und speichert selbst keine Personendaten. Nur deine gewählte Hintergrundkarte und die zuletzt angesehene Stadt bleiben in deinem Browser gespeichert (localStorage).</p>
      <p><b>Besucherstatistik:</b> Für eine grobe Statistik der Seitenaufrufe nutzen wir GoatCounter (goatcounter.com). GoatCounter setzt keine Cookies und speichert laut Anbieter keine Personendaten dauerhaft. Erfasst werden die aufgerufene Seite, die verweisende Seite, Browser, Betriebssystem, Bildschirmgrösse und das Land, ohne Bezug zu einer Person.</p>
      <p><b>Hosting:</b> Die Seite liegt bei Cloudflare, Inc. in den USA. Cloudflare verwaltet auch die DNS-Einträge der Domain. Cloudflare protokolliert technische Zugriffsdaten wie IP-Adresse, Zeitpunkt und Browser, um die Seite auszuliefern und zu schützen. Cloudflare ist nach eigenen Angaben unter dem Swiss-U.S. Data Privacy Framework zertifiziert. Für zertifizierte US-Unternehmen anerkennt der Bundesrat seit dem 15. September 2024 ein angemessenes Datenschutzniveau.</p>
      <p><b>Karten und Daten:</b> Beim Laden ruft dein Browser die Parkfelder direkt bei der jeweiligen Stadt ab (map.bern.ch, map.stadtluzern.ch, daten.stadt.sg.ch, ogd.stadt-zuerich.ch, www.pls-zh.ch oder für Genf beim Kanton unter vector.sitg.ge.ch) und die Hintergrundkarten bei swisstopo (wmts.geo.admin.ch). Die Daten von Biel/Bienne und Lausanne liegen als Kopie auf blauezonen.ch. Für die Adresssuche und die Adresse im Popup geht deine Eingabe beziehungsweise der angeklickte Punkt an geo.admin.ch, die Geodateninfrastruktur des Bundes. Diese Stellen in der Schweiz sehen dabei deine IP-Adresse. Damit du auch Lokale wie Bars oder Restaurants findest, geht deine Sucheingabe zusätzlich an photon.komoot.io (komoot GmbH, Deutschland), eine Suche auf Basis von OpenStreetMap. komoot sieht dabei ebenfalls deine IP-Adresse.</p>
      <p><b>Weiterleitungen:</b> Erst wenn du darauf tippst, öffnet sich Google Maps (Route), Google Kalender (Erinnerung) oder die Spendenseite von TWINT oder Buy Me a Coffee. Die Kalender-Erinnerung als Datei erzeugt blauezonen.ch selbst, ohne etwas zu speichern. Feedback läuft über dein eigenes E-Mail-Programm. Wenn du „Melden“ antippst, stehen der Ort des Feldes und die Seite schon im Entwurf. Gesendet wird erst, wenn du selbst auf Senden tippst. Dort gelten deren Datenschutzbestimmungen.</p>
      <p>Dein Standort wird nur in deinem Browser verwendet und nicht übertragen. Fragen: {MAIL}</p>""",
        "haft_body": """<p>Alle Angaben ohne Gewähr. Massgebend ist immer die Signalisation vor Ort. Für Bussen wird keine Haftung übernommen.</p>
      <p><b>Bern:</b> Geodaten Stadt Bern (Parkplätze öffentlich, Parkkartenzonen), bei jedem Aufruf live abgefragt<span id="standTxt-bern"></span>. Die Stadt Bern übernimmt keine Gewähr für diese Daten; rechtsverbindliche Auskünfte erteilen die Behörden.</p>
      <p><b>Luzern:</b> Geodaten Stadt Luzern, Geoinformationszentrum (Öffentlicher Parkplatz, Parkkartenzonen), bei jedem Aufruf live abgefragt.</p>
      <p><b>Zürich:</b> Geodaten Stadt Zürich, Dienstabteilung Verkehr (öffentlich zugängliche Parkplätze DAV), bei jedem Aufruf live abgefragt. Freie Nutzung.</p>
      <p><b>St. Gallen:</b> Stadt St.Gallen, Open Data (Parkplätze und Parkflächen der Stadt St.Gallen), Datenstand 5.7.2023, bei jedem Aufruf abgefragt. Freie Nutzung mit Quellenangabe.</p>
      <p><b>Biel/Bienne:</b> Geodaten Stadt Biel, Infrastruktur und Mobilität (Öffentliche Parkfelder), einmal pro Monat übernommen und auf blauezonen.ch gespeichert. Nutzung mit Quellenangabe.</p>
      <p><b>Genf:</b> Geodaten Kanton Genf, SITG, Office cantonal des transports (Stationnement sur la voie publique, Zones de parcage avec macaron), bei jedem Aufruf live abgefragt. Freie Nutzung mit Quellenangabe. Die Daten decken die Stadt Genf und die stark verstädterten Gemeinden ab.</p>
      <p><b>Lausanne:</b> Ville de Lausanne, Service de la mobilité et de l’aménagement des espaces publics (Stationnement, über viageo.ch und opendata.swiss), einmal pro Woche übernommen und auf blauezonen.ch gespeichert. Freie Nutzung mit Quellenangabe, auch kommerziell.</p>
      <p><b>Parkhäuser:</b> Bern: Geodaten Stadt Bern (Parkhäuser mit freien Plätzen). Zürich: Parkleitsystem der Stadt Zürich (pls-zh.ch), Standorte über die Adresssuche von geo.admin.ch zugeordnet. St. Gallen: Stadt St.Gallen, Open Data (Freie Parkplätze in der Stadt St.Gallen, PLS), Lizenz CC BY-NC, nur nicht kommerzielle Nutzung. Luzern: Geodaten Stadt Luzern (öffentliches Parkhaus), ohne Belegung. Biel/Bienne: Geodaten Stadt Biel (Parkings), Stand 12.05.2025, ohne Belegung. Genf: Geodaten Kanton Genf, SITG (Parkings), öffentliche Parkhäuser und P+R, ohne Belegung. P+Rail: SBB, Datensatz Bike and Car Parking auf opentransportdata.swiss, wöchentlich übernommen und auf blauezonen.ch gespeichert, freie Nutzung mit Quellenangabe. Die angezeigte Belegung kann von der Lage vor Ort abweichen.</p>
      <p><b>Adressen:</b> Gebäude- und Wohnungsregister und amtliches Strassenverzeichnis über geo.admin.ch. <b>Lokale:</b> © OpenStreetMap-Mitwirkende (ODbL), Suche über Photon von komoot. <b>Karten:</b> © swisstopo (Luftbild, Landeskarte). <b>Regeln:</b> Signalisationsverordnung (SSV), Art. 48a und Anhang 3.</p>
      <p>Schrift: Barlow (SIL Open Font License). Kartenbibliothek: Leaflet (BSD-Lizenz).</p>""",
    },
    "fr": {
        "aria": "Mentions légales et protection des données", "imp": "Mentions légales", "ds": "Protection des données", "haft1": "Responsabilité", "haft2": " et sources", "close": "Fermer",
        "imp_body": f"""<p><i>Traduction de la version allemande. En cas de divergence, la version allemande fait foi.</i></p>
      <p><b>Responsable du contenu</b><br>Jeremie Schmid<br>Eigerstrasse 6<br>3007 Berne, Suisse<br>E-mail : {MAIL}</p>
      <p>Zone bleue (Blaue Zone) est un projet privé et non commercial. Ce n’est pas une offre des villes de Berne, Lucerne, Zurich, Saint-Gall, Bienne, Genève et Lausanne ni du canton de Genève et il n’a aucun lien avec eux.</p>
      <p>Un soutien volontaire via TWINT ou Buy Me a Coffee est un don sans contrepartie.</p>""",
        "ds_body": f"""<p><i>Traduction de la version allemande. En cas de divergence, la version allemande fait foi.</i></p>
      <p>Ce site ne place pas de cookies et n’enregistre lui-même aucune donnée personnelle. Seuls le fond de carte choisi et la dernière ville consultée restent enregistrés dans votre navigateur (localStorage).</p>
      <p><b>Statistique de visites :</b> Pour une statistique sommaire des pages vues, nous utilisons GoatCounter (goatcounter.com). Selon le fournisseur, GoatCounter ne place pas de cookies et n’enregistre pas durablement de données personnelles. Sont enregistrés la page consultée, la page de provenance, le navigateur, le système d’exploitation, la taille d’écran et le pays, sans lien avec une personne.</p>
      <p><b>Hébergement :</b> Le site est hébergé par Cloudflare, Inc. aux États-Unis. Cloudflare gère également les enregistrements DNS du domaine. Cloudflare enregistre des données techniques d’accès comme l’adresse IP, l’heure et le navigateur afin de livrer et de protéger le site. Selon ses propres indications, Cloudflare est certifié selon le Swiss-U.S. Data Privacy Framework. Depuis le 15 septembre 2024, le Conseil fédéral reconnaît un niveau de protection adéquat pour les entreprises américaines certifiées.</p>
      <p><b>Cartes et données :</b> Au chargement, votre navigateur obtient les places directement auprès de la ville concernée (map.bern.ch, map.stadtluzern.ch, daten.stadt.sg.ch, ogd.stadt-zuerich.ch, www.pls-zh.ch ou, pour Genève, auprès du canton sous vector.sitg.ge.ch) et les fonds de carte auprès de swisstopo (wmts.geo.admin.ch). Les données de Bienne et de Lausanne sont stockées en copie sur blauezonen.ch. Pour la recherche d’adresse et l’adresse dans la fenêtre d’information, votre saisie ou le point cliqué est transmis à geo.admin.ch, l’infrastructure fédérale de géodonnées. Ces services en Suisse voient votre adresse IP. Pour que vous trouviez aussi des lieux comme des bars ou des restaurants, votre recherche est en outre transmise à photon.komoot.io (komoot GmbH, Allemagne), une recherche basée sur OpenStreetMap. komoot voit également votre adresse IP.</p>
      <p><b>Redirections :</b> Google Maps (itinéraire), Google Agenda (rappel) ou la page de don de TWINT ou Buy Me a Coffee ne s’ouvrent que si vous les touchez. Le fichier de rappel pour le calendrier est créé par blauezonen.ch, sans rien enregistrer. Les retours passent par votre propre programme de messagerie. Si vous touchez « Signaler », le lieu de la place et la page figurent déjà dans le brouillon. Rien n’est envoyé avant que vous touchiez Envoyer. Leurs règles de protection des données s’y appliquent.</p>
      <p>Votre position n’est utilisée que dans votre navigateur et n’est pas transmise. Questions : {MAIL}</p>""",
        "haft_body": """<p><i>Traduction de la version allemande. En cas de divergence, la version allemande fait foi.</i></p>
      <p>Toutes les indications sans garantie. Seule la signalisation sur place fait foi. Aucune responsabilité n’est assumée pour les amendes.</p>
      <p><b>Berne :</b> Géodonnées Ville de Berne (places publiques, zones de stationnement), consultées en direct à chaque visite<span id="standTxt-bern"></span>. La ville de Berne n’assume aucune garantie pour ces données ; seules les autorités donnent des renseignements juridiquement contraignants.</p>
      <p><b>Lucerne :</b> Géodonnées Ville de Lucerne, centre de géoinformation (places publiques, zones de stationnement), consultées en direct à chaque visite.</p>
      <p><b>Zurich :</b> Géodonnées Ville de Zurich, service de la circulation (places publiques DAV), consultées en direct à chaque visite. Utilisation libre.</p>
      <p><b>Saint-Gall :</b> Ville de Saint-Gall, Open Data (places et surfaces de stationnement), état des données 5.7.2023, consultées à chaque visite. Utilisation libre avec indication de la source.</p>
      <p><b>Bienne :</b> Géodonnées Ville de Bienne, infrastructures et mobilité (places de stationnement publiques), reprises une fois par mois et stockées sur blauezonen.ch. Utilisation avec indication de la source.</p>
      <p><b>Genève :</b> géodonnées du canton de Genève, SITG, Office cantonal des transports (Stationnement sur la voie publique, Zones de parcage avec macaron), interrogées en direct à chaque visite. Utilisation libre avec indication de la source. Les données couvrent la ville de Genève et les communes fortement urbanisées.</p>
      <p><b>Lausanne :</b> Ville de Lausanne, Service de la mobilité et de l’aménagement des espaces publics (Stationnement, via viageo.ch et opendata.swiss), reprises une fois par semaine et enregistrées sur blauezonen.ch. Utilisation libre avec indication de la source, y compris commerciale.</p>
      <p><b>Parkings :</b> Berne : géodonnées Ville de Berne (parkings avec places libres). Zurich : système de guidage de la Ville de Zurich (pls-zh.ch), emplacements attribués via la recherche d’adresse de geo.admin.ch. Saint-Gall : Ville de Saint-Gall, Open Data (places libres, PLS), licence CC BY-NC, usage non commercial uniquement. Lucerne : géodonnées Ville de Lucerne (parkings publics), sans occupation. Bienne : géodonnées Ville de Bienne (parkings), état 12.05.2025, sans occupation. Genève : géodonnées du canton de Genève, SITG (parkings), parkings publics et P+R, sans occupation. P+Rail : CFF, jeu de données Bike and Car Parking sur opentransportdata.swiss, repris chaque semaine et stocké sur blauezonen.ch, utilisation libre avec indication de la source. L’occupation affichée peut différer de la situation sur place.</p>
      <p><b>Adresses :</b> Registre des bâtiments et des logements et répertoire officiel des rues via geo.admin.ch. <b>Lieux :</b> © contributeurs OpenStreetMap (ODbL), recherche via Photon de komoot. <b>Cartes :</b> © swisstopo (photo aérienne, carte nationale). <b>Règles :</b> ordonnance sur la signalisation routière (OSR), art. 48a et annexe 3.</p>
      <p>Police : Barlow (SIL Open Font License). Bibliothèque cartographique : Leaflet (licence BSD).</p>""",
    },
    "en": {
        "aria": "Imprint and privacy", "imp": "Imprint", "ds": "Privacy", "haft1": "Liability", "haft2": " and sources", "close": "Close",
        "imp_body": f"""<p><i>Translation of the German version. In case of discrepancies, the German version prevails.</i></p>
      <p><b>Responsible for the content</b><br>Jeremie Schmid<br>Eigerstrasse 6<br>3007 Bern, Switzerland<br>Email: {MAIL}</p>
      <p>Blue zone (Blaue Zone) is a private, non-commercial project. It is not a service of the cities of Bern, Lucerne, Zurich, St. Gallen, Biel/Bienne, Geneva and Lausanne or of the canton of Geneva and is not affiliated with them.</p>
      <p>Voluntary support via TWINT or Buy Me a Coffee is a donation without any service in return.</p>""",
        "ds_body": f"""<p><i>Translation of the German version. In case of discrepancies, the German version prevails.</i></p>
      <p>This site sets no cookies and stores no personal data itself. Only your chosen base map and the city you last viewed are stored in your browser (localStorage).</p>
      <p><b>Visitor statistics:</b> For rough statistics of page views we use GoatCounter (goatcounter.com). According to the provider, GoatCounter sets no cookies and does not permanently store personal data. It records the page visited, the referring page, browser, operating system, screen size and country, without reference to a person.</p>
      <p><b>Hosting:</b> The site is hosted by Cloudflare, Inc. in the USA. Cloudflare also manages the domain’s DNS records. Cloudflare logs technical access data such as IP address, time and browser to deliver and protect the site. According to its own statement, Cloudflare is certified under the Swiss-U.S. Data Privacy Framework. Since 15 September 2024 the Swiss Federal Council recognises an adequate level of data protection for certified US companies.</p>
      <p><b>Maps and data:</b> When loading, your browser fetches the parking spaces directly from the city concerned (map.bern.ch, map.stadtluzern.ch, daten.stadt.sg.ch, ogd.stadt-zuerich.ch, www.pls-zh.ch or, for Geneva, from the canton at vector.sitg.ge.ch) and the base maps from swisstopo (wmts.geo.admin.ch). The Biel/Bienne and Lausanne data is stored as a copy on blauezonen.ch. For the address search and the address in the popup, your input or the clicked point is sent to geo.admin.ch, the federal geodata infrastructure. These services in Switzerland see your IP address. So that you can also find places such as bars or restaurants, your search is also sent to photon.komoot.io (komoot GmbH, Germany), a search based on OpenStreetMap. komoot also sees your IP address.</p>
      <p><b>Redirects:</b> Google Maps (route), Google Calendar (reminder) or the donation page of TWINT or Buy Me a Coffee only open when you tap them. The calendar reminder file is created by blauezonen.ch itself, without storing anything. Feedback goes through your own e-mail program. When you tap “Report”, the location of the space and the page are already in the draft. Nothing is sent until you tap Send yourself. Their privacy policies apply there.</p>
      <p>Your location is only used in your browser and is not transmitted. Questions: {MAIL}</p>""",
        "haft_body": """<p><i>Translation of the German version. In case of discrepancies, the German version prevails.</i></p>
      <p>All information without guarantee. The signs on site always take precedence. No liability is accepted for fines.</p>
      <p><b>Bern:</b> City of Bern geodata (public parking, permit zones), queried live on every visit<span id="standTxt-bern"></span>. The city of Bern gives no guarantee for this data; legally binding information is provided by the authorities.</p>
      <p><b>Lucerne:</b> City of Lucerne geodata, geoinformation centre (public parking, permit zones), queried live on every visit.</p>
      <p><b>Zurich:</b> City of Zurich geodata, traffic department (public parking DAV), queried live on every visit. Free use.</p>
      <p><b>St. Gallen:</b> City of St. Gallen, open data (parking spaces and areas), data as of 5.7.2023, queried on every visit. Free use with attribution.</p>
      <p><b>Biel/Bienne:</b> City of Biel/Bienne geodata, infrastructure and mobility (public parking spaces), taken over once a month and stored on blauezonen.ch. Use with attribution.</p>
      <p><b>Geneva:</b> Canton of Geneva geodata, SITG, cantonal transport office (Stationnement sur la voie publique, Zones de parcage avec macaron), queried live on every visit. Free use with attribution. The data covers the city of Geneva and the highly urbanised municipalities.</p>
      <p><b>Lausanne:</b> City of Lausanne, mobility and public space department (Stationnement, via viageo.ch and opendata.swiss), taken over once a week and stored on blauezonen.ch. Free use with attribution, including commercial use.</p>
      <p><b>Car parks:</b> Bern: City of Bern geodata (car parks with free spaces). Zurich: City of Zurich parking guidance system (pls-zh.ch), locations matched via the geo.admin.ch address search. St. Gallen: City of St. Gallen, open data (free parking spaces, PLS), licence CC BY-NC, non-commercial use only. Lucerne: City of Lucerne geodata (public car parks), without occupancy. Biel/Bienne: City of Biel/Bienne geodata (parkings), as of 12.05.2025, without occupancy. Geneva: Canton of Geneva geodata, SITG (parkings), public car parks and P+R, without occupancy. P+Rail: SBB, Bike and Car Parking dataset on opentransportdata.swiss, taken over weekly and stored on blauezonen.ch, free use with attribution. The occupancy shown may differ from the situation on site.</p>
      <p><b>Addresses:</b> Federal register of buildings and dwellings and official street directory via geo.admin.ch. <b>Places:</b> © OpenStreetMap contributors (ODbL), search via Photon by komoot. <b>Maps:</b> © swisstopo (aerial imagery, national map). <b>Rules:</b> Swiss Road Signs Ordinance (SSV), Art. 48a and Annex 3.</p>
      <p>Font: Barlow (SIL Open Font License). Map library: Leaflet (BSD licence).</p>""",
    },
    "it": {
        "aria": "Note legali e protezione dei dati", "imp": "Note legali", "ds": "Protezione dei dati", "haft1": "Responsabilità", "haft2": " e fonti", "close": "Chiudi",
        "imp_body": f"""<p><i>Traduzione della versione tedesca. In caso di divergenze fa stato la versione tedesca.</i></p>
      <p><b>Responsabile del contenuto</b><br>Jeremie Schmid<br>Eigerstrasse 6<br>3007 Berna, Svizzera<br>E-mail: {MAIL}</p>
      <p>Zona blu (Blaue Zone) è un progetto privato e non commerciale. Non è un’offerta delle città di Berna, Lucerna, Zurigo, San Gallo, Bienne, Ginevra e Losanna né del Cantone di Ginevra e non ha alcun legame con esse.</p>
      <p>Un sostegno volontario tramite TWINT o Buy Me a Coffee è una donazione senza controprestazione.</p>""",
        "ds_body": f"""<p><i>Traduzione della versione tedesca. In caso di divergenze fa stato la versione tedesca.</i></p>
      <p>Questo sito non usa cookie e non salva dati personali. Nel tuo browser restano salvati solo la mappa di base scelta e l’ultima città visitata (localStorage).</p>
      <p><b>Statistica delle visite:</b> Per una statistica approssimativa delle pagine viste usiamo GoatCounter (goatcounter.com). Secondo il fornitore, GoatCounter non usa cookie e non salva in modo permanente dati personali. Vengono rilevati la pagina visitata, la pagina di provenienza, il browser, il sistema operativo, la dimensione dello schermo e il paese, senza riferimento a una persona.</p>
      <p><b>Hosting:</b> Il sito è ospitato da Cloudflare, Inc. negli Stati Uniti. Cloudflare gestisce anche i record DNS del dominio. Cloudflare registra dati tecnici di accesso come indirizzo IP, ora e browser per fornire e proteggere il sito. Secondo le proprie indicazioni Cloudflare è certificata secondo lo Swiss-U.S. Data Privacy Framework. Dal 15 settembre 2024 il Consiglio federale riconosce un livello adeguato di protezione dei dati per le aziende statunitensi certificate.</p>
      <p><b>Mappe e dati:</b> Al caricamento il tuo browser ottiene i posteggi direttamente dalla città interessata (map.bern.ch, map.stadtluzern.ch, daten.stadt.sg.ch, ogd.stadt-zuerich.ch, www.pls-zh.ch o, per Ginevra, dal Cantone su vector.sitg.ge.ch) e le mappe di base da swisstopo (wmts.geo.admin.ch). I dati di Bienne e Losanna sono salvati come copia su blauezonen.ch. Per la ricerca di indirizzi e l’indirizzo nel popup, il testo inserito o il punto cliccato viene trasmesso a geo.admin.ch, l’infrastruttura federale dei geodati. Questi servizi in Svizzera vedono il tuo indirizzo IP. Per trovare anche locali come bar o ristoranti, la tua ricerca viene inoltre trasmessa a photon.komoot.io (komoot GmbH, Germania), una ricerca basata su OpenStreetMap. Anche komoot vede il tuo indirizzo IP.</p>
      <p><b>Inoltri:</b> Google Maps (percorso), Google Calendar (promemoria) o la pagina di donazione di TWINT o Buy Me a Coffee si aprono solo se li tocchi. Il file del promemoria per il calendario lo crea blauezonen.ch stesso, senza salvare nulla. Il feedback passa dal tuo programma di posta. Se tocchi «Segnala», il luogo del posteggio e la pagina sono già nella bozza. Non viene inviato nulla finché non tocchi tu Invia. Lì valgono le loro norme sulla protezione dei dati.</p>
      <p>La tua posizione è usata solo nel tuo browser e non viene trasmessa. Domande: {MAIL}</p>""",
        "haft_body": """<p><i>Traduzione della versione tedesca. In caso di divergenze fa stato la versione tedesca.</i></p>
      <p>Tutte le indicazioni senza garanzia. Fa stato sempre la segnaletica sul posto. Non si assume alcuna responsabilità per multe.</p>
      <p><b>Berna:</b> Geodati Città di Berna (posteggi pubblici, zone di parcheggio), consultati in diretta a ogni visita<span id="standTxt-bern"></span>. La città di Berna non garantisce questi dati; informazioni giuridicamente vincolanti sono fornite dalle autorità.</p>
      <p><b>Lucerna:</b> Geodati Città di Lucerna, centro di geoinformazione (posteggi pubblici, zone di parcheggio), consultati in diretta a ogni visita.</p>
      <p><b>Zurigo:</b> Geodati Città di Zurigo, servizio traffico (posteggi pubblici DAV), consultati in diretta a ogni visita. Uso libero.</p>
      <p><b>San Gallo:</b> Città di San Gallo, open data (posteggi e superfici di parcheggio), stato dei dati 5.7.2023, consultati a ogni visita. Uso libero con indicazione della fonte.</p>
      <p><b>Bienne:</b> Geodati Città di Bienne, infrastrutture e mobilità (posteggi pubblici), ripresi una volta al mese e salvati su blauezonen.ch. Uso con indicazione della fonte.</p>
      <p><b>Ginevra:</b> geodati del Cantone di Ginevra, SITG, Ufficio cantonale dei trasporti (Stationnement sur la voie publique, Zones de parcage avec macaron), interrogati in diretta a ogni visita. Uso libero con indicazione della fonte. I dati coprono la città di Ginevra e i comuni fortemente urbanizzati.</p>
      <p><b>Losanna:</b> Città di Losanna, servizio della mobilità e degli spazi pubblici (Stationnement, tramite viageo.ch e opendata.swiss), ripresi una volta alla settimana e salvati su blauezonen.ch. Uso libero con indicazione della fonte, anche commerciale.</p>
      <p><b>Autosili:</b> Berna: geodati Città di Berna (autosili con posti liberi). Zurigo: sistema di guida ai parcheggi della Città di Zurigo (pls-zh.ch), ubicazioni assegnate tramite la ricerca di indirizzi di geo.admin.ch. San Gallo: Città di San Gallo, open data (posti liberi, PLS), licenza CC BY-NC, solo uso non commerciale. Lucerna: geodati Città di Lucerna (autosili pubblici), senza occupazione. Bienne: geodati Città di Bienne (parking), stato 12.05.2025, senza occupazione. Ginevra: geodati del Cantone di Ginevra, SITG (parking), autosili pubblici e P+R, senza occupazione. P+Rail: FFS, set di dati Bike and Car Parking su opentransportdata.swiss, ripreso ogni settimana e salvato su blauezonen.ch, uso libero con indicazione della fonte. L’occupazione indicata può differire dalla situazione sul posto.</p>
      <p><b>Indirizzi:</b> Registro federale degli edifici e delle abitazioni e repertorio ufficiale delle vie tramite geo.admin.ch. <b>Locali:</b> © contributori di OpenStreetMap (ODbL), ricerca tramite Photon di komoot. <b>Mappe:</b> © swisstopo (foto aerea, carta nazionale). <b>Regole:</b> ordinanza sulla segnaletica stradale (OSStr), art. 48a e allegato 3.</p>
      <p>Carattere: Barlow (SIL Open Font License). Libreria cartografica: Leaflet (licenza BSD).</p>""",
    },
}
