---
title: "Scorekaart"
nav_order: 1
parent: "Resultaten"
---

# Scorekaart

Elke MFA-methode krijgt een score op 10. Hoe hoger, hoe moeilijker de methode te omzeilen is in de standaardconfiguratie, dus zonder de verdedigingen uit hoofdstuk 8.

**In het kort**

- **De methoden vallen in twee groepen.** Methoden met een sleutel die aan het toestel of het domein gebonden is, halen 7 of meer. Methoden met een code of een goedkeuring die door te sturen is, blijven onder 5. Daartussen zit niets.
- **Geen enkele methode haalt 10.** Ook de sterkste verliezen een punt op tokenrisico en een punt op quantum.
- **De configuratie telt even zwaar als de methode.** Een account scoort als zijn zwakste toegelaten methode: een passkey naast SMS is zo sterk als SMS. CBA zakt van 7 naar 3 door één fout in een certificaattemplate.

{: .todo }
> Alleen de scores met het label **Getest** steunen op een uitgevoerde aanval. **Voorlopig** (software-OTP, hardware-OTP en phone sign-in, die niet getest zijn) en **Analyse** steunen op redenering.

## Overzicht

Elke balk is 10 punten breed. De kleuren tonen waar de punten vandaan komen; het grijze deel zijn de punten die de methode niet haalt.

<style>
.sk { margin: 1.25rem 0 1.75rem; font-size: 0.875rem; color: #27262b; }
.sk-legend { display: flex; flex-wrap: wrap; gap: 0.35rem 1.1rem; margin-bottom: 0.9rem; }
.sk-key { display: inline-flex; align-items: center; gap: 0.4rem; white-space: nowrap; }
.sk-dot { width: 0.8rem; height: 0.8rem; border-radius: 2px; display: inline-block; }
.sk-group { font-weight: 600; margin: 1.1rem 0 0.4rem; padding: 0.3rem 0.6rem; border-left: 4px solid #5c5962; background: #f5f6fa; }
.sk-row { display: grid; grid-template-columns: minmax(0, 1fr) 3.6rem; column-gap: 0.75rem; row-gap: 0.2rem; align-items: center; padding: 0.55rem 0; border-bottom: 1px solid #eeebee; }
.sk-name { grid-column: 1 / -1; font-weight: 600; }
.sk-bar { display: flex; height: 1.15rem; background: #e9e8ee; border-radius: 3px; overflow: hidden; }
.sk-seg { height: 100%; box-sizing: border-box; border-right: 2px solid #fff; }
.sk-total { font-size: 1.15rem; font-weight: 700; text-align: right; white-space: nowrap; }
.sk-of { font-size: 0.75rem; font-weight: 400; color: #5c5962; }
.sk-detail { grid-column: 1 / -1; font-size: 0.75rem; color: #5c5962; }
.sk-status { font-size: 0.6875rem; font-weight: 600; padding: 0.05rem 0.4rem; border-radius: 3px; margin-left: 0.35rem; vertical-align: middle; white-space: nowrap; }
.sk-st-getest { background: #d9f2e3; color: #14532d; }
.sk-st-voorlopig { background: #fdf0c4; color: #6b4a00; }
.sk-st-analyse { background: #e3e8f5; color: #26386b; }
.sk-ph { background: #1f6feb; }
.sk-bi { background: #0f9d8a; }
.sk-to { background: #d99a00; }
.sk-qu { background: #8250c4; }
</style>

<div class="sk">
<div class="sk-legend"><span class="sk-key"><span class="sk-dot sk-ph"></span>Phishing-resistance (max. 4)</span><span class="sk-key"><span class="sk-dot sk-bi"></span>Binding (max. 3)</span><span class="sk-key"><span class="sk-dot sk-to"></span>Tokenrisico (max. 2)</span><span class="sk-key"><span class="sk-dot sk-qu"></span>Quantum (max. 1)</span></div>
<div class="sk-group">Sterk: 7 of meer</div>
<div class="sk-row">
<div class="sk-name">WHFB <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="WHFB: 8 op 10. Phishing-resistance 4/4 · Binding 3/3 · Tokenrisico 1/2 · Quantum 0/1"><span class="sk-seg sk-ph" style="width:40%" title="Phishing-resistance: 4 van 4"></span><span class="sk-seg sk-bi" style="width:30%" title="Binding: 3 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span></div>
<div class="sk-total">8<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 4/4 · Binding 3/3 · Tokenrisico 1/2 · Quantum 0/1</div>
</div>
<div class="sk-row">
<div class="sk-name">Hardware dongle <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="Hardware dongle: 8 op 10. Phishing-resistance 4/4 · Binding 3/3 · Tokenrisico 1/2 · Quantum 0/1"><span class="sk-seg sk-ph" style="width:40%" title="Phishing-resistance: 4 van 4"></span><span class="sk-seg sk-bi" style="width:30%" title="Binding: 3 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span></div>
<div class="sk-total">8<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 4/4 · Binding 3/3 · Tokenrisico 1/2 · Quantum 0/1</div>
</div>
<div class="sk-row">
<div class="sk-name">Passkey in Authenticator <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="Passkey in Authenticator: 7,5 op 10. Phishing-resistance 4/4 · Binding 2,5/3 · Tokenrisico 1/2 · Quantum 0/1"><span class="sk-seg sk-ph" style="width:40%" title="Phishing-resistance: 4 van 4"></span><span class="sk-seg sk-bi" style="width:25%" title="Binding: 2,5 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span></div>
<div class="sk-total">7,5<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 4/4 · Binding 2,5/3 · Tokenrisico 1/2 · Quantum 0/1</div>
</div>
<div class="sk-row">
<div class="sk-name">CBA, correct beheerde PKI <span class="sk-status sk-st-analyse">Analyse</span></div>
<div class="sk-bar" role="img" aria-label="CBA, correct beheerde PKI: 7 op 10. Phishing-resistance 4/4 · Binding 2/3 · Tokenrisico 1/2 · Quantum 0/1"><span class="sk-seg sk-ph" style="width:40%" title="Phishing-resistance: 4 van 4"></span><span class="sk-seg sk-bi" style="width:20%" title="Binding: 2 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span></div>
<div class="sk-total">7<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 4/4 · Binding 2/3 · Tokenrisico 1/2 · Quantum 0/1</div>
</div>
<div class="sk-group">Zwak: minder dan 5</div>
<div class="sk-row">
<div class="sk-name">Passwordless phone sign-in <span class="sk-status sk-st-voorlopig">Voorlopig</span></div>
<div class="sk-bar" role="img" aria-label="Passwordless phone sign-in: 4,5 op 10. Phishing-resistance 1,5/4 · Binding 1,5/3 · Tokenrisico 1/2 · Quantum 0,5/1"><span class="sk-seg sk-ph" style="width:15%" title="Phishing-resistance: 1,5 van 4"></span><span class="sk-seg sk-bi" style="width:15%" title="Binding: 1,5 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span><span class="sk-seg sk-qu" style="width:5%" title="Quantum: 0,5 van 1"></span></div>
<div class="sk-total">4,5<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 1,5/4 · Binding 1,5/3 · Tokenrisico 1/2 · Quantum 0,5/1</div>
</div>
<div class="sk-row">
<div class="sk-name">Authenticator-push <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="Authenticator-push: 3,5 op 10. Phishing-resistance 1/4 · Binding 1/3 · Tokenrisico 1/2 · Quantum 0,5/1"><span class="sk-seg sk-ph" style="width:10%" title="Phishing-resistance: 1 van 4"></span><span class="sk-seg sk-bi" style="width:10%" title="Binding: 1 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span><span class="sk-seg sk-qu" style="width:5%" title="Quantum: 0,5 van 1"></span></div>
<div class="sk-total">3,5<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 1/4 · Binding 1/3 · Tokenrisico 1/2 · Quantum 0,5/1</div>
</div>
<div class="sk-row">
<div class="sk-name">Hardware-OTP <span class="sk-status sk-st-voorlopig">Voorlopig</span></div>
<div class="sk-bar" role="img" aria-label="Hardware-OTP: 3,5 op 10. Phishing-resistance 0,5/4 · Binding 1/3 · Tokenrisico 1/2 · Quantum 1/1"><span class="sk-seg sk-ph" style="width:5%" title="Phishing-resistance: 0,5 van 4"></span><span class="sk-seg sk-bi" style="width:10%" title="Binding: 1 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span><span class="sk-seg sk-qu" style="width:10%" title="Quantum: 1 van 1"></span></div>
<div class="sk-total">3,5<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 0,5/4 · Binding 1/3 · Tokenrisico 1/2 · Quantum 1/1</div>
</div>
<div class="sk-row">
<div class="sk-name">Software-OTP <span class="sk-status sk-st-voorlopig">Voorlopig</span></div>
<div class="sk-bar" role="img" aria-label="Software-OTP: 3 op 10. Phishing-resistance 0,5/4 · Binding 0,5/3 · Tokenrisico 1/2 · Quantum 1/1"><span class="sk-seg sk-ph" style="width:5%" title="Phishing-resistance: 0,5 van 4"></span><span class="sk-seg sk-bi" style="width:5%" title="Binding: 0,5 van 3"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span><span class="sk-seg sk-qu" style="width:10%" title="Quantum: 1 van 1"></span></div>
<div class="sk-total">3<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 0,5/4 · Binding 0,5/3 · Tokenrisico 1/2 · Quantum 1/1</div>
</div>
<div class="sk-row">
<div class="sk-name">CBA, kwetsbare template (ESC1) <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="CBA, kwetsbare template (ESC1): 3 op 10. Phishing-resistance 2/4 · Binding 0/3 · Tokenrisico 1/2 · Quantum 0/1"><span class="sk-seg sk-ph" style="width:20%" title="Phishing-resistance: 2 van 4"></span><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span></div>
<div class="sk-total">3<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 2/4 · Binding 0/3 · Tokenrisico 1/2 · Quantum 0/1</div>
</div>
<div class="sk-row">
<div class="sk-name">SMS <span class="sk-status sk-st-getest">Getest</span></div>
<div class="sk-bar" role="img" aria-label="SMS: 2 op 10. Phishing-resistance 0/4 · Binding 0/3 · Tokenrisico 1/2 · Quantum 1/1"><span class="sk-seg sk-to" style="width:10%" title="Tokenrisico: 1 van 2"></span><span class="sk-seg sk-qu" style="width:10%" title="Quantum: 1 van 1"></span></div>
<div class="sk-total">2<span class="sk-of">/10</span></div>
<div class="sk-detail">Phishing-resistance 0/4 · Binding 0/3 · Tokenrisico 1/2 · Quantum 1/1</div>
</div>
</div>

## 6.2 Het scoremodel

De score is de som van vier criteria uit de opdracht. Phishing-resistance weegt het zwaarst, omdat AiTM de meest gebruikte aanval is.

| Criterium | Maximum | Wat we beoordelen | Hoge score betekent |
|---|---|---|---|
| Phishing-resistance | 4 | Houdt de methode een aanval op afstand tegen? Vooral een proxy of nagemaakte site, daarnaast SIM-swap, een gelekte seed en MFA fatigue | Een AiTM-proxy krijgt geen bruikbare aanmelding |
| Binding | 3 | Is de factor aan een toestel of domein gebonden, en is de sleutel exporteerbaar? | De sleutel verlaat het toestel niet |
| Tokenrisico | 2 | Hoe bruikbaar is het token na de aanmelding voor een aanvaller? | Een gestolen token is elders niet bruikbaar |
| Quantumbestendigheid | 1 | Blijft de onderliggende cryptografie veilig na Q-day? | De cryptografie blijft veilig na Q-day |

Drie dingen om bij het lezen te onthouden:

- **Alleen 4 op 4 betekent phishing-resistent.** De methoden met 0 tot 1,5 houden een proxy niet tegen. Hun punten komen van de andere aanvallen op afstand: geen SIM-swap bij OTP, number matching tegen fatigue bij push, geen wachtwoord meer bij phone sign-in.
- **Tokenrisico is voor alle methoden 1 op 2.** Na de aanmelding ontstaat een sessie die zonder Token Protection niet aan het toestel gebonden is. Dit criterium maakt dus geen verschil tussen de methoden.
- **SAML, OAuth 2.0 en OIDC hebben geen eigen score.** Die protocollen bieden zelf geen phishing-resistance; de factor bepaalt de score. Dezelfde score geldt dus over de drie protocollen heen. CBA is zelf de factor en heeft daarom eigen rijen. Wat de protocoltesten zelf opleverden, staat als bevinding in 10.5. De AiTM-aanval per methode staat in 10.6.

## 10.1 Scorekaart per MFA-methode (over SAML, OAuth 2.0 en OIDC)

Gesorteerd van sterk naar zwak.

| MFA-methode | Score | Aanval geblokkeerd? | Primaire bevinding | Quantum | Onderbouwing | Status |
|---|---|---|---|---|---|---|
| WHFB | **8** | Deels: extractie ja, gebruik pas met Token Protection | Sleutels niet te exporteren; token wel te gebruiken via BrowserCore | Nee | 6.8, 5.4, 7, [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) | Getest |
| Hardware dongle | **8** | Ja | Domain binding houdt stand (`0x2E` onder het namaakdomein); aanraking vereist | Nee | 6.10, [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) | Getest |
| Passkey in Authenticator | **7,5** | Ja | Domain binding stopt AiTM (aanmelding via Evilginx loopt vast); proximity geldt binnen BLE-bereik | Nee | 6.9, [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) | Getest |
| Passwordless phone sign-in | **4,5** | Nee | Geen wachtwoord, wel door te sturen | Gedeeltelijk | 6.7 | Voorlopig |
| Authenticator-push | **3,5** | Nee | Number matching stopt fatigue, geen proxy: sessiecookie buitgemaakt via Evilginx | Gedeeltelijk | 6.6, [Pad A]({{ '/paden/pad-a/' | relative_url }}) | Getest |
| Hardware-OTP | **3,5** | Nee | Code is door te sturen; seed beschermd | Ja | 6.5 | Voorlopig |
| Software-OTP | **3** | Nee | Code is door te sturen; seed kopieerbaar | Ja | 6.4 | Voorlopig |
| SMS | **2** | Nee | Code is door te sturen: sessiecookie buitgemaakt via Evilginx; SIM-swap mogelijk | N.v.t. | 6.3, [Pad A]({{ '/paden/pad-a/' | relative_url }}) | Getest |

**De passkeys zijn getest door Pad C.** De drie scores zijn daarmee bevestigd, niet gewijzigd:

- **WHFB en de hardware dongle: 8.** Beide weigerden een ander domein, en bij beide is de sleutel niet te kopiëren. Ze verliezen een punt op tokenrisico en een punt op quantum.
- **Passkey in Authenticator: 7,5.** Dezelfde domain binding, maar een half punt minder op binding: de nabijheidscheck over Bluetooth werkte nog op 15 m achter twee muren, dus een aanvaller in hetzelfde gebouw voldoet.

Pad C werkte met een eigen schaal en kwam op 9, 8 en 9 (zie [Pad C]({{ '/paden/pad-c/' | relative_url }})). De volgorde is dezelfde. Een 9 past niet in dit model, omdat elke passkey een punt verliest op tokenrisico en een punt op quantum. Dat de Authenticator-app automatisch push toevoegt, telt hier niet mee in de score van de passkey: dat is configuratie, en staat in 10.4.

## 10.2 Scorekaart voor certificate-based authentication

| Configuratie | Score | Aanval geblokkeerd? | Primaire bevinding | Quantum | Onderbouwing | Status |
|---|---|---|---|---|---|---|
| CBA met correct beheerde PKI | **7** | Ja: de AiTM-aanval brak op `certauth` | Geen deelbaar geheim; sterkte hangt af van sleutelopslag | Nee | 4.1, [Pad A]({{ '/paden/pad-a/' | relative_url }}) | Analyse; het AiTM-deel is getest |
| CBA met kwetsbare template (ESC1) | **3** | Nee | Vervalst certificaat aanvaard als MFA | Nee | 4.1, [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}) | Getest |

Met ESC1 zakt phishing-resistance van 4 naar 2 en binding van 2 naar 0, omdat iedereen met inschrijfrechten een geldig certificaat op andermans naam krijgt.

## 10.3 Opbouw van de scores

Dezelfde cijfers als in het overzicht, per criterium.

| Methode | Phishing-resistance (max. 4) | Binding (max. 3) | Tokenrisico (max. 2) | Quantum (max. 1) | Totaal (op 10) |
|---|---|---|---|---|---|
| WHFB | 4 | 3 | 1 | 0 | **8** |
| Hardware dongle | 4 | 3 | 1 | 0 | **8** |
| Passkey in Authenticator | 4 | 2,5 | 1 | 0 | **7,5** |
| CBA, correct beheerde PKI | 4 | 2 | 1 | 0 | **7** |
| Passwordless phone sign-in | 1,5 | 1,5 | 1 | 0,5 | **4,5** |
| Authenticator-push | 1 | 1 | 1 | 0,5 | **3,5** |
| Hardware-OTP | 0,5 | 1 | 1 | 1 | **3,5** |
| Software-OTP | 0,5 | 0,5 | 1 | 1 | **3** |
| CBA, kwetsbare template (ESC1) | 2 | 0 | 1 | 0 | **3** |
| SMS | 0 | 0 | 1 | 1 | **2** |

## 10.4 Methode tegenover configuratie

De scores hierboven beoordelen de methode zelf. Een account is in de praktijk maar zo sterk als de zwakste methode die het mag gebruiken.

**Vuistregel: een account scoort als zijn zwakste toegelaten methode.**

| Account in de geteste tenant | Sterkste methode | Zwakste toegelaten methode | Effectieve score |
|---|---|---|---|
| Passkey, met SMS en push als terugval | Passkey (7,5 of 8) | SMS | **2** |
| Passkey, met alleen push als terugval | Passkey (7,5 of 8) | Push | **3,5** |
| Passkey, zwakkere methoden geblokkeerd door een authentication strength "phishing-resistant MFA" | Passkey (7,5 of 8) | Passkey | **7,5 of 8** |

De derde rij is getest: met die policy bood Microsoft SMS en push niet meer aan en bleef de AiTM-aanval zonder bruikbare sessie ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

Dit is getest: via de Evilginx-proxy liep de aanmelding op het passkey-account vast, terwijl accounts met SMS of push hun sessiecookie verloren ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}), test D3). Op het testaccount van Pad C gold geen enkele Conditional Access-policy, dus een terugval was daar mogelijk. Tijdens de tests zette een policywijziging van een andere beheerder een passkey zelfs ongemerkt buiten gebruik, waarna het account terugviel op SMS en push.

De vuistregel geldt ook buiten passkeys: WHFB naast een werkend wachtwoord, en CBA waarvan de PKI een kwetsbare template heeft.

## 10.5 Protocollen: bevinding, geen cijfer

Het scoremodel is geschreven voor MFA-methoden. De protocollen krijgen daarom geen cijfer, maar een bevinding. CBA is de uitzondering: het is zelf de factor en staat in 10.2.

| Protocol | Bevinding | Status | Onderbouwing |
|---|---|---|---|
| OAuth 2.0 | De device-code-flow geeft de tokens aan wie de flow startte, niet aan wie aanmeldt, en werkt ongeacht de MFA-methode. Een Conditional Access-policy op de authenticatieflow blokkeert de aanval. Een refresh-token van Teams werkte ook voor Office | Getest; consent phishing en de tests op `redirect_uri`, PKCE en `state` nog open | 4.3, PB-11 tot PB-14 |
| OIDC | Solide aan de kant van de uitgever. De beveiliging hangt af van de validatie in de applicatie: een relying party die handtekening, `aud`, `iss`, `exp` en `nonce` controleert, weigerde elk vervormd token; een die dat niet doet, aanvaardt onder meer `alg: none` | Getest | 4.4, [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) |
| SAML | Nog niet getest; alleen analyse | Analyse | 4.2 |

## 10.6 AiTM: methode tegenover verdedigingslaag

Pad A heeft de AiTM-aanval met Evilginx tegen vier methoden uitgevoerd. De uitkomst hangt af van twee assen: de sterkte van de methode, en de verdedigingslaag eromheen.

**As 1 — de methode.**

| MFA-methode | Resultaat van de AiTM-aanval | Waarom | Status |
|---|---|---|---|
| SMS | **Omzeild** | De cookie wordt gestolen ná de authenticatie; de methode doet er dan niet meer toe | Getest |
| Authenticator-push | **Omzeild** | Goedkeuren helpt niet: de sessiecookie is een bearer-cookie en wordt gestolen | Getest |
| Passkey (FIDO2) | **Bestand** | De WebAuthn-assertion is gebonden aan de echte origin; het domein van de proxy komt niet overeen | Getest |
| CBA (certificaat, tenant-breed) | **Bestand** | Het clientcertificaat in mTLS kan niet door de proxy; de flow breekt op `certauth` | Getest |
| Software-OTP, hardware-OTP, phone sign-in | Niet uitgevoerd; verwacht zoals SMS en push | Een code of goedkeuring is door te sturen | Analyse |
| WHFB | Niet uitgevoerd; verwacht zoals de passkey | De sleutel is aan het toestel en het domein gebonden | Analyse; gepland in [PB-20]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}) |

**As 2 — de verdedigingslaag.** Deze lagen kunnen de aanval stoppen, los van de methode.

| Verdedigingslaag | Wat ze doet tegen AiTM | Status |
|---|---|---|
| Reputatiecontrole van de browser (SmartScreen) | Blokkeert het phishingdomein vóór de aanmelding. Edge toonde "Web Page Blocked" na herhaald gebruik van het domein | Getest (waargenomen) |
| Phishing-resistente MFA afdwingen en zwakke methoden verwijderen | Neemt de terugval op SMS of push weg, de enige weg waarlangs AiTM naast een passkey nog slaagt. Met een authentication strength "phishing-resistant MFA" op een account met SMS en push bood Microsoft de zwakke methoden niet meer aan en leverde de proxy geen bruikbare sessie op | Getest ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})) |
| Conditional Access (sign-in frequency, trusted locations, device compliance) | Kan het hergebruik van de gestolen cookie alsnog blokkeren | Analyse |
| Token Protection (token binding) | Zou een gestolen token elders onbruikbaar maken. In onze tests van Pad B dekte Token Protection geen browsersessies (sectie 8.6), dus tegen een gestolen sessiecookie is dit niet aangetoond | Analyse |

De uitwerking staat bij [Pad A]({{ '/paden/pad-a/' | relative_url }}), de aanbevelingen in [Verdediging]({{ '/verdediging/' | relative_url }}).

## 10.7 Wat de scorekaart toont

- **Er is een scherpe grens tussen 4,5 en 7.** Aan de ene kant staan de methoden met een deelbaar geheim of een goedkeuring, aan de andere kant de methoden met een domeingebonden sleutel. Het verschil zit bijna volledig in phishing-resistance en binding.
- **Geen enkele methode haalt 10.** De sterkste methoden verliezen een punt op tokenrisico, omdat de sessie na de aanmelding zonder extra policy niet gebonden is, en een punt op quantum.
- **Configuratie weegt zwaarder dan de methode.** CBA zakt van 7 naar 3 door één fout in een template. WHFB zou stijgen met Token Protection en zonder wachtwoord-terugval. Een passkey naast SMS of push beschermt het account niet tegen een proxy (10.4).
