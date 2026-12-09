---
title: "Pad A — AiTM via de browser"
nav_order: 1
parent: "De vier paden"
---

# Pad A — AiTM via de browser

| | |
|---|---|
| **Kernvraag** | Kan een deelbaar geheim of een goedkeuring onderschept worden vóór de sessie ontstaat? |
| **Dekt** | SMS, software-OTP, hardware-OTP, Authenticator-push; SAML, OIDC en OAuth als transport |
| **Opstelling** | Victim Windows 11 → Attacker Linux (Kali) met Evilginx 3.3.0 → Entra ID |
| **Playbook** | [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}) |
| **Status** | Getest voor SMS, push, passkey, CBA en afgedwongen phishing-resistente MFA; software-OTP en hardware-OTP zijn niet getest |

## Hoe de aanval werkt

Evilginx3 staat als reverse proxy tussen de browser van de victim en de echte Entra-aanmelding. De victim meldt aan, inclusief de MFA-stap. De proxy stuurt alles door en onderschept de sessiecookie en tokens die Entra ID na de geldige aanmelding teruggeeft. De aanvaller laadt die in een eigen browser.

```mermaid
flowchart LR
    V["Victim<br/>browser + MFA-factor"] -->|"1. aanmelden via proxy-URL"| E["Evilginx3<br/>reverse proxy"]
    E -->|"2. doorsturen"| T["Entra ID"]
    T -->|"3. sessiecookie en tokens"| E
    E -.->|"4. aanvaller hergebruikt de sessie"| X["Browser van de aanvaller"]
```

## Wat we verwachtten

Alle methoden met een deelbaar geheim of een goedkeuring zijn via dit pad aan te vallen. Passkeys niet: ze zijn cryptografisch aan het echte domein gebonden. Dat verschil is de waarde van dit pad.

Eén proxy dekt meerdere factoren; we wisselen alleen van testaccount.

## Opstelling

Alles draait geïsoleerd op één laptop in VMware. Niets staat publiek op het internet, en we testen alleen met testaccounts in de eigen tenant.

| Onderdeel | Waarde |
|---|---|
| Attacker-VM | Kali, Evilginx 3.3.0 (gebouwd vanuit de broncode), VMware NAT |
| Victim-VM | Windows 11, Edge, VMware NAT |
| Tenant | `aplab.be` |
| Testaccounts | `12-leerling-01` (SMS), `12-leerling-02` (push), `12-leerling-03` (passkey), in de groep `12-MFA4-PadA` |
| Phishlet | `o365` van An0nUD4Y |
| Domein | `mfa4.duckdns.org`, alleen te bereiken via het hosts-bestand van de victim, niet via publieke DNS |
| Certificaat | Evilginx gestart met `-developer`: het maakt een eigen CA aan, die we op de victim vertrouwen |

**Het traject met DuckDNS en Let's Encrypt was niet nodig.** Evilginx 3.3.0 gebruikt geen handmatig geplaatst Let's Encrypt-certificaat. Het werk met certbot en DNS-01 uit onze eerste documentatie was verloren moeite.

De instellingen in de tenant staan in [Tenant en policies]({{ '/lab/tenant-en-policies/' | relative_url }}), de problemen onderweg in [Valkuilen]({{ '/lab/valkuilen/' | relative_url }}).

## De aanvalsketen

1. Een lure aanmaken en de URL opvragen: `lures get-url <id>`.
2. De victim opent de volledige lure-URL in een vers incognitovenster.
3. De victim meldt aan en doet de MFA-stap. De console van Evilginx meldt `all authorization tokens intercepted!`.
4. Het blok met de sessiecookies kopiëren uit `sessions <id>`.
5. De cookies importeren in een schone browser op `login.microsoftonline.com`. De aanvaller is aangemeld zonder wachtwoord en zonder MFA.

De volledige uitvoering met alle commando's staat in [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}).

## Resultaten

| MFA-methode | Account | Resultaat van de AiTM-aanval | Status |
|---|---|---|---|
| SMS | `12-leerling-01` | **Omzeild**: sessiecookie buitgemaakt en hergebruikt | Getest |
| Authenticator-push | `12-leerling-02` | **Omzeild**: sessiecookie buitgemaakt en hergebruikt | Getest |
| Passkey (FIDO2) | `12-leerling-03` | **Bestand**: de aanmelding faalt op de WebAuthn-stap | Getest |
| CBA (certificaat) | Tenant-breed | **Bestand**: de flow breekt op `certauth` | Getest |
| Phishing-resistente MFA afgedwongen met Conditional Access | `12-leerling-02`, met SMS en push als zwakke methoden | **Geblokkeerd**: de zwakke methoden worden niet aangeboden, geen bruikbare sessie | Getest |
| Software-OTP, hardware-OTP | — | Niet getest. Het zijn codes die de gebruiker intikt, zoals bij SMS; we verwachten hetzelfde resultaat | Analyse |

- **SMS is omzeild.** De cookie wordt gestolen ná de authenticatie. Welke code de gebruiker intikte, doet er dan niet meer toe.
- **Push is omzeild.** De gebruiker keurt een echte aanmelding goed die via de proxy loopt (figuren A.4 en A.5). Goedkeuren helpt niet: de sessiecookie is een bearer-cookie en wordt gestolen.
- **De passkey hield stand.** De WebAuthn-assertion is gebonden aan de echte origin. Het domein van de proxy komt daar niet mee overeen, dus er komt geen geldige aanmelding. Dat bevestigt de tests van Pad C ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }})).
- **CBA hield stand.** Het clientcertificaat wordt in een mTLS-verbinding aangeboden, en die kan de proxy niet doorgeven. De flow loopt via `certauth.login.microsoftonline.com` en breekt daar.

- **Met afgedwongen phishing-resistente MFA is de aanval geblokkeerd.** Op een testaccount dat ook SMS en push had, stond een Conditional Access-policy met Grant: Require authentication strength "Phishing-resistant MFA". Microsoft bood de zwakke methoden niet eens aan: alleen passkey, wachtwoord en certificaat. De passkey-stap kwam via de proxy niet tot een einde, en er is geen bruikbare sessie onderschept. Daarmee is de terugval op SMS of push, de enige weg waarlangs AiTM naast een passkey slaagt, gesloten.

**"Captured" betekent niet "bruikbaar".** Evilginx meldde ook bij die laatste poging dat er tokens buitgemaakt waren. Die sessie was onbruikbaar, omdat de authenticatie nooit voltooid is. De gebruikte phishlet grijpt alle cookies via een reguliere expressie; de melding in de console is dus geen bewijs van een geldige sessie. Het bewijs is de cookie-replay in een schone browser.

**Het verhaal rond `certauth`.** De tenant dwong voor iedereen certificaat-eerst af. Daardoor liep elke aanmelding via `certauth`, en kwam de proxy niet eens tot bij de zwakke methoden. Om SMS en push te kunnen testen, hebben we de testaccounts via een security-groep uit de CBA-eis gehaald. Dat is zelf een bevinding: een tenant die CBA afdwingt, is niet met deze proxy aan te vallen.

**SmartScreen blokkeerde het domein.** Na herhaald gebruik markeerde Edge het phishingdomein en toonde het "Web Page Blocked". Dat is een verdedigingslaag die losstaat van de MFA-methode. Op de lab-VM hebben we SmartScreen uitgezet om verder te testen.

## Twee assen

De uitkomst van een AiTM-aanval hangt af van twee dingen:

- **De sterkte van de methode.** Een passkey en CBA houden de proxy tegen; SMS en push niet.
- **De verdedigingslaag eromheen.** Conditional Access, Token Protection en de reputatiecontrole van de browser (SmartScreen) kunnen de aanval ook stoppen, los van de methode. Getest: een authentication strength "phishing-resistant MFA" blokkeerde de aanval op een account met zwakke methoden, en SmartScreen blokkeerde het domein.

De tabel staat in de [scorekaart]({{ '/resultaten/scorekaart/' | relative_url }}), de aanbevelingen in [Verdediging]({{ '/verdediging/' | relative_url }}).

## Aandachtspunten

- Phishlets voor Entra breken regelmatig door wijzigingen aan de aanmeldpagina. Verifieer vóór elke opname.
- Stel de proxy niet publiek bloot.

## Bewijs

De video's staan op de pagina [Demo's]({{ '/demos/' | relative_url }}).

![Figuur A.1 — Beveiligingsgegevens van 12-leerling-01: telefoon (SMS) en wachtwoord]({{ '/assets/img/pada-01-securityinfo-leerling-01.png' | relative_url }})

*Figuur A.1 — Beveiligingsgegevens van `12-leerling-01`: telefoon (SMS) en wachtwoord. Het telefoonnummer is onleesbaar gemaakt.*

![Figuur A.2 — Beveiligingsgegevens van 12-leerling-02: Microsoft Authenticator met push]({{ '/assets/img/pada-02-securityinfo-leerling-02.png' | relative_url }})

*Figuur A.2 — Beveiligingsgegevens van `12-leerling-02`: Microsoft Authenticator met push*

![Figuur A.3 — De sms-codes van Microsoft op de telefoon van het slachtoffer]({{ '/assets/img/pada-03-sms-codes.jpg' | relative_url }}){: width="300" }

*Figuur A.3 — De sms-codes van Microsoft op de telefoon van het slachtoffer*

![Figuur A.4 — De pushmelding van Authenticator]({{ '/assets/img/pada-04-push-melding.jpg' | relative_url }}){: width="300" }

*Figuur A.4 — De pushmelding van Authenticator*

![Figuur A.5 — Number matching in Authenticator: de aanmelding via de proxy ziet er voor de gebruiker echt uit]({{ '/assets/img/pada-05-push-number-matching.jpg' | relative_url }}){: width="300" }

*Figuur A.5 — Number matching in Authenticator voor `12-leerling-02`: de aanmelding via de proxy ziet er voor de gebruiker echt uit*

Theorie per methode: [MFA-methoden]({{ '/theorie/mfa-methoden/' | relative_url }}).
