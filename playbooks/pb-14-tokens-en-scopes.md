---
title: "PB-14 Tokens en scopes inspecteren"
nav_order: 14
parent: "Playbooks"
---

# PB-14 Tokens en scopes inspecteren

| | |
|---|---|
| **Pad** | B (protocoltest OAuth 2.0, met het ID-token voor OIDC) |
| **Doel** | Vastleggen wat een publieke client aan scopes krijgt, hoe de wachtwoord-flow (ROPC) zich gedraagt en wat er in het ID-token staat |
| **Tooling** | roadtx |
| **Waar** | Attacker Windows |
| **Status** | Getest — wachtwoord-flow geblokkeerd door Conditional Access; tokens en ID-token geïnspecteerd |
| **Testplan** | OAuth 3.7; OIDC 4.2 |

## Startcondities

Attacker Windows-VM. Account `28_tu_token` (alleen wachtwoord).

Datum: 22/11/2026. Actief voor `28_tu_token`: `28-CA-BlockUnknownPlatform`, `28-CA-TokenProtection` en `28-CA-DeviceRegMFA` (zie [Tenant en policies]({{ '/lab/tenant-en-policies/' | relative_url }})). De policies zijn bewust niet uitgezet: het resultaat beschrijft de tenant zoals hij op dat moment stond.

## Uitvoering

**1. ROPC.** De flow uit PB-01 en PB-04, nu als bevinding op zich:

```
roadtx gettokens -u 28_tu_token@aplab.be -p '<wachtwoord>' -c azcli -r msgraph
```

**2. Access-token inspecteren.**

```
roadtx describe -f .roadtools_auth
```

Noteer `aud`, `appid`, `scp`, `amr`, `iat` en `exp`.

**3. Wat kan het token?** Enkele Graph-aanroepen met het access-token:

```
$t = (Get-Content .roadtools_auth | ConvertFrom-Json).accessToken
$h = @{Authorization = "Bearer $t"}
Invoke-RestMethod -Headers $h -Uri https://graph.microsoft.com/v1.0/me
Invoke-RestMethod -Headers $h -Uri "https://graph.microsoft.com/v1.0/users?`$top=5"
Invoke-RestMethod -Headers $h -Uri "https://graph.microsoft.com/v1.0/groups?`$top=5"
```

Alleen lezen; de tenant is gedeeld. Noteer per aanroep of ze lukt.

**4. ROPC met een MFA-account.** Zelfde commando voor `28_tu_whbf`, om te zien of Entra de flow weigert zodra MFA vereist is. Noteer de foutcode.

**5. ID-token (OIDC).** Het bestand `.roadtools_auth` bevat ook een `idToken`:

```
$id = (Get-Content .roadtools_auth | ConvertFrom-Json).idToken
roadtx describe -t $id
```

Noteer `iss`, `aud`, `sub`, `exp`, en of er een `nonce` in zit. Vergelijk `aud` met die van het access-token.

## Resultaat

**De wachtwoord-flow is geblokkeerd.** Stap 1 leverde geen tokens op: Conditional Access weigerde de aanvraag met foutcode 53003. De details staan onder "Wat niet lukte". De stappen 2 tot 4 zijn daardoor niet met `28_tu_token` uitgevoerd.

Vergelijking met de eerdere tests:

| Datum | Policies | Wachtwoord-flow met roadtx |
|---|---|---|
| 12/11/2026 (PB-01, PB-04) | Geen verdedigingspolicies actief | Geslaagd: tokens met alleen een wachtwoord |
| 22/11/2026 (dit playbook) | `28-CA-BlockUnknownPlatform` actief | Geblokkeerd (53003) |

**Tokens en scopes.** De inhoud van een access-token van een publieke Microsoft-client is vastgelegd met de tokens uit de device-code-flow ([PB-11]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}), account `28_tu_whbf`):

| Claim | Access-token (Azure CLI) | Access-token (Teams) | ID-token |
|---|---|---|---|
| `aud` | `https://graph.microsoft.com/` | `https://graph.microsoft.com/` | `1fec8e78-bce4-4aaf-ab1b-5451cc387264` (de Teams-client zelf) |
| `iss` | `https://sts.windows.net/23e9bcdc-5cb9-4867-9310-76cc0b462ddc/` | idem | idem |
| `appid` / `azp` | `04b07795-8ddb-461a-bbee-02f9e1bf7b46` | `1fec8e78-bce4-4aaf-ab1b-5451cc387264` | afwezig |
| `scp` | Beheer van de directory (`User.ReadWrite.All`, `Group.ReadWrite.All`, …) | Gegevens van de gebruiker (`Mail.ReadWrite`, `Files.ReadWrite.All`, …) | n.v.t. |
| `amr` | `pwd` | `pwd` | `pwd` |
| `nonce` | n.v.t. | n.v.t. | afwezig |
| Geldigheid | ongeveer 69 minuten | ongeveer 79 minuten | 65 minuten |
| Handtekening (`alg`) | RS256 | RS256 | **`none`** |

**Het ID-token (stap 5, OIDC).** Het ID-token komt uit de device-code-aanmelding met Teams als client (`.roadtools_auth`, veld `idToken`) en is gedecodeerd met `roadtx describe -t` (figuur 14.2). Drie vaststellingen:

- **Het ID-token is niet ondertekend.** De header vermeldt `alg: none`. De access-tokens uit dezelfde flow zijn wel ondertekend met RS256.
- **De `aud` is de client, niet de API.** Het ID-token is bestemd voor de applicatie die de aanmelding vroeg (Teams); het access-token is bestemd voor Microsoft Graph. De twee zijn niet uitwisselbaar.
- **Er is geen `nonce`.** De device-code-flow heeft geen authorize-aanvraag vanuit de browser van de client, dus er is geen waarde om het token aan een aanvraag te koppelen.

![Figuur 14.2 — Het gedecodeerde ID-token: alg "none", aud is de client-ID van Teams]({{ '/assets/img/pb14-02-id-token.png' | relative_url }})

In figuur 14.2 is het publieke IP-adres onleesbaar gemaakt.

## Waarom

De wachtwoord-flow (Resource Owner Password Credentials) stuurt het wachtwoord rechtstreeks naar het token-endpoint. Er is geen aanmeldpagina, dus ook geen plaats om MFA of een phishing-resistente factor te vragen. RFC 9700 raadt de flow daarom af. Dat de flow op 12/11/2026 in de tenant werkte, is een zwakte van de standaardconfiguratie.

De flow zelf is in Entra niet uit te schakelen per tenant, maar Conditional Access kan hem wel stoppen. In deze test deed een platformpolicy dat: roadtx meldt geen besturingssysteem, valt daardoor onder "alle platformen behalve Windows" en wordt geblokkeerd. Een aanvaller kan het platform in zijn aanvraag vervalsen; de policy stopt dus het standaardgedrag van de tool, niet elke variant. Dat is in dit playbook niet getest.

De scopes van een publieke Microsoft-client zijn vooraf toegekend. De gebruiker krijgt geen toestemmingsscherm, en de client bepaalt wat het token mag (zie de tabel en PB-11).

**Het niet-ondertekende ID-token.** De client ontving dit ID-token rechtstreeks van het token-endpoint, over TLS. In dat geval steunt de echtheid op de verbinding met Entra en niet op een handtekening; OpenID Connect laat `alg: none` alleen in die situatie toe. Het risico zit bij applicaties die zo'n token daarna doorgeven of van een andere partij aanvaarden: zonder handtekening kan iedereen de claims aanpassen. Dit is de zwakte "`alg: none` aanvaarden" uit de theorie (4.4), gezien vanaf de kant van de identiteitsprovider. Of een applicatie zo'n token ook aanvaardt, is hier niet getest; dat hoort bij de validatietests van OIDC (testplan 4.3).

{: .todo }
> Niet geverifieerd: of Entra altijd een niet-ondertekend ID-token geeft via dit endpoint (roadtx gebruikt het v1-endpoint), en of het v2-endpoint wel ondertekent. Na te kijken in de documentatie van Microsoft of met een aanvraag met scope `openid` op het v2-endpoint.

## Wat niet lukte

**De wachtwoord-flow voor `28_tu_token` is geblokkeerd (22/11/2026, 15:23:32).** Stap 1 gaf geen tokens. Sign-in log (interactive):

| Veld | Waarde |
|---|---|
| Status | Failure |
| Sign-in error code | 53003 |
| Failure reason | Access has been blocked by Conditional Access policies. The access policy does not allow token issuance. |
| Application | Microsoft Azure CLI |
| Authentication requirement | Single-factor authentication |
| Blokkerende policy | `28-CA-BlockUnknownPlatform` — Enabled — Result: Failure |

In de details van de policy zijn drie voorwaarden als "Matched" gemarkeerd: User (`28_tu_token`), Resource (Microsoft Graph) en Device platform. De controle is Grant: Block.

De instelling van de policy is nagekeken en komt overeen met de labdocumentatie: onder Target resources staat alleen Office 365 Exchange Online (`00000002-0000-0ff1-ce00-000000000000`) (figuur 14.1).

![Figuur 14.1 — Target resources van 28-CA-BlockUnknownPlatform: alleen Office 365 Exchange Online]({{ '/assets/img/pb14-01-policy-target-resources.png' | relative_url }})

**Bevinding.** Een policy die alleen op Exchange Online gericht is, blokkeerde een tokenaanvraag van Azure CLI voor Microsoft Graph. Entra past de policy dus breder toe dan het ingestelde doel doet vermoeden. roadtx meldt geen platform, waardoor de voorwaarde "alle platformen behalve Windows" van toepassing is. Op 12/11/2026 werkte dezelfde flow nog (PB-01 en PB-04), toen de verdedigingspolicies uit stonden.

De verklaring is niet geverifieerd. Vermoedelijk behandelt Entra Microsoft Graph als afhankelijk van Exchange Online, zodat een policy op Exchange ook geldt voor Graph-aanvragen die bij Exchange-gegevens kunnen. Voor de verdediging is dit gunstig: de policy uit [PB-06]({{ '/playbooks/pb-06-platform-policy/' | relative_url }}) stopt niet alleen de omzeiling voor Exchange, maar ook de wachtwoord-flow van roadtx naar Graph.

{: .todo }
> De verklaring opzoeken in de documentatie van Microsoft over Conditional Access en afhankelijke resources, en PB-06 aanvullen met deze bevinding.

Stap 4 (de wachtwoord-flow met een account waarvoor MFA vereist is) is niet uitgevoerd.

## Bewijs

Figuur 14.1 (hierboven) toont de instelling van de blokkerende policy. De screenshots van de access-tokens staan in PB-11 (figuren 11.1, 11.2, 11.17 en 11.18). Figuur 14.2 toont het ID-token.
