---
title: "PB-20 WHFB omzeilen: testplan"
nav_order: 20
parent: "Playbooks"
---

# PB-20 WHFB omzeilen: testplan

| | |
|---|---|
| **Pad** | B, met de proxy van Pad A voor test 1 en 2 |
| **Doel** | Nagaan langs welke wegen een account met Windows Hello for Business toch over te nemen is, naast de vergelijking van PIN en wachtwoord |
| **Tooling** | Evilginx 3.3.0, roadtx, AADInternals, de browser |
| **Waar** | Victim-VM (Entra-joined, vTPM, `28_tu_whbf`), Attacker Linux, Attacker Windows |
| **Status** | Test 1 en 2 uitgevoerd (10/12/2026); test 3 tot 5 nog niet |

De onderzoeksvraag (PIN van 4 cijfers tegenover wachtwoord van 12 tekens) is geen aanval op WHFB. Dit playbook bundelt de aanvallen die WHFB zelf of het account eromheen op de proef stellen.

## Wat al getest is

| Test | Resultaat | Playbook |
|---|---|---|
| De sleutels en de PRT exporteren | Geblokkeerd door TPM, Defender, Tamper Protection en Intune | [PB-02]({{ '/playbooks/pb-02-prt-extractie/' | relative_url }}) |
| Een PRT-token laten uitgeven via BrowserCore | Geslaagd: token voor Exchange Online en Intune MDM | [PB-03]({{ '/playbooks/pb-03-browsercore/' | relative_url }}) |
| Dezelfde aanval met Token Protection | Geblokkeerd (530084) | [PB-05]({{ '/playbooks/pb-05-token-protection/' | relative_url }}) |
| De PIN raden | TPM vergrendelt na 31 pogingen, daarna één per 10 minuten | [PB-08]({{ '/playbooks/pb-08-tpm-lockout/' | relative_url }}) |
| WHFB gebruiken op een ander domein | Niet aangeboden | [PB-17]({{ '/playbooks/pb-17-whfb-passkey/' | relative_url }}) |

## Wat nog te testen is

| # | Test | Vraag | Verwachting | Nodig |
|---|---|---|---|---|
| 1 | AiTM-proxy tegen het WHFB-account (**uitgevoerd**, zie hieronder) | Krijgt de proxy een bruikbare sessie als de gebruiker Windows Hello kiest? | Mislukt, zoals bij de passkey | Proxy van Pad A, victim |
| 2 | Terugval op het wachtwoord (**uitgevoerd**, zie hieronder) | Is het account te kapen door WHFB links te laten liggen? | Slaagt zolang het wachtwoord een geldige methode is | Proxy van Pad A, victim |
| 3 | Het PRT-cookie op een ander toestel | Werkt het cookie uit BrowserCore ook buiten de victim? | Onbekend; Token Protection zou het moeten blokkeren voor de beschermde resources | Victim, Attacker Windows |
| 4 | Een eigen Hello-sleutel registreren | Kan een aanvaller met een buitgemaakt token een WHFB-sleutel op naam van het slachtoffer toevoegen? | Slaagt als het token een verse MFA-claim draagt | Attacker Windows, roadtx |
| 5 | De PIN resetten | Wat vraagt Windows bij "Ik ben mijn pincode vergeten"? | De PIN is zo sterk als de methoden die de reset toelaat | Victim |

## Startcondities

- Victim-VM: Entra-joined, vTPM, WHFB-PIN ingesteld; account `28_tu_whbf` met lokale adminrechten (zie [Victim-VM]({{ '/lab/victim-vm/' | relative_url }})).
- Maak vóór elke test een snapshot van de victim.
- Noteer per test welke Conditional Access-policies aanstaan. Voor `28_tu_whbf` bestaan `28-CA-TokenProtection` en `28-CA-BlockDeviceCode` (zie [Tenant en policies]({{ '/lab/tenant-en-policies/' | relative_url }})); zet ze voor de basismeting uit en herhaal daarna met de policy aan.
- Voor test 1 en 2 moet het account uit de CBA-eis van de tenant gehaald zijn, anders breekt elke aanmelding via de proxy op `certauth` (valkuil 27).

## Test 1 — AiTM-proxy tegen het WHFB-account

1. Start Evilginx en vraag de lure-URL op, zoals bij [Pad A]({{ '/paden/pad-a/' | relative_url }}).
2. Open de lure-URL op de victim in een incognitovenster.
3. Vul `28_tu_whbf@aplab.be` in en kies aanmelden met Windows Hello of een beveiligingssleutel.
4. Noteer wat de browser toont en wat de console van Evilginx meldt.

**Verwacht.** Het WHFB-credential is gebonden aan `login.microsoft.com`. Via het domein van de proxy biedt Windows het niet aan, of de aanmelding loopt vast, zoals bij de passkey in [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}) (test D3).

**Vast te leggen.** Een schermopname, de melding in de browser, en of Evilginx een sessie registreert.

### Uitvoering en resultaat (10/12/2026) — Getest

Evilginx 3.3.0 in `-developer`-modus op de Kali attacker-VM, phishlet `o365`, domein `mfa4.duckdns.org` via het hosts-bestand van de victim. De CA van Evilginx stond in de Trusted Root van de victim. De lure-URL is geopend in een InPrivate-venster van Edge op de victim.

1. Na het invullen van `28_tu_whbf@aplab.be` bood Microsoft de aanmelding met Windows Hello of een beveiligingssleutel aan.
2. Na de keuze voor die methode verliet de browser het domein van de proxy: de adresbalk stond op `login.microsoft.com/common/fido/get`.
3. Daar brak de aanmelding af met `AADSTS135004: Invalid postBackUrl parameter`. Windows toonde geen PIN-venster.

![De browser staat op login.microsoft.com en de aanmelding breekt af met AADSTS135004]({{ '/assets/img/pb20-01-fido-postbackurl.png' | relative_url }})

*Figuur 20.1 — Na de keuze voor Windows Hello staat de browser op `login.microsoft.com`, niet meer op het domein van de proxy.*

De console van Evilginx meldde vijf keer `tokens intercepted`, telkens bij een pagina van vóór de aanmelding: `/`, `/login`, `/common/oauth2/v2.0/authorize`, `/common/GetCredentialType` en `/common/instrumentation/dssostatus`. De regels `Username:`, `Password:` en `all authorization tokens intercepted!`, die bij een geslaagde aanval verschijnen ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})), ontbraken. Na `GetCredentialType` zag de proxy geen verkeer meer.

![De console van Evilginx: alleen pagina's van vóór de aanmelding]({{ '/assets/img/pb20-02-evilginx-console.png' | relative_url }})

*Figuur 20.2 — De laatste regel is `dssostatus`; daarna loopt het verkeer niet meer via de proxy.*

In `sessions` staat de poging als sessie 18, zonder gebruikersnaam en zonder wachtwoord. De kolom tokens toont `captured`, maar dat zijn cookies van vóór de aanmelding: de authenticatie is nooit voltooid.

![Sessie 18 in Evilginx: geen gebruikersnaam, geen wachtwoord]({{ '/assets/img/pb20-03-evilginx-sessions.png' | relative_url }})

*Figuur 20.3 — Sessie 18 (10/12/2026) heeft geen gebruikersnaam en geen wachtwoord.*

**Bevinding.** De aanval is mislukt. De stap met de sleutel loopt rechtstreeks met `login.microsoft.com` en niet via de proxy, zoals Pad A ook zag bij de passkey. Microsoft weigerde de aanvraag daar; de foutcode wijst op het terugkeeradres (`postBackUrl`), dat via de proxy niet naar een domein van Microsoft verwijst. Die verklaring is afgeleid uit de foutcode en de adresbalk, niet uit het verkeer zelf. Windows Hello is niet om een handtekening gevraagd, en de proxy heeft geen bruikbare sessie.

**Wat de test niet toont.** De test toont dat deze phishlet de sleutelstap niet kan doorsturen. Dat een sleutel ook bij een beter aangepaste proxy alleen voor het echte domein tekent, is aangetoond in [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}) en [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}), niet hier.

{: .todo }
> Tijdens de test stond op `28_tu_whbf` geen Conditional Access-policy aan. Nog aan te vullen: de uitvoer van `sessions 18` en een schermopname van de volledige poging. Een cookie-replay is niet uitgevoerd; zonder voltooide aanmelding is er geen sessiecookie om af te spelen.

## Test 2 — Terugval op het wachtwoord

1. Dezelfde lure-URL, hetzelfde account.
2. Kies nu niet Windows Hello, maar "Andere manier om aan te melden" en gebruik het wachtwoord, met de MFA-methode die het account daarnaast heeft.
3. Slaagt de aanmelding, kopieer dan de sessiecookie uit `sessions <id>` en speel ze af in een schone browser.
4. Herhaal met een Conditional Access-policy op `28_tu_whbf` met Grant: Require authentication strength "Phishing-resistant MFA".

**Verwacht.** Zonder de policy slaagt de aanval: WHFB is niet gebroken, maar omzeild via het wachtwoord. Met de policy weigert Entra de aanmelding met het wachtwoord.

**Vast te leggen.** Welke methoden het aanmeldscherm aanbiedt, of de cookie-replay werkt, en het sign-in log van beide pogingen (tabblad Conditional Access).

### Uitvoering en resultaat (10/12/2026) — Getest

Dezelfde opstelling als test 1, met een nieuwe lure. Op `28_tu_whbf` stond geen enkele Conditional Access-policy aan.

1. Op het aanmeldscherm via de proxy is niet Windows Hello gekozen, maar het wachtwoord.
2. Microsoft aanvaardde het wachtwoord en vroeg geen tweede factor.
3. De console van Evilginx toonde de gebruikersnaam en het wachtwoord, gevolgd door de pagina's `/kmsi` en `/landingv2`: de aanmelding is voltooid.

![De console van Evilginx toont de gebruikersnaam en het wachtwoord; het wachtwoord is afgedekt]({{ '/assets/img/pb20-04-wachtwoord-onderschept.png' | relative_url }})

*Figuur 20.4 — Gebruikersnaam en wachtwoord onderschept, daarna `/kmsi` en `/landingv2`. Het wachtwoord is afgedekt.*

![Sessie 19 in Evilginx, met gebruikersnaam en tokens]({{ '/assets/img/pb20-05-sessie-19.png' | relative_url }})

*Figuur 20.5 — Sessie 19 heeft, anders dan sessie 18 uit test 1, een gebruikersnaam en een wachtwoord.*

**Cookie-replay.** De cookies uit `sessions 19` zijn in een incognitovenster van een andere browser geïmporteerd op `login.microsoftonline.com`, met de extensie StorageAce. `ESTSAUTH`, `ESTSAUTHPERSISTENT` en `ESTSAUTHLIGHT` werden gezet; vijf hulpcookies (`esctx`, `buid`, `fpc`, `stsservicecookie`, `x-ms-gateway-slice`) niet. Daarna opende de browser Microsoft 365 als `28_tu_whbf`, zonder gebruikersnaam, wachtwoord of PIN in te tikken.

![StorageAce meldt welke cookies gezet zijn]({{ '/assets/img/pb20-06-cookies-geimporteerd.png' | relative_url }})

*Figuur 20.6 — De sessiecookies zijn gezet; de vijf geweigerde cookies zijn niet nodig voor de replay.*

![Aangemeld als 28_tu_whbf in een incognitovenster, na het importeren van de cookies]({{ '/assets/img/pb20-07-replay-geslaagd.webp' | relative_url }})

*Figuur 20.7 — De adresbalk toont `AutoSignIn`; linksonder staat het werkaccount `28_tu_whbf`.*

**Bevinding.** De aanval is geslaagd. WHFB is niet gebroken en is ook niet aangevallen: het wachtwoord was nog een geldige methode en volstond op zichzelf. Omdat Microsoft geen tweede factor vroeg, is dit geen omzeiling van MFA maar wachtwoordphishing tegen een account dat zonder MFA bereikbaar is; de proxy levert de aanvaller daarbij meteen een bruikbare sessie. Een account met WHFB is zonder policy dus zo sterk als zijn wachtwoord, wat aansluit bij de waarneming in [PB-09]({{ '/playbooks/pb-09-smart-lockout/' | relative_url }}) dat het wachtwoord bleef werken terwijl de PIN vergrendeld was.

{: .todo }
> Nog aan te vullen: het sign-in log van de aanmelding en van de eerste replay, en een schermopname.

### Tegenproef: de gestolen sessie na het aanzetten van de policy (10/12/2026) — Getest

Na de geslaagde replay is de policy `28-CA-PhishResistant` aangemaakt: alleen op `28_tu_whbf`, voor alle resources, met Grant: Require authentication strength "Phishing-resistant MFA". Ongeveer tien minuten na het aanzetten is het incognitovenster met de gestolen sessie ververst; het precieze tijdstip is niet genoteerd.

1. Microsoft toonde "Verify your identity: your organization requires additional sign in methods to access this resource", met als enige keuze "Use a certificate or smart card".
2. Zonder certificaat van het slachtoffer eindigde die stap op "We couldn't sign you in with a certificate".
3. Het sign-in log toont de policy `28-CA-PhishResistant` met resultaat Failure: gebruiker en resource (OfficeHome) kwamen overeen, Grant Controls stond op "Not satisfied".

![Microsoft vraagt een certificaat of smartcard voor de gestolen sessie]({{ '/assets/img/pb20-08-verify-identity.png' | relative_url }})

*Figuur 20.8 — De gestolen sessie volstaat niet meer; de enige aangeboden methode is een certificaat of smartcard.*

![De aanmelding met een certificaat mislukt]({{ '/assets/img/pb20-09-certificaat-mislukt.webp' | relative_url }})

*Figuur 20.9 — Zonder certificaat van het slachtoffer loopt de aanmelding vast.*

![Sign-in log: de policy 28-CA-PhishResistant met resultaat Failure]({{ '/assets/img/pb20-10-ca-policy-failure.png' | relative_url }})

*Figuur 20.10 — De policy is toegepast en de grant control is niet voldaan. Het IP-adres en de locatie zijn afgedekt.*

**Bevinding.** De policy houdt ook een sessie tegen die al gestolen was. De sessiecookie steunde op een aanmelding met alleen een wachtwoord en voldoet dus niet aan de vereiste authentication strength; Entra vraagt dan een phishing-resistente methode. In de browser van de aanvaller is geen Windows Hello of passkey van het slachtoffer beschikbaar, en het certificaat heeft de aanvaller niet. Dat Microsoft hier alleen het certificaat aanbood, verklaren we uit de CBA-configuratie van de tenant; dat is niet apart nagegaan.

### Tegenproef: een nieuwe aanval met de policy aan (10/12/2026) — Getest

Met `28-CA-PhishResistant` nog actief is de aanval van voren af aan herhaald: nieuwe lure, InPrivate-venster op de victim, aanmelden met het wachtwoord.

1. Het wachtwoordscherm verscheen nog steeds, op het domein van de proxy. Conditional Access wordt pas beoordeeld na de eerste aanmeldstap.
2. Na het wachtwoord stuurde Microsoft de browser naar de certificaatstap. Via de proxy werd dat `certauth.login.mfa4.duckdns.org`, een host die de phishlet niet afhandelt: de browser toonde "Niet beveiligd" en `404 page not found`.
3. Evilginx registreerde sessie 21 met gebruikersnaam en wachtwoord. De pagina's `/kmsi` en `/landingv2`, die bij de geslaagde aanval volgden, ontbraken: de aanmelding is niet voltooid.

![De certificaatstap via de proxy eindigt op 404 page not found]({{ '/assets/img/pb20-11-certauth-404.png' | relative_url }})

*Figuur 20.11 — De browser wordt naar `certauth` gestuurd en loopt daar vast.*

![Sessie 21 in Evilginx: gebruikersnaam en wachtwoord onderschept, aanmelding niet voltooid]({{ '/assets/img/pb20-12-sessie-21.png' | relative_url }})

*Figuur 20.12 — Sessie 21 bevat de gebruikersnaam en het wachtwoord, maar de console toont na `/common/login` geen `/kmsi` of `/landingv2`. Het wachtwoord is afgedekt.*

**Bevinding.** De aanval is deels geslaagd.

| Doel van de aanvaller | Resultaat met de policy aan |
|---|---|
| Gebruikersnaam en wachtwoord buitmaken | **Geslaagd** |
| Het account overnemen met een bruikbare sessie | **Mislukt** |

De policy beschermt de sessie, niet het wachtwoord. De phishing zelf lukte: het slachtoffer tikte het wachtwoord in op de pagina van de proxy en de aanvaller heeft het. Zonder phishing-resistente methode geeft Entra daarna geen sessie uit. Het wachtwoord blijft wel geldig en is bruikbaar overal waar de policy niet geldt: bij hergebruik op een andere dienst, voor een uitgesloten applicatie of gebruiker, of wanneer de policy uitstaat, zoals in de eerste uitvoering van deze test. Conditional Access neemt dat risico niet weg; dat doet alleen een account zonder wachtwoord. Het breekpunt is hetzelfde als bij de CBA-test van Pad A ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})).

**Valkuil: `certauth` ging via publieke DNS.** Het hosts-bestand van de victim bevat alleen `login.` en `www.mfa4.duckdns.org`. De naam `certauth.login.mfa4.duckdns.org` is daardoor via het internet opgezocht en verwees naar een publiek adres buiten het lab, niet naar de Kali-VM. Het verzoek bevatte geen wachtwoord, maar het verliet wel het labnetwerk. Voeg voor een volgende test ook deze host toe aan het hosts-bestand.

**Poging tot overname.** Met wat sessie 21 opleverde is vanaf een ander toestel geprobeerd het account te openen, rechtstreeks bij Microsoft en niet via de proxy. Microsoft herkende het account `28_tu_whbf@aplab.be` en vroeg via `certauth.login.microsoftonline.com` om een certificaat. De browser bood alleen de certificaten van het toestel van de aanvaller aan; geen daarvan hoort bij het slachtoffer. Na annuleren eindigde de poging op "We couldn't sign you in with a certificate".

![De poging tot overname eindigt op de melding dat aanmelden met een certificaat niet lukte]({{ '/assets/img/pb20-13-overname-mislukt.webp' | relative_url }})

*Figuur 20.13 — Zonder certificaat van het slachtoffer komt de aanvaller niet binnen, ook met het buitgemaakte wachtwoord.*

{: .todo }
> Nog te noteren: of deze poging liep via de cookies van sessie 21 of via rechtstreeks aanmelden met het buitgemaakte wachtwoord, en bij de cookies welke StorageAce kon zetten. Niet gemeten: hoe snel de policy op de lopende sessie ingreep; tussen het aanzetten en de verversing zat ongeveer tien minuten, en in die tijd is de sessie niet gecontroleerd.

## Test 3 — Het PRT-cookie op een ander toestel

1. Op de victim, in PowerShell 7 als beheerder:

   ```
   $prtToken = Get-AADIntUserPRTToken -Method BrowserCore
   $prtToken
   ```

2. Kopieer de waarde naar de Attacker Windows.
3. Open daar een schone browser, ga naar `login.microsoftonline.com` en zet een cookie met de naam `x-ms-RefreshTokenCredential`, de waarde uit stap 1 en de vlaggen Secure en HttpOnly.
4. Ga naar `https://outlook.office.com` en noteer of de sessie opent.
5. Herhaal met `28-CA-TokenProtection` aan.

**Verwacht.** Het cookie is kort geldig en bevat een nonce; of het buiten de victim werkt, is precies wat de test moet uitwijzen. Met Token Protection verwachten we een weigering voor Exchange Online.

**Vast te leggen.** De tijd tussen het ophalen en het gebruiken van het cookie, het resultaat in de browser, en het sign-in log met het toestel-ID.

## Test 4 — Een eigen Hello-sleutel registreren

Het idee komt uit het onderzoek van Dirk-jan Mollema: wie een token van het slachtoffer heeft dat een verse MFA-claim draagt, kan daarmee een nieuwe WHFB-sleutel op naam van de gebruiker laten registreren. De aanvaller heeft daarna een eigen sleutel voor dat account, los van de TPM van het slachtoffer.

1. Verkrijg een token van `28_tu_whbf` met een MFA-claim, bijvoorbeeld via device code phishing ([PB-11]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }})) waarbij het slachtoffer met WHFB of MFA aanmeldt.
2. Registreer een toestel en vraag een PRT aan, zoals in [PB-01]({{ '/playbooks/pb-01-toestelregistratie/' | relative_url }}).
3. Verrijk de PRT met de MFA-claim en registreer de sleutel. roadtx heeft daarvoor de subcommando's `prtenrich` en `winhello`; lees de opties na:

   ```
   roadtx prtenrich -h
   roadtx winhello -h
   ```

4. Vraag met de nieuwe sleutel een PRT aan en haal een access-token op.

**Verwacht.** De registratie slaagt alleen binnen een kort venster na de MFA-stap. Met `28-CA-DeviceRegMFA` op het account zou de toestelregistratie in stap 2 al moeten stranden ([PB-07]({{ '/playbooks/pb-07-mfa-bij-registratie/' | relative_url }})).

**Vast te leggen.** De gebruikte commando's met uitvoer, of de nieuwe sleutel bij de authenticatiemethoden van de gebruiker in Entra verschijnt, en het sign-in log.

{: .note }
> De exacte opties van `prtenrich` en `winhello` zijn hier niet uitgeschreven: ze zijn niet door ons getest en verschillen per versie van roadtx. Vul ze in bij de uitvoering.

## Test 5 — De PIN resetten

1. Kies op het vergrendelscherm van de victim "Ik ben mijn pincode vergeten".
2. Noteer elke stap: welke gegevens Windows vraagt en welke MFA-methode volstaat.
3. Stel een nieuwe PIN in en controleer met `dsregcmd /status` of `NgcSet` nog op YES staat.

**Verwacht.** De reset vraagt een aanmelding bij Entra met MFA. Volstaan daar wachtwoord en SMS, dan beschermt de PIN niet beter dan die twee.

**Vast te leggen.** Screenshots van elke stap en de methode waarmee de reset lukte.

## Kanttekening bij het lab

De victim heeft een vTPM, geen hardware-TPM. Wie de VM-bestanden en het encryptiewachtwoord heeft, kan de hele VM klonen, met de sleutels erbij. Dat is een beperking van het lab en geen zwakte van WHFB; op een fysiek toestel zit de sleutel in een chip die niet te kopiëren is.

## Resultaat

{: .todo }
> Per test: de datum, de actieve policies, het resultaat (geslaagd, geblokkeerd of niet uitvoerbaar) en het bewijs. Werk daarna sectie 6.8 van [MFA-methoden]({{ '/theorie/mfa-methoden/' | relative_url }}) en de rij WHFB in sectie 10.6 van de [scorekaart]({{ '/resultaten/scorekaart/' | relative_url }}) bij.

| # | Test | Datum | Policies | Resultaat | Bewijs |
|---|---|---|---|---|---|
| 1 | AiTM-proxy tegen WHFB | 10/12/2026 | Geen | **Mislukt**: afgebroken met AADSTS135004 op `login.microsoft.com/common/fido/get`; geen bruikbare sessie | Figuren 20.1 tot 20.3 |
| 2 | Terugval op het wachtwoord | 10/12/2026 | Geen | **Geslaagd** zonder policy: wachtwoord volstond, geen MFA gevraagd; cookie-replay opende Microsoft 365. Met `28-CA-PhishResistant`: de gestolen sessie werd **geblokkeerd**; bij een nieuwe aanval werd het wachtwoord **onderschept**, maar strandde de overname op `certauth` | Figuren 20.4 tot 20.13 |
| 3 | PRT-cookie op een ander toestel | | | | |
| 4 | Eigen Hello-sleutel registreren | | | | |
| 5 | PIN resetten | | | | |
