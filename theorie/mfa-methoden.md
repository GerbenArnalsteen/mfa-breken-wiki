---
title: "MFA-methoden"
nav_order: 3
parent: "Theorie"
---

# MFA-methoden

## 6.1 Twee eigenschappen die de sterkte bepalen

MFA combineert kennis (wachtwoord, PIN), bezit (telefoon, sleutel, certificaat) en inherentie (biometrie). De sterkte van een methode hangt vooral af van twee eigenschappen:

- **Phishing-resistance.** Kan een nagemaakte site of een reverse proxy de factor doorsturen? Methoden met een deelbaar geheim (een code intikken, een melding goedkeuren) zijn phishbaar. Methoden die cryptografisch aan het echte domein gebonden zijn (FIDO2, passkeys) zijn dat niet.
- **Token binding.** Na elke aanmelding blijft een token of sessiecookie achter. Zonder binding aan het toestel is dat token te stelen en elders te gebruiken, welke MFA-methode er ook aan voorafging.

| Groep | Methoden | Phishbaar via AiTM? |
|---|---|---|
| Deelbaar geheim | SMS, software-OTP, hardware-OTP | Ja |
| Goedkeuring | Authenticator-push, passwordless phone sign-in | Ja |
| Domeingebonden sleutel | WHFB, passkey in Authenticator, hardware dongle | Nee |

## 6.2 Het scoremodel

Elke methode krijgt een score op 10, opgebouwd uit de vier criteria die de opdracht noemt. Phishing-resistance weegt het zwaarst, omdat AiTM de meest gebruikte aanval is.

| Criterium | Maximum | Wat we beoordelen |
|---|---|---|
| Phishing-resistance | 4 | Houdt de methode een aanval op afstand tegen? Vooral een proxy of nagemaakte site, daarnaast SIM-swap, een gelekte seed en MFA fatigue |
| Binding | 3 | Is de factor aan een toestel of domein gebonden, en is de sleutel exporteerbaar? |
| Tokenrisico | 2 | Hoe bruikbaar is het token na de aanmelding voor een aanvaller? |
| Quantumbestendigheid | 1 | Blijft de onderliggende cryptografie veilig na Q-day? |

Elke score hieronder is de som van die vier deelscores; de deelscores staan telkens in de motivatie, zodat ze na te rekenen zijn. De volledige opbouw staat op de [scorekaart]({{ '/resultaten/scorekaart/' | relative_url }}).

De scores gelden voor de standaardconfiguratie zonder de verdedigingen uit hoofdstuk 8. Het tokenrisico is voor bijna alle methoden gelijk: na de aanmelding ontstaat een sessie die zonder Token Protection niet aan het toestel gebonden is.

{: .todo }
> De scores voor software-OTP, hardware-OTP en phone sign-in zijn voorlopig: die methoden zijn niet getest en steunen op analyse. SMS en push (Pad A) en de passkey-methoden (Pad C) zijn getest.

## 6.3 MFA met SMS

**Werking.** Na het wachtwoord stuurt Entra ID een eenmalige code per sms naar het geregistreerde nummer. De bezitsfactor is de simkaart.

**Aanvalsoppervlak.** De code is een deelbaar geheim: via een proxy tikt de gebruiker ze gewoon door. Daarnaast kan een aanvaller het nummer laten overzetten naar een eigen simkaart (SIM-swapping), laat het telecomnetwerk in bepaalde gevallen onderschepping toe (SS7), en kan malware op de telefoon sms'en lezen. SIM-swapping en SS7 zijn theoretisch beschreven en niet getest: ze zijn binnen een schoolproject niet legaal uit te voeren.

**Aanval en demo (Pad A) — Getest.** AiTM met Evilginx 3.3.0: de victim (`12-leerling-01`) meldt aan via de proxy-URL en tikt de sms-code in. De proxy onderschept de sessiecookie die Entra ID na de geldige MFA-stap uitgeeft. De aanvaller laadde die cookie in een schone browser en was aangemeld zonder wachtwoord en zonder MFA. In dit proxy-scenario doet de code er dus niet meer toe: de cookie wordt gestolen nadat de code al gebruikt is. De console van Evilginx toonde de gebruikersnaam, het wachtwoord en de melding `all authorization tokens intercepted!`; het eigenlijke bewijs is de geslaagde replay. Uitwerking: [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}).

De figuren bij deze test staan op de pagina [Pad A]({{ '/paden/pad-a/' | relative_url }}): figuur A.1 toont de beveiligingsgegevens van het testaccount (alleen telefoon en wachtwoord), figuur A.3 de sms-codes van Microsoft op de telefoon van het slachtoffer.

**Verdediging.** SMS uitschakelen als MFA-methode. De maatregelen op een rij: phishing-resistente MFA afdwingen met een Conditional Access-authentication strength, de zwakke methoden als terugval verwijderen, en rekening houden met de grens van Token Protection: die dekt geen sessiecookies uit een browser (sectie 8.6). Dat de eerste maatregel werkt, is getest: op een account met SMS en push bood Microsoft met zo'n policy de zwakke methoden niet meer aan, en de proxy kreeg geen bruikbare sessie ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

**Quantum.** Niet relevant voor de factor zelf: de zwakte is de telecomlaag en het deelbare geheim, niet de cryptografie.

**Score: 2/10.** Phishing-resistance 0: de code is volledig door te sturen en SIM-swapping maakt zelfs een proxy overbodig. Binding 0: het nummer is overdraagbaar en hangt af van de processen van een telecomoperator. Tokenrisico 1 op 2: de sessie na aanmelding is niet gebonden. Token Protection verandert dat hier niet, want het dekt geen sessiecookies uit een browser, en dat is precies wat de proxy steelt. Quantum 1: geen afhankelijkheid van asymmetrische cryptografie. SMS is de zwakste methode in de opdracht. NIST SP 800-63B behandelt authenticatie via sms als een beperkte ("restricted") methode, en Microsoft raadt aan om van sms en spraak over te stappen op sterkere methoden.

## 6.4 MFA met software-OTP

**Werking.** Een app (Microsoft Authenticator, Google Authenticator) bewaart een gedeeld geheim (seed) en berekent daaruit met de huidige tijd elke 30 seconden een code van 6 cijfers (TOTP, RFC 6238).

**Aanvalsoppervlak.** De code blijft een deelbaar geheim en is via AiTM binnen het geldigheidsvenster te gebruiken. Wie de seed bemachtigt (uit een back-up, een foto van de QR-code of een gecompromitteerde telefoon) genereert zelf codes.

**Aanval (Pad A) — Analyse.** Er is geen demo uitgevoerd. De AiTM-keten is dezelfde als bij SMS, die wel getest is: ook hier tikt de gebruiker een code in op de pagina van de proxy, en de proxy steelt daarna de sessiecookie. Het verschil met SMS zit in de aflevering van de code: de app berekent ze zelf, zonder simkaart of telecomnetwerk, dus SIM-swapping en SS7 vallen weg.

**Verdediging.** De seed beschermen met toestelversleuteling en app-vergrendeling. De maatregelen op een rij: phishing-resistente MFA afdwingen met een Conditional Access-authentication strength, de zwakke methoden als terugval verwijderen, en rekening houden met de grens van Token Protection: die dekt geen sessiecookies uit een browser (sectie 8.6). Dat de eerste maatregel werkt, is getest: op een account met SMS en push bood Microsoft met zo'n policy de zwakke methoden niet meer aan, en de proxy kreeg geen bruikbare sessie ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

**Quantum.** TOTP steunt op een symmetrisch geheim en HMAC. Het algoritme van Grover halveert alleen de effectieve sleutellengte; de cryptografie is hier niet de zwakke schakel.

**Score: 3/10.** Phishing-resistance 0,5 op 4: tegen een proxy even zwak als SMS. Het halve punt komt alleen van de andere aanvallen op afstand die wegvallen (SIM-swap en SS7), niet van weerstand tegen AiTM. Binding 0,5: de seed zit op één toestel, maar is kopieerbaar. Tokenrisico 1. Quantum 1.

## 6.5 MFA met hardware-OTP

**Werking.** Een los OATH-token toont de TOTP-code op een eigen scherm. De seed zit in het apparaat, dat offline is.

**Aanvalsoppervlak.** Tegen AiTM biedt de hardware geen extra bescherming: het blijft een code die de gebruiker intikt. Het voordeel zit elders: de seed zit in een los apparaat zonder netwerkverbinding en is daardoor niet via malware op een telefoon of via een back-up te bemachtigen. Onmogelijk is het niet: met fysieke toegang tot het token zijn hardware- en side-channel-aanvallen denkbaar, maar die vragen veel meer dan een aanval op afstand.

**Aanval (Pad A) — Analyse.** Er is geen demo uitgevoerd. De AiTM-keten is dezelfde als bij SMS, die wel getest is.

**Verdediging.** De maatregelen op een rij: phishing-resistente MFA afdwingen met een Conditional Access-authentication strength, de zwakke methoden als terugval verwijderen, en rekening houden met de grens van Token Protection: die dekt geen sessiecookies uit een browser (sectie 8.6). Dat de eerste maatregel werkt, is getest: op een account met SMS en push bood Microsoft met zo'n policy de zwakke methoden niet meer aan, en de proxy kreeg geen bruikbare sessie ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

**Quantum.** Zoals software-OTP: symmetrisch, relatief quantumrobuust.

**Score: 3,5/10.** Phishing-resistance 0,5 op 4, gelijk aan software-OTP: tegen een proxy zijn beide even zwak. Binding 1 op 3: de seed is hardwarematig opgeslagen en niet op afstand te kopiëren. Tokenrisico 1. Quantum 1. Het halve punt verschil met software-OTP zit dus volledig in binding, de opslag van de seed, en niet in weerstand tegen de belangrijkste aanval.

## 6.6 MFA met Microsoft Authenticator (push)

**Werking.** Na het wachtwoord krijgt de gebruiker een melding in de Authenticator-app. Met number matching moet de gebruiker een getal van het aanmeldscherm overtikken in de app.

**Aanvalsoppervlak.** Number matching beperkt MFA fatigue (blijven pushen tot de gebruiker goedkeurt) sterk. Het stopt AiTM niet: de proxy toont de gebruiker het juiste getal, want de gebruiker keurt een echte aanmelding goed die via de proxy loopt.

**Aanval en demo (Pad A) — Getest.** AiTM met Evilginx 3.3.0 tegen `12-leerling-02`. Number matching stond aan: de gebruiker tikte het getal van het aanmeldscherm over in de app en keurde goed. De proxy maakte de sessiecookie buit, en de aanvaller meldde ermee aan zonder wachtwoord en zonder MFA. Uitwerking: [PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }}).

**Onthouden MFA ("previously satisfied").** Bij de eerste pogingen kwam er geen pushmelding: Entra beschouwde de MFA-eis als al voldaan door een eerdere aanmelding. Pas met een Conditional Access-policy met Sign-in frequency = Every time verscheen er bij elke aanmelding een verse melding. Die policy dwong alleen een nieuwe authenticatie af; de replay van de gestolen cookie blokkeerde ze niet.

De figuren bij deze test staan op de pagina [Pad A]({{ '/paden/pad-a/' | relative_url }}): figuur A.2 toont de beveiligingsgegevens van het testaccount (wachtwoord en Authenticator met push), figuur A.4 de pushmelding op de telefoon, en figuur A.5 het scherm met number matching, met het account, de locatie en de applicatie. Voor de gebruiker ziet de aanmelding via de proxy er echt uit.

**Verdediging.** Number matching helpt tegen fatigue, maar stopt een proxy niet; het is dus geen maatregel tegen deze aanval. De maatregelen op een rij: phishing-resistente MFA afdwingen met een Conditional Access-authentication strength, de zwakke methoden als terugval verwijderen, en rekening houden met de grens van Token Protection: die dekt geen sessiecookies uit een browser (sectie 8.6). Dat de eerste maatregel werkt, is getest: op een account met SMS en push bood Microsoft met zo'n policy de zwakke methoden niet meer aan, en de proxy kreeg geen bruikbare sessie ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})). Sign-in frequency verkort hoe lang een gestolen sessie bruikbaar blijft, en token binding maakt een gestolen token elders onbruikbaar waar het ondersteund wordt.

**Quantum.** De registratie in de app steunt op een asymmetrisch sleutelpaar, zoals bij phone sign-in; dat geeft een half minpunt. De echte zwakte blijft de mens en de sessie.

**Score: 3,5/10.** Phishing-resistance 1: beter dan OTP tegen fatigue en raden, maar niet bestand tegen een proxy. Binding 1: de goedkeuring hangt aan één geregistreerde app op één toestel. Tokenrisico 1. Quantum 0,5: hetzelfde sleutelpaar in de app als bij phone sign-in.

## 6.7 Passwordless MFA

**Werking.** "Passwordless" is een categorie: het wachtwoord verdwijnt als primaire factor. In Entra ID gaat het om WHFB, FIDO2-sleutels, passkeys in Authenticator, CBA en passwordless phone sign-in. De eerste vier komen elders in dit rapport aan bod; deze sectie beoordeelt phone sign-in, waarbij de gebruiker alleen zijn gebruikersnaam ingeeft en de aanmelding in de app bevestigt met number matching en biometrie of PIN.

**Aanvalsoppervlak.** Er is geen wachtwoord meer dat gelekt, geraden of gephisht kan worden. De bevestiging in de app is echter niet aan het domein gebonden, dus AiTM werkt zoals bij push. Verder is de methode zo sterk als de zwakste toegelaten terugvaloptie: kan de gebruiker terugvallen op SMS of een wachtwoord, dan zakt de effectieve sterkte naar die methode. Onze eigen meting bevestigt dat principe voor WHFB: het wachtwoord bleef werken terwijl de PIN vergrendeld was (hoofdstuk 7).

**Aanval en demo — Aan te vullen.**

{: .todo }
> Is passwordless phone sign-in via de proxy getest, en met welk resultaat?

**Verdediging.** Terugvalmethoden beperken; phishing-resistente Authentication Strength afdwingen.

**Quantum.** De app-registratie gebruikt een asymmetrisch sleutelpaar; dat geeft een half minpunt.

**Score: 4,5/10.** Phishing-resistance 1,5: geen wachtwoord meer om te stelen, maar de bevestiging is via een proxy door te sturen. Binding 1,5: sleutel op het toestel, ontgrendeld met biometrie. Tokenrisico 1. Quantum 0,5.

## 6.8 Passkey met Windows Hello for Business (WHFB)

**Werking.** Bij inschrijving maakt WHFB een asymmetrisch sleutelpaar aan. De privésleutel zit in de TPM van het toestel en verlaat die nooit. De gebruiker ontgrendelt de sleutel lokaal met een PIN of biometrie. De PIN gaat niet over het netwerk. De aanmelding is een challenge-response met die sleutel, en levert op een Entra-joined toestel een PRT op.

**Aanvalsoppervlak.** De sleutel is niet exporteerbaar en niet op afstand te phishen. Het realistische pad is lokale compromittering: malware of een aanvaller met beheerdersrechten op het toestel.

**Aanval en demo (Pad B) — Getest.** Vier tests, alle op de victim-VM met vTPM:

| Test | Resultaat | Verwijzing |
|---|---|---|
| Sleutels en PRT exporteren (AADInternals) | Geblokkeerd door TPM-binding, Defender, Tamper Protection en Intune | 5.4.1 |
| PRT gebruiken via BrowserCore | Geslaagd: token voor Exchange Online en Intune MDM | 5.4.2 |
| Dezelfde aanval met Token Protection | Geblokkeerd (foutcode 530084) | 8.2 |
| PIN raden | TPM vergrendelt na 31 pogingen, daarna één per 10 minuten | 7 |
| WHFB als passkey op een ander domein (webauthn.io) | Niet aangeboden: Windows vraagt een USB-beveiligingssleutel | [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) |

De laatste test is van Pad C (26/11/2026), op dezelfde VM. Aanmelden vereist een lokaal Hello-gebaar op het toestel zelf, zonder QR-code, Bluetooth of tweede toestel. Omdat de sleutel de TPM niet verlaat, is ze niet te relayen naar een ander toestel.

**Aanval via een AiTM-proxy (Pad A en B) — Getest.** Op 10/12/2026 is het WHFB-account via Evilginx aangevallen, op de Entra-joined victim ([PB-20]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}), test 1 en 2).

| Wat de gebruiker koos | Policy op het account | Wachtwoord buitgemaakt | Account overgenomen |
|---|---|---|---|
| Windows Hello | Geen | N.v.t. | **Nee**: afgebroken met AADSTS135004 op `login.microsoft.com` |
| Wachtwoord | Geen | Ja | **Ja**: geen MFA gevraagd; de gestolen sessiecookie opende Microsoft 365 |
| Wachtwoord | Phishing-resistente MFA afgedwongen | Ja | **Nee**: Entra eiste een certificaat; ook de eerder gestolen sessie werd geweigerd |

WHFB zelf hield stand, het account niet: zonder Conditional Access-policy volstond het wachtwoord, en dan is geen MFA omzeild maar een wachtwoord gephisht. De policy beschermt de sessie, niet het wachtwoord: dat werd ook met de policy aan onderschept.

**Nog te testen.** Het PRT-cookie op een ander toestel, een eigen Hello-sleutel registreren en de PIN resetten: zie het testplan in [PB-20]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}).

**Verdediging.** Token Protection stopt de BrowserCore-aanval voor de beschermde resources. Een Conditional Access-policy met authentication strength "Phishing-resistant MFA" sluit de terugval op het wachtwoord: in onze test kreeg de aanvaller dan geen sessie meer. Wachtwoord-aanmelding uitschakelen neemt ook het wachtwoord zelf weg, dat anders nog altijd te phishen is. Lokale beheerdersrechten beperken neemt de uitgangspositie van de aanval weg.

**Quantum.** WHFB steunt op asymmetrische cryptografie (RSA of ECC). Vandaag veilig, maar kwetsbaar voor Shor. Dit is het minpunt dat de opdracht noemt.

**Score: 8/10.** Phishing-resistance 4: geen deelbaar geheim, de sleutel is aan het toestel gebonden. Binding 3: onze tests toonden dat geen enkele methode de sleutels uit de TPM kreeg. Tokenrisico 1: zonder Token Protection kon code in de gebruikerssessie een bruikbaar token laten uitgeven. Quantum 0. Met Token Protection en zonder wachtwoord-terugval zou het tokenrisico naar 2 stijgen. De score geldt voor de methode: een account met WHFB naast een wachtwoord en zonder policy was in onze test zo zwak als dat wachtwoord.

## 6.9 Passkey met Microsoft Authenticator

**Werking.** De Authenticator-app bewaart een toestelgebonden FIDO2-passkey in de beveiligde opslag van de telefoon. Aanmelden op een pc gebeurt via een challenge die de gebruiker op de telefoon bevestigt met biometrie of PIN.

**Domain binding.** FIDO2 bindt de passkey aan de origin. De browser geeft het echte domein door aan de authenticator, die alleen tekent voor het domein waarvoor de passkey is aangemaakt. Een phishingpagina op een ander domein krijgt geen geldige assertion.

**Proximity check.** Bij cross-device aanmelding scant de gebruiker een QR-code. Het hybride transport gebruikt daarna Bluetooth Low Energy om te bevestigen dat pc en telefoon fysiek dicht bij elkaar zijn. Dat moet relaying over het internet tegenhouden. Een waarschuwing uit de literatuur: in 2025 claimde het beveiligingsbedrijf Expel een geslaagde relay in de PoisonSeed-campagne en trok die claim later in, omdat de proximity-check wel degelijk had standgehouden (zie [Bronnen]({{ '/naslag/bronnen/' | relative_url }})). Een proxy kan een QR-code doorsturen zonder dat de Bluetooth-controle omzeild is.

**Aanval en demo — Getest.** De tests op proximity en op een ander domein zijn van Pad C, uitgevoerd op 25 en 26/11/2026 met een iPhone 15 en Microsoft Authenticator. De test met de AiTM-proxy is van Pad A ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})). Details in [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}).

| Test | Resultaat |
|---|---|
| Aanmelden met de telefoon naast de laptop | Geslaagd |
| Bluetooth uit op de laptop | Geblokkeerd: Windows toont geen QR-code |
| QR-code doorgestuurd, telefoon op 15 m achter 2 muren | Geslaagd: nog binnen BLE-bereik |
| QR-code doorgestuurd, telefoon op 30 tot 40 m | Mislukt: geen aanmelding |
| Passkey gebruiken op een ander domein (webauthn.io) | De telefoon biedt de passkey niet aan |
| AiTM-proxy (Evilginx, Pad A) | Passkey-account: de aanmelding loopt vast. Accounts met alleen SMS of push: sessiecookie buitgemaakt |
| AiTM-proxy met afgedwongen phishing-resistente MFA (Pad A) | Account met ook SMS en push: de zwakke methoden worden niet aangeboden, geen bruikbare sessie |

De proximity check wordt dus afgedwongen, maar "nabijheid" betekent BLE-bereik en geen vaste afstand: een aanvaller in hetzelfde gebouw volstaat. De domain binding hield in al onze tests stand, tot in een echte AiTM-test. Dat is geen bewijs dat ze onder alle omstandigheden standhoudt: een gecompromitteerd toestel of een fout in de browser valt buiten wat wij getest hebben.

Wat niet lukte of niet getest is: een passkey registreren op Android 13 (externe passkey-providers bestaan pas vanaf Android 14 en iOS 17), en een relay van het Bluetooth-signaal met hardware bij het slachtoffer (theoretisch mogelijk, niet getest).

**Bijkomend risico.** Het account toevoegen in Authenticator registreert automatisch push-MFA. Zonder een policy die phishing-resistente MFA afdwingt, kan een proxy het slachtoffer naar die zwakkere methode sturen.

**Verdediging.** Attestation afdwingen zodat alleen goedgekeurde authenticators toegelaten worden. De terugval beperken doe je op twee manieren: een Conditional Access-authentication strength "phishing-resistant MFA" afdwingen, en de zwakke methoden (SMS, push) van het account verwijderen. De eerste is getest en blokkeerde de AiTM-aanval op een account dat ook SMS en push had ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

**Quantum.** Asymmetrisch (ECDSA P-256): vandaag veilig, minpunt richting Q-day.

**Score: 7,5/10.** Phishing-resistance 4. Binding 2,5: toestelgebonden, maar op een telefoon die een groter aanvalsoppervlak heeft dan een speciale chip, en met een draadloos kanaal bij cross-device gebruik. Tokenrisico 1. Quantum 0. Het halve punt minder dan de dongle is getest: de nabijheidscheck over Bluetooth werkte nog op 15 m achter twee muren.

## 6.10 Passkey met hardware dongle

**Werking.** Een FIDO2-sleutel (YubiKey) bewaart de privésleutel in een beveiligde chip. Aanmelden vereist de sleutel inpluggen of aantikken, plus een aanraking en eventueel een PIN.

**Domain binding en relaying.** De sleutel weigert te tekenen voor een verkeerde origin. Voor relaying zou een aanvaller het USB- of NFC-verkeer tussen de sleutel en een pc op afstand moeten doorsturen. Zelfs als dat lukt, tekent de sleutel alleen voor het domein dat de browser doorgeeft, en is een fysieke aanraking nodig.

**Aanval en demo (Pad C) — Getest.** Uitgevoerd op 25/11/2026 met een YubiKey 5 NFC (firmware 5.1.2) en eigen scripts op python-fido2; details in [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}).

| Test | Resultaat |
|---|---|
| Credential aanmaken zonder de knop aan te raken | Afgebroken na 8 s (`0x2D CTAP2_ERR_KEEPALIVE_CANCEL`), geen credential |
| Credential aanmaken met aanraking | Geslaagd; UP- en UV-vlag gezet |
| Aanmelden via een namaakdomein | Geweigerd (`0x2E CTAP2_ERR_NO_CREDENTIALS`), ook na een aanraking |
| Aanmelden via het echte domein | Geslaagd; rpIdHash = SHA-256 van het echte domein |

De test loopt op CTAP2-niveau, rechtstreeks tegen de sleutel en zonder Entra-tenant. De bevestiging in een echte browserflow is de Evilginx-test bij de Authenticator-passkey (6.9).

**Relay-onderzoek.** Er is geen relay uitgevoerd; de vraag is geanalyseerd. Een AiTM-proxy krijgt geen bruikbare handtekening. Het USB-toestel zelf doorsturen (USB-over-IP) kan technisch wel, en Windows doet het zelfs legitiem bij RDP, maar het vereist code-uitvoering op de computer van het slachtoffer en per aanmelding een aanraking en de PIN. De aanraking bewijst aanwezigheid, geen afstand. De volledige analyse staat bij [Pad C]({{ '/paden/pad-c/' | relative_url }}).

**Verdediging.** PIN op de sleutel verplichten tegen verlies of diefstal; attestation afdwingen.

**Quantum.** Asymmetrisch: de huidige generatie sleutels verdient het minpunt.

**Score: 8/10.** Phishing-resistance 4: de referentie voor phishing-resistente MFA. Binding 3: sleutel in een speciale chip, niet exporteerbaar, fysieke aanwezigheid vereist. Tokenrisico 1: de browsersessie na aanmelding is niet gebonden. Quantum 0.