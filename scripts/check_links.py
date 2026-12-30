#!/usr/bin/env python3
"""Prüft alle Links von blauezonen.ch.

Intern: jeder Link auf blauezonen.ch muss auf eine gebaute Datei zeigen.
Extern (mit --extern): jede Adresse auf anderen Websites muss erreichbar sein.

Ergebnis als Markdown in $GITHUB_STEP_SUMMARY (falls gesetzt) und auf stdout.
Exit-Code 1, wenn ein Link kaputt ist. Seiten, die automatische Abrufe
sperren (403, 429) oder vom Prüfserver aus nicht antworten, gelten als «nicht prüfbar» und lassen den Lauf nicht scheitern.
"""
import argparse, collections, concurrent.futures as cf, glob, html, os, re, ssl, sys, time
import urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://blauezonen.ch"
UA = "Mozilla/5.0 (compatible; blauezonen-linkcheck/1.0; +https://blauezonen.ch)"

# Adressen, die keine Links für Besucher sind (Schemas, Zähler, Kartenkacheln, Vorlagen)
SKIP_HOSTS = {"schema.org", "www.w3.org", "blauezonen.goatcounter.com", "wmts.geo.admin.ch"}

URL_RE = re.compile(r"""https?://[^\s"'<>`\\)\]]+""")
HREF_RE = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""")


def pages():
    for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if rel.split(os.sep)[0] in {"src", "scripts", "node_modules", ".git"}:
            continue
        yield rel, open(f, encoding="utf-8").read()


def page_url(rel):
    p = "/" + rel.replace(os.sep, "/")
    return p[: -len("index.html")] if p.endswith("index.html") else p


def local_exists(path):
    path = urllib.parse.unquote(path.split("#")[0].split("?")[0])
    if not path or path == "/":
        return os.path.isfile(os.path.join(ROOT, "index.html"))
    base = os.path.join(ROOT, path.lstrip("/"))
    if path.endswith("/"):
        return os.path.isfile(os.path.join(base, "index.html"))
    return os.path.isfile(base) or os.path.isfile(base + ".html") or os.path.isfile(os.path.join(base, "index.html"))


def is_template(u):
    return any(c in u for c in "{}$") or u.endswith(("=", "/id", "(")) or "%7B" in u


def collect():
    internal = collections.defaultdict(set)  # Pfad -> Seiten
    external = collections.defaultdict(set)  # URL -> Seiten
    for rel, text in pages():
        src = page_url(rel)
        for raw in HREF_RE.findall(text):
            h = html.unescape(raw).strip()
            if is_template(h) or h.startswith(("mailto:", "tel:", "data:", "javascript:", "#")):
                continue
            if h.startswith("/") and not h.startswith("//"):
                internal[h].add(src)
            elif h.startswith(SITE):
                internal[h[len(SITE):] or "/"].add(src)
        for u in URL_RE.findall(text):
            u = html.unescape(u).rstrip(".,;:")
            if is_template(u):
                continue
            host = urllib.parse.urlsplit(u).hostname or ""
            if host == "blauezonen.ch":
                internal[u[len(SITE):] or "/"].add(src)
            elif host and host not in SKIP_HOSTS:
                external[u].add(src)
    # Store-Links, die erst im Browser zusammengesetzt werden
    app = open(os.path.join(ROOT, "src", "app.html"), encoding="utf-8").read()
    for ios in re.findall(r"ios:'(\d+)'", app):
        external["https://apps.apple.com/ch/app/id" + ios].add("(Per App bezahlen, iPhone)")
    for pkg in re.findall(r"and:'([\w.]+)'", app):
        external["https://play.google.com/store/apps/details?id=" + pkg].add("(Per App bezahlen, Android)")
    return internal, external


def fetch(url):
    """Gibt (Status, Endadresse, Fehler) zurück. Status 0 = keine Verbindung."""
    ctx = ssl.create_default_context()
    last = (0, url, "")
    for attempt, method in enumerate(["HEAD", "GET", "GET"]):
        if attempt:
            time.sleep(3 * attempt)
        req = urllib.request.Request(url, method=method, headers={
            "User-Agent": UA, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
            "Accept-Language": "de-CH,de;q=0.9,fr;q=0.8,en;q=0.7"})
        try:
            with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
                return r.status, r.geturl(), ""
        except urllib.error.HTTPError as e:
            last = (e.code, url, e.reason)
            if e.code in (404, 410):
                return last
        except Exception as e:  # DNS, Zeitüberschreitung, TLS
            last = (0, url, type(e).__name__ + ": " + str(e)[:120])
    return last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extern", action="store_true", help="auch Links auf andere Websites abrufen")
    a = ap.parse_args()

    internal, external = collect()
    out = ["# Linkprüfung blauezonen.ch", ""]
    broken = 0

    missing = {p: s for p, s in internal.items() if not local_exists(p)}
    out.append(f"**Interne Links:** {len(internal)} geprüft, {len(missing)} kaputt")
    for p, s in sorted(missing.items()):
        broken += 1
        out.append(f"- ❌ `{p}` auf {len(s)} Seite(n), z. B. {sorted(s)[0]}")
    out.append("")

    if a.extern:
        res = {}
        with cf.ThreadPoolExecutor(8) as ex:
            for u, r in zip(external, ex.map(fetch, external)):
                res[u] = r
        # Kaputt nur bei eindeutiger Antwort des Servers. Zeitüberschreitung und DNS-Fehler
        # sind von GitHub aus häufig (Schweizer Behördenserver sperren ausländische Rechenzentren).
        bad = {u: r for u, r in res.items() if r[0] in (404, 410) or r[0] >= 500}
        blocked = {u: r for u, r in res.items() if r[0] in (0, 401, 403, 405, 429)}
        moved = {u: r for u, r in res.items() if 200 <= r[0] < 400 and r[1].rstrip("/") != u.rstrip("/")
                 and urllib.parse.urlsplit(u).hostname != "apps.apple.com"}
        out.append(f"**Externe Links:** {len(res)} geprüft, {len(bad)} kaputt, {len(blocked)} nicht prüfbar, {len(moved)} umgeleitet")
        for u, (st, fin, err) in sorted(bad.items()):
            broken += 1
            out.append(f"- ❌ {u} → {st or err} (auf {len(external[u])} Seite(n), z. B. {sorted(external[u])[0]})")
        if blocked:
            out += ["", "<details><summary>Nicht prüfbar (Website sperrt automatische Abrufe oder ist vom Prüfserver aus nicht erreichbar)</summary>", ""]
            out += [f"- {u} → {st or err}" for u, (st, _, err) in sorted(blocked.items())]
            out += ["", "</details>"]
        if moved:
            out += ["", "<details><summary>Umgeleitet (funktioniert, Adresse evtl. aktualisieren)</summary>", ""]
            out += [f"- {u} → {fin}" for u, (_, fin, _) in sorted(moved.items())]
            out += ["", "</details>"]
    else:
        out.append(f"Externe Links: {len(external)} gefunden, nicht abgerufen (nur mit --extern).")

    report = "\n".join(out) + "\n"
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
