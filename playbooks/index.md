---
title: "Playbooks"
nav_order: 6
has_children: true
---

# Playbooks

Eén pagina per aanval of test, stap voor stap uitvoerbaar. Elk playbook heeft dezelfde opbouw: startcondities, uitvoering, resultaat, verklaring en bewijs.

| # | Playbook | Pad | Soort | Resultaat |
|---|---|---|---|---|
| PB-01 | [Toestelregistratie en PRT]({{ '/playbooks/pb-01-toestelregistratie/' | relative_url }}) | B | Aanval | Geslaagd |
| PB-02 | [PRT-sleutels exporteren]({{ '/playbooks/pb-02-prt-extractie/' | relative_url }}) | B | Aanval | Geblokkeerd |
| PB-03 | [PRT gebruiken via BrowserCore]({{ '/playbooks/pb-03-browsercore/' | relative_url }}) | B | Aanval | Geslaagd |
| PB-04 | [Refresh-token replay]({{ '/playbooks/pb-04-refresh-token-replay/' | relative_url }}) | B | Aanval | Geslaagd |
| PB-05 | [Token Protection]({{ '/playbooks/pb-05-token-protection/' | relative_url }}) | B | Verdediging | Deels geblokkeerd |
| PB-06 | [Onbekende platformen blokkeren]({{ '/playbooks/pb-06-platform-policy/' | relative_url }}) | B | Verdediging | Omzeiling gesloten |
| PB-07 | [MFA bij toestelregistratie]({{ '/playbooks/pb-07-mfa-bij-registratie/' | relative_url }}) | B | Verdediging | Geblokkeerd |
| PB-08 | [TPM-lockout van de WHFB-PIN]({{ '/playbooks/pb-08-tpm-lockout/' | relative_url }}) | B | Meting | Voltooid |
| PB-09 | [Smart lockout van het wachtwoord]({{ '/playbooks/pb-09-smart-lockout/' | relative_url }}) | B | Meting | Voltooid |
| PB-10 | [ESC1 op CBA]({{ '/playbooks/pb-10-esc1/' | relative_url }}) | D | Aanval | Geslaagd on-prem; in de cloud aangemeld, MFA-omzeiling nog niet sluitend aangetoond |
| PB-11 | [Device code phishing]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}) | B (OAuth) | Aanval | Geslaagd |
| PB-12 | [Device-code-flow blokkeren]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }}) | B (OAuth) | Verdediging | Geblokkeerd |
| PB-13 | [Refresh-token naar een andere client (FOCI)]({{ '/playbooks/pb-13-foci/' | relative_url }}) | B (OAuth) | Aanval | Geslaagd met Teams; geweigerd met Azure CLI |
| PB-14 | [Tokens en scopes inspecteren]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}) | B (OAuth, OIDC) | Meting | Voltooid; wachtwoord-flow geblokkeerd |
| PB-15 | [YubiKey: proximity en domain binding]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) | C | Meting | Voltooid; beide eigenschappen houden stand |
| PB-16 | [Passkey in Authenticator: proximity en domain binding]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) | C | Aanval | Passkey niet gephisht; proximity geldt binnen BLE-bereik; downgrade geslaagd |
| PB-17 | [WHFB als passkey: proximity en domain binding]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) | C | Meting | Voltooid; beide eigenschappen houden stand |
| PB-18 | [OIDC: validatie van het ID-token]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) | C (OIDC) | Aanval | Sterke relying party weigert alles; zwakke aanvaardt alles |
| PB-19 | [Continuous Access Evaluation]({{ '/playbooks/pb-19-continuous-access-evaluation/' | relative_url }}) | B | Verdediging | CAE-token geweigerd na 17 seconden; gewone tokens werken na 14 minuten nog |
| PB-20 | [WHFB omzeilen: testplan]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}) | B (met proxy van Pad A) | Aanval | Aan te vullen: vijf tests gepland, nog niet uitgevoerd |
| PB-21 | [AiTM: sessiecookie stelen met Evilginx]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}) | A | Aanval | Geslaagd tegen SMS en push; mislukt tegen passkey, CBA en met afgedwongen phishing-resistente MFA |
| — | [Sjabloon voor een nieuw playbook]({{ '/playbooks/sjabloon/' | relative_url }}) | | | |
