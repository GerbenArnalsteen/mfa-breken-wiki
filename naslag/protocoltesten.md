---
title: "Testplan protocollen"
nav_order: 4
parent: "Naslag"
---

# Testplan protocollen: CBA, SAML, OAuth 2.0 en OIDC

*Opgesteld op 18 november 2026. Status: voorstel, nog te verdelen in het team.*

## Waarom dit document

Tot nu toe is het werk georganiseerd rond de MFA-methoden (de vier paden). De opdracht vraagt daarnaast dat de vier authenticatieprotocollen **elk apart** worden getest en afgewerkt. Dat is nog niet gebeurd: alleen CBA heeft een eigen test, de andere drie liften mee op de paden of zijn alleen geanalyseerd.

Dit document zet per protocol op een rij wat er al is, wat er nog moet gebeuren en wanneer het protocol "af" is.

**Wat "apart testen" betekent.** Het gaat om het protocol zelf, niet om de MFA-methode die erover loopt. De vraag per protocol is: waar zit de zwakte in het protocol of in de implementatie ervan, los van welke factor de gebruiker heeft? AiTM tegen een MFA-methode hoort bij de paden en telt hier niet als protocoltest.

## Stand van zaken

| Protocol | Wat er nu is | Status | Wat ontbreekt |
|---|---|---|---|
| CBA | ESC1 uitgevoerd in Pad D, on-prem en cloud | Getest en gedocumenteerd (PB-10, aangevuld 03/12/2026) | Sluitend bewijs van de MFA-omzeiling in het sign-in log; controletest met correcte PKI; intrekkingstest |
| SAML | Theorie en analyse (4.2) | Alleen analyse | Een test-SP en tests op de assertion en de handtekeningvalidatie |
| OAuth 2.0 | Tokenkant (Pad B) en protocoltest op 22/11/2026: device code, familietokens, wachtwoord-flow (PB-11 tot PB-14) | Grotendeels getest | Consent phishing en de tests op redirect, PKCE en `state` (eigen app-registratie nodig) |
| OIDC | Eigen relying party en aanvalsharnas op 02/12/2026: validatie van het ID-token, `nonce`, verwarring tussen ID-token en access-token (PB-18) | Getest | De controle op `state`; een test tegen een externe bibliotheek |

## Randvoorwaarden

Dezelfde regels als in de rest van het project (zie Opdracht en scope, 2.4):

- Alleen eigen testaccounts met prefix `28` in de tenant `aplab.be`.
- Geen tenant-brede instellingen wijzigen. Elke policy en elke app-registratie blijft gescopeerd op eigen gebruikers of de eigen groep.
- Niets publiek blootstellen, geen accounts van derden.

Voor SAML en OAuth zijn app-registraties of enterprise apps nodig. Eerst nagaan of ons account die rechten heeft; zo niet, aanvragen bij de lector.

---

## 1. CBA

**Al gedaan.** ESC1 via een kwetsbare template; aangemeld als Administrator on-prem en MFA omzeild in Entra ID.

**Nog te doen.**

| # | Taak | Resultaat |
|---|---|---|
| 1.1 | Certipy-commando's vastleggen (`certipy find`, `certipy req`, `certipy auth`) met uitvoer. Stand 03/12/2026: `find`, `req` en `auth` staan in PB-10, en `req` is herhaald met een gewone domeingebruiker; `auth` met dat certificaat is niet opnieuw vastgelegd | Reproduceerbare stappen in PB-10 |
| 1.2 | Templateconfiguratie documenteren (Supply in the request, EKU, inschrijfrechten). Stand 03/12/2026: gedaan (Subject Name, EKU, inschrijfrechten, `certipy find`) | Screenshot + beschrijving |
| 1.3 | Entra CBA-configuratie documenteren: telt het certificaat als één of twee factoren, welke mapping (naam, of uitgever + serienummer/SKI). Stand 03/12/2026: gedaan. Het certificaat telt als multi-factor; de mapping is op UPN met low affinity. Open: welke Conditional Access-policy gold voor de testgebruiker | Screenshot + beschrijving |
| 1.4 | Screenshots van de aanmelding on-prem en in de cloud, plus het sign-in log in Entra. Stand 03/12/2026: het sign-in log staat in PB-10, maar toont "Single-factor authentication"; de tabbladen Authentication details en Conditional Access ontbreken, net als het scherm na het aanmelden | Bewijs in het rapport |
| 1.5 | Controletest: dezelfde aanval met de verdediging aan (Supply in the request uit, of sterke mapping) | Aanval faalt: onderbouwt de score 7 voor "correct beheerd" |
| 1.6 | Intrekking testen: certificaat intrekken en opnieuw aanmelden (wordt de CRL gecontroleerd?) | Aanvaard of geweigerd |
| 1.7 | Optioneel: exporteerbaarheid van de privésleutel testen (software-sleutel tegenover TPM) | Onderbouwt het criterium "binding" |

**Af wanneer:** PB-10 volledig is, 1.5 is uitgevoerd en de twee rijen in scorekaart 10.2 allebei op "Getest" staan.

---

## 2. SAML

**Al gedaan.** Alleen analyse. Het openstaande punt "SAML: analyse of test-SP" is hiermee beslist: er moet een test komen.

**Nog te doen.**

| # | Taak | Resultaat |
|---|---|---|
| 2.1 | Test-SP opzetten: een eenvoudige SAML-app (bv. een open-source SAML-testapp op een lab-VM) | Werkende SP in het lab |
| 2.2 | Enterprise app met SAML-SSO aanmaken in Entra, toegewezen aan alleen de eigen testgebruikers | Werkende aanmelding IdP → SP |
| 2.3 | Normale flow vastleggen: AuthnRequest en assertion bekijken (SAML-tracer of Burp) | Referentie voor het rapport |
| 2.4 | Assertion manipuleren: `NameID` of een attribuut wijzigen en opnieuw aanbieden; handtekening verwijderen | Per test: aanvaard of geweigerd |
| 2.5 | XML Signature Wrapping proberen (bv. met de SAML Raider-extensie in Burp) | Per variant: aanvaard of geweigerd |
| 2.6 | Veldvalidatie testen: assertion hergebruiken (replay), `Audience`, `Recipient` en tijdsvenster aanpassen | Per test: aanvaard of geweigerd |
| 2.7 | Dezelfde tests tegen een bewust zwak geconfigureerde SP (handtekeningcontrole uit of alleen op de response) | Toont het verschil tussen goede en slechte validatie |
| 2.8 | Golden SAML: beslissen of dit analyse blijft | Zie opmerking hieronder |
| 2.9 | Paragraaf 4.2 herschrijven van "Analyse" naar "Getest", playbook toevoegen | Rapport bijgewerkt |

**Opmerking bij Golden SAML.** In een cloud-only tenant vraagt dit beheerdersrechten op de federatie-instellingen, en dat is een tenant-brede wijziging: buiten scope. Twee opties: (a) analyse laten, met duidelijke motivatie, of (b) volledig on-prem nabootsen met AD FS op de bestaande domeincontroller en de eigen test-SP, zonder de tenant te raken. Optie (b) kost merkbaar meer tijd.

**Af wanneer:** 2.1–2.6 zijn uitgevoerd met screenshots, en 2.8 is beslist en gemotiveerd.

---

## 3. OAuth 2.0

**Al gedaan.** Pad B: tokens verkrijgen met ROPC, refresh-token replay, PRT inwisselen. Dat is de tokenkant, geen OAuth-specifieke aanval op de flow.

**Nog te doen.**

| # | Taak | Resultaat |
|---|---|---|
| 3.1 | Device code phishing: flow starten als aanvaller (roadtx, device-code-optie), code laten invoeren door het testslachtoffer, tokens ontvangen | Toont dat de flow zelf de tokens aan de aanvaller geeft |
| 3.2 | De buitgemaakte tokens gebruiken (Graph-aanroep, refresh) | Bewijs van impact |
| 3.3 | Verdediging: Conditional Access-policy die de device-code-flow blokkeert, gescopeerd op de testgebruiker; aanval herhalen | Aanval faalt |
| 3.4 | Consent phishing: eigen app-registratie met `offline_access` en een leesscope, consent laten geven door het testslachtoffer, daarna toegang zonder wachtwoord of MFA | Toont dat consent de authenticatie omzeilt |
| 3.5 | Nagaan of gebruikersconsent in de tenant is toegestaan; zo niet, dat als bevinding noteren (de verdediging staat al aan) | Bevinding |
| 3.6 | Redirect en code testen op de eigen app-registratie: afwijkende `redirect_uri`, code inwisselen zonder of met foute PKCE-`code_verifier`, code tweemaal inwisselen, `state` weglaten | Per test: aanvaard of geweigerd door Entra |
| 3.7 | Scopes: nagaan welke scopes een token van een publieke client (bv. Azure CLI) krijgt en wat ermee bereikbaar is | Onderbouwt "te ruime scopes" |
| 3.8 | Refresh-token inwisselen voor een andere client (FOCI), met een controletest buiten de familie | Toont dat een refresh-token niet aan één client gebonden is |
| 3.9 | Paragraaf 4.3 aanvullen, todo sluiten | Rapport bijgewerkt |

**Playbooks (Pad B).** 3.1–3.2: [PB-11]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}); 3.3: [PB-12]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }}); 3.8: [PB-13]({{ '/playbooks/pb-13-foci/' | relative_url }}); 3.7 en OIDC 4.2: [PB-14]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}). Voor 3.4–3.6 is een eigen app-registratie nodig; die volgen later.

**Stand op 02/12/2026.** 3.5 is vastgesteld tijdens de OIDC-test: gebruikerstoestemming staat uit in de tenant, een nieuwe applicatie heeft admin-consent nodig ([PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }})). Consent phishing (3.4) is daardoor niet uitvoerbaar zonder een beheerder.

**Stand op 22/11/2026.** PB-11 tot PB-14 zijn uitgevoerd. 3.1–3.3, 3.7 en 3.8 zijn daarmee getest, net als OIDC 4.2. Paragraaf 4.3 van het rapport is bijgewerkt (3.9). Open blijven 3.4–3.6 (consent phishing, `redirect_uri`, PKCE en `state`).

**Af wanneer:** minstens 3.1–3.3 en 3.6 zijn uitgevoerd met screenshots. 3.4 is sterk aanbevolen; als de tenant het blokkeert volstaat 3.5.

---

## 4. OIDC

**Stand op 02/12/2026: getest.** Pad C heeft 4.1 tot 4.6 uitgevoerd met een eigen relying party en een aanvalsharnas; de uitwerking staat in [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) en paragraaf 4.4 is bijgewerkt (4.7). De sterke relying party weigerde elk vervormd token, de bewust zwakke aanvaardde alles. Niet uitgevoerd uit 4.4: de test op `state`. De testapp draaide lokaal en niet op een lab-VM.

**De taken.**

| # | Taak | Resultaat |
|---|---|---|
| 4.1 | Eigen OIDC-testapp opzetten (kleine webapp op een lab-VM) met een app-registratie in Entra, toegewezen aan de eigen testgebruikers | Werkende aanmelding |
| 4.2 | Normale flow vastleggen: authorize-request, ID-token decoderen, claims tonen (`iss`, `aud`, `exp`, `nonce`) | Referentie voor het rapport |
| 4.3 | Validatie van het ID-token testen tegen de app: handtekening aanpassen, `alg: none`, verkeerde `aud` (token van een andere app), verkeerde `iss`, verlopen token | Per test: aanvaard of geweigerd |
| 4.4 | `nonce` en `state`: ID-token opnieuw aanbieden (replay), `nonce` weglaten of wijzigen | Per test: aanvaard of geweigerd |
| 4.5 | Dezelfde tests tegen een bewust zwak geconfigureerde versie van de app (validatie uitgeschakeld) | Toont het verschil tussen goede en slechte validatie |
| 4.6 | Verwarring tussen ID-token en access-token: ID-token aanbieden aan een API, access-token gebruiken als identiteitsbewijs | Aanvaard of geweigerd |
| 4.7 | Paragraaf 4.4 aanvullen, playbook toevoegen | Rapport bijgewerkt |

**Af wanneer:** 4.1–4.4 zijn uitgevoerd met screenshots.

---

## Gevolgen voor de scorekaart

De scorekaart (10.1) scoort nu alleen de MFA-methoden en behandelt SAML, OAuth 2.0 en OIDC als één groep. Alleen CBA heeft een eigen tabel (10.2). Na de protocoltesten:

- SAML, OAuth 2.0 en OIDC krijgen elk een eigen rij of tabel met de bevindingen van de protocoltest, zoals CBA nu al heeft.
- De OAuth-aanvallen (device code, consent) werken ongeacht de MFA-methode. Dat past niet in de tabel per methode en hoort in de protocoltabel.
- Het scoremodel (6.2) is geschreven voor MFA-methoden. Beslist door het team: de protocollen krijgen een bevinding zonder cijfer. Die bevindingen staan in sectie 10.5 van de scorekaart.

## Voorgestelde volgorde

1. **OAuth 3.1–3.3** — tooling (roadtx) staat al klaar, weinig opzet.
2. **CBA 1.1–1.6** — de aanval is al gelukt, vooral documentatie plus twee controletests.
3. **App-registraties aanvragen of aanmaken** — nodig voor OAuth 3.4 en 3.6, OIDC en SAML; eerst de rechten in de tenant nagaan.
4. **OIDC 4.1–4.4** — één kleine testapp, die ook voor OAuth 3.6 dient.
5. **SAML 2.1–2.6** — meeste opzetwerk, dus vroeg starten met 2.1 en 2.2.
6. Optionele punten (1.7, 2.7, 2.8b, 3.4, 3.7, 4.5, 4.6) als er tijd over is.

## Eigenaars

| Protocol | Eigenaar | Deadline |
|---|---|---|
| CBA | Pad D | Te bepalen |
| SAML | Te bepalen | Te bepalen |
| OAuth 2.0 | Pad B | Te bepalen |
| OIDC | Pad C | Afgerond op 02/12/2026 |
