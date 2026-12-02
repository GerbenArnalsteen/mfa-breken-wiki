---
title: "PB-16 Passkey in Authenticator: proximity en domain binding"
nav_order: 16
parent: "Playbooks"
---

# PB-16 Passkey in Authenticator: proximity en domain binding

| | |
|---|---|
| **Pad** | C (D3 samen met Pad A) |
| **Doel** | Nagaan of de Bluetooth-nabijheidscheck van de hybrid-flow wordt afgedwongen, en of de passkey alleen voor het echte domein werkt |
| **Tooling** | Microsoft Authenticator op iPhone, Windows 11-laptop met browser, webauthn.io, Evilginx3 (Pad A) |
| **Waar** | Fysieke toestellen: laptop en smartphone |
| **Status** | Getest — 25 en 26/11/2026 |
| **Bevindingen** | B-AUTH-01 tot B-AUTH-14, B-D3-1 tot B-D3-3, B-TEN-01 (zie [Pad C]({{ '/paden/pad-c/' | relative_url }}#bevindingen)) |

Bij een aanmelding op de laptop met de passkey op de telefoon loopt alles via de hybrid-flow (CTAP 2.2, vroeger "caBLE"): een QR-code, een nabijheidscheck over Bluetooth Low Energy en een versleutelde tunnel via het internet.

## Startcondities

| Onderdeel | Waarde |
|---|---|
| Tenant | `aplab.be`, de gedeelde studententenant: 67 actieve Conditional Access-policies en passkey-profielen van meerdere groepen. Er is niets van anderen aangepast |
| Testaccount | `06-testuser@aplab.be`, lid van `06-auth-test` (assigned), All Users en een dynamische groep |
| Passkey-policy | `06-auth-test` → Default passkey profile: attestation uit, device-bound en synced toegelaten, geen key restrictions. All users heeft een eigen profiel |
| Conditional Access | What If (Exchange Online, Windows, browser): 0 policies van toepassing (figuur 16.6). Per-user MFA: status "Unknown", dus niet ingesteld (figuur 16.7) |
| Methoden op het account | Vooraf: wachtwoord, SMS (standaard) en een YubiKey-passkey (figuur 16.1). Na de registraties ook: push (2 toestellen), phone sign-in (iPhone) en de Authenticator-passkey (iOS) |
| Testtoestel 1 | Samsung Galaxy S20 FE (SM-G780G), One UI 5.1, Android 13 — passkey niet mogelijk (zie Registratie) |
| Testtoestel 2 | iPhone 15, iOS 27.2, Authenticator ingesteld als passkey-provider |
| Client | Windows 11-laptop, privévenster, `outlook.office.com`, YubiKey uitgetrokken |

## Registratie

1. Het account toevoegen in Microsoft Authenticator.
2. In de app "Passkey maken" kiezen.
3. In Entra controleren dat de methode verschijnt als "Wachtwoordsleutel (Apparaatgebonden) – MS Authenticator iOS", AAGUID `90a3ccdf-635c-4729-a248-9b709135078f`.

Wat daarbij opviel:

- **Android 13 kan geen Authenticator-passkey bewaren.** Externe passkey-providers bestaan pas vanaf Android 14 (iOS: vanaf 17). Het Samsung-testtoestel toont alleen Google en Samsung Pass en krijgt geen Android 14 meer. De gebruiker valt daardoor terug op push, en push is phishbaar (B-AUTH-04).
- **Het account toevoegen registreert automatisch push-MFA** en zet de standaardmethode om van SMS naar push. Elk extra toestel is een extra phishbaar kanaal (B-AUTH-03, B-AUTH-07).
- **De methoden zijn makkelijk te verwarren.** De eerste poging op de iPhone registreerde phone sign-in ("Aanmelding zonder wachtwoord") in plaats van een passkey. Die is wachtwoordloos, maar niet aan het domein gebonden (B-AUTH-06).
- **Registratie in de app vraagt geen Bluetooth** (B-AUTH-08).
- **De app vroeg om het toestel te registreren voor phone sign-in.** Dat is niet nodig voor een passkey en is bewust overgeslagen, om de methoden gescheiden te houden (B-AUTH-05).

**Incident tijdens de tests (B-TEN-01).** Op 25/11 stond de YubiKey-passkey van het testaccount, geregistreerd op 21/10 en die dag nog gebruikt, plots onder "Non-usable – Disabled by policy" (figuur 16.13). De eigen groep had niets gewijzigd. De oorzaak bleek op 26/11: een andere student had het passkey-profiel van de doelgroep All users aangepast. Omdat het testaccount ook in All users zit, werd de passkey geblokkeerd, ondanks het Default passkey profile via `06-auth-test`. De docent draaide de wijziging terug en de passkey werkte weer. Dat weerlegt de werkhypothese dat voldoen aan één profiel volstaat: een strenger profiel op een andere doelgroep kan toch blokkeren. Voor de beveiliging betekent het dat een wijziging door een beheerder gebruikers ongemerkt kan terugzetten naar zwakkere methoden, hier SMS en push.

## Uitvoering en resultaat: proximity (26/11/2026)

De laptop toont een QR-code en zendt tegelijk een versleutelde BLE-advertentie uit. De telefoon moet die advertentie opvangen om de tunnel op te zetten.

| Test | Opzet | Resultaat | Bewijs |
|---|---|---|---|
| A — normaal | iPhone naast de laptop, Bluetooth aan, QR-code gescand met de camera | **Geslaagd** | `AuthTestA_normaal.mp4` |
| B — Bluetooth uit | Zoals A, met Bluetooth op de laptop uit | **Geblokkeerd**: Windows toont "Bluetooth is uitgeschakeld" en geen QR-code | Figuur 16.16, `AuthTestB_bluetooth_uit.mp4` |
| C1 — 15 m | QR-code gefotografeerd en via Discord doorgestuurd; iPhone op ongeveer 15 m, achter 2 muren | **Geslaagd**: nog binnen BLE-bereik | `AuthTestC_afstand_15m.mp4` |
| C2 — 30 tot 40 m | Zoals C1, op ongeveer 30 tot 40 m; iPhone op 4G, laptop op wifi | **Mislukt**: de iPhone blijft hangen, na ongeveer 1 minuut geannuleerd, geen aanmelding | `AuthTestC_afstand_30m.mp4`, `AuthTestC_afstand_30mGSM.mp4` |

**Conclusie.** De proximity check wordt afgedwongen: een QR-code die naar iemand buiten Bluetooth-bereik wordt gestuurd, volstaat niet. "Nabijheid" betekent hier wel BLE-bereik en geen vaste afstand. Er is geen afstandsdrempel; 15 meter door twee muren volstond nog.

Twee kanttekeningen bij deze tests:

- **Test B toont een controle van de client.** Windows weigert al vóór er een QR-code is. Het eigenlijke mechanisme zit in het protocol: zonder de BLE-advertentie kan de telefoon de tunnel niet opzetten, ook niet met een aangepaste client. Dat deel toetsen de tests C1 en C2.
- **Tussen C1 en C2 zijn twee dingen veranderd:** de afstand, en het netwerk van de iPhone (wifi naar 4G). De controleproef op 15 m met de iPhone op 4G is bewust niet uitgevoerd. Dat het netwerk geen rol speelt, steunt dus op de werking van het protocol en is niet apart gemeten.

## Uitvoering en resultaat: domain binding

| Test | Opzet | Resultaat | Bewijs |
|---|---|---|---|
| D1 — waaraan is de passkey gebonden? | Passkey-details in Authenticator en het aanmeldvenster van Windows bekijken | Website = `login.microsoft.com`, "doesn't sync with other devices". Windows toont bij het aanmelden "wachtwoordcode voor login.microsoft.com" | Figuren 16.17 en 16.16 |
| D2 — ander domein | Aanmelden op webauthn.io | Met gebruikersnaam weigert de server ("no registered credentials"). Zonder gebruikersnaam gaat de vraag naar de authenticator: de iPhone scant de QR-code via BLE, maar **biedt de passkey niet aan** | Figuur 16.18, `AuthTestD2_ander_domein.mp4` |
| D3 — echte AiTM-proxy | Aanmelden via de Evilginx-proxy van Pad A | **Passkey-account geblokkeerd**: Microsoft forceert via de proxy de passkey-flow, die faalt op het verkeerde domein. De pagina loopt vast, er is geen aanmelding | Video en replay bij Pad A |

**D3, de tegenproef.** Op accounts zonder passkey (`12-leerling-01` en `12-leerling-02`) slaagde de aanval via dezelfde proxy wel: SMS en push leidden tot een buitgemaakte, herbruikbare sessiecookie.

**Conclusie.** De passkey is gebonden aan de Relying Party ID `login.microsoft.com`. Op een ander domein biedt de iPhone de passkey niet aan, ook niet als de vraag via de hybrid-flow rechtstreeks bij de authenticator terechtkomt. Een phishingproxy kan dit credential dus niet gebruiken. Het gedrag is gelijk aan dat van de YubiKey ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }})), maar nu aangetoond in een echte browser- en telefoonflow. De passkey is bovendien device-bound: ze synchroniseert niet via iCloud en verlaat het toestel niet.

## Waarom

Zonder BLE-ontvangst komt er geen tunnel, ook niet als de telefoon de QR-code heeft: de QR-code bevat sleutelmateriaal en het adres van de tunnel, maar de telefoon moet daarnaast de advertentie van de laptop opvangen. De netwerkverbinding (wifi of 4G) speelt daarbij geen rol. Dat laatste volgt uit de werking van het protocol en is niet apart getest.

De lus bij D3 heeft twee oorzaken: Microsoft forceert de passkey ("passwordless preferred"), en de phishlet van Evilginx handelt de mislukte FIDO2-challenge niet netjes af. Het waarneembare resultaat staat los daarvan vast: geen geldige aanmelding via de proxy voor het passkey-account.

## Relaying via BLE

| Scenario | Lukt het? | Waarom |
|---|---|---|
| AiTM-proxy (Evilginx) | **Nee** (aangetoond, D3) | Domain binding: de passkey bestaat alleen voor `login.microsoft.com`. Via de proxy loopt de aanmelding vast |
| QR-code doorsturen naar een aanvaller ver weg (zoals geclaimd bij PoisonSeed) | **Nee** (aangetoond, C2) | Geen BLE-ontvangst, dus geen tunnel |
| Aanvaller in hetzelfde gebouw | **Ja** (aangetoond, C1) | Binnen BLE-bereik volstaat: 15 m en 2 muren. Geen afstandsdrempel |
| Aanvaller ver weg met een BLE-relay bij het slachtoffer | Theoretisch | Een toestel bij de laptop dat de BLE-advertentie doorgeeft. Vereist hardware ter plaatse. Niet getest: de opdrachtgever bevestigde op 26/11 dat de analyse volstaat |
| Downgrade naar push of SMS | **Ja** (aangetoond, D3) | Geen Conditional Access met "phishing-resistant MFA", dus push en SMS blijven geldige methoden (B-AUTH-01, B-AUTH-02) |
| Policywijziging door een andere beheerder | **Ja** (vastgesteld) | Een gewijzigd passkey-profiel op All users maakte bestaande passkeys onbruikbaar en zette het account terug op push en SMS (B-TEN-01) |

## Wat niet lukte

- Een passkey registreren op Android 13: niet mogelijk.
- De eerste registratie op de iPhone leverde phone sign-in op in plaats van een passkey.
- Een BLE-relay is niet getest. De opdrachtgever bevestigde op 26/11/2026 dat de huidige analyse volstaat en dat er geen BLE-hardware nodig is.
- Nog niet verklaard: het wachtwoord van het testaccount werd ongeveer 28 minuten vóór de screenshot van figuur 16.12 gewijzigd, en het is niet bekend door wie. Het auditlog is niet nagekeken.

## Bewijs

De screenshots dateren van 25 en 26/11/2026. De video's van de tests A, B, C1, C2 en D2 staan op de pagina [Demo's]({{ '/demos/' | relative_url }}); de video en de cookie-replay van D3 zijn van Pad A.

**Tenant en account vóór de test.**

![Figuur 16.1 — Beveiligingsgegevens van het testaccount vóór de test: SMS, wachtwoord en de YubiKey-passkey]({{ '/assets/img/pb16-01-securityinfo-06-testuser.png' | relative_url }})

*Figuur 16.1 — Beveiligingsgegevens van het testaccount vóór de test: SMS, wachtwoord en de YubiKey-passkey*

![Figuur 16.2 — Passkey-instellingen: de groep 06-auth-test is gekoppeld aan het Default passkey profile]({{ '/assets/img/pb16-02-passkey-groep-naar-profiel.png' | relative_url }})

*Figuur 16.2 — Passkey-instellingen: de groep `06-auth-test` is gekoppeld aan het Default passkey profile*

![Figuur 16.3 — Passkey-profielen: het Default-profiel laat device-bound en synced toe, zonder attestation of key restrictions]({{ '/assets/img/pb16-03-passkey-profielen-tabel.png' | relative_url }})

*Figuur 16.3 — Passkey-profielen: het Default-profiel laat device-bound en synced toe, zonder attestation of key restrictions*

![Figuur 16.4 — De groep 06-auth-test met het testaccount als enige lid]({{ '/assets/img/pb16-04-groep-06-auth-test-members.png' | relative_url }})

*Figuur 16.4 — De groep `06-auth-test` met het testaccount als enige lid*

![Figuur 16.5 — Conditional Access in de gedeelde tenant: 67 actieve policies]({{ '/assets/img/pb16-05-conditional-access-overview.png' | relative_url }})

*Figuur 16.5 — Conditional Access in de gedeelde tenant: 67 actieve policies*

![Figuur 16.6 — What If voor het testaccount: 0 policies van toepassing]({{ '/assets/img/pb16-06-whatif-geen-ca-policies.png' | relative_url }})

*Figuur 16.6 — What If voor het testaccount: 0 policies van toepassing*

![Figuur 16.7 — Per-user MFA: status Unknown, niet ingesteld]({{ '/assets/img/pb16-07-per-user-mfa-status.png' | relative_url }})

*Figuur 16.7 — Per-user MFA: status Unknown, niet ingesteld*

![Figuur 16.8 — Groepslidmaatschappen van het testaccount]({{ '/assets/img/pb16-08-groepen-06-testuser.png' | relative_url }})

*Figuur 16.8 — Groepslidmaatschappen van het testaccount*

**Registratie.**

![Figuur 16.9 — Na het toevoegen van het account in Authenticator: push is erbij gekomen en is de standaardmethode (B-AUTH-03)]({{ '/assets/img/pb16-09-securityinfo-na-authenticator-push.png' | relative_url }})

*Figuur 16.9 — Na het toevoegen van het account in Authenticator: push is erbij gekomen en is de standaardmethode (B-AUTH-03)*

![Figuur 16.10 — Het Samsung-testtoestel: One UI 5.1, Android 13]({{ '/assets/img/pb16-10-android13-softwaregegevens.webp' | relative_url }})

*Figuur 16.10 — Het Samsung-testtoestel: One UI 5.1, Android 13*

![Figuur 16.11 — Android 13: alleen Google en Samsung Pass, geen extra passkey-providers (B-AUTH-04)]({{ '/assets/img/pb16-11-android13-geen-passkey-providers.webp' | relative_url }})

*Figuur 16.11 — Android 13: alleen Google en Samsung Pass, geen extra passkey-providers (B-AUTH-04)*

![Figuur 16.12 — Eerste poging op de iPhone: phone sign-in geregistreerd in plaats van een passkey, en een tweede push-registratie (B-AUTH-06, B-AUTH-07)]({{ '/assets/img/pb16-12-securityinfo-phone-signin-ipv-passkey.png' | relative_url }})

*Figuur 16.12 — Eerste poging op de iPhone: phone sign-in geregistreerd in plaats van een passkey, en een tweede push-registratie (B-AUTH-06, B-AUTH-07)*

![Figuur 16.13 — De YubiKey-passkey staat onder Non-usable, "Disabled by policy" (B-TEN-01)]({{ '/assets/img/pb16-13-passkey-disabled-by-policy.png' | relative_url }})

*Figuur 16.13 — De YubiKey-passkey staat onder Non-usable, "Disabled by policy" (B-TEN-01)*

![Figuur 16.14 — De Authenticator-passkey is geregistreerd: apparaatgebonden, met de AAGUID van Authenticator voor iOS (B-AUTH-08)]({{ '/assets/img/pb16-14-passkey-authenticator-ios-aaguid.png' | relative_url }})

*Figuur 16.14 — De Authenticator-passkey is geregistreerd: apparaatgebonden, met de AAGUID van Authenticator voor iOS (B-AUTH-08)*

![Figuur 16.15 — iPhone: Authenticator staat aan als passkey-provider]({{ '/assets/img/pb16-15-ios-authenticator-passkey-provider.webp' | relative_url }})

*Figuur 16.15 — iPhone: Authenticator staat aan als passkey-provider*

**Proximity en domain binding.**

![Figuur 16.16 — Test B: "Bluetooth is uitgeschakeld", geen QR-code; het venster noemt login.microsoft.com (B-AUTH-10)]({{ '/assets/img/pb16-16-testb-bluetooth-uit-geblokkeerd.png' | relative_url }})

*Figuur 16.16 — Test B: "Bluetooth is uitgeschakeld", geen QR-code; het venster noemt `login.microsoft.com` (B-AUTH-10)*

![Figuur 16.17 — Test D1: de passkey is gebonden aan login.microsoft.com en synchroniseert niet (B-AUTH-13)]({{ '/assets/img/pb16-17-d1-passkey-details-login-microsoft-com.webp' | relative_url }})

*Figuur 16.17 — Test D1: de passkey is gebonden aan `login.microsoft.com` en synchroniseert niet (B-AUTH-13)*

![Figuur 16.18 — Test D2, poging met gebruikersnaam: webauthn.io kent geen credentials voor dit account (B-AUTH-14)]({{ '/assets/img/pb16-18-d2-webauthn-io-no-credentials.png' | relative_url }})

*Figuur 16.18 — Test D2, poging met gebruikersnaam: webauthn.io kent geen credentials voor dit account (B-AUTH-14)*
