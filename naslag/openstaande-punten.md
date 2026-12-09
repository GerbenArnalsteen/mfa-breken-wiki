---
title: "Openstaande punten"
nav_order: 3
parent: "Naslag"
---

# Openstaande punten

| # | Punt | Eigenaar |
|---|---|---|
| 1 | Pad A: SMS, push, passkey en CBA zijn getest en staan sinds 02/12/2026 op de pagina Pad A. Het playbook staat sinds 09/12/2026 in PB-21, met de phishlet (o365 van An0nUD4Y) en de commando's. Nog aan te vullen: screenshots van de console, de namen van de Conditional Access-policies, en de datum van de tests. Software-OTP en hardware-OTP zijn niet getest | Pad A |
| 2 | OAuth-specifieke demo (device code of consent phishing): uitgevoerd of analyse? | Pad A |
| 3 | Pad C: resultaten, screenshots, scripts en terminaluitvoer staan sinds 02/12/2026 in PB-15, PB-16 en PB-17. De 10 video's staan op de pagina Demo's. De proximity-mechanismen (USB, BLE, NFC) zijn sinds 09/12/2026 uitgeschreven op de pagina Pad C. Nog aan te vullen: een screenshot van `dsregcmd /status` bij de WHFB-test (het join-type zelf is ingevuld: Entra-joined) | Pad C |
| 5 | Pad D: PB-10 is op 03/12/2026 aangevuld met de templateconfiguratie, `certipy find`, de CBA-instellingen, de aanvraag als gewone gebruiker en het sign-in log. Nog open: het sign-in log toont "Single-factor authentication", dus de tabbladen Authentication details en Conditional Access zijn nodig om de MFA-omzeiling hard te maken; welke policy gold voor de testgebruiker; `certipy auth` met het certificaat van `testuser` | Pad D |
| 6 | SAML: beslissing analyse of test-SP | Team |
| 7 | Duur van de wachtwoordblokkade (smart lockout) | Pad B |
| 8 | Exacte namen van de policies voor het platform en de toestelregistratie controleren in de tenant | Pad B |
| 9 | Screenshots toevoegen: run 2 (terminal), toestelrecord `attackerdevice`, policy-instellingen, pogingen 1 en 2 van de toestelregistratie | Pad B |
| 10 | Schermopnames van alle demo's, en de links invullen op de pagina Demo's. Stand 02/12/2026: de 10 video's van Pad C staan erop; de 6 video's van Pad A staan er ook; de 2 video's van Pad B staan er sinds 03/12/2026; van Pad D bestaan alleen screenshots | Allen |
| 11 | Afgehandeld: AiTM herhaald met afgedwongen phishing-resistente MFA; de aanval is geblokkeerd (PB-21, 03/12/2026). De video staat op de pagina Demo's | Pad A |
| 12 | Voorlopige scores bevestigen of bijstellen | Allen |
| 13 | Labdiagram als afbeelding invoegen | Pad B |
| 14 | Opruimen: policies uitzetten, testtoestellen verwijderen | Pad B |

## Protocollen apart testen

*Toegevoegd op 18 november 2026.*

De MFA-methoden worden getest via de vier paden, maar de vier protocollen (CBA, SAML, OAuth 2.0, OIDC) moeten daarnaast elk apart getest en afgewerkt worden. Het gaat daarbij om het protocol zelf, niet om de MFA-methode die erover loopt. Dat is nog niet gebeurd. De uitwerking per protocol staat in het [Testplan protocollen]({{ '/naslag/protocoltesten/' | relative_url }}). Punt 6 hierboven (SAML: analyse of test-SP) is hiermee beslist: er komt een test. Punt 2 gaat op in punt 17.

| # | Punt | Eigenaar |
|---|---|---|
| 15 | Rechten nagaan voor app-registraties en enterprise apps in de tenant (nodig voor SAML, OAuth en OIDC). Stand 02/12/2026: een app-registratie aanmaken lukte voor de OIDC-test; toestemming vraagt admin-consent | Team |
| 16 | CBA: ESC1 documenteren, controletest met correcte PKI en intrekkingstest uitvoeren | Pad D |
| 17 | OAuth 2.0: device code phishing met Conditional Access als verdediging, tests op `redirect_uri`, PKCE en `state`; consent phishing indien de tenant het toelaat. Stand 22/11/2026: PB-11 tot PB-14 uitgevoerd en paragraaf 4.3 bijgewerkt; nog te doen zijn consent phishing en de tests op `redirect_uri`, PKCE en `state` | Pad B |
| 18 | Afgehandeld op 02/12/2026: OIDC is getest door Pad C met een eigen relying party (PB-18, paragraaf 4.4). Niet uitgevoerd: de test op `state` | Pad C |
| 19 | SAML: test-SP en enterprise app opzetten, assertion-manipulatie, XML Signature Wrapping en veldvalidatie testen; Golden SAML beslissen | Te bepalen |
| 20 | Scorekaart: beslist dat protocollen een bevinding krijgen en geen cijfer. Sectie 10.5 van de scorekaart bevat OAuth en OIDC; SAML volgt na de test | Allen |
| 21 | Eigenaars en deadlines voor de protocoltesten verdelen | Team |
| 22 | `28-CA-BlockUnknownPlatform` blokkeerde op 22/11/2026 een aanvraag voor Microsoft Graph, terwijl alleen Exchange Online als doel is ingesteld (nagekeken, de documentatie klopt): de verklaring opzoeken en PB-06 aanvullen met deze bevinding (zie PB-14) | Pad B |
| 23 | Afgehandeld op 02/12/2026: het scorevoorstel van Pad C is omgezet naar het gezamenlijke model (8, 7,5 en 8 blijven). Daarbij is push van 4 naar 3,5 gegaan (quantum gelijkgetrokken met phone sign-in), is de omschrijving van phishing-resistance verbreed en is de vuistregel "een account scoort als zijn zwakste toegelaten methode" toegevoegd. Nog door het team na te lezen | Allen |
| 24 | Evilginx-test tegen een passkey: gedocumenteerd op de pagina Pad A (02/12/2026). De video staat op de pagina Demo's en het playbook is PB-21 | Pad A, Pad C |
| 25 | Optioneel voor Pad C: RDP-demo (WebAuthn-redirectie). Een BLE-relay hoeft niet: de opdrachtgever bevestigde op 26/11/2026 dat de analyse volstaat | Pad C |
| 26 | WHFB omzeilen, naast PIN tegenover wachtwoord: vijf tests gepland in PB-20 (AiTM-proxy tegen WHFB, terugval op het wachtwoord, PRT-cookie op een ander toestel, een eigen Hello-sleutel registreren, de PIN resetten). Test 1 en 2 vragen de proxy van Pad A | Pad B, Pad A |
