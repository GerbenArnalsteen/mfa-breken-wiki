---
title: "Openstaande punten"
nav_order: 3
parent: "Naslag"
---

# Openstaande punten

| # | Punt | Eigenaar |
|---|---|---|
| 1 | Demoresultaten Pad A: AiTM tegen SMS, software-OTP, hardware-OTP en push | Pad A |
| 2 | OAuth-specifieke demo (device code of consent phishing): uitgevoerd of analyse? | Pad A |
| 3 | Demoresultaten Pad C: passkey in Authenticator, hardware dongle, proximity en relaying | Pad C |
| 5 | Pad D: commando's, opstelling en screenshots staan sinds 26/11/2026 in PB-10. Nog aan te vullen: templateconfiguratie en `certipy find`, tabblad Configure van Entra CBA (factoren en mapping), stand van de Conditional Access-policy (Report-only of On), sign-in log van de aanmelding in de cloud, en de aanvraag herhalen met een gewone domeingebruiker | Pad D |
| 6 | SAML: beslissing analyse of test-SP | Team |
| 7 | Duur van de wachtwoordblokkade (smart lockout) | Pad B |
| 8 | Exacte namen van de policies voor het platform en de toestelregistratie controleren in de tenant | Pad B |
| 9 | Screenshots toevoegen: run 2 (terminal), toestelrecord `attackerdevice`, policy-instellingen, pogingen 1 en 2 van de toestelregistratie | Pad B |
| 10 | Schermopnames van alle demo's | Allen |
| 11 | AiTM herhalen met afgedwongen phishing-resistente MFA | Pad A |
| 12 | Voorlopige scores bevestigen of bijstellen | Allen |
| 13 | Labdiagram als afbeelding invoegen | Pad B |
| 14 | Opruimen: policies uitzetten, testtoestellen verwijderen | Pad B |

## Protocollen apart testen

*Toegevoegd op 18 november 2026.*

De MFA-methoden worden getest via de vier paden, maar de vier protocollen (CBA, SAML, OAuth 2.0, OIDC) moeten daarnaast elk apart getest en afgewerkt worden. Het gaat daarbij om het protocol zelf, niet om de MFA-methode die erover loopt. Dat is nog niet gebeurd. De uitwerking per protocol staat in het [Testplan protocollen]({{ '/naslag/protocoltesten/' | relative_url }}). Punt 6 hierboven (SAML: analyse of test-SP) is hiermee beslist: er komt een test. Punt 2 gaat op in punt 17.

| # | Punt | Eigenaar |
|---|---|---|
| 15 | Rechten nagaan voor app-registraties en enterprise apps in de tenant (nodig voor SAML, OAuth en OIDC) | Team |
| 16 | CBA: ESC1 documenteren, controletest met correcte PKI en intrekkingstest uitvoeren | Pad D |
| 17 | OAuth 2.0: device code phishing met Conditional Access als verdediging, tests op `redirect_uri`, PKCE en `state`; consent phishing indien de tenant het toelaat. Stand 22/11/2026: PB-11 tot PB-14 uitgevoerd en paragraaf 4.3 bijgewerkt; nog te doen zijn consent phishing en de tests op `redirect_uri`, PKCE en `state` | Pad B |
| 18 | OIDC: eigen testapp opzetten en de validatie van het ID-token testen (handtekening, `alg: none`, `aud`, `iss`, `nonce`) | Te bepalen |
| 19 | SAML: test-SP en enterprise app opzetten, assertion-manipulatie, XML Signature Wrapping en veldvalidatie testen; Golden SAML beslissen | Te bepalen |
| 20 | Scorekaart: eigen rij of tabel per protocol voor SAML, OAuth en OIDC, zoals CBA al heeft | Allen |
| 21 | Eigenaars en deadlines voor de protocoltesten verdelen | Team |
| 22 | `28-CA-BlockUnknownPlatform` blokkeerde op 22/11/2026 een aanvraag voor Microsoft Graph, terwijl alleen Exchange Online als doel is ingesteld (nagekeken, de documentatie klopt): de verklaring opzoeken en PB-06 aanvullen met deze bevinding (zie PB-14) | Pad B |
