---
title: "Valkuilen"
nav_order: 6
parent: "Lab"
---

# Valkuilen

Problemen die we tegenkwamen, met oorzaak en oplossing. De nummers 1 tot 22 komen uit Pad B, 23 tot 29 uit [Pad A]({{ '/paden/pad-a/' | relative_url }}) (Evilginx).

| # | Valkuil | Oorzaak | Oplossing |
|---|---|---|---|
| 1 | Twijfel over het MDM-gebruikersbereik | Stond al op "All" in de gedeelde tenant | Niet aanpassen; policies op de eigen groep scopen |
| 2 | Temporary Access Pass werkte niet | Policy niet actief | Authentication methods policy voor TAP inschakelen |
| 3 | roadtx faalde bij de eerste aanmelding | Tijdelijk wachtwoord bij een nieuw account | Wachtwoord eerst wijzigen via myaccount.microsoft.com |
| 4 | Geen lokale adminrechten na Entra-join | Standaardgedrag | Rol "Microsoft Entra Joined Device Local Administrator"; volledig af- en aanmelden |
| 5 | OOBE dwong een Microsoft-account af | Netwerkverbinding tijdens OOBE | Netwerkadapter loskoppelen vóór de eerste start |
| 6 | Geen PIN-prompt na Entra-join | Geen actieve WHFB-policy | Policy aanmaken in Intune en laten synchroniseren |
| 7 | `pip` niet herkend | Python Install Manager zet `Scripts` niet op PATH | `py -3.12 -m pip` of PATH handmatig aanvullen |
| 8 | Bouwfout bij roadtx (`zstandard`) | Geen kant-en-klaar pakket voor nieuwe Python-versies | Python 3.12 gebruiken |
| 9 | `py -m roadtx` werkt niet | Geen `__main__.py` | `roadtx` rechtstreeks aanroepen |
| 10 | TokenTacticsV2 "not digitally signed" | Mark of the Web | `Get-ChildItem -Recurse \| Unblock-File` |
| 11 | TokenTacticsV2: pad niet gevonden | Dubbele mapnesteling in de ZIP | Het binnenste pad gebruiken |
| 12 | AADInternals niet zichtbaar | Gescheiden modulemappen voor PowerShell 5.1 en 7 | Altijd `pwsh` gebruiken, `-Scope AllUsers` |
| 13 | `Get-AADIntUserPRTKeys -CloudAP` bestaat niet | Hernoemd vanaf v0.9.7 | `Get-AADIntUserPRTKeysFromCloudAP` |
| 14 | `Set-MpPreference` zonder effect | Tamper Protection | Exclusies alleen via Intune |
| 15 | Helper-programma verwijderd ondanks exclusie | Willekeurige naam; temp-mappen niet uitgesloten | Vier paden uitsluiten; module daarna opnieuw installeren |
| 16 | `roadtx -u ...` geeft "invalid choice" | Subcommando ontbreekt | `roadtx gettokens -u ...` |
| 17 | MS Graph-token via BrowserCore faalt | Redirect-incompatibiliteit AADInternals v0.9.8 met PowerShell 7 | Niet opgelost; Exchange Online en Intune MDM werken |
| 18 | `Invoke-RefreshToMSGraphToken` geeft AADSTS70000 | Tokenformaat van roadtx | `roadtx refreshtokento` gebruiken |
| 19 | Token Protection blokkeert niets | Aanvraag niet als Windows herkend | Bij tests `-ua` met een Windows-user-agent; als verdediging onbekende platformen blokkeren |
| 20 | Maar één regel in het aanmeldlogboek | Non-interactive aanmeldingen worden gegroepeerd en lopen achter | Regel openklappen; tot 15 minuten wachten |
| 21 | Registratie lukt ondanks MFA-policy | Oud token in `.roadtools_auth` | Bestand verwijderen vóór een hertest |
| 22 | Policy lijkt niet te werken direct na aanmaken | Policy nog niet actief | Enkele minuten wachten; tijdstip van aanmaken noteren |
| 23 | Evilginx laadt de phishlet niet | Het bestand heette `.yml`; Evilginx leidt de naam van de phishlet af van de bestandsnaam, niet van het veld `name:` | Het bestand `.yaml` noemen, met de gewenste naam |
| 24 | De aanmelding via de proxy loopt vast na de gebruikersnaam | Phishlet-drift: de minimale o365-phishlet van jamescullum handelt het element `desktopSso` niet af. Microsoft wijzigt de aanmeldflow vaak | De versie van An0nUD4Y werkt. Die repository is intussen door GitHub offline gehaald; een onderhouden versie loopt via de docent |
| 25 | "Failed to set cookie ESTSAUTH" bij de cookie-replay | De cookies werden geïmporteerd op de landingspagina van office.com, of het JSON-blok was onvolledig gekopieerd | Importeren terwijl de browser op `login.microsoftonline.com` staat; de terminal maximaliseren en het volledige blok kopiëren |
| 26 | Edge toont "Web Page Blocked" | SmartScreen markeert het phishingdomein na herhaald gebruik. Dat is zelf een verdedigingslaag en dus een bevinding | Op de lab-VM SmartScreen uitzetten om verder te testen |
| 27 | De proxy komt niet tot bij SMS of push | De tenant dwong certificaat-eerst (CBA) af voor iedereen; de flow loopt dan via `certauth.login.microsoftonline.com` en breekt daar | De testaccounts via een security-groep uit de CBA-eis halen. Opgelet: zo'n uitsluiting kan de hele MFA-eis wegnemen; los dat op met een aparte Conditional Access-policy die gewone MFA vereist |
| 28 | Er verschijnt geen nieuwe pushmelding ("previously satisfied") | Onthouden MFA of een bestaande sessie; ook een PRT of SSO op de victim kan meespelen | Conditional Access-policy op de testgroep met Require MFA en Sign-in frequency = Every time; de victim niet joinen en geen account aangemeld laten |
| 29 | Tijd verloren aan DuckDNS, certbot en Let's Encrypt | Evilginx 3.3.0 gebruikt geen handmatig geplaatst Let's Encrypt-certificaat | Starten met `-developer`: Evilginx maakt een eigen CA aan, die je op de victim vertrouwt. Het domein via het hosts-bestand van de victim laten verwijzen |
