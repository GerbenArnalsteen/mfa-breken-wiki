---
title: "Demo-overzicht"
nav_order: 2
parent: "Naslag"
---

# Demo-overzicht

| # | Demo | Pad | Startcondities | Tooling | Resultaat | Bewijs |
|---|---|---|---|---|---|---|
| 1 | Toestelregistratie en PRT met alleen een wachtwoord | B | Geen verdedigingspolicies | roadtx | Geslaagd | 5.3 |
| 2 | PRT-sleutels exporteren op beheerd toestel | B | vTPM, Intune, Defender | AADInternals | Geblokkeerd | 5.4.1 |
| 3 | PRT gebruiken via BrowserCore | B | Lokale beheerder op de victim | AADInternals | Geslaagd | 5.4.2 |
| 4 | Refresh-token replay | B | Geen verdedigingspolicies | roadtx | Geslaagd | 5.5 |
| 5 | Token Protection tegen replay en PRT | B | `28-CA-TokenProtection` | roadtx | Deels geblokkeerd | 8.2 |
| 6 | Platform-omzeiling en tegenmaatregel | B | Beide policies | roadtx | Omzeiling gesloten | 8.3 |
| 7 | BrowserCore met Token Protection | B | `28-CA-TokenProtection` | AADInternals | Geblokkeerd | 8.2 |
| 8 | MFA bij toestelregistratie | B | `28-CA-DeviceRegMFA` | roadtx | Geblokkeerd | 8.4 |
| 9 | TPM-lockout en smart lockout | B | WHFB-policy, vTPM | `Get-Tpm` | Meting voltooid | 7 |
| 10 | ESC1: vervalst certificaat als MFA | D | Kwetsbare template | Certipy | Geslaagd | 4.1 |
| 11 | AiTM tegen SMS | A | Aan te vullen | Evilginx3 | Aan te vullen | 6.3 |
| 12 | AiTM tegen software-OTP | A | Aan te vullen | Evilginx3 | Aan te vullen | 6.4 |
| 13 | AiTM tegen hardware-OTP | A | Aan te vullen | Evilginx3 | Aan te vullen | 6.5 |
| 14 | AiTM tegen push | A | Aan te vullen | Evilginx3 | Aan te vullen | 6.6 |
| 15 | Passkey in Authenticator: proximity over BLE, ander domein en AiTM | C | iPhone 15, geen CA-policy van toepassing | Authenticator, webauthn.io, Evilginx3 | Proximity afgedwongen binnen BLE-bereik; domain binding houdt stand | 6.9, [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) |
| 16 | Hardware dongle: aanraking en domain binding | C | YubiKey 5 NFC, CTAP2-niveau, geen tenant | python-fido2 | Geen credential zonder aanraking; geweigerd onder het namaakdomein | 6.10, [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) |
| 17 | WHFB als passkey: proximity en domain binding | C | Victim-VM van Pad B, `28_tu_whbf` | `Get-Tpm`, webauthn.io | Niet aangeboden op een ander domein | 6.8, [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) |
| 18 | OIDC: validatie van het ID-token | C | Eigen app-registratie `06-oidc-testapp`, `06-testuser` | Eigen relying party (Flask, PyJWT) | Sterke RP weigert elk vervormd token; zwakke RP aanvaardt alles | 4.4, [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) |

{: .todo }
> De opdracht vraagt per MFA-methode een schermopname of live-demo. De video's staan per pad op de pagina [Demo's]({{ '/demos/' | relative_url }}). De 10 video's van Pad C staan erop; van de demo's van Pad B en Pad D bestaan alleen screenshots, schermopnames moeten nog gemaakt worden.
