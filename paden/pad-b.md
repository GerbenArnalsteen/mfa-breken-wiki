---
title: "Pad B — Tokendiefstal en WHFB"
nav_order: 2
parent: "De vier paden"
---

# Pad B — Tokendiefstal en WHFB

| | |
|---|---|
| **Kernvraag** | Wat kan een aanvaller met gestolen toegang of een token, en houdt binding dat tegen? |
| **Dekt** | PRT, refresh-token, access-token; WHFB; onderzoeksvraag PIN tegenover wachtwoord; verdedigingen |
| **Opstelling** | Attacker Windows (roadtx, AADInternals) en Victim Windows 11 met vTPM |
| **Status** | Getest en gedocumenteerd |

## Kernonderscheid

"PRT stelen" (de sleutels exporteren) is iets anders dan "PRT gebruiken" (een token laten uitgeven via een geautoriseerd kanaal). TPM-binding stopt het eerste, niet het tweede.

```mermaid
flowchart LR
    subgraph AW["Attacker Windows"]
        RX["roadtx<br/>registratie, PRT, replay"]
    end
    subgraph VW["Victim Windows 11 · vTPM"]
        AA["AADInternals<br/>BrowserCore"]
        TP["Get-Tpm<br/>lockout meten"]
    end
    EN["Entra ID"]
    RX -->|"sub-aanpak 2: toestel registreren"| EN
    RX -->|"token hergebruiken"| EN
    AA -->|"sub-aanpak 1: PRT-token via TokenBroker"| EN
```

## Aanvallen en resultaten

| Playbook | Uitgangspositie | Resultaat |
|---|---|---|
| [PB-01 Toestelregistratie en PRT]({{ '/playbooks/pb-01-toestelregistratie/' | relative_url }}) | Alleen een wachtwoord | **Geslaagd** |
| [PB-02 PRT-sleutels exporteren]({{ '/playbooks/pb-02-prt-extractie/' | relative_url }}) | Lokale beheerder op beheerd toestel | **Geblokkeerd** |
| [PB-03 PRT gebruiken via BrowserCore]({{ '/playbooks/pb-03-browsercore/' | relative_url }}) | Lokale beheerder op beheerd toestel | **Geslaagd** |
| [PB-04 Refresh-token replay]({{ '/playbooks/pb-04-refresh-token-replay/' | relative_url }}) | Een geldig refresh-token | **Geslaagd** |

## Verdedigingen en resultaten

| Playbook | Resultaat |
|---|---|
| [PB-05 Token Protection]({{ '/playbooks/pb-05-token-protection/' | relative_url }}) | Blokkeert ongebonden tokens en BrowserCore; omzeilbaar via het platform; laat de PRT van een aanvallerstoestel door |
| [PB-06 Onbekende platformen blokkeren]({{ '/playbooks/pb-06-platform-policy/' | relative_url }}) | Sluit de platform-omzeiling |
| [PB-07 MFA bij toestelregistratie]({{ '/playbooks/pb-07-mfa-bij-registratie/' | relative_url }}) | Stopt de registratie, behalve met een eerder verkregen token |
| [PB-19 Continuous Access Evaluation]({{ '/playbooks/pb-19-continuous-access-evaluation/' | relative_url }}) | Een CAE-token wordt 17 seconden na het intrekken van de sessies geweigerd; een gewoon token werkt na 14 minuten nog |

## Nog te testen: WHFB omzeilen

De vergelijking van PIN en wachtwoord is de onderzoeksvraag, geen aanval. De AiTM-proxy tegen het WHFB-account is op 10/12/2026 getest. Met Windows Hello mislukte de aanval (AADSTS135004, geen sessie). Met het wachtwoord slaagde ze zolang er geen policy op het account stond; met phishing-resistente MFA afgedwongen werd het wachtwoord nog onderschept, maar het account niet overgenomen. Drie aanvallen op WHFB of op het account eromheen staan nog gepland: het PRT-cookie op een ander toestel, een eigen Hello-sleutel registreren en de PIN resetten. Het testplan staat in [PB-20]({{ '/playbooks/pb-20-whfb-omzeilen/' | relative_url }}).

## Onderzoeksvraag

| Playbook | Resultaat |
|---|---|
| [PB-08 TPM-lockout]({{ '/playbooks/pb-08-tpm-lockout/' | relative_url }}) | TPM vergrendelt na 31 foute PINs; daarna één poging per 10 minuten |
| [PB-09 Smart lockout]({{ '/playbooks/pb-09-smart-lockout/' | relative_url }}) | Account vergrendeld na 10 foute wachtwoorden |

Het antwoord staat op [PIN tegenover wachtwoord]({{ '/resultaten/onderzoeksvraag/' | relative_url }}).

## Protocoltest OAuth 2.0

Naast de tokentests neemt Pad B de protocoltest van OAuth 2.0 op zich, omdat roadtx zelf een OAuth-client is. Het gaat om het protocol, niet om een MFA-methode. Zie het [Testplan protocollen]({{ '/naslag/protocoltesten/' | relative_url }}).

| Playbook | Wat het test | Resultaat |
|---|---|---|
| [PB-11 Device code phishing]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}) | Tokens gaan naar wie de flow startte | **Geslaagd** met Azure CLI en met Teams als client |
| [PB-12 Device-code-flow blokkeren]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }}) | Conditional Access op de authenticatieflow | **Geblokkeerd** (foutcode 53003) |
| [PB-13 Refresh-token naar een andere client]({{ '/playbooks/pb-13-foci/' | relative_url }}) | Een refresh-token werkt voor een hele familie clients | **Geslaagd** van Teams naar Office; het token van Azure CLI is geen familietoken |
| [PB-14 Tokens en scopes inspecteren]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}) | ROPC, scopes van een publieke client, ID-token | Wachtwoord-flow **geblokkeerd** door de platformpolicy (53003); ID-token is niet ondertekend (`alg: none`) |

Niet in deze ronde, omdat er een eigen app-registratie voor nodig is: consent phishing en de tests op `redirect_uri`, PKCE en `state`.

## Conclusie

Een token is een toegangsbewijs dat losstaat van de manier waarop de gebruiker zich aanmeldde. Zonder binding aan een toestel is elk refresh-token overdraagbaar. Met TPM-binding is de PRT niet te stelen, maar wel te gebruiken door wie code kan uitvoeren in de sessie van de gebruiker. En wie een eigen toestel kan registreren, krijgt een PRT die volledig van hem is. Hoofdstuk 8 toont welke verdedigingen elk van deze drie gevallen tegenhouden.
