---
title: "PB-11 Device code phishing"
nav_order: 11
parent: "Playbooks"
---

# PB-11 Device code phishing

| | |
|---|---|
| **Pad** | B (protocoltest OAuth 2.0) |
| **Doel** | Tonen dat de device-code-flow de tokens aflevert bij wie de flow startte, niet bij wie aanmeldt |
| **Tooling** | roadtx |
| **Waar** | Attacker Windows (flow starten), Victim Windows 11 (code invoeren) |
| **Status** | Getest — geslaagd (twee runs: Azure CLI en Teams) |
| **Verdediging** | [PB-12]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }}) |
| **Testplan** | 3.1 en 3.2 |

## Startcondities

- Attacker Windows-VM met roadtx; geen verdedigingspolicies actief voor de device-code-flow.
- Slachtoffer: `28_tu_whbf`, aangemeld op de victim met WHFB.
- Datum van de eerste run: 22/11/2026.

- Conditional Access: volgens het sign-in log is op deze aanmelding geen enkele policy toegepast. `28-CA-TokenProtection` geldt wel voor `28_tu_whbf`, maar alleen voor Exchange Online en SharePoint Online, niet voor Microsoft Graph.

{: .todo }
> De roadtx-versie (`py -3.12 -m pip show roadtx`) invullen.

## Uitvoering

**1. Aanvaller start de flow.** Op de attacker:

```
roadtx auth --device-code -c azcli -r msgraph
```

roadtx toont een URL (`https://login.microsoft.com/device`) en een gebruikerscode, en blijft wachten. De code is ongeveer 15 minuten geldig.

Werk in een eigen map (bv. `C:\Users\attacker\oauth`) en niet in `C:\Windows\System32`: roadtx schrijft `.roadtools_auth` in de huidige map.

**2. Slachtoffer voert de code in.** Op de victim, in de browser van `28_tu_whbf`: open de URL, tik de code in, bevestig de aanmelding. In een echte aanval komt de code via een phishingmail; hier geven we ze zelf door.

Let op wat het slachtoffer ziet: de echte Microsoft-pagina, de naam van de applicatie ("Microsoft Azure CLI") en of er om MFA of WHFB gevraagd wordt.

**3. Aanvaller ontvangt de tokens.** roadtx meldt dat de tokens naar `.roadtools_auth` geschreven zijn.

```
roadtx describe -f .roadtools_auth
```

**4. Tokens gebruiken.** Op de attacker:

```
$t = (Get-Content .roadtools_auth | ConvertFrom-Json).accessToken
Invoke-RestMethod -Headers @{Authorization = "Bearer $t"} -Uri https://graph.microsoft.com/v1.0/me
```

**5. Refresh-token gebruiken**, om te tonen dat de toegang blijft:

```
roadtx refreshtokento -r msgraph
```

## Resultaat

**Geslaagd (22/11/2026).** Stap 1 tot 3 zijn uitgevoerd. Uitvoer van roadtx op de attacker:

```
Requesting token for resource https://graph.microsoft.com/
To sign in, use a web browser to open the page https://login.microsoft.com/device and enter the code <code> to authenticate.
Tokens were written to .roadtools_auth
```

**Wat het slachtoffer zag.** Eén tabblad met de vraag om de code in te voeren (figuur 11.12). De link `https://login.microsoft.com/device` leidt door naar `https://login.microsoftonline.com/common/oauth2/deviceauth`: de echte aanmeldpagina van Microsoft, met een geldig certificaat. De pagina waarschuwt wel: "Zodra u de code hebt ingevoerd die wordt weergegeven op uw app of apparaat, heeft deze toegang tot uw account. Voer geen codes in uit bronnen die u niet vertrouwt." De pagina toont op dit punt niet welke applicatie of welk toestel de toegang krijgt.

Het volgende scherm doet dat wel (figuur 11.13): "U meldt zich aan bij **Microsoft Azure Cross-platform Command Line Interface** op een ander apparaat dat zich in **België** bevindt. Sluit deze pagina als u dit niet doet." Een oplettende gebruiker die geen Azure CLI gebruikt, kan hier afhaken. Het is een aanwijzing, geen bescherming:

- De aanvaller kiest zelf de client. Dat is getest: met `roadtx auth --device-code -c msteams -r msgraph` staat op hetzelfde scherm "U meldt zich aan bij **Microsoft Teams**" (figuur 11.14), een naam die een slachtoffer wel verwacht.
- De locatie is die van het toestel van de aanvaller. In dit lab is dat België, hetzelfde land als het slachtoffer; een aanvaller kan dat nabootsen met een VPN.
- Een legitieme device-code-aanmelding toont exact hetzelfde scherm.

**Goedkeuringsscherm.** Na het wachtwoord (figuur 11.15) volgt in beide runs een apart scherm, "Aanmelden op een ander apparaat goedkeuren" (figuur 11.16). Het noemt het account, de applicatie en de gemeente en het land van het andere toestel, en zegt uitdrukkelijk: keur dit niet goed als u de toepassing, de locatie of het domein niet herkent, de aanmelding niet zelf vanaf een extern apparaat startte, of onverwacht een code kreeg via e-mail of een berichtenplatform. De knop "Dit heb ik niet gedaan" is de gemarkeerde standaardkeuze; "Goedkeuren" is de grijze knop.

Dit is de sterkste rem die Microsoft in de flow heeft gebouwd: het scherm beschrijft de phishingaanval letterlijk en stuurt de gebruiker naar weigeren. Het blijft een beslissing van de gebruiker. Wie op "Goedkeuren" klikt, geeft de tokens aan de aanvaller; een technische blokkade is er alleen met Conditional Access (PB-12).

**Slotpagina.** Na het goedkeuren ziet het slachtoffer: "U hebt u aangemeld bij de Microsoft Teams-toepassing op uw apparaat. U kunt dit venster nu sluiten." (figuur 11.19). De pagina spreekt van "uw apparaat", terwijl het toestel van de aanvaller is. Er opent geen Teams en er verandert niets op de victim; voor het slachtoffer is er geen teken dat er iets misging.

**Tweede run met Microsoft Teams als client.** Na "Goedkeuren" kreeg roadtx opnieuw tokens. Vergelijking van de twee access-tokens:

| Claim | Run 1: Azure CLI | Run 2: Teams |
|---|---|---|
| `app_displayname` | Microsoft Azure CLI | Microsoft Teams |
| `appid` | `04b07795-8ddb-461a-bbee-02f9e1bf7b46` | `1fec8e78-bce4-4aaf-ab1b-5451cc387264` |
| `aud` | `https://graph.microsoft.com/` | `https://graph.microsoft.com/` |
| `amr` | `pwd` | `pwd` |
| `scp` | Beheer van de directory: `User.ReadWrite.All`, `Group.ReadWrite.All`, `Application.ReadWrite.All`, … | Gegevens van de gebruiker: `Mail.ReadWrite`, `Mail.Send`, `Files.ReadWrite.All`, `Sites.ReadWrite.All`, `Calendars.ReadWrite`, `ChannelMessage.Send`, `Notes.ReadWrite.All`, … |
| Geldigheid (`iat` → `exp`) | ongeveer 69 minuten | ongeveer 79 minuten |

De aanvaller kiest met de client niet alleen de naam die het slachtoffer ziet, maar ook de scopes die hij krijgt. Azure CLI geeft toegang tot het beheer van gebruikers, groepen en applicaties; Teams geeft toegang tot mail, bestanden, agenda en chat. In geen van beide gevallen krijgt het slachtoffer een overzicht van die rechten te zien. Welke rechten de aanvaller daarna via het refresh-token van één client bij andere clients kan ophalen, test [PB-13]({{ '/playbooks/pb-13-foci/' | relative_url }}).

Daarna moest `28_tu_whbf` zich aanmelden met het wachtwoord. Er werd geen MFA en geen WHFB gevraagd; WHFB werd alleen aangeboden om de gegevens automatisch in te vullen.

**Het token van de aanvaller** (`roadtx describe -f .roadtools_auth`):

| Claim | Waarde | Betekenis |
|---|---|---|
| `upn` | `28_tu_whbf@aplab.be` | Het token staat op naam van het slachtoffer |
| `app_displayname` / `appid` | Microsoft Azure CLI / `04b07795-8ddb-461a-bbee-02f9e1bf7b46` | De client die de aanvaller koos |
| `aud` | `https://graph.microsoft.com/` | Geldig voor Microsoft Graph |
| `amr` | `pwd` | Alleen een wachtwoord; geen MFA-bewijs in het token |
| `scp` | `Application.ReadWrite.All`, `AppRoleAssignment.ReadWrite.All`, `AuditLog.Read.All`, `DelegatedPermissionGrant.ReadWrite.All`, `Directory.AccessAsUser.All`, `Group.ReadWrite.All`, `SubjectNameRegistration.ReadWrite`, `User.Read.All`, `User.ReadWrite.All` | Ruime, vooraf toegekende scopes; geen toestemmingsscherm |
| `wids` | `9f06204d-…` | De rol "Microsoft Entra Joined Device Local Administrator" uit de labopzet |
| `iat` → `exp` | ongeveer 69 minuten | Geldigheid van het access-token |
| `alg` | RS256 | Handtekening van het token |

Naast het access-token kreeg de aanvaller een refresh-token.

**Stap 4: het token gebruiken.** De aanroep van `https://graph.microsoft.com/v1.0/me` vanaf de attacker gaf het profiel van het slachtoffer terug:

```
displayName       : 28_tu_whbf
mail              : 28_tu_whbf@aplab.be
userPrincipalName : 28_tu_whbf@aplab.be
id                : 073802b7-7c41-4e86-a352-19b0d90f116b
```

De `id` is dezelfde als de `oid` in het token. Graph aanvaardt het token dus als een geldige sessie van het slachtoffer.

**Stap 5: het refresh-token gebruiken.**

```
PS> roadtx refreshtokento -r msgraph
Requesting token for resource https://graph.microsoft.com/
Tokens were written to .roadtools_auth
```

De aanvaller kreeg een nieuw access-token zonder dat het slachtoffer nog iets moest doen. De toegang blijft dus bestaan na de 69 minuten van het eerste token, zolang het refresh-token geldig is.

**Sign-in log in Entra.** De aanmelding staat onder *User sign-ins (interactive)* (Users → `28_tu_whbf` → Sign-in logs):

| Veld | Waarde |
|---|---|
| Datum | 22/11/2026, 14:06:29 |
| Status | Success |
| Authentication requirement | Single-factor authentication |
| Application | Microsoft Azure CLI (`04b07795-8ddb-461a-bbee-02f9e1bf7b46`) |
| Resource | Microsoft Graph |
| Client app | Mobile Apps and Desktop clients |
| Authentication Protocol | Device Code |
| Original transfer method | Device code flow |
| Token Protection - Sign In Session | None |
| Continuous access evaluation | No |
| User agent | Edge 157 op Windows (de browser van het slachtoffer) |
| Session ID | `00ab3c0a-f31a-936e-4d4c-6f9b94411283` |

Wat het log toont:

- De aanmelding is correct herkend als device-code-flow. Een verdediger kan er dus op filteren en er een policy op zetten (PB-12).
- De user agent is de browser van het slachtoffer, niet roadtx. In deze regel is niets te zien van het toestel dat de tokens kreeg.
- De Session ID is dezelfde als de `sid`-claim in het token van de aanvaller: het log en het buitgemaakte token horen bij dezelfde sessie.
- Er was geen MFA vereist en de sessie is niet aan een toestel gebonden.

**Device info van dezelfde regel.**

| Veld | Waarde |
|---|---|
| Device ID | leeg |
| Browser | Edge 157.0.0 |
| Operating System | leeg |
| Compliant | No |
| Managed | No |
| Join Type | leeg |

Entra koppelt de aanmelding aan geen enkel toestel, ook niet aan de Entra-joined victim. Dat past bij wat het slachtoffer zag: geen automatische aanmelding via de PRT, maar een wachtwoordprompt.

**Conditional Access.** Geen policy toegepast op deze aanmelding.

**Vergelijking met een gebonden sessie.** Onder *User sign-ins (non-interactive)* staat rond hetzelfde tijdstip (14:12:51) een aanmelding van de victim zelf, voor Microsoft Defender Platform. Die hoort niet bij de aanval, maar toont het verschil:

| Veld | Device-code-sessie (aanvaller) | Achtergrondaanmelding victim |
|---|---|---|
| Application | Microsoft Azure CLI | Microsoft Defender Platform |
| Incoming token type | None | Primary refresh token |
| Token Protection - Sign In Session | None | Bound |
| Session ID | `00ab3c0a-…` | `009bd2ba-…` |

De sessie van het toestel is aan de PRT en het toestel gebonden; de sessie die de aanvaller via de device-code-flow kreeg niet.

**Het refresh-token in het log (stap 5).** Onder *User sign-ins (non-interactive)* staat de regel van `roadtx refreshtokento`:

| Veld | Interactieve regel (slachtoffer) | Non-interactive regel (aanvaller) |
|---|---|---|
| Datum | 22/11/2026, 14:06:29 | 22/11/2026, 14:14:31 |
| Application | Microsoft Azure CLI | Microsoft Azure CLI |
| Session ID | `00ab3c0a-…` | `00ab3c0a-…` |
| Authentication Protocol | Device Code | None |
| Original transfer method | Device code flow | Device code flow |
| Token Protection - Sign In Session | None | Unbound (statusCode: 1002) |
| Authentication requirement | Single-factor | Single-factor |
| User agent | Edge 157 op Windows | `python-requests/2.34.2` |

Wat dit toont:

- **Hier wordt de aanvaller zichtbaar.** De user agent `python-requests` is roadtx. Binnen één sessie wisselt de user agent van een browser naar een Python-script; dat is een bruikbaar detectiesignaal.
- **De herkomst blijft aan de sessie hangen.** Ook bij het latere gebruik van het refresh-token vermeldt Entra "Original transfer method: Device code flow". Een verdediger kan dus ook achteraf alle tokens terugvinden die uit een device-code-aanmelding voortkomen.
- **De sessie is uitdrukkelijk ongebonden.** Entra markeert ze als "Unbound", tegenover "Bound" bij de PRT-sessie van het toestel.

**IP-adres.** Beide regels tonen exact hetzelfde IP-adres. Dat is een eigenschap van het lab: attacker en victim zitten achter dezelfde internetverbinding. In een echte aanval staat de aanvaller op een ander netwerk en zou het adres tussen de twee regels verschillen, wat naast de user agent een tweede detectiesignaal is. Dat verschil is in dit lab niet aan te tonen.

**Windows Hello op de aanmeldpagina is hier geen tweede factor.** De Windows Hello-prompt die het slachtoffer kreeg, komt van de wachtwoordbeheerder van Edge: die ontgrendelt het opgeslagen wachtwoord en vult het in. Naar Entra gaat nog steeds alleen een wachtwoord, en `amr` blijft `pwd`.

{: .todo }
> Optioneel, variant met een sterke factor: een aanmelding waarbij geen wachtwoordpagina verschijnt, via de PRT van het toestel (accountkiezer in Edge) of via "Aanmeldingsopties" → Windows Hello of beveiligingssleutel. Alleen dan kan `amr` een MFA-bewijs bevatten dat de aanvaller erft. In de eerste run herkende Entra het toestel niet (lege Device ID), dus het is niet zeker dat dit in de huidige opstelling lukt.

## Waarom

De flow is ontworpen voor toestellen zonder browser. De aanmelding gebeurt op een ander toestel dan het toestel dat de tokens krijgt, en niets bindt die twee aan elkaar. Het slachtoffer deed alles op de echte Microsoft-pagina; de tokens gingen naar de attacker, die alleen de flow startte en het token-endpoint bevroeg.

Twee bijkomende bevindingen uit deze run:

- **Geen MFA gevraagd.** Voor dit account stond op het moment van de test geen policy aan die MFA eist voor Microsoft Graph via Azure CLI. De aanval slaagde dus met alleen het wachtwoord van het slachtoffer, dat de aanvaller zelf nooit zag.
- **Ruime scopes zonder toestemming.** Azure CLI is een eigen client van Microsoft met vooraf toegekende rechten. Het slachtoffer kreeg geen overzicht van wat de applicatie mag.

Dat ook een phishing-resistente factor de aanval niet stopt, is met deze run nog niet aangetoond; daarvoor dient de variant met WHFB.

## Wat niet lukte

Niets; alle vijf de stappen slaagden. Opmerking: de eerste run gebeurde vanuit `C:\Windows\System32`, waardoor `.roadtools_auth` daar terechtkwam.

## Bewijs

Alle screenshots dateren van 22/11/2026.

**Het token van de aanvaller.**

![Figuur 11.1 — roadtx ontvangt de tokens; begin van het gedecodeerde access-token met amr "pwd" en de scopes]({{ '/assets/img/pb11-01-token-deel1.png' | relative_url }})

![Figuur 11.2 — Vervolg van het token: sid, upn en de rollen (wids)]({{ '/assets/img/pb11-02-token-deel2.png' | relative_url }})

**Het token gebruiken.**

![Figuur 11.3 — Graph geeft het profiel van het slachtoffer terug aan de attacker]({{ '/assets/img/pb11-03-graph-me.png' | relative_url }})

![Figuur 11.4 — Het refresh-token levert een nieuw access-token op]({{ '/assets/img/pb11-04-refreshtokento.png' | relative_url }})

**Sign-in log: de aanmelding van het slachtoffer (interactive).**

![Figuur 11.5 — Single-factor, Microsoft Azure CLI naar Microsoft Graph]({{ '/assets/img/pb11-05-log-interactief-1.png' | relative_url }})

![Figuur 11.6 — Authentication Protocol "Device Code", Token Protection "None", user agent Edge]({{ '/assets/img/pb11-06-log-interactief-2.png' | relative_url }})

![Figuur 11.7 — Device info: geen Device ID, niet beheerd]({{ '/assets/img/pb11-07-log-device-info.png' | relative_url }})

**Sign-in log: het refresh-token van de aanvaller (non-interactive).**

![Figuur 11.8 — Zelfde Session ID als de aanmelding van het slachtoffer]({{ '/assets/img/pb11-10-log-refresh-1.png' | relative_url }})

![Figuur 11.9 — Original transfer method "Device code flow", "Unbound", user agent python-requests]({{ '/assets/img/pb11-11-log-refresh-2.png' | relative_url }})

**Ter vergelijking: de gebonden sessie van de victim (Microsoft Defender Platform).**

![Figuur 11.10 — Andere Session ID, applicatie Microsoft Defender Platform]({{ '/assets/img/pb11-08-log-defender-1.png' | relative_url }})

![Figuur 11.11 — Incoming token type "Primary refresh token", Token Protection "Bound"]({{ '/assets/img/pb11-09-log-defender-2.png' | relative_url }})

**Wat het slachtoffer ziet.**

![Figuur 11.12 — De codepagina op het echte Microsoft-domein, met de waarschuwing over onbetrouwbare bronnen]({{ '/assets/img/pb11-12-codepagina.png' | relative_url }})

![Figuur 11.13 — Het aanmeldscherm noemt de applicatie en het land van het andere toestel]({{ '/assets/img/pb11-13-aanmeldscherm.png' | relative_url }})

![Figuur 11.14 — Zelfde scherm met Microsoft Teams als client: de aanvaller kiest de naam]({{ '/assets/img/pb11-14-aanmeldscherm-teams.png' | relative_url }})

![Figuur 11.15 — De wachtwoordpagina; alleen een wachtwoord wordt gevraagd]({{ '/assets/img/pb11-15-wachtwoordpagina.png' | relative_url }})

![Figuur 11.16 — Het goedkeuringsscherm waarschuwt uitdrukkelijk voor onverwachte codes]({{ '/assets/img/pb11-16-goedkeuringsscherm.png' | relative_url }})

**Het token uit de run met Teams.**

![Figuur 11.17 — Access-token met Microsoft Teams als client, amr "pwd"]({{ '/assets/img/pb11-17-token-teams-deel1.png' | relative_url }})

![Figuur 11.18 — De scopes van de Teams-client: mail, bestanden, agenda en chat]({{ '/assets/img/pb11-18-token-teams-deel2.png' | relative_url }})

In figuur 11.17 is het publieke IP-adres onleesbaar gemaakt.

**De slotpagina.**

![Figuur 11.19 — Na het goedkeuren: "U hebt u aangemeld bij de Microsoft Teams-toepassing op uw apparaat"]({{ '/assets/img/pb11-19-slotpagina.png' | relative_url }})

In figuur 11.1 is het publieke IP-adres (`ipaddr`) onleesbaar gemaakt.
