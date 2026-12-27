#!/usr/bin/env python3
"""Prüft die Steuerung der Tutondo-Musikzentrale per UDP direkt auf dem Pi-Host (nur Standardbibliothek).

  python3 tools/tutondo_test.py lesen                     Fragt Zone 1-9 ab. Verändert nichts.
  python3 tools/tutondo_test.py setzen --zone 1 ein       Befehle wie NEXTos: aus | umschalten | lauter | leiser | quelle_weiter
                                                          nur aus der App: ein | stumm | laut | lautstaerke 15 | quelle 0-7

Protokoll: 3 Byte [Befehl, Zone, Wert] an UDP 53280, Zonen ab 1.
Laut NEXT-Konfiguration (Screenshot Paul, 2026-12-27), im Haus in Betrieb:
  04 z 00 = aus   04 z 02 = umschalten   05 z 00 = lauter   06 z 00 = leiser   0D z 00 = nächste Quelle
Nicht vom Hersteller, sondern aus dem Quelltext einer fremden App (github.com/Pisellino84/UdpNative), dezimal:
  4 = ein (Wert 1)   15 = Lautstärke 0-80   19 = Quelle 0-7   22 = stumm (1/0)
  50 = Zustand lesen -> Antwort: [50, ., ., ., Flags, Lautstärke, Quelle]; Flags: 0x02 = ein, 0x04 = stumm
  61 = Name lesen    -> Antwort: [61, ., ., ., Name als Text]
"""
import argparse
import socket
import sys
import time

PORT = 53280
ZONEN = range(1, 10)
MAX_LAUT = 30  # Schutz vor Tippfehlern beim Testen
EIN_AUS, LAUTER, LEISER, QUELLE_WEITER = 0x04, 0x05, 0x06, 0x0D  # NEXTos
LAUTSTAERKE, QUELLE, STUMM, ZUSTAND, NAME = 15, 19, 22, 50, 61  # App


def hexa(daten):
    return " ".join(f"{b:02X}" for b in daten)


def fragen(sock, ziel, befehl, zone, frist=0.6):
    """Sendet eine Leseabfrage, liefert die passende Antwort oder None. Verspätete Antworten werden verworfen."""
    sock.setblocking(False)
    try:
        while True:
            sock.recvfrom(2048)
    except BlockingIOError:
        pass
    sock.sendto(bytes([befehl, zone, 0]), ziel)
    ende = time.monotonic() + frist
    while (rest := ende - time.monotonic()) > 0:
        sock.settimeout(rest)
        try:
            daten, absender = sock.recvfrom(2048)
        except socket.timeout:
            return None
        if absender[0] == ziel[0] and daten and daten[0] == befehl:
            return daten
    return None


def zerlegen(daten):
    if daten is None or len(daten) < 7:
        return None
    return {"ein": bool(daten[4] & 2), "stumm": bool(daten[4] & 4), "laut": daten[5], "quelle": daten[6] % 16}


def als_text(z):
    return (f"{'EIN' if z['ein'] else 'aus'}{', stumm' if z['stumm'] else ''}, "
            f"Lautstärke {z['laut']}, Quelle {z['quelle']}")


def verbinden(ip):
    """Sucht den Absenderport, auf den die Zentrale antwortet: erst ein beliebiger, dann fest 53280 (wie die App)."""
    for lokal in (0, PORT):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.bind(("", lokal))
        except OSError as f:
            print(f"Absenderport {lokal} nicht nutzbar: {f}")
            sock.close()
            continue
        for _ in range(3):
            if fragen(sock, (ip, PORT), ZUSTAND, 1):
                return sock, "beliebig" if lokal == 0 else f"nur {PORT}"
        sock.close()
    return None, None


def lesen(sock, ziel, port_art):
    ok = 0
    for zone in ZONEN:
        roh = fragen(sock, ziel, ZUSTAND, zone)
        name = fragen(sock, ziel, NAME, zone)
        z = zerlegen(roh)
        ok += z is not None
        text = name[4:].split(b"\0")[0].decode("utf-8", "replace").strip() if name else "?"
        print(f"Zone {zone}  {text:<16} {als_text(z) if z else 'keine verwertbare Antwort'}")
        print(f"        roh Zustand: {hexa(roh) if roh else '-'}   roh Name: {hexa(name) if name else '-'}")
    print(f"\nERGEBNIS: {ok} von {len(ZONEN)} Zonen lesbar, Absenderport {port_art}.")
    return 0 if ok == len(ZONEN) else 1


def setzen(sock, ziel, zone, was, wert):
    # Befehl, Wert, Prüfung(vorher, nachher)
    befehl, w, passt = {
        "ein": (EIN_AUS, 1, lambda v, n: n["ein"]),
        "aus": (EIN_AUS, 0, lambda v, n: not n["ein"]),
        "umschalten": (EIN_AUS, 2, lambda v, n: n["ein"] != v["ein"]),
        "lauter": (LAUTER, 0, lambda v, n: n["laut"] > v["laut"]),
        "leiser": (LEISER, 0, lambda v, n: n["laut"] < v["laut"]),
        "quelle_weiter": (QUELLE_WEITER, 0, lambda v, n: (n["quelle"], n["ein"]) != (v["quelle"], v["ein"])),
        "stumm": (STUMM, 1, lambda v, n: n["stumm"]),
        "laut": (STUMM, 0, lambda v, n: not n["stumm"]),
        "lautstaerke": (LAUTSTAERKE, wert, lambda v, n: n["laut"] == wert),
        "quelle": (QUELLE, wert, lambda v, n: n["quelle"] == wert)}[was]
    vorher = zerlegen(fragen(sock, ziel, ZUSTAND, zone)) if sock else None
    print("Vorher: ", als_text(vorher) if vorher else "nicht lesbar")
    if vorher and passt(vorher, vorher):
        print("ERGEBNIS: Zustand war schon so, der Test sagt nichts aus. Nichts gesendet.")
        return 1
    paket = bytes([befehl, zone, w])
    absenden(sock, ziel, paket)
    if not vorher:
        print("ERGEBNIS: gesendet, aber nicht prüfbar. Bitte in der Zone hinhören.")
        return 1
    nachher = None
    for _ in range(4):  # bis zu ca. 3 s auf die Übernahme warten
        time.sleep(0.4)
        nachher = zerlegen(fragen(sock, ziel, ZUSTAND, zone)) or nachher
        if nachher and passt(vorher, nachher):
            break
    print("Nachher:", als_text(nachher) if nachher else "nicht lesbar")
    ok = bool(nachher and passt(vorher, nachher))
    print("ERGEBNIS: OK, die Zentrale hat den Befehl übernommen." if ok
          else "ERGEBNIS: FEHLER, der Zustand passt nicht zum Befehl.")
    return 0 if ok else 1


def absenden(sock, ziel, paket):
    print(f"Sende:   {hexa(paket)}")
    if sock:
        sock.sendto(paket, ziel)
        return
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.sendto(paket, ziel)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ip", default="192.168.0.210")
    u = p.add_subparsers(dest="modus", required=True)
    u.add_parser("lesen")
    s = u.add_parser("setzen")
    s.add_argument("--zone", type=int, required=True, choices=ZONEN)
    s.add_argument("was", choices=["aus", "umschalten", "lauter", "leiser", "quelle_weiter",
                                    "ein", "stumm", "laut", "lautstaerke", "quelle"])
    s.add_argument("wert", type=int, nargs="?")
    a = p.parse_args()

    if a.modus == "setzen":
        grenze = {"lautstaerke": MAX_LAUT, "quelle": 7}.get(a.was)
        if (grenze is None) != (a.wert is None) or (grenze is not None and not 0 <= a.wert <= grenze):
            p.error(f"{a.was}: " + ("kein Wert erlaubt" if grenze is None else f"Wert 0 bis {grenze} angeben"))

    ziel = (a.ip, PORT)
    sock, port_art = verbinden(a.ip)
    if not sock:
        print(f"Keine Antwort von {a.ip}:{PORT} auf die Zustandsabfrage.")
        if a.modus == "lesen":
            print("ERGEBNIS: FEHLER, nichts lesbar. Schalten kann trotzdem gehen, UDP meldet keinen Empfang.")
            return 1
    if a.modus == "lesen":
        return lesen(sock, ziel, port_art)
    return setzen(sock, ziel, a.zone, a.was, a.wert)


if __name__ == "__main__":
    sys.exit(main())
