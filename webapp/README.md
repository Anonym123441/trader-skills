# Video Poster (öffentliche Web-App)

Creator melden sich mit TikTok an, wählen ein eigenes Video, stellen alles selbst ein und posten.
Läuft als Cloudflare Worker. Es gibt keine Datenbank: Die TikTok-Tokens liegen verschlüsselt in einem
Cookie im Browser des Nutzers, Videos werden nur an TikTok durchgereicht.

## Online stellen

1. Domain kaufen und in einem Cloudflare-Konto hinzufügen (Nameserver beim Domain-Anbieter umstellen).
2. Cloudflare → *Workers & Pages* → dieses GitHub-Repo verbinden. Root-Verzeichnis `webapp`, Deploy-Befehl `npx wrangler deploy`.
3. Beim Worker unter *Settings → Variables and Secrets* drei **Secrets** anlegen:
   - `TIKTOK_CLIENT_KEY` und `TIKTOK_CLIENT_SECRET`: zuerst die Werte der TikTok-**Sandbox**, nach der Freigabe die echten
   - `SESSION_SECRET`: ein zufälliger Text mit mindestens 32 Zeichen, z. B. aus `openssl rand -hex 32`
4. Beim Worker unter *Settings → Domains & Routes* die eigene Domain eintragen.

## Vor dem Einreichen bei TikTok

- Website `https://DOMAIN/`, Terms `https://DOMAIN/terms`, Privacy `https://DOMAIN/privacy`, Redirect `https://DOMAIN/auth/callback`
- Domain im TikTok-Portal verifizieren.
- Nur `user.info.basic` und `video.publish` beantragen. `video.upload` nutzt diese App nicht.
- Mit einem **privaten** Testkonto in der Sandbox einmal komplett posten.
- Demo-Video auf der echten Domain aufnehmen: Login, Video wählen, alle Einstellungen, posten, Ergebnis in TikTok.
- Impressum, Betreiberangaben und eine Kontakt-E-Mail ergänzen; Terms und Privacy rechtlich prüfen lassen.
- Der Video-Bot (`tiktok/poster.py`) postet ohne Bestätigung durch einen Menschen. Das passt nicht zu den TikTok-Regeln,
  deshalb seinen TikTok-Upload vorher abschalten. Er nutzt außerdem `video.upload` und die alte Redirect-Adresse.

App-Review und Audit entscheidet TikTok. Bis zum Audit geht Posten nur mit privaten Konten.

## Entwickeln

```bash
npm install
npm test          # Tests mit einem nachgebauten TikTok
npm run dev       # lokal; Secrets in .dev.vars
```
