"""Erzeugt die Vorschaubilder (og:image) für Startseite und Städte in allen Sprachen.

Aufruf (lokal, braucht Playwright mit Chromium):  python3 scripts/make_og.py
Ausgabe: og/<sprache>-<seite>.png (1200 x 630) und og.png (Deutsch, Startseite).
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from i18n import CITYNAME  # noqa: E402

LANGS = ["de", "fr", "en", "it"]
CITIES = ["bern", "luzern", "zuerich", "stgallen", "biel", "geneve", "lausanne"]
T = {
    "de": {"brand": "Blaue Zone", "sub": "Alle blauen Parkfelder auf einer Karte, mit Parkscheiben-Rechner", "pill": "Blaue Zone", "hour": "1 Std. mit Parkscheibe"},
    "fr": {"brand": "Zone bleue", "sub": "Toutes les places bleues sur une carte, avec calculateur de disque", "pill": "Zone bleue", "hour": "1 h avec disque"},
    "en": {"brand": "Blue zone", "sub": "Every blue zone parking space on one map, with parking disc calculator", "pill": "Blue zone", "hour": "1 h with parking disc"},
    "it": {"brand": "Zona blu", "sub": "Tutti i posteggi blu su una mappa, con calcolatore del disco orario", "pill": "Zona blu", "hour": "1 ora con disco orario"},
}
FONTS = (ROOT / "assets" / "fonts").as_uri()

LOGO = '<svg viewBox="0 0 64 64" width="76" height="76"><circle cx="32" cy="32" r="32" fill="#fff"/><g fill="none" stroke="#0068e0" stroke-linecap="round"><path d="M22 49V27" stroke-width="7"/><circle cx="33" cy="27" r="11" stroke-width="7"/><path d="M33 27v-4.6M33 27l3.6 2.2" stroke-width="2.8"/></g></svg>'


def street_map():
    """Stilisierte Karte: Strassenraster mit blauen Parkfeldern, einem Parkhaus und einem Standort."""
    s = ['<svg viewBox="0 0 1200 630" width="1200" height="630" xmlns="http://www.w3.org/2000/svg">',
         '<rect width="1200" height="630" fill="#e8edf2"/>',
         '<g transform="rotate(-18 900 315)">']
    # Häuserblöcke
    for x in range(380, 1500, 170):
        for y in range(-260, 900, 150):
            s.append(f'<rect x="{x+18}" y="{y+18}" width="134" height="114" rx="10" fill="#dde4eb"/>')
    s.append('<rect x="890" y="-90" width="304" height="264" rx="14" fill="#cfe6cf"/>')  # Park
    # Strassen
    for x in range(380, 1500, 170):
        s.append(f'<rect x="{x-9}" y="-400" width="18" height="1500" fill="#fff"/>')
    for y in range(-260, 900, 150):
        s.append(f'<rect x="300" y="{y-9}" width="1300" height="18" fill="#fff"/>')
    # Parkfelder entlang der Strassen
    def bay(x, y, w, h, c):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}"/>')
    blue, white = "#1a7dff", "#9aa7b5"
    for i, x in enumerate(range(380, 1500, 170)):
        for y in range(-240, 880, 150):
            c = white if (i * 7 + y) % 5 == 0 else blue
            for k in range(4):
                bay(x + 12, y + 22 + k * 26, 9, 20, c)
            if (i + y // 150) % 3:
                for k in range(4):
                    bay(x - 21, y + 22 + k * 26, 9, 20, blue)
    for y in range(-260, 900, 150):
        for x in range(400, 1500, 170):
            if (x // 170 + y // 150) % 2:
                for k in range(4):
                    bay(x + 14 + k * 30, y + 12, 24, 9, blue)
    s.append('</g>')
    # Parkhaus mit Ampelpunkt
    s.append('<g transform="translate(1040 190)"><circle r="25" fill="#0a4ea8" stroke="#fff" stroke-width="5"/>'
             '<text y="10" text-anchor="middle" font-family="Barlow Semi Condensed" font-weight="700" font-size="30" fill="#fff">P</text>'
             '<circle cx="19" cy="-19" r="9" fill="#1f9d4c" stroke="#fff" stroke-width="4"/></g>')
    # Standort
    s.append('<g transform="translate(880 330)"><circle r="40" fill="#0068e0" opacity=".18"/><circle r="15" fill="#0068e0" stroke="#fff" stroke-width="5"/></g>')
    s.append('</svg>')
    return "".join(s)


def page(lang, city):
    t = T[lang]
    title = t["brand"] if not city else f'{t["brand"]}<br>{CITYNAME[city][lang]}'
    cities = "" if city else '<div class="chips">' + "".join(f"<span>{CITYNAME[c][lang]}</span>" for c in CITIES) + "</div>"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Barlow";font-weight:600;src:url({FONTS}/barlow-latin-600-normal.woff2)}}
@font-face{{font-family:"Barlow";font-weight:500;src:url({FONTS}/barlow-latin-500-normal.woff2)}}
@font-face{{font-family:"Barlow Semi Condensed";font-weight:700;src:url({FONTS}/barlow-semi-condensed-latin-700-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;position:relative;font-family:Barlow,sans-serif}}
.map{{position:absolute;inset:0}}
.panel{{position:absolute;left:0;top:0;bottom:0;width:700px;background:#0068e0;clip-path:polygon(0 0,100% 0,84% 100%,0 100%);padding:58px 0 0 70px;color:#fff}}
.brand{{display:flex;align-items:center;gap:18px;font:600 30px/1 Barlow,sans-serif;opacity:.95}}
h1{{font:700 {104 if city else 128}px/0.95 "Barlow Semi Condensed",sans-serif;margin:{44 if city else 60}px 0 26px;letter-spacing:-1px}}
p{{font:500 29px/1.3 Barlow,sans-serif;max-width:500px;opacity:.92}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px;max-width:520px}}
.chips span{{font:600 22px/1 Barlow,sans-serif;background:rgba(255,255,255,.16);border-radius:999px;padding:10px 16px}}
.card{{position:absolute;right:56px;bottom:54px;background:#fff;border-radius:22px;padding:20px 24px;box-shadow:0 12px 34px rgba(10,30,60,.25);width:390px}}
.pill{{display:inline-block;font:600 18px/1 Barlow,sans-serif;color:#0058c0;background:#e6f0ff;border-radius:999px;padding:7px 12px}}
.card b{{display:block;font:700 34px/1.1 "Barlow Semi Condensed",sans-serif;color:#0068e0;margin-top:12px}}
</style></head><body>
<div class="map">{street_map()}</div>
<div class="panel"><div class="brand">{LOGO}blauezonen.ch</div><h1>{title}</h1><p>{t["sub"]}</p>{cities}</div>
<div class="card"><span class="pill">{t["pill"]}</span><b>{t["hour"]}</b></div>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    out = ROOT / "og"
    out.mkdir(exist_ok=True)
    tmp = ROOT / "og" / "_tmp.html"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        for lang in LANGS:
            for city in [None] + CITIES:
                tmp.write_text(page(lang, city), encoding="utf-8")
                pg.goto(tmp.as_uri())
                pg.wait_for_timeout(150)
                name = f"{lang}-{city or 'home'}.png"
                pg.screenshot(path=str(out / name))
        b.close()
    tmp.unlink()
    (ROOT / "og.png").write_bytes((out / "de-home.png").read_bytes())
    print("Vorschaubilder erzeugt:", len(list(out.glob("*.png"))))


if __name__ == "__main__":
    main()
