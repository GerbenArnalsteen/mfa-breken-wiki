---
title: "Verdediging"
nav_order: 7
---

# Verdediging

| Verdediging | Wat ze doet | Getest? |
|---|---|---|
| TPM-binding van sleutels | Privésleutels zijn niet exporteerbaar | Ja (sectie 5.4.1) |
| Defender, Tamper Protection, Intune | Verwijderen aanvalstooling en vergrendelen instellingen | Ja (sectie 5.4.1) |
| Token Protection (Conditional Access) | Vereist dat het token aan een toestel gebonden is | Ja (sectie 8.2) |
| Onbekende platformen blokkeren | Sluit de omzeiling van platformgebonden policies | Ja (sectie 8.3) |
| MFA bij toestelregistratie | Voorkomt registratie met alleen een wachtwoord | Ja (sectie 8.4) |
| Continuous Access Evaluation | Laat een dienst een token weigeren zodra de sessies zijn ingetrokken | Ja ([PB-19]({{ '/playbooks/pb-19-continuous-access-evaluation/' | relative_url }})): werkt voor CAE-tokens, niet voor gewone tokens |
| Phishing-resistente MFA (passkey, CBA) | Houdt een AiTM-proxy tegen: geen bruikbare aanmelding | Ja (Pad A en Pad C) |
| Phishing-resistente MFA afdwingen met een authentication strength | Neemt de terugval op SMS of push weg | Ja ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})): aanval geblokkeerd |
| Reputatiecontrole van de browser (SmartScreen) | Blokkeert het phishingdomein vóór de aanmelding | Waargenomen (Pad A) |
| Compliant device vereisen | Laat alleen beheerde toestellen toe | Niet getest; analyse |
| Gebruikerstoestemming uitschakelen (admin-consent vereist) | Een gebruiker kan niet zelf een applicatie toestemming geven; stopt consent phishing | Vastgesteld in de tenant (sectie 4.4); de aanval zelf is niet getest |
| Validatie van het ID-token in de applicatie | Weigert vervalste, verlopen en hergebruikte tokens | Ja (sectie 4.4) |

De uitvoering per verdediging staat in de playbooks: [PB-05 Token Protection]({{ '/playbooks/pb-05-token-protection/' | relative_url }}), [PB-06 Onbekende platformen blokkeren]({{ '/playbooks/pb-06-platform-policy/' | relative_url }}), [PB-07 MFA bij toestelregistratie]({{ '/playbooks/pb-07-mfa-bij-registratie/' | relative_url }}) en [PB-19 Continuous Access Evaluation]({{ '/playbooks/pb-19-continuous-access-evaluation/' | relative_url }}).

## 8.5 Wat stopt welke aanval?

| Aanval | Zonder verdediging | Token Protection | + onbekende platformen blokkeren | + MFA bij registratie |
|---|---|---|---|---|
| Token ophalen met alleen een wachtwoord | Geslaagd | Geblokkeerd als Windows; omzeilbaar | Geblokkeerd | Geblokkeerd |
| Refresh-token replay | Geslaagd | Geblokkeerd als Windows; omzeilbaar | Geblokkeerd | Geblokkeerd |
| Toestel registreren en PRT aanvragen | Geslaagd | Niet geblokkeerd | Niet geblokkeerd | **Geblokkeerd** (behalve met een oud token) |
| PRT van aanvallerstoestel gebruiken | Geslaagd | Niet geblokkeerd | Niet geblokkeerd | N.v.t.: toestel bestaat niet |
| BrowserCore op de victim | Geslaagd | **Geblokkeerd** | Geblokkeerd | N.v.t. |
| PRT-sleutels exporteren | Geblokkeerd door TPM | — | — | — |

Alle cellen in deze tabel zijn getest. Geen enkele verdediging stopt alles; pas de combinatie sluit de keten.

## 8.6 Verdedigingen per MFA-methode

De opdracht vraagt per MFA-methode welke aanvallen de verdedigingen blokkeren. De tokenaanvallen uit dit hoofdstuk staan los van de gebruikte MFA-methode: ze beginnen bij een wachtwoord of bij een bestaande sessie. De tabel combineert onze geteste resultaten met de analyse voor de AiTM-aanval.

| MFA-methode | AiTM bij de aanmelding | Sessie of token na de aanmelding | Wat blokkeert | Status |
|---|---|---|---|---|
| SMS, push | Slaagt: sessiecookie buitgemaakt en hergebruikt | Te stelen via de proxy | Phishing-resistente MFA afdwingen; Token Protection voor ondersteunde apps | **Getest** (Pad A) |
| Software-OTP, hardware-OTP | Slaagt (verwacht, zoals SMS) | Te stelen via de proxy | Zoals hierboven | Analyse |
| Passwordless phone sign-in | Slaagt | Te stelen via de proxy | Zoals hierboven | Aan te vullen |
| WHFB | Mislukt (verwacht): geen deelbaar geheim. Via de proxy niet getest | Bruikbaar token via BrowserCore | Token Protection blokkeert BrowserCore | Tokendeel **Getest** (Pad B); AiTM: Analyse, gepland in [PB-20]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}) |
| Passkey in Authenticator, hardware dongle | Mislukt door domain binding; slaagt wel via een terugval op SMS of push als die toegelaten is | Browsersessie blijft ongebonden | Phishing-resistente MFA afdwingen sluit de terugval (getest); Token Protection dekt browsersessies niet | **Getest** (Pad A en Pad C) |
| CBA | Mislukt: de flow breekt op `certauth`, het clientcertificaat kan niet door de proxy | Vervalst certificaat telt als MFA | PKI-hardening (sectie 4.1) | **Getest** (Pad A voor AiTM, Pad D voor ESC1) |

Voor de passkeys staat de verdediging per aanval uitgewerkt bij [Pad C]({{ '/paden/pad-c/' | relative_url }}#verdediging-per-aanval).

Eén beperking geldt voor alle methoden: Token Protection zoals wij het testten, dekt desktop- en mobiele apps op Windows voor een beperkt aantal resources. Een sessiecookie die een proxy uit een browser steelt, valt daarbuiten.

## 8.7 Verdediging tegen AiTM

Uit de tests van [Pad A]({{ '/paden/pad-a/' | relative_url }}) ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})) volgen drie aanbevelingen.

- **Phishing-resistente MFA verslaat AiTM principieel.** De passkey en CBA hielden in de test stand: de passkey is cryptografisch aan de origin gebonden, en het clientcertificaat van CBA zit in een mTLS-verbinding die niet te proxyen is. De privésleutel verlaat de authenticator niet. Geen aanpassing aan de phishlet omzeilt dat. Voor WHFB geldt hetzelfde principe; dat is via de proxy niet getest (Analyse).
- **Dwing phishing-resistente MFA af én verwijder de zwakke terugval.** AiTM breekt een passkey niet. De aanval kan alleen slagen via een zwakkere methode die nog toegelaten is (MFA-downgrade). De maatregel is dus tweeledig: phishing-resistent verplichten, en SMS en push weghalen. Dit is getest: met een Conditional Access-policy met de authentication strength "Phishing-resistant MFA" op een account dat ook SMS en push had, bood Microsoft alleen nog passkey, wachtwoord en certificaat aan. De passkey-stap kwam via de proxy niet tot een einde en er is geen bruikbare sessie onderschept. Evilginx meldde wel buitgemaakte tokens, maar die waren onbruikbaar omdat de authenticatie nooit voltooid is.
- **Leg extra lagen rond de aanmelding.** De reputatiecontrole van de browser hield het phishingdomein in onze test tegen vóór de aanmelding (SmartScreen, waargenomen). Conditional Access met sign-in frequency, trusted locations of device compliance kan het hergebruik van een gestolen cookie blokkeren (Analyse). Token Protection bindt tokens aan het toestel, maar dekte in onze tests geen browsersessies (8.6); tegen een gestolen sessiecookie is het dus niet aangetoond (Analyse).
