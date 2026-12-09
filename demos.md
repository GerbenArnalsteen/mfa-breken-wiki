---
title: "Demo's"
nav_order: 9
---

# Demo's

Alle video-opnames van de tests op één plaats. De opdracht vraagt per MFA-methode een schermopname of live-demo; deze pagina houdt bij welke er zijn en waar ze staan.

De grote video's (Pad C) staan op Google Drive: per video staat hier wat je ziet, bij welke test ze hoort en de link, die de video opent in de speler van Google Drive. De kleinere video's (Pad A en Pad B) staan in de wiki zelf en spelen op deze pagina af. Het overzicht van alle demo's met startcondities en resultaat staat in het [demo-overzicht]({{ '/naslag/demo-overzicht/' | relative_url }}).

| Pad | Video's | Status |
|---|---|---|
| A — AiTM via de browser | 6 video's: SMS, push, passkey, CBA, afgedwongen phishing-resistente MFA en een valkuil | Beschikbaar |
| B — Tokendiefstal en WHFB | 2 video's: de aanvallen zonder en met Token Protection | Beschikbaar |
| C — Passkeys | 10 video's | Beschikbaar |
| D — PKI en CBA | — | Alleen screenshots; schermopnames nog te maken |

## Pad A — AiTM via de browser

Uitwerking: [Pad A]({{ '/paden/pad-a/' | relative_url }}) en [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}). De screenshots bij deze tests staan op die pagina als figuren A.1 tot A.5. Deze video's zijn klein genoeg om in de wiki zelf te staan en spelen hier rechtstreeks af.

### SMS

De AiTM-aanval tegen SMS van begin tot eind: aanmelden via de proxy, de cookie buitmaken en hergebruiken. Resultaat: **MFA omzeild**.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-sms.mp4' | relative_url }}"></video>

### Authenticator-push

Dezelfde aanval tegen Authenticator-push, met een verse pushmelding. Resultaat: **MFA omzeild**.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-push.mp4' | relative_url }}"></video>

### Passkey

Aanmelden met een passkey via de proxy: de poging faalt op de WebAuthn-stap. Resultaat: **Aanval mislukt**.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-passkey.mp4' | relative_url }}"></video>

### CBA

Aanmelden met certificaat-eerst via de proxy: de flow breekt op `certauth`. Resultaat: **Aanval mislukt**.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-cba.mp4' | relative_url }}"></video>

### Phishing-resistente MFA afgedwongen

Dezelfde aanval tegen een account met SMS en push, nu met een Conditional Access-policy die phishing-resistente MFA afdwingt: de zwakke methoden worden niet aangeboden en de proxy krijgt geen bruikbare sessie. Resultaat: **Aanval geblokkeerd**.

In de video: de lure wordt aangemaakt, `12-leerling-02` meldt aan via de proxy, en Microsoft toont "Bevestig uw identiteit" met alleen "Gezicht, vingerafdruk, pincode of beveiligingssleutel". De console van Evilginx meldt onderschepte tokens, maar na het importeren van de cookies in een schone browser staat daar nog altijd het aanmeldscherm.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-phishing-resistant.mp4' | relative_url }}"></video>

### Valkuil: onthouden MFA

Illustratie bij valkuil 28: door onthouden MFA ("previously satisfied") komt er geen nieuwe pushmelding. Dit is niet de demo van de push-aanval zelf. Resultaat: **Valkuil**.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/pada-push-remembered-mfa.mp4' | relative_url }}"></video>

## Pad B — tokendiefstal en WHFB

Uitwerking: [Pad B]({{ '/paden/pad-b/' | relative_url }}). Opgenomen op 2 en 3/12/2026. De twee video's tonen dezelfde aanvallen, eerst zonder en dan met Token Protection.

### Aanval zonder verdediging

Op de attacker-VM: met alleen het wachtwoord van `28_tu_token` een token ophalen, het toestel `demodevice` registreren, een PRT aanvragen en die inwisselen voor een token voor Outlook ([PB-01]({{ '/playbooks/pb-01-toestelregistratie/' | relative_url }})). Daarna toont het Entra-beheercentrum dat `demodevice` als Entra-joined toestel in de tenant staat. Tot slot op de victim-VM, als `28_tu_whbf`: het PRT-token ophalen via BrowserCore en er een access-token voor Exchange Online mee krijgen ([PB-03]({{ '/playbooks/pb-03-browsercore/' | relative_url }})). Resultaat: **alle stappen slagen**.

Het PRT en de sessiesleutel zijn in de video afgedekt.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/padb-aanval-zonder-verdediging.mp4' | relative_url }}"></video>

### Dezelfde aanvallen met Token Protection

Met de policy `28-CA-TokenProtection` aan ([PB-05]({{ '/playbooks/pb-05-token-protection/' | relative_url }})). Op de attacker-VM wordt het inwisselen van het refresh-token geblokkeerd met `AADSTS530084`. Met de PRT van het zelf geregistreerde toestel lukt het daarna wel: `roadtx prtauth` levert tokens op. Op de victim-VM wordt de BrowserCore-aanval nu geblokkeerd met dezelfde foutcode `530084`. Resultaat: **deels geblokkeerd** — de replay en BrowserCore stoppen, de PRT van het toestel van de aanvaller niet.

In de video staat eerst een aanvraag met een tikfout in de resource (`oulook`), die de fout `AADSTS500011` geeft; die hoort niet bij de test.

<video controls preload="metadata" style="width:100%;max-width:760px" src="{{ '/assets/video/padb-aanval-met-token-protection.mp4' | relative_url }}"></video>

## Pad C — passkeys

### YubiKey

Playbook: [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}). Opgenomen op 25/11/2026.

| Video | Wat je ziet | Resultaat | Grootte | Link |
|---|---|---|---|---|
| `ProximityCheck.mp4` | Schermopname van `proximity_test.py`: de sleutel knippert zonder aanraking en de operatie wordt afgebroken; met aanraking slaagt ze | Proximity afgedwongen | 18 MB | [Bekijk de video](https://drive.google.com/file/d/1Q0AkxB9n_FyHex6kOeWGiltNCmSkIlz7/view) |
| `ProximityCheckCamera.mp4` | Camerabeeld van de YubiKey tijdens dezelfde test: het knipperen en de aanraking | Proximity afgedwongen | 52 MB | [Bekijk de video](https://drive.google.com/file/d/1NDj9Igyy9VGSz1vMRPUg5HImnsMuOb0V/view) |
| `DomainBinding.mp4` | Schermopname van `domain_binding_test.py`, met de nadruk op stap 2 (namaakdomein, geweigerd) en stap 3 (echt domein, geslaagd) | Domain binding houdt stand | 16 MB | [Bekijk de video](https://drive.google.com/file/d/1uvdvET_y5PLS4b_3GLoPQl9lDJlppavO/view) |
| `DomainBindingCamera.mp4` | Camerabeeld van de YubiKey tijdens de domain-binding-test: de sleutel vraagt ook onder het namaakdomein een aanraking | Domain binding houdt stand | 48 MB | [Bekijk de video](https://drive.google.com/file/d/1PSm99prET2LHjZQJLEOTdciA7P5IC69h/view) |

### Passkey in Microsoft Authenticator

Playbook: [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}). Opgenomen op 26/11/2026.

| Video | Test | Wat je ziet | Resultaat | Grootte | Link |
|---|---|---|---|---|---|
| `AuthTestA_normaal.mp4` | A | iPhone naast de laptop: QR-code scannen, passkey bevestigen met Face ID, aanmelding slaagt | Geslaagd | 18 MB | [Bekijk de video](https://drive.google.com/file/d/1v3EUr28WNFL3rTtFbf8c9K5tgNp7l-TM/view) |
| `AuthTestB_bluetooth_uit.mp4` | B | Bluetooth uit op de laptop: Windows toont "Bluetooth is uitgeschakeld" en geen QR-code | Geblokkeerd | 31 MB | [Bekijk de video](https://drive.google.com/file/d/1roypfgabJHlT7OBOesCLfNZrX21cwpl5/view) |
| `AuthTestC_afstand_15m.mp4` | C1 | QR-code doorgestuurd via Discord; iPhone op ongeveer 15 m achter 2 muren; aanmelding slaagt | Geslaagd | 119 MB | [Bekijk de video](https://drive.google.com/file/d/1VQu7M61A52Y0_lAlwASCY3qadUWFdEhy/view) |
| `AuthTestC_afstand_30m.mp4` | C2 | Dezelfde test op 30 tot 40 m, gezien vanaf de laptop: er komt geen aanmelding | Mislukt | 84 MB | [Bekijk de video](https://drive.google.com/file/d/1aeeB-6LYA2YGegpDzI25YE7HahR-y-95/view) |
| `AuthTestC_afstand_30mGSM.mp4` | C2 | Dezelfde poging, gezien vanaf de iPhone: de telefoon blijft hangen na het scannen | Mislukt | 321 MB | [Bekijk de video](https://drive.google.com/file/d/1hrrPpdV9Tlf7cbpFP6SPi5NJwDWE1p3s/view) |
| `AuthTestD2_ander_domein.mp4` | D2 | Aanmelden op webauthn.io: de iPhone scant de QR-code maar biedt de passkey niet aan | Passkey niet aangeboden | 50 MB | [Bekijk de video](https://drive.google.com/file/d/1i1CJVfnaCXHejmurJhP_qz-QI6MA-mpR/view) |

De Evilginx-test tegen een passkey-account is opgenomen door Pad A en staat hierboven bij Pad A.

### WHFB als passkey

Playbook: [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}). Van deze test zijn er alleen screenshots.

## Pad D — PKI en CBA

{: .todo }
> Van [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}) bestaan alleen screenshots; een schermopname moet nog gemaakt worden.
