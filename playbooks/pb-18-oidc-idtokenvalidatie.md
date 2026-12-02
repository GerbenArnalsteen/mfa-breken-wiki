---
title: "PB-18 OIDC: validatie van het ID-token"
nav_order: 18
parent: "Playbooks"
---

# PB-18 OIDC: validatie van het ID-token

| | |
|---|---|
| **Pad** | C (protocoltest OIDC) |
| **Doel** | Nagaan of een applicatie (relying party) een OIDC ID-token correct valideert, en wat een zwak geconfigureerde applicatie aanvaardt |
| **Tooling** | Eigen relying party in Flask (`app.py`, `validation.py`), aanvalsharnas (`attack_harness.py`), `token_confusion.py`; Python 3.12, PyJWT 2.10.1, Flask 3.1.0 |
| **Waar** | Lokaal op `http://localhost:5000`, tegen de tenant `aplab.be` |
| **Status** | Getest — 02/12/2026 |
| **Testplan** | 4.1 tot 4.6 |

Bij OAuth testten we Entra zelf (device code, familietokens, wachtwoord-flow). Bij OIDC ligt de zwakte elders: Entra geeft een correct ondertekend ID-token, en het is de applicatie die moet controleren of ze dat token mag vertrouwen. Daarom is hier een eigen relying party (RP) gebouwd die in twee standen draait:

- **Sterk:** handtekening, `iss`, `aud`, `exp` en `nonce` worden gecontroleerd.
- **Bewust zwak:** niets wordt gecontroleerd (testplan 4.5).

Daarna bieden we vervormde tokens aan en kijken we wat elke stand aanvaardt.

## Startcondities

- App-registratie `06-oidc-testapp` in `aplab.be`: single tenant, redirect-URI `http://localhost:5000/callback` (platform Web), web-client met clientgeheim.
- Enterprise app: "Assignment required" staat op Yes, toegewezen aan alleen `06-testuser@aplab.be`.
- Admin-consent gegeven voor `User.Read`. Gebruikerstoestemming staat uit in de tenant (zie Waarom).
- Flow: authorization code met PKCE, `state` en `nonce`. Scopes: `openid profile email User.Read`.
- Datum: 02/12/2026.

## Scripts

| Bestand | Rol |
|---|---|
| [`app.py`]({{ '/assets/oidc/app.py' | relative_url }}) | De relying party: meldt aan bij Entra, valideert het ID-token, toont de claims en bewaart het ID-token en het access-token lokaal |
| [`validation.py`]({{ '/assets/oidc/validation.py' | relative_url }}) | De validatie van het ID-token, in sterke en zwakke stand |
| [`attack_harness.py`]({{ '/assets/oidc/attack_harness.py' | relative_url }}) | Haalt acht vervormde tokens en een replay door beide standen en drukt de matrix af |
| [`token_confusion.py`]({{ '/assets/oidc/token_confusion.py' | relative_url }}) | Biedt het ID-token aan Microsoft Graph aan en het access-token aan de RP |
| [`config.example.py`]({{ '/assets/oidc/config.example.py' | relative_url }}) | Sjabloon voor `config.py` (tenant-ID, client-ID, clientgeheim, validatiestand) |
| [`requirements.txt`]({{ '/assets/oidc/requirements.txt' | relative_url }}) | Afhankelijkheden: Flask 3.1.0, requests 2.32.3, PyJWT 2.10.1, cryptography 44.0.0 |

`config.py` en de buitgemaakte tokens (`captured_id_token.txt`, `captured_access_token.txt`) staan niet op de wiki: ze bevatten het clientgeheim en echte tokens.

## Uitvoering

**1. App-registratie aanmaken.** Entra-beheercentrum → App-registraties → Nieuwe registratie. Alleen deze organisatie; redirect-URI `http://localhost:5000/callback` op platform Web. De client-ID en de tenant-ID gaan in `config.py`, samen met een clientgeheim. De enterprise app toewijzen aan alleen de eigen testgebruiker.

**2. Live aanmelding (4.1 en 4.2).**

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 app.py
```

Open `http://localhost:5000` en meld aan als `06-testuser`. De RP valideert het token in de sterke stand en toont de claims.

**3. Aanvalsmatrix (4.3, 4.4 en 4.5).**

```powershell
py -3.12 attack_harness.py
```

Het harnas ondertekent de testtokens met een eigen RSA-sleutel en geeft de bijhorende JWKS aan de validator mee. Zo slaagt de handtekeningcontrole voor een correct token en is elke andere controle (`aud`, `iss`, `exp`, `nonce`) apart te testen. Elk token gaat door de sterke en door de zwakke stand. Daarna test het harnas ook het echte Entra-token uit stap 2.

**4. ID-token tegenover access-token (4.6).** Na de aanmelding uit stap 2 zijn beide tokens bewaard.

```powershell
py -3.12 token_confusion.py
```

## Resultaat

**Live aanmelding.** De RP meldde `validatiemodus: STRICT`, `aanvaard: true`, "token geldig" (figuur 18.1). De claims: `aud` is de client-ID van de app, `iss` is `https://login.microsoftonline.com/<tenant>/v2.0`, de `nonce` komt overeen met die uit het verzoek, `ver` is `2.0`. Het token was 65 minuten geldig.

**Validatiematrix met lokaal ondertekende tokens** (figuur 18.2).

| Testgeval | Testplan | Sterke RP | Reden van de weigering | Zwakke RP |
|---|---|---|---|---|
| 1. Geldig token (basislijn) | 4.2 | Aanvaard | — | Aanvaard |
| 2. Verkeerde handtekening | 4.3 | **Geweigerd** | `InvalidSignatureError` | Aanvaard |
| 3. `alg: none` | 4.3 | **Geweigerd** | Header heeft geen `kid` | Aanvaard |
| 4. Verkeerde `aud` (andere app) | 4.3 | **Geweigerd** | `InvalidAudienceError` | Aanvaard |
| 5. Verkeerde `iss` | 4.3 | **Geweigerd** | `InvalidIssuerError` | Aanvaard |
| 6. Verlopen token (`exp` in het verleden) | 4.3 | **Geweigerd** | `ExpiredSignatureError` | Aanvaard |
| 7. `nonce` ontbreekt | 4.4 | **Geweigerd** | `nonce` komt niet overeen | Aanvaard |
| 8. Verkeerde `nonce` | 4.4 | **Geweigerd** | `nonce` komt niet overeen | Aanvaard |

De redenen komen uit [`resultaten_harnas.json`]({{ '/assets/oidc/resultaten_harnas.json' | relative_url }}).

**Replay (4.4).** De sterke RP aanvaardt hetzelfde geldige token twee keer. Het ID-token heeft zelf geen bescherming tegen hergebruik; wat hergebruik in de flow tegenhoudt, is de `nonce`, die aan één aanmeldverzoek gebonden is (gevallen 7 en 8).

**Het echte Entra-token, gevalideerd tegen de JWKS van Entra.**

| Test | Resultaat |
|---|---|
| Basislijn (juiste `aud`) | Aanvaard, "token geldig" |
| Verkeerde `aud` (alsof het token voor een andere app was) | Geweigerd, `InvalidAudienceError` |

**ID-token tegenover access-token (4.6)** (figuur 18.3). De `aud` van het ID-token is de client-ID van de app; de `aud` van het access-token is `00000003-0000-0000-c000-000000000000`, Microsoft Graph.

| Test | Resultaat |
|---|---|
| A. ID-token aanbieden aan Graph (`/me`) | **HTTP 401**, `InvalidAuthenticationToken` |
| Controle: access-token aanbieden aan Graph (`/me`) | HTTP 200 |
| B. Access-token aanbieden aan de RP als identiteitsbewijs | **Geweigerd**, `InvalidSignatureError` |

## Waarom

- **Een correcte RP weigert elk vervormd token.** Een gewijzigde handtekening faalt op de handtekeningcontrole, een token voor een andere app op `aud`, een token van een vreemde uitgever op `iss`, een oud token op `exp`.
- **`alg: none` is de klassieke fout.** Een RP die de header van het token gelooft, aanvaardt een token zonder handtekening. De sterke RP zoekt de sleutel op via de `kid` in de header en laat alleen `RS256` toe.
- **De `nonce` koppelt het ID-token aan één aanmelding.** Dat blokkeert hergebruik en het injecteren van een token uit een andere aanmelding.
- **ID-token en access-token zijn niet uitwisselbaar.** Het ID-token is een bewijs van aanmelding voor de applicatie, geen sleutel voor een API. Het access-token is bedoeld voor de API en niet voor de applicatie.
- **Admin-consent als verdediging.** Bij de eerste aanmelding vroeg Entra om admin-consent, omdat gebruikerstoestemming in de tenant uitstaat. Een gebruiker kan dus niet zelf een applicatie toestemming geven. Dat is de verdediging tegen consent phishing uit het testplan voor OAuth (3.5).

## Verdediging

| Aanval | Tegenmaatregel | Blokkeert? | Status |
|---|---|---|---|
| Vervalst token, `alg: none` | Een beproefde OIDC-bibliotheek met handtekeningcontrole; alleen `RS256` toelaten | Ja | Getest (gevallen 2 en 3) |
| Verkeerde `aud` of `iss`, verlopen token | Validatie van de claims `aud`, `iss` en `exp` aan | Ja | Getest (gevallen 4 tot 6) |
| Hergebruik of injectie van een token | `nonce` en `state` controleren; PKCE | Ja | `nonce` getest (gevallen 7 en 8); `state` en PKCE niet getest |
| Verwarring tussen ID-token en access-token | Alleen het ID-token gebruiken als identiteitsbewijs, het access-token alleen voor de API | Ja | Getest (4.6) |
| Open redirect, code-injectie | Exacte redirect-URI zonder wildcards; PKCE | Ja | Analyse; niet getest (OAuth-testplan 3.6) |
| Consent phishing | Gebruikerstoestemming beperken, zodat admin-consent nodig is | Ja | In de tenant al actief; de aanval zelf is niet getest |

**De kern: een beproefde OIDC-bibliotheek gebruiken met alle validatie aan, en de controle van het token niet zelf verzinnen.** De kolom van de zwakke RP in de matrix toont wat er misgaat zodra de controles wegvallen.

## Kanttekeningen

- **De zwakke RP aanvaardt alles omdat ze zo gebouwd is.** In de zwakke stand slaat de validator elke controle over. De matrix toont dus wat het gevolg is van ontbrekende validatie, niet dat een bestaande applicatie of bibliotheek die fout maakt.
- **De zwakke stand is alleen in het harnas getest.** Er is geen vervalst token in de draaiende applicatie geïnjecteerd.
- **`alg: none` werd geweigerd op de ontbrekende `kid`,** vóór de controle op het algoritme. Dat de beperking tot `RS256` een `alg: none`-token met een `kid` ook tegenhoudt, is niet apart getest.
- **Het access-token werd geweigerd op de handtekening, niet op `aud`.** De RP kon de handtekening van het Graph-token niet verifiëren en kwam dus niet tot de controle van `aud`. Het resultaat is hetzelfde (geweigerd), maar de test toont niet dat de `aud`-controle hier het werk deed.
- **`state` is niet getest.** De applicatie controleert `state` bij de callback, maar er is geen test met een ontbrekende of gewijzigde `state` uitgevoerd (testplan 4.4 noemt `nonce` en `state`).
- **De tests draaien tegen een eigen RP.** De werking van een externe OIDC-bibliotheek en het uitwisselen van tokens tussen twee echte applicaties zijn niet getest.

## Wat niet lukte

Niets; alle geplande tests (4.1 tot 4.6) zijn uitgevoerd.

## Bevinding

Protocollen krijgen een bevinding, geen cijfer.

OIDC is solide aan de kant van de uitgever: Entra levert correct ondertekende ID-tokens. De beveiliging in de praktijk hangt af van de validatie in de applicatie. Een RP die de handtekening, `aud`, `iss`, `exp` en `nonce` controleert, weigerde elk vervormd token uit de test. Een RP die dat niet doet, aanvaardt onder meer `alg: none` en tokens voor een andere app.

**Aanbeveling.** Een beproefde OIDC-bibliotheek gebruiken met de validatie van handtekening en claims aan, het toegelaten algoritme vastleggen, en de `nonce` controleren.

## Bewijs

Screenshots van 02/12/2026. De adresbalk met de autorisatiecode is uit figuur 18.1 weggesneden.

![Figuur 18.1 — Live aanmelding: de sterke RP aanvaardt het token en toont de claims]({{ '/assets/img/pb18-01-live-flow-claims.png' | relative_url }})

*Figuur 18.1 — Live aanmelding: de sterke RP aanvaardt het token en toont de claims*

![Figuur 18.2 — Uitvoer van attack_harness.py: de matrix, de replay en het echte Entra-token]({{ '/assets/img/pb18-02-validatiematrix.png' | relative_url }})

*Figuur 18.2 — Uitvoer van `attack_harness.py`: de matrix, de replay en het echte Entra-token*

![Figuur 18.3 — Uitvoer van token_confusion.py: ID-token naar Graph geweigerd, access-token naar de RP geweigerd]({{ '/assets/img/pb18-03-token-confusion.png' | relative_url }})

*Figuur 18.3 — Uitvoer van `token_confusion.py`: ID-token naar Graph geweigerd, access-token naar de RP geweigerd*
