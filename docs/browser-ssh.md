# Browser-SSH über Cloudflare Access

Gleicher Aufbau wie bei docker-stacks: Paul öffnet `https://ssh-peter.<domain>`, meldet sich
bei Cloudflare Access an und bekommt ein Terminal im Browser. Kein offener Port.

**Wichtig:** `cloudflared` läuft im Docker-Netz. `localhost:22` wäre der Container selbst,
nicht der Pi. Ziel ist deshalb die **LAN-IP des Pi**.

1. **SSH auf dem Pi aktiv?** (einmalig lokal am Pi oder im LAN)
   `sudo systemctl enable --now ssh && systemctl is-active ssh` → `active`
2. **Route im Tunnel:** Cloudflare-Dashboard → Zero Trust → Networking → Tunnels →
   Tunnel von Peters Pi → Routes → Add route → Published application.
   Subdomain `ssh-peter`, Domain wählen, Service **SSH**, URL `<Pi-LAN-IP>:22` → Add route.
3. **Access-Anwendung:** Zero Trust → Access controls → Applications → Add an application →
   Self-hosted. Domain `ssh-peter.<domain>`. Policy: Action **Allow**, Include → Emails → Pauls Adresse.
   Unter den Einstellungen **„Allow access through browser-based RDP, SSH, or VNC sessions“** → **SSH**.
   Speichern.
4. **Test:** `https://ssh-peter.<domain>` öffnen → Access-Login (Code per Mail) →
   Benutzer `petern` + Passwort.

Wenn das Terminal mit einem Key-Exchange-Fehler abbricht: Der Browser-Client kann nur
curve25519-sha256 und ecdh-sha2-nistp*. Raspberry Pi OS bietet diese standardmäßig an.

Quelle: developers.cloudflare.com → Cloudflare One → „Connect to SSH in the browser“ und
„Browser-rendered terminal“ (Stand Dez 2026).
