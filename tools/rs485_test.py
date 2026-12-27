#!/usr/bin/env python3
"""Prüft den USB-RS485-Adapter direkt auf dem Pi-Host (nur Python-Standardbibliothek).

  sudo python3 tools/rs485_test.py senden   Sendet 10 s Testdaten. NUR wenn an A/B nichts hängt.
  sudo python3 tools/rs485_test.py elsner   Hört 15 s auf die Wetterstation. Sendet nie.
  sudo python3 tools/rs485_test.py zaehler  Sucht und liest die Schneider iEM3155 (Modbus RTU, nur FC03 = lesen).
                                            NUR wenn NEXTos vom Zählerbus getrennt ist (ein Master pro Bus).
  sudo python3 tools/rs485_test.py mithoeren  Zeigt 60 s lang, was NEXTos von den Zählern abfragt. Sendet nie.

"senden" und "zaehler" hören zuerst mit und brechen ab, wenn auf dem Bus schon jemand sendet.

Elsner P03/3-RS485 basic: 19200 8N1, 40 Byte pro Sekunde, 'W' ... Prüfsumme, 0x03.
"""
import argparse
import os
import select
import struct
import sys
import termios
import time

ADAPTER = "/dev/serial/by-id/usb-1a86_USB_Single_Serial_5A99022710-if00"
LAENGE = 40
ZAEHLER = {10: "Heizung", 20: "Hauptzähler", 30: "Warmwasser"}  # Adressen laut Paul, 2026-12-27
BAUD = {9600: termios.B9600, 19200: termios.B19200, 38400: termios.B38400}
PARITAET = {"E": termios.PARENB, "N": 0, "O": termios.PARENB | termios.PARODD}


def oeffnen(pfad):
    fd = os.open(pfad, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    einstellen(fd, 19200, "N")
    return fd


def einstellen(fd, baud, paritaet):
    attr = termios.tcgetattr(fd)
    attr[0] = 0  # iflag
    attr[1] = 0  # oflag
    attr[2] = termios.CS8 | termios.CREAD | termios.CLOCAL | PARITAET[paritaet]  # 8 Datenbits, 1 Stopbit
    attr[3] = 0  # lflag: kein Echo, sonst ginge Empfangenes zurück auf den Bus
    attr[4] = attr[5] = BAUD[baud]
    termios.tcsetattr(fd, termios.TCSAFLUSH, attr)


def bus_ist_still(fd, dauer):
    """Hört nur zu. Schützt davor, in einen Bus mit laufendem Verkehr zu senden."""
    print(f"Höre {dauer} s mit, ob der Bus frei ist ...")
    if select.select([fd], [], [], dauer)[0]:
        print("ABBRUCH: Auf dem Bus sendet noch jemand (Wetterstation oder NEXTos). Es wurde nichts gesendet.")
        return False
    return True


def senden(fd, dauer):
    if not bus_ist_still(fd, 3):
        return 1
    block = b"U" * 192  # 0x55 = Wechselbits, rund 0,1 s
    ende = time.monotonic() + dauer
    gesendet = 0
    while time.monotonic() < ende:
        if not select.select([], [fd], [], 2)[1]:
            print("FEHLER: Adapter nimmt keine Daten an")
            return 1
        gesendet += os.write(fd, block)
        termios.tcdrain(fd)
        time.sleep(0.1)
    print(f"SENDEN OK: {gesendet} Byte ohne Fehler an den Adapter übergeben")
    print("Das prüft USB und Chip, nicht die Klemmen A/B.")
    return 0


def telegramme(puffer):
    """Liefert gültige Telegramme und den unverbrauchten Rest."""
    gueltig = []
    i = 0
    while len(puffer) - i >= LAENGE:
        t = puffer[i:i + LAENGE]
        if (t[:1] == b"W" and t[39] == 3 and t[35:39].isdigit()
                and sum(t[:35]) == int(t[35:39])):
            gueltig.append(t)
            i += LAENGE
        else:
            i += 1
    return gueltig, puffer[i:]


def anzeigen(t):
    s = t.decode("ascii", "replace")
    print(f"Temp {s[1:6]} °C | Sonne S/W/O {s[6:8]}/{s[8:10]}/{s[10:12]} klx | "
          f"Dämmerung {s[12]} | Tageslicht {s[13:16]} lx | Wind {s[16:20]} m/s | Regen {s[20]}")


def elsner(fd, dauer):
    ende = time.monotonic() + dauer
    rest, anzahl, roh = b"", 0, b""
    while time.monotonic() < ende:
        if not select.select([fd], [], [], 0.5)[0]:
            continue
        daten = os.read(fd, 4096)
        roh += daten
        gefunden, rest = telegramme(rest + daten)
        for t in gefunden:
            anzahl += 1
            anzeigen(t)
    if anzahl:
        print(f"EMPFANG OK: {anzahl} gültige Telegramme")
        return 0
    if roh:
        print(f"NUR DATENMÜLL: {len(roh)} Byte, kein gültiges Telegramm. A/B tauschen und wiederholen.")
        print("Anfang:", roh[:40].hex(" "))
    else:
        print("KEIN EMPFANG: 0 Byte")
    return 1


def crc16(daten):
    crc = 0xFFFF
    for b in daten:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return struct.pack("<H", crc)


def lesen_fc03(fd, adresse, register, anzahl, timeout=0.3):
    """Liest Holding-Register (Registernummer wie im Handbuch). Liefert (Daten, Fehlertext)."""
    anfrage = struct.pack(">BBHH", adresse, 3, register - 1, anzahl)
    anfrage += crc16(anfrage)
    time.sleep(0.01)  # Sendepause zwischen Telegrammen
    termios.tcflush(fd, termios.TCIFLUSH)
    os.write(fd, anfrage)
    ende = time.monotonic() + timeout
    puffer = b""
    while (rest := ende - time.monotonic()) > 0:
        if not select.select([fd], [], [], rest)[0]:
            break
        puffer += os.read(fd, 4096)
        antwort = puffer[len(anfrage):] if puffer.startswith(anfrage) else puffer  # Echo des Adapters
        if len(antwort) >= 5 and antwort[0] == adresse:
            if antwort[1] == 0x83 and crc16(antwort[:3]) == antwort[3:5]:
                return None, f"Zähler meldet Modbus-Fehler {antwort[2]}"
            n = 5 + 2 * anzahl
            if (antwort[1] == 3 and antwort[2] == 2 * anzahl and len(antwort) >= n
                    and crc16(antwort[:n - 2]) == antwort[n - 2:n]):
                return antwort[3:n - 2], None
    return None, "unlesbare Antwort" if puffer else "keine Antwort"


def zaehler_ausgeben(fd, adresse):
    """Registernummern und Einheiten laut Schneider-Handbuch iEM3100/3200/3300."""
    felder = [
        ("Modell", 50, 20, lambda d: d.decode("utf-8", "replace").strip("\0 ")),
        ("Seriennummer", 130, 2, lambda d: str(struct.unpack(">I", d)[0])),
        ("Spannung L1/L2/L3", 3028, 6, lambda d: "/".join(f"{v:.1f}" for v in struct.unpack(">3f", d)) + " V"),
        ("Leistung gesamt", 3060, 2, lambda d: f"{struct.unpack('>f', d)[0]:.3f} kW"),
        ("Frequenz", 3110, 2, lambda d: f"{struct.unpack('>f', d)[0]:.2f} Hz"),
        ("Energie Bezug", 3204, 4, lambda d: f"{struct.unpack('>q', d)[0] / 1000:.1f} kWh"),
    ]
    print(f"--- Adresse {adresse}: {ZAEHLER[adresse]} ---")
    ok = True
    for name, register, anzahl, umrechnen in felder:
        daten, fehler = lesen_fc03(fd, adresse, register, anzahl, 0.6)
        ok = ok and daten is not None
        print(f"{name}: {umrechnen(daten) if daten is not None else 'FEHLER, ' + fehler}")
    gut = sum(lesen_fc03(fd, adresse, 3060, 2, 0.6)[0] is not None for _ in range(20))
    print(f"Dauertest: {gut} von 20 Abfragen beantwortet")
    return ok and gut == 20


def zaehler(fd):
    if not bus_ist_still(fd, 10):
        return 1
    unlesbar = False
    for paritaet in "ENO":
        for baud in (19200, 9600, 38400):
            print(f"Suche Adressen {list(ZAEHLER)} mit {baud} 8{paritaet}1 ...")
            einstellen(fd, baud, paritaet)
            gefunden = []
            for adresse in ZAEHLER:
                daten, fehler = lesen_fc03(fd, adresse, 3110, 2)
                if daten is not None or fehler.startswith("Zähler"):
                    gefunden.append(adresse)
                unlesbar = unlesbar or fehler == "unlesbare Antwort"
            if gefunden:
                alle_ok = all([zaehler_ausgeben(fd, a) for a in gefunden])
                for a in ZAEHLER.keys() - set(gefunden):
                    alle_ok = False
                    print(f"FEHLT: Adresse {a} ({ZAEHLER[a]}) antwortet nicht")
                print(f"{'ZAEHLER OK' if alle_ok else 'ZAEHLER MIT FEHLERN'}: "
                      f"{len(gefunden)} gefunden, Adressen {gefunden}, {baud} 8{paritaet}1")
                return 0 if alle_ok else 1
    print("KEIN ZAEHLER: " + ("es kam etwas an, aber nichts Lesbares." if unlesbar else "keine Antwort.")
          + " A/B tauschen und wiederholen.")
    return 1


# Registernummer laut Schneider-Handbuch: Name, Anzahl Register, Format, Einheit
BEKANNT = {
    3028: ("Spannung L1", 2, ">f", "V"), 3030: ("Spannung L2", 2, ">f", "V"), 3032: ("Spannung L3", 2, ">f", "V"),
    3054: ("Leistung L1", 2, ">f", "kW"), 3056: ("Leistung L2", 2, ">f", "kW"), 3058: ("Leistung L3", 2, ">f", "kW"),
    3060: ("Leistung gesamt", 2, ">f", "kW"), 3110: ("Frequenz", 2, ">f", "Hz"),
    3204: ("Energie Bezug", 4, ">q", "Wh"), 3208: ("Energie Lieferung", 4, ">q", "Wh"),
    45100: ("Energie Bezug (Float)", 2, ">f", "Wh laut Handbuch"),
}


def zerlegen(puffer, fertig):
    """Zerlegt mitgehörten Modbus-RTU-Verkehr. Liefert Telegramme, Rest und Zahl der unlesbaren Byte."""
    gefunden, i, unlesbar = [], 0, 0
    while len(puffer) - i >= 5:
        rest = puffer[i:]
        if rest[1] in (3, 4):
            if len(rest) >= 8 and crc16(rest[:6]) == rest[6:8]:
                gefunden.append(("anfrage", rest[0], struct.unpack(">HH", rest[2:6])))
                i += 8
                continue
            n = 5 + rest[2]
            if len(rest) >= n and rest[2] and crc16(rest[:n - 2]) == rest[n - 2:n]:
                gefunden.append(("antwort", rest[0], rest[3:n - 2]))
                i += n
                continue
            if len(rest) < max(8, n) and not fertig:
                break
        i += 1
        unlesbar += 1
    return gefunden, puffer[i:], unlesbar


def werte(start, daten):
    """Bekannte Größen, die vollständig im gelesenen Bereich liegen."""
    aus = []
    for reg, (name, n, fmt, einheit) in BEKANNT.items():
        o = 2 * (reg - start)
        if o >= 0 and o + 2 * n <= len(daten):
            v = struct.unpack(fmt, daten[o:o + 2 * n])[0]
            aus.append(f"{name} {v:.3f} {einheit}" if fmt == ">f" else f"{name} {v} {einheit}")
    return ", ".join(aus) or "Rohwert " + daten[:32].hex(" ")


def mithoeren(fd, dauer):
    einstellen(fd, 19200, "E")
    print(f"Höre {dauer:.0f} s auf dem Zählerbus mit (19200 8E1), sende nichts ...")
    beginn = time.monotonic()
    rest, offen, tabelle, byte, unlesbar, einzeln = b"", None, {}, 0, 0, 0
    while True:
        fertig = time.monotonic() - beginn >= dauer
        if not fertig and select.select([fd], [], [], 0.2)[0]:
            daten = os.read(fd, 4096)
            byte += len(daten)
            rest += daten
        gefunden, rest, n = zerlegen(rest, fertig)
        unlesbar += n
        for art, adresse, inhalt in gefunden:
            if art == "anfrage":
                offen = (adresse, inhalt[0] + 1, inhalt[1])
                tabelle.setdefault(offen, [0, 0, b""])[0] += 1
            elif offen and offen[0] == adresse and len(inhalt) == 2 * offen[2]:
                tabelle[offen][1] += 1
                tabelle[offen][2] = inhalt
                offen = None
            else:
                einzeln += 1
        if fertig:
            break
    for (adresse, start, anzahl), (anfragen, antworten, daten) in sorted(tabelle.items()):
        print(f"Adresse {adresse} ({ZAEHLER.get(adresse, 'unbekannt')}), Register {start}-{start + anzahl - 1}: "
              f"{anfragen} Anfragen, {antworten} Antworten")
        if daten:
            print("    zuletzt: " + werte(start, daten))
    print(f"{byte} Byte empfangen, {unlesbar} unlesbar, {einzeln} Antworten ohne passende Anfrage")
    beantwortet = {a for (a, _, _), z in tabelle.items() if z[1]}
    if beantwortet >= set(ZAEHLER):
        print("MITHOEREN OK: Verkehr mit allen drei Zählern lesbar")
        return 0
    if byte == 0:
        print("KEIN EMPFANG: NEXTos fragt gerade nicht ab oder der Adapter ist nicht verbunden")
    else:
        print("MITHOEREN UNVOLLSTAENDIG: nicht alle drei Zähler lesbar")
    return 1


def main():
    p = argparse.ArgumentParser(description="USB-RS485-Adapter prüfen")
    p.add_argument("modus", choices=["senden", "elsner", "zaehler", "mithoeren"])
    p.add_argument("--port", default=ADAPTER)
    p.add_argument("--dauer", type=float, help="Sekunden (senden, elsner, mithoeren)")
    a = p.parse_args()
    try:
        fd = oeffnen(a.port)
    except OSError as e:
        print(f"FEHLER beim Öffnen: {e}")
        return 1
    try:
        if a.modus == "senden":
            return senden(fd, a.dauer or 10)
        if a.modus == "zaehler":
            return zaehler(fd)
        if a.modus == "mithoeren":
            return mithoeren(fd, a.dauer or 60)
        return elsner(fd, a.dauer or 15)
    except OSError as e:
        print(f"FEHLER während des Tests: {e}")
        return 1
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
