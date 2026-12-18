// Cloudflare Worker für blauezonen.ch
// Statische Dateien kommen direkt aus den Assets. Der Worker beantwortet nur
// /erinnerung.ics: ein Kalendertermin mit Alarm vor Ablauf der Parkscheibe.

const T = {
  de: { sum: "Parkscheibe läuft ab", desc: (t, m) => `Wegfahren bis ${t} Uhr. Parkscheibe gestellt auf ${m} Uhr. Massgebend ist die Signalisation vor Ort. blauezonen.ch`, alarm: "In 10 Minuten läuft deine Parkscheibe ab" },
  fr: { sum: "Le disque de stationnement expire", desc: (t, m) => `Partir avant ${t}. Disque réglé sur ${m}. Seule la signalisation sur place fait foi. blauezonen.ch`, alarm: "Votre disque expire dans 10 minutes" },
  en: { sum: "Parking disc expires", desc: (t, m) => `Leave by ${t}. Disc set to ${m}. The signs on site take precedence. blauezonen.ch`, alarm: "Your parking disc expires in 10 minutes" },
  it: { sum: "Il disco orario scade", desc: (t, m) => `Partire entro le ${t}. Disco impostato sulle ${m}. Fa stato la segnaletica sul posto. blauezonen.ch`, alarm: "Il tuo disco orario scade tra 10 minuti" },
};

const VTZ = [
  "BEGIN:VTIMEZONE", "TZID:Europe/Zurich",
  "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST", "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
  "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET", "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD",
  "END:VTIMEZONE",
];

const esc = (s) => s.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n");
const fmt = (hhmm) => hhmm.slice(0, 2) + ":" + hhmm.slice(2);

function ics(url) {
  const q = url.searchParams;
  const d = q.get("d") || "", t = q.get("t") || "", m = q.get("m") || "";
  if (!/^\d{8}$/.test(d) || !/^([01]\d|2[0-3])[0-5]\d$/.test(t) || !/^([01]\d|2[0-3])[0-5]\d$/.test(m)) return null;
  const L = T[q.get("l")] || T.de;
  const end = new Date(Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8), +t.slice(0, 2), +t.slice(2) + 5));
  const p = (n) => String(n).padStart(2, "0");
  const endS = `${end.getUTCFullYear()}${p(end.getUTCMonth() + 1)}${p(end.getUTCDate())}T${p(end.getUTCHours())}${p(end.getUTCMinutes())}00`;
  const now = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
  const lines = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//blauezonen.ch//Parkscheibe//DE", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    ...VTZ,
    "BEGIN:VEVENT",
    `UID:${d}${t}-${crypto.randomUUID()}@blauezonen.ch`,
    `DTSTAMP:${now}`,
    `DTSTART;TZID=Europe/Zurich:${d}T${t}00`,
    `DTEND;TZID=Europe/Zurich:${endS}`,
    `SUMMARY:${esc(L.sum)}`,
    `DESCRIPTION:${esc(L.desc(fmt(t), fmt(m)))}`,
    "BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${esc(L.alarm)}`, "TRIGGER:-PT10M", "END:VALARM",
    "END:VEVENT", "END:VCALENDAR",
  ];
  return lines.join("\r\n") + "\r\n";
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/erinnerung.ics") {
      const body = ics(url);
      if (!body) return new Response("Ungültige Angaben", { status: 400 });
      return new Response(body, {
        headers: {
          "content-type": "text/calendar; charset=utf-8",
          "content-disposition": 'inline; filename="parkscheibe.ics"',
          "cache-control": "no-store",
          "x-robots-tag": "noindex",
        },
      });
    }
    return env.ASSETS.fetch(request);
  },
};
