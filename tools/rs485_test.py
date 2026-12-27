#!/usr/bin/env python3
"""Prüft den USB-RS485-Adapter direkt auf dem Pi-Host (nur Python-Standardbibliothek).

  sudo python3 tools/rs485_test.py senden   Sendet 10 s Testdaten. NUR wenn an A/B nichts hängt.
  sudo python3 tools/rs485_test.py elsner   Hört 15 s auf die Wetterstation. Sendet nie.

Elsner P03/3-RS485 basic: 19200 8N1, 40 Byte pro Sekunde, 'W' ... Prüfsumme, 0x03.
"""
import argparse
import os
import select
import sys
import termios
import time

ADAPTER = "/dev/serial/by-id/usb-1a86_USB_Single_Serial_5A99022710-if00"
LAENGE = 40


def oeffnen(pfad):
    fd = os.open(pfad, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    attr = termios.tcgetattr(fd)
    attr[0] = 0  # iflag
    attr[1] = 0  # oflag
    attr[2] = termios.CS8 | termios.CREAD | termios.CLOCAL  # 8N1
    attr[3] = 0  # lflag: kein Echo, sonst ginge Empfangenes zurück auf den Bus
    attr[4] = attr[5] = termios.B19200
    termios.tcsetattr(fd, termios.TCSAFLUSH, attr)
    return fd


def senden(fd, dauer):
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


def main():
    p = argparse.ArgumentParser(description="USB-RS485-Adapter prüfen")
    p.add_argument("modus", choices=["senden", "elsner"])
    p.add_argument("--port", default=ADAPTER)
    p.add_argument("--dauer", type=float, help="Sekunden")
    a = p.parse_args()
    try:
        fd = oeffnen(a.port)
    except OSError as e:
        print(f"FEHLER beim Öffnen: {e}")
        return 1
    try:
        if a.modus == "senden":
            return senden(fd, a.dauer or 10)
        return elsner(fd, a.dauer or 15)
    except OSError as e:
        print(f"FEHLER während des Tests: {e}")
        return 1
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main())
