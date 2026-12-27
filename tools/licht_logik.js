// GENERIERT aus tools/licht_logik.js + SSOT (tools/gen_licht.py). TROCKENLAUF: schreibt nie an Wago/DMX.
// Eingang: haus/io/<koppler>/<modul>/<kanal>        Zustand ON/OFF
//          haus/io/<koppler>/<modul>/<kanal>/event  {"event_type":"kurz|lang|lang_ende"}
// Ausgang: haus/trocken/licht/...  (Soll je Licht, letzte Entscheidung, Vergleich mit den echten Relais)
const D = __DATEN__;
const P = {
    pruef_ms: 4000,        // so lange darf NEXTos nach der letzten Aenderung brauchen
    dimm_takt_ms: 200, dimm_schritt: 5, dimm_min: 5,   // ANNAHME: 0-100 % in 4 s
    stufen: [100],         // K1/K2 Kurzdruck: derzeit nur 100 % (Paul 2026-12-27). Spaeter erweiterbar, z. B. [100, 50, 20]
};
const B = 'haus/trocken/licht/';
const S = context.get('s') || {soll: {}, ist: {}, seq: {}, zeit: {}, pruef: {}, dimm: {}, ok: 0, abw: 0};
S.di = S.di || {}; S.auto = S.auto || {};   // Kontext ueberlebt ein Deploy, aeltere Staende kennen beides nicht
context.set('s', S);

const sende = (topic, payload, retain) => node.send({topic: B + topic, retain,
    payload: typeof payload === 'object' ? JSON.stringify(payload) : String(payload)});
const lichter = z => D.gruppen[z] || (D.lichter[z] ? [z] : []);
const wert = l => S.soll[l] || 0;
const relaisSoll = r => D.relais[r].some(l => wert(l) > 0);

function setze(l, w) {
    w = Math.max(0, Math.min(100, Math.round(w)));
    if (S.soll[l] === w) return;
    const r = D.lichter[l].relais, vorher = r && relaisSoll(r);
    S.soll[l] = w;
    sende('soll/' + D.lichter[l].slug, w, true);
    if (r && relaisSoll(r) !== vorher) pruefeSpaeter(r);
}
function zeitStopp(z) { clearTimeout(S.zeit[z]); delete S.zeit[z]; }
function dimmStopp(z) { clearInterval(S.dimm[z]); delete S.dimm[z]; }
function aus(z) {
    dimmStopp(z);
    for (const l of lichter(z)) { zeitStopp(l); setze(l, 0); }
    zeitStopp(z);
}
function szene(n) { for (const [l, w] of D.szenen[n]) { zeitStopp(l); setze(l, w); } }

const A = {
    ein: z => { zeitStopp(z); for (const l of lichter(z)) { zeitStopp(l); setze(l, 100); } },
    preset: z => { for (const l of lichter(z)) if (!(D.preset_ohne[z] || []).includes(l)) setze(l, D.lichter[l].preset); },
    aus,
    szene,
    szene_aus: n => { for (const [l] of D.szenen[n]) setze(l, 0); },
    zeit: (z, s) => {
        A.ein(z);
        S.zeit[z] = setTimeout(() => { delete S.zeit[z]; aus(z); melde('Zeit abgelaufen', z + ' aus'); }, s * 1000);
    },
    folge: (n, szenen) => { const i = S.seq[n] || 0; S.seq[n] = (i + 1) % szenen.length; szene(szenen[i]); },
    stufe: (n, z) => { const i = S.seq[n] || 0; S.seq[n] = (i + 1) % P.stufen.length;
        for (const l of lichter(z)) setze(l, P.stufen[i]); },
    folge_reset: n => { S.seq[n] = 0; },
    dimmen: (z, richtung) => {
        dimmStopp(z);
        const t0 = Date.now();
        S.dimm[z] = setInterval(() => {
            for (const l of lichter(z)) setze(l, Math.max(P.dimm_min, wert(l) + richtung * P.dimm_schritt));
            if (Date.now() - t0 > 10000) dimmStopp(z);     // Sicherung, falls lang_ende fehlt
        }, P.dimm_takt_ms);
    },
    dimm_stopp: dimmStopp,
};
function melde(ausloeser, text) {
    sende('entscheidung', {zeit: new Date().toISOString(), ausloeser, aktion: text}, true);
    node.status({fill: 'blue', shape: 'dot', text: ausloeser + ': ' + text});
}

// --- Vergleich mit dem, was NEXTos wirklich schaltet (nur Relais; DMX ist nicht ruecklesbar) ---
function pruefeSpaeter(r) {
    clearTimeout(S.pruef[r]);
    S.pruef[r] = setTimeout(() => pruefe(r), P.pruef_ms);
}
function pruefe(r) {
    delete S.pruef[r];
    if (S.ist[r] === undefined) return;
    const soll = relaisSoll(r), ist = S.ist[r], namen = D.relais[r].join(' / ');
    // Melder-Lichter zaehlen erst ab dem ersten eigenen Ausloeser: davor ist ein laufender Nachlauf unbekannt.
    const anlauf = Object.values(D.melder).some(m => D.lichter[m.licht].relais === r) && !S.auto[r];
    const gleich = soll === ist, auto = D.automatik.includes(r) || anlauf;
    if (gleich) S.ok++; else if (!auto) S.abw++;
    const e = {zeit: new Date().toISOString(), licht: namen, soll: soll ? 'ein' : 'aus', ist: ist ? 'ein' : 'aus',
               ergebnis: gleich ? 'gleich' : anlauf ? 'Automatik (Anlauf)' : auto ? 'Automatik (noch nicht abgebildet)' : 'ABWEICHUNG'};
    sende('vergleich/' + D.relais_slug[r], e, true);
    if (!gleich && !auto) sende('abweichung', e, true);
    sende('zaehler', {gleich: S.ok, abweichung: S.abw}, true);
    if (!gleich) uebernehme(r);                            // sonst zoege sich ein Fehler durch alle Folgeschritte
}
function uebernehme(r) {
    for (const l of D.relais[r]) {
        const w = S.ist[r] ? (wert(l) || D.lichter[l].preset) : 0;
        if (S.ist[r] && l !== D.relais[r][0] && relaisSoll(r)) continue;
        if (S.soll[l] !== w) { S.soll[l] = w; sende('soll/' + D.lichter[l].slug, w, true); }
    }
}

// --- Bewegungsmelder und Kontakte (logic.yaml: innenlicht_automatik) ---
function melder(m, ein) {
    if (m.art === 'bewegung' && !ein) return;   // Ende des Impulses ist ohne Bedeutung
    const l = m.licht;
    S.auto[D.lichter[l].relais] = true;
    if (ein) {
        zeitStopp(l);
        if (!wert(l)) melde(m.art === 'kontakt' ? 'Kontakt' : 'Bewegung', l + ' ein');   // Verlaengerungen nicht melden
        setze(l, wert(l) || D.lichter[l].preset);
    }
    if (m.art === 'bewegung' || !ein) {         // Nachlauf: Bewegung ab Impulsbeginn, Kontakt ab OFF
        zeitStopp(l);
        S.zeit[l] = setTimeout(() => {
            delete S.zeit[l];
            if (wert(l)) { setze(l, 0); melde('Nachlauf abgelaufen', l + ' aus'); }
        }, m.nachlauf_s * 1000);
    }
}

// --- Eingang ---
const topic = msg.topic || '';
let kanal = topic, ev = null;
if (topic.endsWith('/event')) {
    kanal = topic.slice(0, -6);
    const p = typeof msg.payload === 'string' ? JSON.parse(msg.payload) : msg.payload;
    ev = p.event_type;
} else if (D.relais[topic]) {
    const neu = String(msg.payload) === 'ON';
    if (S.ist[topic] === neu) return null;
    const erst = S.ist[topic] === undefined;
    S.ist[topic] = neu;
    if (erst) uebernehme(topic); else pruefeSpaeter(topic);
    return null;
} else if (D.melder[topic]) {
    const ein = String(msg.payload) === 'ON', vorher = S.di[topic];
    S.di[topic] = ein;
    if (vorher !== undefined && vorher !== ein) melder(D.melder[topic], ein);
    return null;
} else if (D.taster[topic]) {
    // Nur echte Flanke AUS -> EIN. Nicht msg.retain pruefen: bei MQTT 5 ist das auch bei Live-Werten gesetzt.
    // Der erste Wert nach dem Start ist nur der Ausgangszustand.
    const ein = String(msg.payload) === 'ON', vorher = S.di[topic];
    S.di[topic] = ein;
    if (ein && vorher === false) ev = 'druck';
}
const t = ev && D.taster[kanal];
if (!t || !t.ev[ev]) return null;
for (const [f, ...args] of t.ev[ev]) A[f](...args);
melde(t.name + ' ' + ev, t.ev[ev].map(a => a[0] + ' ' + a[1]).join(', '));
return null;
