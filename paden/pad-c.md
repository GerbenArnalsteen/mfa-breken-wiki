---
title: "Pad C — Proximity bij passkeys"
nav_order: 3
parent: "De vier paden"
---

# Pad C — Proximity bij passkeys

| | |
|---|---|
| **Kernvraag** | Houdt de proximity-check stand, of is relaying mogelijk? En werkt een passkey alleen voor het echte domein? |
| **Dekt** | Passkey met hardware dongle (YubiKey), passkey in Microsoft Authenticator, WHFB als passkey |
| **Opstelling** | Fysieke toestellen op de host (geen VM): YubiKey 5 NFC, iPhone 15, Windows 11-laptop; python-fido2. Voor WHFB: de victim-VM van Pad B |
| **Status** | Getest — 25 en 26/11/2026; screenshots, scripts en uitvoer staan in de playbooks, video's op de pagina [Demo's]({{ '/demos/' | relative_url }}) |

## Wat dit pad onderzoekt

Passkeys binden de privésleutel aan het echte domein. Een proxy met een nagemaakte pagina krijgt geen geldige assertion. Dit pad onderzoekt per methode twee vragen:

- **Proximity check.** Kan de fysieke aanwezigheid van de sleutel of het toestel geveinsd of doorgestuurd worden?
- **Domain binding.** Weigert de passkey echt te tekenen voor een ander domein?

## Resultaat in één tabel

| Methode | Proximity | Domain binding | Playbook |
|---|---|---|---|
| YubiKey (USB) | **Afgedwongen**: zonder aanraking geen credential (`0x2D`). Bewijst aanwezigheid, geen afstand | **Houdt stand**: geweigerd onder het namaakdomein (`0x2E`), geslaagd onder het echte | [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) |
| Passkey in Authenticator (hybrid/BLE) | **Afgedwongen**, maar ruim: geslaagd op 15 m achter 2 muren, mislukt op 30 tot 40 m | **Houdt stand**: niet aangeboden op een ander domein; aanmelding via Evilginx loopt vast | [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) |
| WHFB (platform/TPM) | **Sterkst**: sleutel in de TPM, lokaal gebaar, niet verplaatsbaar | **Houdt stand**: niet aangeboden op een ander domein | [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) |

**Geen enkele passkey is gephisht.** Wat wel lukte, lag telkens naast de passkey: een aanvaller binnen Bluetooth-bereik, een terugval op SMS of push, of het token na de aanmelding.

## Stand van zaken

| Onderdeel | Status |
|---|---|
| CTAP2-analyse van de YubiKey (GetInfo, AAGUID, vlaggen) | Klaar |
| Proximity check YubiKey (User Presence) | Klaar (25/11) |
| Domain binding YubiKey (rpIdHash) | Klaar (25/11) |
| Relaying-analyse USB | Klaar (25/11), analyse; RDP-demo optioneel |
| Passkey in Authenticator: proximity, domain binding en Evilginx-test | Klaar (26/11) |
| WHFB als passkey: proximity en domain binding | Klaar (26/11), op de VM van Pad B |
| Quantumbestendigheid | Klaar (26/11), zie [Quantumbestendigheid]({{ '/theorie/quantum/' | relative_url }}) |
| Score per methode | Klaar; verwerkt in de gezamenlijke scorekaart (02/12) |
| Proximity-mechanismen uitgeschreven (USB, BLE, NFC) | Klaar (09/12) |
| Evilginx-demo met Pad A: video's en cookie-replay koppelen | Aan te vullen |
| Video's van Pad C gekoppeld op de pagina Demo's | Klaar (02/12) |
| Verdediging per aanval | Klaar (02/12) |
| Protocoltest OIDC: validatie van het ID-token | Klaar (02/12), zie [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) |

## Waarom geen VM

USB- en NFC-doorgifte naar een gast-VM werkt niet betrouwbaar voor FIDO2. De tests met de YubiKey en de smartphone draaien daarom op de host. Alleen WHFB is op een VM getest, omdat daarvoor een Entra-joined toestel met TPM nodig is.

## Methodologische waarschuwing

In 2025 claimde Expel een geslaagde relay in de PoisonSeed-campagne en trok die claim later in: de proximity-check had wel standgehouden. Een proxy kan een QR-code doorsturen zonder dat de Bluetooth-controle omzeild is.

Onze test is daarom zo opgezet dat dit onderscheid hard is: de QR-code is gefotografeerd en doorgestuurd, en de telefoon is bewust op afstand geplaatst. Op 15 m slaagde de aanmelding nog, op 30 tot 40 m niet meer (tests C1 en C2 in PB-16). Een doorgestuurde QR-code volstaat dus niet; Bluetooth-bereik is nodig.

## Relaying-analyse: USB-dongle

De opdracht vraagt of relaying mogelijk is bij een passkey op een hardware dongle. Kort: **de handtekening relayen naar een phishingdomein kan niet; het toestel zelf relayen kan wel, maar alleen met controle over de computer van het slachtoffer en met medewerking van het slachtoffer (aanraking en PIN).** Op dat punt is het geen phishing meer maar een gecompromitteerd toestel.

Een passkey-aanmelding heeft drie schakels: authenticator (YubiKey) ↔ client (browser en besturingssysteem) ↔ Relying Party (Entra ID). Vier mechanismen beschermen die keten:

| Mechanisme | Wat het afdwingt |
|---|---|
| User Presence (UP) | Er moet een mens bij het toestel zijn |
| User Verification (UV) | Die mens moet de PIN kennen |
| Domain binding | De handtekening geldt alleen voor de rpId die de client doorgeeft; de browser leidt die af uit de echte origin |
| Origin in `clientDataJSON` | De Relying Party controleert in de ondertekende clientdata of de origin klopt |

| Scenario | Hoe | Lukt het? | Wat houdt het tegen, of wat is nodig |
|---|---|---|---|
| A. AiTM-proxy (Evilginx) | Het slachtoffer meldt aan op het phishingdomein; de proxy stuurt alles door naar Entra | **Nee** (aangetoond) | De browser zet rpId = phishingdomein, de sleutel vindt geen credential (`0x2E`). Ook met een vervalste rpId zou de origin in `clientDataJSON` niet kloppen |
| B. USB-relay op afstand (USB-over-IP: usbip, VirtualHere) | Malware op de pc van het slachtoffer stuurt de sleutel door naar de machine van de aanvaller, die aanmeldt op het echte domein | **Ja, onder voorwaarden** (analyse) | Domain binding helpt hier niet: de client van de aanvaller zit op de echte origin. Nodig: code-uitvoering op het toestel, een aanraking van het slachtoffer op een moment dat die er een verwacht, en de PIN (keylogger) |
| C. Legitieme relay (WebAuthn-redirectie in RDP) | Windows stuurt WebAuthn-verzoeken van een RDP-sessie bewust door naar de lokale sleutel | **Ja, by design** (analyse) | Toont dat afstand op zich geen grens is bij USB-passkeys. De beveiliging rust op aanraking, PIN en binding, niet op nabijheid tot de browser |
| D. NFC-relay | Een verborgen lezer (Proxmark, Chameleon) vangt een "tap" op en stuurt die door | **Theoretisch** | NFC heeft geen knop: aanwezigheid in het veld telt als UP. De aanvaller moet binnen enkele centimeters komen en heeft de PIN nodig. Domain binding blijft gelden. Bekend van betaalkaarten, voor FIDO2 vrijwel niet gedocumenteerd |
| E. Downgrade | De proxy verbergt de passkey-optie en stuurt het slachtoffer naar SMS, OTP of push | **Ja, als een zwakkere methode actief is** (aangetoond in PB-16, D3) | Geen relay van de sleutel maar een omweg erlangs. Alleen te stoppen met een Conditional Access-authentication strength "phishing-resistant MFA" |
| F. Sessie of token na de aanmelding | Na een geldige aanmelding worden de sessiecookie, de PRT of het refresh-token gestolen | **Ja** ([Pad B]({{ '/paden/pad-b/' | relative_url }})) | De passkey beschermt de authenticatie, niet de sessie daarna. Tegenmaatregel: Token Protection en korte sessies |

**Conclusie.** Relaying is niet mogelijk in de vorm die MFA vandaag het vaakst breekt: een AiTM-proxy krijgt geen bruikbare handtekening. De proximity check (UP) bewijst aanwezigheid, niet afstand. Wie de computer van het slachtoffer controleert, kan de sleutel op afstand gebruiken, maar heeft per aanmelding een aanraking en de PIN nodig. Dat verschuift de aanval van phishing naar het compromitteren van het toestel, met een veel hogere drempel. De reële restrisico's liggen naast de sleutel: een downgrade naar een zwakkere methode, en diefstal van tokens na een geldige aanmelding.

**Optionele demo.** Scenario's B en C zijn zonder malware te tonen: met RDP aanmelden op een tweede Windows-machine en daar een WebAuthn-aanmelding uitvoeren terwijl de YubiKey in de lokale laptop zit. De sleutel knippert lokaal, de aanmelding slaagt op afstand. Dit is nog niet uitgevoerd.

De relaying-analyse voor Bluetooth staat in [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}#relaying-via-ble).

## Proximity per transport: USB, BLE en NFC

De drie transporten dwingen nabijheid elk op een eigen manier af. Dat verschil bepaalt hoeveel ruimte er is voor een relay. De echte verdediging tegen phishing is in alle gevallen de domain binding; het transport bepaalt alleen of, en van hoe ver, een aanvaller de operatie kan laten plaatsvinden.

| Transport | Hoe nabijheid wordt afgedwongen | Bereik | Relay-risico | In dit project |
|---|---|---|---|---|
| USB (YubiKey) | Een aanraking van de capacitieve knop (User Presence): iemand moet bij het toestel staan | Aan de poort; binair (aangeraakt of niet), geen afstandsmeting | USB-over-IP kan, maar vereist een gecompromitteerd toestel en een aanraking en PIN van het slachtoffer. Geen onbemande relay | Getest ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }})); relaying geanalyseerd |
| BLE, hybrid-flow (passkey in Authenticator) | Een QR-code voor de sleuteluitwisseling, en een versleutelde BLE-advertentie die de telefoon moet opvangen om de tunnel op te zetten | BLE-bereik: tientallen meters, door muren heen; geen afstandsdrempel | Het grootste oppervlak. Een doorgestuurde QR-code volstaat niet, maar een aanvaller binnen BLE-bereik, of met een BLE-relay bij het slachtoffer, voldoet | Getest ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}), tests A, B, C1 en C2) |
| NFC (YubiKey 5 NFC tegen een lezer) | Aanwezigheid in het NFC-veld, dat maar enkele centimeters reikt | Enkele centimeters | Het kleinste venster. Een relay met een Proxmark of Chameleon is theoretisch mogelijk, maar de aanvaller moet tot op enkele centimeters van het slachtoffer komen. Domain binding blijft gelden | Analyse; niet getest. De opdrachtgever bevestigde op 26/11 dat BLE- en NFC-hardware niet nodig is |
| Platform (WHFB) | Geen transport: de sleutel zit in de TPM van het toestel en verlaat die niet; ontgrendelen met een lokaal Hello-gebaar | Alleen op dit toestel | Het sterkst: de sleutel is niet verplaatsbaar, dus relayen op afstand kan per constructie niet | Getest ([PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }})) |

**Samengevat.** USB-nabijheid is een knopdruk zonder begrip van afstand. BLE vervangt afstand door bereik en heeft daardoor het grootste relay-oppervlak. NFC heeft het kleinste venster, maar vraagt nabijheid tot op centimeters. Het platform kent geen transport en is niet te relayen. De sterkte van de proximity loopt dus op van BLE (ruim) over USB (aanraking) naar platform met TPM (lokaal, niet verplaatsbaar).

## De drie methoden vergeleken

| Criterium | YubiKey 5 NFC (USB/NFC) | Authenticator-passkey (hybrid/BLE) | WHFB (platform/TPM) |
|---|---|---|---|
| Domain binding | Sterk, aangetoond | Sterk, aangetoond | Sterk, aangetoond |
| Proximity en relay | Aanraking op het toestel; relay alleen na compromittering van de computer; geen afstandsmeting | BLE-bereik (tientallen meters, geen drempel); een aanvaller in het gebouw volstaat | Sterkst: sleutel in de TPM, lokaal gebaar, niet verplaatsbaar |
| Device-bound | Ja (hardware) | Ja (in Authenticator, geen sync) | Ja (TPM) |
| Tokenrisico na de aanmelding | Niet gedekt: de passkey beveiligt de authenticatie, niet de sessie daarna | Niet gedekt | Niet gedekt: de PRT blijft bruikbaar via BrowserCore |
| Inzetbaarheid | Elke pc met USB | Vereist Android 14+ of iOS 17+ | Vereist een beheerd of joined toestel met TPM |
| Bijkomend risico | Oudere firmware (CTAP 2.0), niet te updaten; geen extra phishbare methode | De app voegt automatisch een phishbare push-methode toe | Gebonden aan één toestel; een gecompromitteerd toestel is niet beschermd |
| Quantum | Minpunt: asymmetrische handtekening, kwetsbaar voor Shor | Minpunt | Minpunt |

## Verdediging per aanval

Per aanval de tegenmaatregel en of die de aanval blokkeert. "Gedeeltelijk" betekent dat de maatregel de drempel verhoogt of de schade beperkt, zonder de aanval uit te sluiten. De passkey beschermt de authenticatie; verschillende restrisico's liggen na de aanmelding of bij de organisatie.

| Aanval | Tegenmaatregel | Blokkeert? | Status |
|---|---|---|---|
| AiTM of phishing tegen de passkey | Domain binding, ingebouwd in FIDO2/WebAuthn | **Ja** | Getest: `0x2E` ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }})) en de aanmelding via Evilginx loopt vast ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }})) |
| Downgrade naar SMS of push | Conditional Access-authentication strength "phishing-resistant MFA" | **Ja**: de zwakke methoden vallen weg als alternatief | Analyse; de downgrade zelf is getest, de policy niet |
| Een niet-vertrouwde authenticator registreren | Passkey-policy met key restrictions (lijst van toegelaten AAGUID's) en attestation | Grotendeels: alleen goedgekeurde modellen | Analyse; in de geteste tenant stonden beide uit |
| USB-relay op afstand (USB-over-IP) | User Presence (aanraking) en een device-bound sleutel; de aanval vereist een gecompromitteerd toestel en de PIN | Gedeeltelijk: geen onbemande aanval meer | Analyse; aanraking getest |
| BLE-relay tegen de Authenticator-passkey | Proximity (BLE-bereik), aangevuld met device compliance of Conditional Access | Gedeeltelijk: binnen BLE-bereik blijft het risico, er is geen afstandsdrempel | Bereik getest (15 m geslaagd, 30 tot 40 m mislukt); relay niet getest |
| Diefstal van de sessiecookie of de PRT na de aanmelding | Token Protection, Continuous Access Evaluation, korte sessies, sign-in frequency, device compliance | Gedeeltelijk: de passkey zelf dekt dit niet | Token Protection getest door Pad B ([PB-05]({{ '/playbooks/pb-05-token-protection/' | relative_url }}), [PB-06]({{ '/playbooks/pb-06-platform-policy/' | relative_url }})); de rest is analyse |
| Policywijziging door een andere beheerder | Scoping per groep, change control, audit- en monitoringlogs | Organisatorisch, geen technische maatregel | Het probleem is vastgesteld (B-TEN-01); de maatregel is analyse |
| Quantum (ES256, ECDSA P-256) | Migratie naar post-quantum handtekeningen (ML-DSA) zodra beschikbaar | Toekomstig: nog niet beschikbaar in hardware | Analyse |

**Token binding: het gat na de aanmelding.** Een passkey geeft een sterke aanmelding, maar het resultaat is een gewone sessiecookie, een PRT of een refresh-token. Wordt dat token daarna buitgemaakt, via malware op het toestel of via tokendiefstal, dan is het op een andere machine te gebruiken zonder dat de passkey nog nodig is. De sterkte van de passkey valt daarmee na de aanmelding weg.

Token binding koppelt het uitgegeven token cryptografisch aan de sleutel van één toestel. Een gestolen token mist op een ander toestel die sleutel en is daar onbruikbaar. In Entra heet dat Token Protection. De passkey beveiligt zo de aanmelding en token binding wat je daarna in handen hebt; samen sluiten ze de aanmelding én het hergebruik. Beperking: Token Protection geldt vandaag alleen voor bepaalde clients op beheerde Windows-toestellen, en dekte in onze tests geen browsersessies.

De opdracht vraagt token binding ook te testen. Dat is gebeurd in het tokenwerk van Pad B: Token Protection bleek deels te omzeilen, omdat de PRT van een door de aanvaller geregistreerd toestel er nog door kwam ([PB-05]({{ '/playbooks/pb-05-token-protection/' | relative_url }})), en een policy die onbekende platformen blokkeert, sloot de omzeiling voor ongebonden tokens ([PB-06]({{ '/playbooks/pb-06-platform-policy/' | relative_url }})). Voor Pad C is dit de verdediging tegen het risico dat overblijft na een geldige aanmelding met een passkey.

**De sterkste losse verdediging voor alle drie de passkeys is een authentication strength "phishing-resistant MFA".** Die neemt de downgrade weg, zodat een account scoort als de passkey zelf en niet als zijn zwakste terugval (sectie 10.4 van de scorekaart). Bescherming van de sessie en de migratie naar post-quantum dekken de twee risico's die dan overblijven: tokendiefstal na de aanmelding, en quantum.

## Bevindingen

Het bevindingenlogboek van Pad C geeft elke bevinding een ID. De playbooks verwijzen ernaar.

**YubiKey** ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}))

| ID | Bevinding | Effect op de score |
|---|---|---|
| B-YK-01 | Proximity (UP) wordt afgedwongen: zonder aanraking geen credential (`0x2D`), met aanraking geslaagd | Positief |
| B-YK-02 | UV = True: de handtekening bewijst aanwezigheid (aanraking) en kennis (PIN), twee factoren in één operatie | Positief |
| B-YK-03 | Domain binding bevestigd: geweigerd onder het namaakdomein (`0x2E`), geslaagd onder het echte | Sterk positief |
| B-YK-04 | Ook onder het namaakdomein vraagt de sleutel eerst een aanraking: stil aftasten van credentials kan niet | Positief |
| B-YK-05 | UP meet geen afstand. Een relay via USB-over-IP of RDP kan technisch, maar vereist een gecompromitteerd toestel, een aanraking en de PIN | Neutraal |
| B-YK-06 | Oude firmware (5.1.2, CTAP 2.0): geen PIN-tokens die aan een permissie of rpId gebonden zijn; niet te updaten | Klein minpunt |
| B-YK-07 | ES256 (ECDSA P-256) is kwetsbaar voor Shor | Minpunt |

**Passkey in Authenticator** ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}))

| ID | Bevinding | Effect op de score |
|---|---|---|
| B-AUTH-01 | Niets wordt afgedwongen op het testaccount: geen Conditional Access, geen per-user MFA. Wachtwoord met SMS blijft een geldige aanmelding | Minpunt (configuratie) |
| B-AUTH-02 | Downgrade mogelijk: naast de passkeys staan phishbare methoden op het account. Alleen een authentication strength "phishing-resistant MFA" blokkeert dat | Minpunt (configuratie) |
| B-AUTH-03 | Het account toevoegen in Authenticator registreert automatisch push-MFA en maakt push de standaardmethode | Klein minpunt |
| B-AUTH-04 | Android 13 kan geen Authenticator-passkey bewaren (vereist Android 14+, iOS 17+). Op oudere toestellen blijven gebruikers op push | Minpunt (inzetbaarheid) |
| B-AUTH-05 | De app vroeg om toestelregistratie voor phone sign-in; bewust overgeslagen | Procesnotitie |
| B-AUTH-06 | Phone sign-in en passkey zijn bij de registratie makkelijk te verwarren. Phone sign-in is niet aan het domein gebonden | Minpunt (gebruiksrisico) |
| B-AUTH-07 | Elk extra toestel geeft een extra push-registratie, dus een extra phishbaar kanaal | Klein minpunt |
| B-AUTH-08 | Passkey geregistreerd op iOS, device-bound, zonder Bluetooth bij de registratie | Positief |
| B-AUTH-09 | Test A: normale cross-device aanmelding geslaagd | Positief |
| B-AUTH-10 | Test B: met Bluetooth uit op de laptop geblokkeerd vóór de QR-code | Positief |
| B-AUTH-11 | Test C1: aanmelding op ongeveer 15 m achter 2 muren geslaagd. "Nabijheid" is BLE-bereik, geen afstand in meters | Minpunt |
| B-AUTH-12 | Test C2: buiten BLE-bereik (30 tot 40 m) mislukt. Een doorgestuurde QR-code volstaat niet | Positief |
| B-AUTH-13 | Test D1: de passkey is gebonden aan `login.microsoft.com` en synchroniseert niet | Positief |
| B-AUTH-14 | Test D2: op een ander domein (webauthn.io) wordt de passkey niet aangeboden | Sterk positief |
| B-D3-1 | Evilginx tegen het passkey-account: geblokkeerd, de aanmelding loopt vast | Sterk positief |
| B-D3-2 | Evilginx tegen een account zonder passkey, met SMS: sessiecookie buitgemaakt en herbruikbaar | Minpunt (configuratie) |
| B-D3-3 | Evilginx tegen een account zonder passkey, met push: sessiecookie buitgemaakt en herbruikbaar | Minpunt (configuratie) |

**Tenant**

| ID | Bevinding | Effect op de score |
|---|---|---|
| B-TEN-01 | Een andere student wijzigde het passkey-profiel op All users. De YubiKey-passkey van het testaccount werd "Disabled by policy" en het account viel terug op SMS en push, tot de docent de wijziging terugdraaide | Risico van het lab; toont de afhankelijkheid van de configuratie |

**WHFB** ([PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}))

| ID | Bevinding | Effect op de score |
|---|---|---|
| B-WHFB-01 | Proximity: aanmelden vereist een lokale Hello-PIN; de sleutel zit in de TPM en is niet verplaatsbaar | Positief |
| B-WHFB-02 | Domain binding: op webauthn.io biedt Windows de Hello-passkey niet aan | Sterk positief |
| B-WHFB-03 | De PIN van 4 cijfers is veiliger door hardwarebinding en lokaliteit, niet door lengte (bron: [PB-08]({{ '/playbooks/pb-08-tpm-lockout/' | relative_url }})) | Positief |

## Score

In de gezamenlijke [scorekaart]({{ '/resultaten/scorekaart/' | relative_url }}) staan de drie methoden zo:

| Methode | Score | Phishing-resistance (4) | Binding (3) | Tokenrisico (2) | Quantum (1) | Wat de tests van Pad C daaraan bijdragen |
|---|---|---|---|---|---|---|
| YubiKey | **8** | 4 | 3 | 1 | 0 | Geweigerd onder het namaakdomein; geen credential zonder aanraking; sleutel in hardware |
| WHFB | **8** | 4 | 3 | 1 | 0 | Niet aangeboden op een ander domein; sleutel in de TPM, niet verplaatsbaar |
| Authenticator-passkey | **7,5** | 4 | 2,5 | 1 | 0 | Even sterke domain binding; half punt minder omdat de nabijheidscheck binnen heel het BLE-bereik geldt |

Alle drie verliezen een punt op tokenrisico (de sessie na de aanmelding is niet gebonden) en een punt op quantum.

**Het oorspronkelijke voorstel van Pad C.** Pad C werkte in het werkdocument met een eigen schaal en kwam op 9 (YubiKey), 8 (Authenticator-passkey) en 9 (WHFB). De volgorde is dezelfde als in het gezamenlijke model. De cijfers liggen hoger omdat tokenrisico en quantum daar minder zwaar doorwogen, en het verschil voor Authenticator is groter omdat de automatisch toegevoegde push-methode werd meegeteld. In het gezamenlijke model hoort dat laatste bij de configuratie en niet bij de methode.

**Methode tegenover configuratie.** De scores gelden voor de methode zelf. In de geteste tenant ligt de beveiliging van een account lager: zolang SMS en push aanstaan en geen policy phishing-resistente MFA afdwingt, is een downgrade mogelijk. De scorekaart rekent daarvoor met een vuistregel: een account scoort als zijn zwakste toegelaten methode (sectie 10.4).

## Protocoltest OIDC

Naast de passkeys heeft Pad C de protocoltest voor OIDC uitgevoerd: een eigen relying party in een sterke en een bewust zwakke stand, en een harnas dat vervormde ID-tokens aanbiedt. De sterke stand weigerde elk vervormd token, de zwakke aanvaardde alles. Dat staat los van de passkeys en is uitgewerkt in [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) en in paragraaf 4.4 van [Protocollen]({{ '/theorie/protocollen/' | relative_url }}).

## Nog te doen

- De video's en de cookie-replay van de Evilginx-test (D3) koppelen, samen met Pad A.
- Optioneel: de RDP-demo. Een test met een BLE-relay is niet nodig: de opdrachtgever bevestigde op 26/11/2026 dat de analyse volstaat.

Theorie per methode: [MFA-methoden]({{ '/theorie/mfa-methoden/' | relative_url }}).
