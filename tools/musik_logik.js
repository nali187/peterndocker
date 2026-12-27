// GENERIERT aus tools/musik_logik.js + SSOT (tools/gen_musik.py). Tutondo-Zentrale per UDP, Protokoll: docs/tutondo.md
// Eingang: haus/aktion/musik  {"zone":2,"befehl":"lauter"} bzw. mit "wert" bei lautstaerke/quelle
//          haus/io/...        Wandtaster (senden nur, wenn global.musik.taster_aktiv = true)
//          UDP-Antworten (Buffer), msg.topic 'takt' (fragt reihum eine Zone ab)
//          haus/musik/letzt/zone<n> (retained): gemerkte Lautstaerke und Quelle nach einem Neustart
// Ausgang 1: UDP, Ausgang 2: MQTT haus/musik/zone<n>, haus/musik/status, haus/trocken/musik/entscheidung
const D = __DATEN__;
const cfg = Object.assign({taster_aktiv: false, rampe_ms: 400, rampe_max_ms: 5000}, global.get('musik'));
const S = context.get('s') || {i: 0, zuletzt: 0, status: null, zonen: {}, di: {}, rampe: {}, warte: [], sendet: null, nach: {}};
for (const k of ['letzt', 'an', 'frei', 'ruhe']) S[k] = S[k] || {};
context.set('s', S);

const FEST = {aus: [4, 0], ein: [4, 1], umschalten: [4, 2], lauter: [5, 0], leiser: [6, 0], quelle_weiter: [13, 0],
              stumm: [22, 1], laut: [22, 0]};
const MIT_WERT = {lautstaerke: [15, 80], quelle: [19, 7]};      // [Befehl, Maximum]
const ABSTAND_MS = 60;                                          // zwischen zwei Paketen

const mqtt = (topic, payload, retain) => node.send([null, {topic, retain, payload}]);
function status(neu) {
    if (S.status === neu) return;
    S.status = neu;
    mqtt('haus/musik/status', neu, true);
    node.status(neu === 'online' ? {fill: 'green', shape: 'dot', text: 'Zentrale antwortet'}
        : {fill: 'red', shape: 'ring', text: 'Zentrale antwortet nicht'});
}
function abschicken() {
    const p = S.warte.shift();
    if (!p) { S.sendet = null; return; }
    node.send([{payload: Buffer.from(p)}, null]);
    S.sendet = setTimeout(abschicken, ABSTAND_MS);
}
function udp(bytes) {
    S.warte.push(bytes);
    if (!S.sendet) abschicken();
}
// --- Letzter Zustand je Zone: beim Einschalten Lautstärke und Quelle wiederherstellen, egal wer eingeschaltet hat ---
// S.letzt = gemerkt, S.an = Einschaltbefehl gesehen, S.frei = danach schon verstellt (dann nicht überschreiben),
// S.ruhe = bis dahin nichts merken, weil die Wiederherstellung noch läuft.
function merke(zone, neu) {
    const l = Object.assign({}, S.letzt[zone], neu);
    if (JSON.stringify(l) === JSON.stringify(S.letzt[zone])) return;
    S.letzt[zone] = l;
    mqtt('haus/musik/letzt/zone' + zone, JSON.stringify(l), true);
}
function vormerken(zone, name, wert) {      // auch für Taster, die NEXTos bedient
    const war = S.zonen[zone] && JSON.parse(S.zonen[zone]);
    if (!war || war.ein && name !== 'aus') return;
    if (name === 'lautstaerke') return merke(zone, {lautstaerke: wert});
    if (name === 'quelle') return merke(zone, {quelle: wert});
    const kurz_an = Date.now() - (S.an[zone] || 0) < 5000;
    if (!kurz_an) S.frei[zone] = {};
    if (name === 'aus') { delete S.an[zone]; return; }
    if (name === 'lauter' || name === 'leiser') S.frei[zone].lautstaerke = true;
    if (name === 'quelle_weiter' && kurz_an) S.frei[zone].quelle = true;
    if (!kurz_an && ['ein', 'umschalten', 'quelle_weiter'].includes(name)) S.an[zone] = Date.now();
}
function zustand(zone, z) {
    const vorher = S.zonen[zone] && JSON.parse(S.zonen[zone]);
    if (!z.ein) return;
    if (vorher && !vorher.ein) {            // gerade eingeschaltet
        const l = S.letzt[zone] || {}, frei = Date.now() - (S.an[zone] || 0) < 5000 ? S.frei[zone] || {} : {};
        const weg = [];
        if (l.quelle !== undefined && l.quelle !== z.quelle && !frei.quelle) weg.push([19, zone, l.quelle]);
        if (l.lautstaerke !== undefined && l.lautstaerke !== z.lautstaerke && !frei.lautstaerke) weg.push([15, zone, l.lautstaerke]);
        delete S.an[zone]; delete S.frei[zone];
        if (weg.length) {
            weg.forEach(udp);
            S.ruhe[zone] = Date.now() + 1500;
            nachlesen(zone);
            return;
        }
    }
    if (Date.now() > (S.ruhe[zone] || 0)) merke(zone, {lautstaerke: z.lautstaerke, quelle: z.quelle});
}
function nachlesen(zone) {
    clearTimeout(S.nach[zone]);
    S.nach[zone] = setTimeout(() => udp([50, zone, 0]), 300);
}
function befehl(zone, name, wert) {
    let b = Object.hasOwn(FEST, name) ? FEST[name] : null;
    if (Object.hasOwn(MIT_WERT, name)) {
        const [code, max] = MIT_WERT[name];
        if (Number.isInteger(wert) && wert >= 0 && wert <= max) b = [code, wert];
    }
    if (!b || !D.zonen.includes(zone)) { node.warn('Ungültiger Musikbefehl: ' + JSON.stringify({zone, befehl: name, wert})); return; }
    vormerken(zone, name, wert);
    udp([b[0], zone, b[1]]);
    nachlesen(zone);                                            // Ergebnis gleich nachlesen
}
function rampeStopp(t) { clearInterval(S.rampe[t]); delete S.rampe[t]; }
function taster(t, art) {
    const e = D.taster[t];
    if (art === 'lang_ende') { rampeStopp(t); return; }
    const akt = e.ev[art];
    if (!akt) return;
    const los = () => { for (const [zone, name] of akt) befehl(zone, name); };
    mqtt('haus/trocken/musik/entscheidung', JSON.stringify({zeit: new Date().toISOString(), ausloeser: e.name + ' ' + art,
        aktion: akt.map(([z, n]) => 'Zone ' + z + ' ' + n).join(', '), gesendet: cfg.taster_aktiv}), true);
    if (!cfg.taster_aktiv) { for (const [zone, name] of akt) vormerken(zone, name); return; }
    los();
    if (art !== 'lang') return;
    rampeStopp(t);                                              // Halten: lauter/leiser läuft weiter
    const t0 = Date.now();
    S.rampe[t] = setInterval(() => {
        if (Date.now() - t0 > cfg.rampe_max_ms) rampeStopp(t); else los();   // Sicherung, falls lang_ende fehlt
    }, cfg.rampe_ms);
}

if (Buffer.isBuffer(msg.payload)) {
    const b = msg.payload;
    if (msg.ip !== D.ip || b[0] !== 50 || b.length < 7 || !D.zonen.includes(b[1])) return null;
    S.zuletzt = Date.now();
    status('online');
    const neu = {ein: !!(b[4] & 2), stumm: !!(b[4] & 4), lautstaerke: b[5], quelle: b[6] & 15}, z = JSON.stringify(neu);
    zustand(b[1], neu);
    if (S.zonen[b[1]] !== z) { S.zonen[b[1]] = z; mqtt('haus/musik/zone' + b[1], z, true); }
    return null;
}
const t = String(msg.topic);
if (t === 'takt') {
    if (Date.now() - S.zuletzt > 10000) status('offline');
    if (S.warte.length < 5) udp([50, D.zonen[S.i++ % D.zonen.length], 0]);
} else if (t.startsWith('haus/musik/letzt/zone')) {
    const zone = Number(t.slice(21));
    if (!msg.retain || S.letzt[zone]) return null;              // nur beim Start laden, nie über Neueres
    let l;
    try { l = JSON.parse(msg.payload); } catch (e) { return null; }
    const passt = (w, max) => Number.isInteger(w) && w >= 0 && w <= max;
    if (l && passt(l.lautstaerke, 80) && passt(l.quelle, 7)) S.letzt[zone] = {lautstaerke: l.lautstaerke, quelle: l.quelle};
} else if (t === 'haus/aktion/musik') {
    if (msg.retain) return null;                                // alte, gespeicherte Befehle nie ausführen
    let a;
    try { a = JSON.parse(msg.payload); } catch (e) { a = null; }
    if (!a || typeof a !== 'object') { node.warn('Musikbefehl ist kein JSON-Objekt: ' + msg.payload); return null; }
    befehl(a.zone, a.befehl, a.wert);
} else if (t.endsWith('/event')) {
    const k = t.slice(0, -6);
    if (!D.taster[k] || msg.retain) return null;
    let a;
    try { a = JSON.parse(msg.payload); } catch (e) { return null; }
    taster(k, a.event_type);
} else if (D.taster[t]) {
    const vorher = S.di[t];
    S.di[t] = msg.payload;
    if (msg.payload === 'ON' && vorher === 'OFF') taster(t, 'druck');
    if (msg.payload === 'OFF') rampeStopp(t);
}
return null;
