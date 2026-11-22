---
title: "PB-13 Refresh-token naar een andere client (FOCI)"
nav_order: 13
parent: "Playbooks"
---

# PB-13 Refresh-token naar een andere client (FOCI)

| | |
|---|---|
| **Pad** | B (protocoltest OAuth 2.0) |
| **Doel** | Tonen dat een refresh-token van één Microsoft-client inwisselbaar is voor tokens van een andere client, met andere scopes |
| **Tooling** | roadtx |
| **Waar** | Attacker Windows |
| **Status** | Getest — geslaagd met Teams als startclient (Teams naar Office); geweigerd met Azure CLI |
| **Bouwt voort op** | [PB-04]({{ '/playbooks/pb-04-refresh-token-replay/' | relative_url }}) |
| **Testplan** | 3.8 |

## Achtergrond

Volgens de OAuth-standaard hoort een refresh-token bij één client. Microsoft wijkt daarvan af voor een groep eigen applicaties, de *family of client IDs* (FOCI): een refresh-token van één lid werkt voor alle leden. Azure CLI, Teams en Office horen bij die groep.

## Startcondities

Attacker Windows-VM; een geldig refresh-token in `.roadtools_auth`, verkregen met de Azure CLI-client (zoals in PB-04 of PB-11).

{: .todo }
> Datum en actieve policies invullen.

## Uitvoering

**1. Uitgangspunt vastleggen.**

```
roadtx gettokens -u 28_tu_token@aplab.be -p '<wachtwoord>' -c azcli -r msgraph
roadtx describe -f .roadtools_auth
```

Noteer `appid` en `scp`.

**2. Inwisselen voor een andere client.**

```
roadtx refreshtokento -c msteams -r msgraph
roadtx describe -f .roadtools_auth
```

Noteer opnieuw `appid` en `scp` en vergelijk.

**3. Herhalen met een ander doel**, bijvoorbeeld Office of Outlook (`roadtx listaliases` toont de beschikbare namen) en met een andere resource (`-r outlook`).

**4. Controletest met een client buiten de familie.** Gebruik de client-ID van een Microsoft-app die niet tot FOCI hoort, bijvoorbeeld Microsoft Graph Command Line Tools (`14d82eec-204b-4c2f-b7e8-296a70dab67e`):

```
roadtx refreshtokento -c 14d82eec-204b-4c2f-b7e8-296a70dab67e -r msgraph
```

{: .note }
> Bewaar vóór stap 2 een kopie van `.roadtools_auth`; elk commando overschrijft het bestand. Controleer de opties met `roadtx refreshtokento -h`.

## Resultaat

**Geslaagd met Teams als startclient; niet met Azure CLI (22/11/2026).** De test is anders verlopen dan onder Uitvoering beschreven. Het uitgangspunt was telkens een refresh-token uit de device-code-flow voor `28_tu_whbf` (PB-11), en het inwisselen gebeurde rechtstreeks bij het token-endpoint met `Invoke-RestMethod`.

| Refresh-token van | Ingewisseld voor | `foci` in het antwoord | Resultaat |
|---|---|---|---|
| Azure CLI (`04b07795-…`) | Azure CLI (zelfde client) | leeg | Geslaagd |
| Azure CLI (`04b07795-…`) | Teams (`1fec8e78-…`) | — | Geweigerd: `AADSTS70000` |
| Teams (`1fec8e78-…`) | Teams (zelfde client) | `1` | Geslaagd |
| Teams (`1fec8e78-…`) | Office (`d3590ed6-52b3-4102-aeff-aad2292ab01c`) | — | **Geslaagd**, zonder nieuwe aanmelding |
| Teams (`1fec8e78-…`) | Microsoft Graph Command Line Tools (`14d82eec-204b-4c2f-b7e8-296a70dab67e`), buiten de familie | — | Geweigerd: `AADSTS70000` |
| Teams (`1fec8e78-…`) | Azure CLI (`04b07795-…`) | — | Geweigerd: `AADSTS70000` |

Het refresh-token van Teams is een familietoken (`foci: 1`) en levert bij Office een access-token op met de scopes van Office. Die lijst is breder dan die van Teams en bevat onder meer `Directory.AccessAsUser.All`, `Directory.Read.All`, `Group.ReadWrite.All`, `Files.ReadWrite.All`, `Mail.ReadWrite`, `Mail.Send`, `Sites`- en `Printer`-rechten en `User.Read.All` (figuur 13.3). Het slachtoffer heeft alleen een aanmelding bij "Microsoft Teams" goedgekeurd.

Het refresh-token van Azure CLI is in deze tenant geen familietoken en blijft aan zijn client gebonden. De details van die mislukte poging staan onder "Wat niet lukte".

![Figuur 13.3 — foci: 1 voor het Teams-token; inwisselen voor Office geeft de scopes van Office]({{ '/assets/img/pb13-03-teams-naar-office.png' | relative_url }})

De gebruikte aanvragen, op de attacker, na `roadtx auth --device-code -c msteams -r msgraph`:

```
$rt = (Get-Content .roadtools_auth | ConvertFrom-Json).refreshToken

# zelfde client: is het een familietoken?
$a = Invoke-RestMethod -Method Post -Uri https://login.microsoftonline.com/aplab.be/oauth2/v2.0/token -Body @{client_id='1fec8e78-bce4-4aaf-ab1b-5451cc387264'; grant_type='refresh_token'; refresh_token=$rt; scope='https://graph.microsoft.com/.default offline_access'}
"foci: $($a.foci)"

# andere client uit de familie: Office
$b = Invoke-RestMethod -Method Post -Uri https://login.microsoftonline.com/aplab.be/oauth2/v2.0/token -Body @{client_id='d3590ed6-52b3-4102-aeff-aad2292ab01c'; grant_type='refresh_token'; refresh_token=$rt; scope='https://graph.microsoft.com/.default offline_access'}
$b.scope
```

**Controletests (22/11/2026, 14:55 UTC).** Hetzelfde Teams-token is geweigerd voor een client buiten de familie en voor Azure CLI, telkens met `invalid_grant` en `AADSTS70000` (figuur 13.4). Het inwisselen werkt dus alleen binnen de familie, en Azure CLI gedraagt zich in deze tenant in beide richtingen als een client daarbuiten: het geeft geen familietoken uit en aanvaardt er ook geen.

![Figuur 13.4 — Het Teams-token wordt geweigerd voor een client buiten de familie en voor Azure CLI]({{ '/assets/img/pb13-04-controletests.png' | relative_url }})

## Waarom

De OAuth-standaard bindt een refresh-token aan de client waarvoor het is uitgegeven (RFC 6749, sectie 6). Microsoft wijkt daarvan af voor een groep eigen applicaties: hun refresh-token is een familietoken dat bij elke client van de groep inwisselbaar is. Entra meldt dat zelf met het veld `foci` in het tokenantwoord.

Gevolg voor een aanvaller: wie één familietoken buitmaakt, krijgt de som van de rechten van alle clients in de familie. De scopes van het oorspronkelijke token en de applicatienaam die het slachtoffer zag, begrenzen de schade niet. In deze test keurde het slachtoffer "Microsoft Teams" goed en kreeg de aanvaller daarna ook de rechten van Office.

Niet elke Microsoft-client hoort bij de familie. Azure CLI gaf in deze tenant geen familietoken en aanvaardde er ook geen, hoewel de literatuur die client als lid vermeldt. De reden is niet vastgesteld. Voor de aanvaller betekent het dat de beheerscopes van Azure CLI (PB-11, run 1) niet via een Teams-token te bereiken zijn; daarvoor is een aparte device-code-aanmelding met Azure CLI nodig.

## Wat niet lukte

**De wachtwoord-flow voor `28_tu_token` (22/11/2026).** Stap 1 zoals hierboven beschreven werd geblokkeerd door een Conditional Access-policy uit de eerdere verdedigingstests. Als uitgangspunt is daarom een refresh-token uit de device-code-flow gebruikt (PB-11), voor `28_tu_whbf`, met `28-CA-BlockDeviceCode` uitgeschakeld.

Het sign-in log van `28_tu_token` (interactive, 22/11/2026 15:23:32) toont foutcode 53003, "The access policy does not allow token issuance", met `28-CA-BlockUnknownPlatform` als policy met resultaat Failure. Zie [PB-14]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}).

**Eerste poging om in te wisselen (22/11/2026, 14:29 UTC).**

```
PS> roadtx auth --device-code -c azcli -r msgraph
Tokens were written to .roadtools_auth
PS> roadtx refreshtokento -c msteams -r msgraph
Requesting token for resource https://graph.microsoft.com/
Error during authentication: AADSTS70000: Provided grant is invalid or malformed.
```

Het bestand `.roadtools_auth` bleef ongewijzigd: `roadtx describe` toont daarna nog het token van Microsoft Azure CLI. Het refresh-token van Azure CLI is dus niet aanvaard voor de Teams-client.

![Figuur 13.1 — Het inwisselen voor de Teams-client faalt met AADSTS70000]({{ '/assets/img/pb13-01-poging1-aadsts70000.png' | relative_url }})

Het sign-in log (non-interactive, 22/11/2026 15:29:36) toont voor deze aanvraag: Status Failure, Sign-in error code 70000, "Provided grant is invalid or malformed", met als toelichting "Developer error - the app is attempting to sign in without the necessary or correct authentication parameters". De aanvraag hoort bij dezelfde sessie als het device-code-token. Er is geen Conditional Access-blokkade gemeld: Entra beschouwt de aanvraag zelf als ongeldig.

**Rechtstreekse aanvraag zonder roadtx (22/11/2026, 14:40 UTC).** Om roadtx als oorzaak uit te sluiten is hetzelfde refresh-token rechtstreeks aan het token-endpoint aangeboden met `Invoke-RestMethod` (`grant_type=refresh_token`, scope `https://graph.microsoft.com/.default offline_access`):

| Test | `client_id` | Resultaat |
|---|---|---|
| A | Azure CLI (`04b07795-…`), de client van het token | Geslaagd. Scopes van Azure CLI. Het veld `foci` in het antwoord is leeg. |
| B | Teams (`1fec8e78-…`) | Geweigerd: `invalid_grant`, `AADSTS70000: Provided grant is invalid or malformed` |

![Figuur 13.2 — Test A slaagt zonder foci-veld; test B wordt geweigerd]({{ '/assets/img/pb13-02-rechtstreekse-aanvraag.png' | relative_url }})

De fout ligt dus niet aan roadtx. Entra geeft bij dit refresh-token geen `foci`-veld mee: het is geen familietoken en werkt alleen voor de client waarvoor het is uitgegeven. Dat verklaart ook waarom `roadtx refreshtokento -r msgraph` met dezelfde client slaagde (PB-11, stap 5), en vermoedelijk waarom TokenTacticsV2 in PB-04 dezelfde foutcode gaf: die tool gebruikt standaard een andere client dan roadtx. Die fout is toen toegeschreven aan het bestandsformaat.

Waarom Entra hier geen familietoken uitgeeft, is niet vastgesteld. De literatuur beschrijft Azure CLI als lid van de familie.

De controle met Teams als startclient (zie Resultaat) toont dat het aan de client ligt en niet aan de tenant of de device-code-flow: een Teams-token is wel een familietoken.

## Bewijs

{: .todo }
> Screenshots van `roadtx describe` vóór en na, en van de fout in stap 4.
