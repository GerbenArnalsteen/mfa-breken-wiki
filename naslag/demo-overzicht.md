---
title: "Demo-overzicht"
nav_order: 2
parent: "Naslag"
---

# Demo-overzicht

| # | Demo | Pad | Startcondities | Tooling | Resultaat | Bewijs |
|---|---|---|---|---|---|---|
| 1 | AiTM tegen SMS | A | `12-leerling-01`, uit de CBA-eis gehaald | Evilginx 3.3.0 | MFA omzeild: sessiecookie hergebruikt | 6.3, [Pad A]({{ '/paden/pad-a/' | relative_url }}); video op de pagina Demo's |
| 2 | AiTM tegen software-OTP | A | — | Evilginx3 | Niet uitgevoerd (Analyse) | 6.4 |
| 3 | AiTM tegen hardware-OTP | A | — | Evilginx3 | Niet uitgevoerd (Analyse) | 6.5 |
| 4 | AiTM tegen push | A | `12-leerling-02`, Sign-in frequency = Every time | Evilginx 3.3.0 | MFA omzeild: sessiecookie hergebruikt | 6.6, [Pad A]({{ '/paden/pad-a/' | relative_url }}); video op de pagina Demo's |
| 5 | AiTM tegen een passkey | A | `12-leerling-03` | Evilginx 3.3.0 | Aanval mislukt op de WebAuthn-stap | 6.9, [Pad A]({{ '/paden/pad-a/' | relative_url }}); video op de pagina Demo's |
| 6 | AiTM tegen CBA | A | Certificaat-eerst, tenant-breed | Evilginx 3.3.0 | Aanval mislukt: de flow breekt op `certauth` | 4.1, [Pad A]({{ '/paden/pad-a/' | relative_url }}); video op de pagina Demo's |
| 7 | AiTM met afgedwongen phishing-resistente MFA | A | `12-leerling-02`; authentication strength "Phishing-resistant MFA"; 03/12/2026 | Evilginx 3.3.0 | Geblokkeerd: geen bruikbare sessie | [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}); video op de pagina Demo's |
| 8 | Toestelregistratie en PRT met alleen een wachtwoord | B | Geen verdedigingspolicies | roadtx | Geslaagd | 5.3 |
| 9 | PRT-sleutels exporteren op beheerd toestel | B | vTPM, Intune, Defender | AADInternals | Geblokkeerd | 5.4.1 |
| 10 | PRT gebruiken via BrowserCore | B | Lokale beheerder op de victim | AADInternals | Geslaagd | 5.4.2 |
| 11 | Refresh-token replay | B | Geen verdedigingspolicies | roadtx | Geslaagd | 5.5 |
| 12 | Token Protection tegen replay en PRT | B | `28-CA-TokenProtection` | roadtx | Deels geblokkeerd | 8.2 |
| 13 | Platform-omzeiling en tegenmaatregel | B | Beide policies | roadtx | Omzeiling gesloten | 8.3 |
| 14 | BrowserCore met Token Protection | B | `28-CA-TokenProtection` | AADInternals | Geblokkeerd | 8.2 |
| 15 | MFA bij toestelregistratie | B | `28-CA-DeviceRegMFA` | roadtx | Geblokkeerd | 8.4 |
| 16 | TPM-lockout en smart lockout | B | WHFB-policy, vTPM | `Get-Tpm` | Meting voltooid | 7 |
| 17 | Passkey in Authenticator: proximity over BLE, ander domein en AiTM | C | iPhone 15, geen CA-policy van toepassing | Authenticator, webauthn.io, Evilginx3 | Proximity afgedwongen binnen BLE-bereik; domain binding houdt stand | 6.9, [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) |
| 18 | Hardware dongle: aanraking en domain binding | C | YubiKey 5 NFC, CTAP2-niveau, geen tenant | python-fido2 | Geen credential zonder aanraking; geweigerd onder het namaakdomein | 6.10, [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) |
| 19 | WHFB als passkey: proximity en domain binding | C | Victim-VM van Pad B, `28_tu_whbf` | `Get-Tpm`, webauthn.io | Niet aangeboden op een ander domein | 6.8, [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) |
| 20 | OIDC: validatie van het ID-token | C | Eigen app-registratie `06-oidc-testapp`, `06-testuser` | Eigen relying party (Flask, PyJWT) | Sterke RP weigert elk vervormd token; zwakke RP aanvaardt alles | 4.4, [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) |
| 21 | ESC1: vervalst certificaat als MFA | D | Kwetsbare template | Certipy | Geslaagd | 4.1 |

{: .todo }
> De opdracht vraagt per MFA-methode een schermopname of live-demo. De video's staan per pad op de pagina [Demo's]({{ '/demos/' | relative_url }}). De 10 video's van Pad C staan erop; de 6 video's van Pad A staan er ook; de 2 video's van Pad B (de aanvallen zonder en met Token Protection, demo's 8, 10, 12 en 14) staan er ook; van Pad D bestaan alleen screenshots.
