---
title: "PB-12 Device-code-flow blokkeren"
nav_order: 12
parent: "Playbooks"
---

# PB-12 Device-code-flow blokkeren

| | |
|---|---|
| **Pad** | B (protocoltest OAuth 2.0) |
| **Doel** | Nagaan of een Conditional Access-policy op de authenticatieflow de aanval uit PB-11 stopt |
| **Tooling** | Entra-beheercentrum, roadtx |
| **Waar** | Tenant, Attacker Windows, Victim Windows 11 |
| **Status** | Getest — aanval geblokkeerd |
| **Aanval** | [PB-11]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}) |
| **Testplan** | 3.3 |

## Startcondities

PB-11 is geslaagd uitgevoerd. Zelfde accounts en VM's.

## Uitvoering

**1. Policy aanmaken.** In het Entra-beheercentrum (`https://entra.microsoft.com`): Protection → Conditional Access → Policies → New policy. Vul in:

| Veld | Waarde |
|---|---|
| Naam | `28-CA-BlockDeviceCode` |
| Users | Alleen `28_tu_whbf`; niets tenant-breed |
| Target resources | All resources |
| Conditions → Authentication flows | Configure: Yes, en "Device code flow" aanvinken |
| Grant | Block access |
| Enable policy | On |

Opslaan met Create.

**2. Wachten** tot de policy actief is; meestal enkele minuten.

**3. De aanval herhalen.** Op de attacker:

```
roadtx auth --device-code -c azcli -r msgraph
```

Op de victim de code invoeren op `https://login.microsoft.com/device` en aanmelden als `28_tu_whbf`, zoals in PB-11.

**4. Controle.** `28_tu_whbf` gewoon aanmelden in de browser, bijvoorbeeld op `https://myaccount.microsoft.com`. Dat moet nog werken: de policy mag alleen de device-code-flow raken.

**5. Opruimen** na de test: policy uitzetten (zie openstaande punt 14).

## Resultaat

**Geblokkeerd (22/11/2026).** De aanvaller kreeg geen tokens.

**Waar de flow stopt.** Pas na de aanmelding. Het slachtoffer kon de code invoeren en het wachtwoord intikken, net als in PB-11. Daarna verscheen in plaats van het goedkeuringsscherm de melding (figuur 12.1):

> U hebt geen toegang tot deze. Uw aanmelding is voltooid, maar voldoet niet aan de criteria voor toegang tot deze resource. Mogelijk meldt u zich aan via een browser, app, locatie of een verificatiestroom die door uw beheerder wordt beperkt.

**Bij de aanvaller.** roadtx toonde geen foutmelding en schreef geen tokens weg. Het commando bleef gewoon doorlopen: roadtx blijft het token-endpoint bevragen, en tijdens de test kwam er geen melding. De aanvaller ziet dus niet dat de flow geblokkeerd is, alleen dat er niets komt.

**Controle.** Een gewone aanmelding van `28_tu_whbf` in de browser werkte nog. De policy raakt alleen de device-code-flow.

**Sign-in log** (Users → `28_tu_whbf` → Sign-in logs, interactive):

| Veld | Waarde |
|---|---|
| Datum | 22/11/2026, 15:08:45 |
| Status | Failure |
| Sign-in error code | 53003 |
| Failure reason | Access has been blocked by Conditional Access policies. The access policy does not allow token issuance. |
| Authentication requirement | Single-factor authentication |
| Conditional Access | `28-CA-BlockDeviceCode` — Grant: Block — Result: Failure |

## Waarom

De policy beoordeelt de flow zelf, niet de factor of de applicatie. Entra herkent de aanvraag als device-code-flow (dezelfde herkenning als in het sign-in log van PB-11) en weigert tokens uit te geven, ook al is het wachtwoord correct. Daarmee hangt de verdediging niet meer af van de oplettendheid van de gebruiker op het goedkeuringsscherm.

Twee kanttekeningen:

- **Het wachtwoord wordt nog steeds ingevoerd.** De blokkade komt na de aanmelding. Omdat dat op de echte Microsoft-pagina gebeurt, krijgt de aanvaller het wachtwoord niet in handen.
- **De policy werkt alleen voor wie erin zit.** In dit lab is ze gescopeerd op `28_tu_whbf`. In een productietenant hoort ze voor alle gebruikers te gelden, met uitzonderingen voor de toestellen die de flow echt nodig hebben (bv. vergaderzaaltoestellen).

## Wat niet lukte

Niets. De voorwaarde "Authentication flows" was beschikbaar in de tenant.

## Bewijs

Screenshots van 22/11/2026.

![Figuur 12.1 — Het slachtoffer na de aanmelding: geen toegang]({{ '/assets/img/pb12-01-geblokkeerd-victim.png' | relative_url }})

![Figuur 12.2 — Sign-in log: foutcode 53003, geblokkeerd door Conditional Access]({{ '/assets/img/pb12-03-log-basic-info.png' | relative_url }})

![Figuur 12.3 — Tabblad Conditional Access: 28-CA-BlockDeviceCode geeft Failure]({{ '/assets/img/pb12-02-log-conditional-access.webp' | relative_url }})

De instellingen van de policy staan als stappen onder Uitvoering.
