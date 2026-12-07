---
title: "PB-19 Continuous Access Evaluation"
nav_order: 19
parent: "Playbooks"
---

# PB-19 Continuous Access Evaluation

| | |
|---|---|
| **Pad** | B (verdediging tegen tokendiefstal) |
| **Doel** | Meten hoe lang een access-token bruikbaar blijft nadat de sessies van de gebruiker zijn ingetrokken, met en zonder Continuous Access Evaluation (CAE) |
| **Tooling** | roadtx, PowerShell (`Invoke-RestMethod`), Entra-beheercentrum |
| **Waar** | Attacker Windows, tegen Microsoft Graph |
| **Status** | Getest — CAE-token geweigerd na 17 seconden; gewone tokens werkten na 14 minuten nog |
| **Datum** | 06/12/2026 |

## Theorie

Een access-token is standaard ongeveer een uur geldig. De dienst die het token ontvangt, controleert de handtekening en de vervaltijd, maar vraagt niet bij Entra ID na of de sessie nog bestaat. Trekt een beheerder de sessies in, dan worden refresh-tokens ongeldig, maar een access-token dat al is uitgegeven, blijft werken tot het verloopt.

Continuous Access Evaluation sluit dat venster. Entra ID meldt kritieke gebeurtenissen (sessies ingetrokken, wachtwoord gewijzigd, account uitgeschakeld) aan diensten die CAE ondersteunen, zoals Microsoft Graph, Exchange Online en SharePoint. Die weigeren het token dan vrijwel meteen. In ruil krijgt een CAE-client een token met een langere geldigheid.

CAE geldt alleen voor clients die bij de aanvraag aangeven dat ze het ondersteunen. In het token is dat te zien aan de claim `xms_cc` met de waarde `CP1`. Een token zonder die claim wordt niet tussentijds geweigerd.

## Startcondities

| | |
|---|---|
| Account | `28_tu_token@aplab.be`, aanmelding met alleen een wachtwoord |
| Resource | Microsoft Graph, aanroep `GET /v1.0/me` |
| `28-CA-TokenProtection` | Off |
| `28-CA-BlockUnknownPlatform` | Off |
| `28-CA-DeviceRegMFA` | On (speelt geen rol in deze test) |
| CAE in de tenant | Standaardinstelling; geen aangepaste policy |

De twee policies moesten uit: met de policies aan kreeg de aanvaller geen token om mee te testen (zie [Wat niet lukte](#wat-niet-lukte)).

{: .note }
> De klok van de attacker-VM liep tijdens de test ongeveer 18 minuten achter. De tabellen geven daarom de tijd sinds het intrekken, niet de kloktijd.

## Uitvoering

**1. Drie tokens ophalen**, elk in een eigen map.

```
# cae-gewoon: gewoon token
roadtx gettokens -u 28_tu_token@aplab.be -p $pw -r msgraph

# cae-token: optie --cae met de resource-parameter
roadtx gettokens -u 28_tu_token@aplab.be -p $pw -r msgraph --cae

# cae-echt: optie --cae met de scope-parameter
roadtx gettokens -u 28_tu_token@aplab.be -p $pw -s https://graph.microsoft.com/.default --cae
```

**2. Tokens inspecteren.**

```
roadtx describe -f .roadtools_auth
```

| Map | `iat` | `exp` | Geldigheid | Claim `xms_cc` | Soort token |
|---|---|---|---|---|---|
| `cae-gewoon` | 1796577577 | 1796582613 | 84 minuten | Niet aangetroffen | Gewoon |
| `cae-token` | 1796577612 | 1796581538 | 65 minuten | Afwezig | Gewoon |
| `cae-echt` | 1796579962 | 1796666662 | 24 uur en 5 minuten | `CP1` | **CAE** |

De optie `--cae` had met `-r` geen effect. De hulptekst van roadtx zegt het ook: "requires use of scope parameter instead of resource". Pas met `-s` leverde ze een CAE-token op. Dat token is ruim 24 uur geldig, tegenover 65 en 84 minuten voor de gewone tokens: de langere geldigheid is de tegenprestatie voor de mogelijkheid om het tussentijds te weigeren.

**3. Testfunctie.** De functie roept Microsoft Graph aan met het access-token uit een map en meldt of de aanroep slaagt.

```
function tt($m) {
$t = (gc C:\Users\attacker\$m\.roadtools_auth -Raw | ConvertFrom-Json).accessToken
try { irm https://graph.microsoft.com/v1.0/me -Headers @{Authorization="Bearer $t"} | Out-Null; "$(Get-Date -Format T) $m WERKT" }
catch { "$(Get-Date -Format T) $m GEWEIGERD" }
}
```

**4. Baseline meten**, daarna in het Entra-beheercentrum: Users → `28_tu_token` → Revoke sessions. Vervolgens herhaald meten.

```
tt cae-gewoon; tt cae-token
tt cae-echt
```

## Resultaat

### Meting 1 — gewone tokens

| Tijd sinds intrekken | `cae-gewoon` | `cae-token` | Refresh-tokens |
|---|---|---|---|
| Vóór | Werkt | Werkt | — |
| 0:09 | Werkt | Werkt | — |
| ± 1:15 en ± 1:40 | — | — | **Geweigerd** (AADSTS50173) |
| 2:10 | Werkt | Werkt | — |
| 4:30 | Werkt | Werkt | — |
| 6:40 | Werkt | Werkt | — |
| 14:13 | Werkt | Werkt | — |

Foutmelding bij de refresh-tokens: `AADSTS50173: The provided grant has expired due to it being revoked, a fresh auth token is needed.` Entra ID meldde daarbij dat tokens van vóór 17:35:34 UTC niet meer geldig zijn; de twee tokens dateerden van 17:24:37 en 17:25:12 UTC.

### Meting 2 — CAE-token

| Tijd sinds intrekken | `cae-echt` |
|---|---|
| 0:29 vóór | Werkt |
| 0:17 | **Geweigerd** |
| 0:24 | **Geweigerd** |

![Meting 2: het CAE-token wordt 17 seconden na het intrekken geweigerd]({{ '/assets/img/pb19-01-cae-meting.png' | relative_url }})

*Meting 2: het CAE-token wordt 17 seconden na het intrekken geweigerd*

## Bevindingen

1. **Intrekken stopt het vernieuwen snel.** Binnen twee minuten waren beide refresh-tokens ongeldig. De aanvaller kan geen nieuwe tokens meer halen.
2. **Een gewoon access-token overleeft het intrekken.** Veertien minuten na het intrekken werkten beide tokens nog. Ze waren 65 en 84 minuten geldig; een aanvaller houdt dus tot ruim een uur toegang nadat de beheerder heeft ingegrepen.
3. **Een CAE-token overleeft het intrekken niet.** Het werd 17 seconden na het intrekken geweigerd, terwijl het volgens zijn vervaltijd nog bijna 24 uur geldig was.
4. **De aanvaller kiest zelf welk soort token hij aanvraagt.** CAE beschermt alleen sessies van clients die erom vragen. Wie een token steelt uit een CAE-client, verliest de toegang bij het intrekken. Wie met gestolen credentials zelf een token aanvraagt, laat de CAE-optie weg en houdt het token tot het verloopt.

## Waarom

De dienst beslist op basis van het token. Een gewoon token bevat geen aanwijzing dat de client tussentijdse weigering aankan, dus Microsoft Graph aanvaardt het tot de vervaltijd. Bij een token met `xms_cc` controleert Graph ook de intrekkingsgebeurtenissen die Entra ID doorgeeft.

Dat verklaart bevinding 4: CAE is een afspraak tussen client, Entra ID en dienst, geen eigenschap die de tenant voor elk token afdwingt.

## Wat dit betekent voor de verdediging

- CAE verkort de reactietijd bij een incident van ruim een uur naar seconden, voor clients die het ondersteunen.
- Het is geen bescherming tegen een aanvaller die zelf tokens aanvraagt. Daarvoor zijn de maatregelen nodig die de uitgifte tegenhouden: [Token Protection]({{ '/playbooks/pb-05-token-protection/' | relative_url }}), [onbekende platformen blokkeren]({{ '/playbooks/pb-06-platform-policy/' | relative_url }}) en [MFA bij toestelregistratie]({{ '/playbooks/pb-07-mfa-bij-registratie/' | relative_url }}).
- Sessies intrekken alleen volstaat niet als reactie op een gestolen token: reken op een venster tot de vervaltijd van het access-token.

## Wat niet lukte

**Tokens ophalen met de policies aan.** De eerste pogingen, met `28-CA-TokenProtection` en `28-CA-BlockUnknownPlatform` op On, werden allemaal geweigerd.

| Poging | Resultaat | Tegengehouden door |
|---|---|---|
| `gettokens -r msgraph`, zonder user-agent | AADSTS53003 | De platform-policy |
| `gettokens -r msgraph -ua <Windows>` | AADSTS530084 | Token Protection |

Dat is op zich een resultaat: de twee policies samen houden een aanmelding met alleen een wachtwoord ook voor Microsoft Graph tegen.

In `28-CA-TokenProtection` staan alleen Office 365 Exchange Online en Office 365 SharePoint Online geselecteerd; Microsoft Graph staat er niet bij. Toch werd de aanvraag voor Graph geweigerd. Het beheercentrum waarschuwt bij die selectie zelf dat het kiezen van SharePoint Online ook andere apps raakt, zoals Microsoft Teams. De vermoedelijke verklaring is dat Microsoft Graph als afhankelijke dienst onder dezelfde policy valt. Dat is niet verder geverifieerd.

**CAE-token via `-r`.** Zie stap 2: de optie `--cae` werkt alleen met de scope-parameter.

## Beperkingen van de meting

- De gewone tokens zijn gevolgd tot 14 minuten na het intrekken, niet tot hun vervaltijd.
- De testfunctie toont alleen of de aanroep slaagt; de HTTP-statuscode van de weigering is niet vastgelegd.
- Alleen Microsoft Graph is getest, met één aanroep (`/v1.0/me`).
- Alleen het intrekken van sessies is getest; een wachtwoordwijziging of het uitschakelen van het account niet.

## Bewijs

Screenshots van de meetreeksen en van de gedecodeerde tokens. In de token-screenshots staan het IP-adres en het tenant-ID; die zijn niet in de wiki opgenomen.
