---
title: "Pad D — PKI en CBA"
nav_order: 4
parent: "De vier paden"
---

# Pad D — PKI en CBA

| | |
|---|---|
| **Kernvraag** | Is de certificaatketen zelf het zwakke punt? |
| **Dekt** | Certificate-based authentication |
| **Opstelling** | Attacker Linux (Kali) met Certipy; DC met AD CS; Entra CBA |
| **Status** | Getest; opstelling, commando's en screenshots staan in PB-10, enkele punten nog aan te vullen |

## De aanvalsketen

```mermaid
flowchart LR
    F["1. certipy find<br/>CA's, templates, rechten"] --> V["2. kwetsbare template<br/>Supply in the request"]
    V --> R["3. certipy req<br/>certificaat op andermans naam"]
    R --> A1["4a. certipy auth<br/>on-prem als Administrator"]
    R --> A2["4b. browser<br/>Entra CBA telt als MFA"]
```

## Uitgevoerde aanval: ESC1

De aanval misbruikt een certificaattemplate waarin "Supply in the request" aanstaat: de aanvrager kiest dan zelf op welke naam het certificaat wordt uitgegeven.


| Stap | Wat er gebeurt |
|---|---|
| 1 | Kwetsbare template in AD CS vinden: "Supply in the request" staat aan |
| 2 | Certificaat aanvragen op een zelfgekozen naam: voor de domeinbeheerder en voor een Entra-testgebruiker |
| 3 | Aanmelden met dat certificaat: on-prem met Certipy, in de cloud via de browser |

Resultaat: geslaagd op beide fronten.

- **On-prem:** aangemeld als Administrator via LDAPS op de domain controller.
- **Cloud:** de MFA-policy is omzeild. Entra ID aanvaardde het certificaat als MFA, zonder dat de Authenticator-app nodig was.

## Opstelling

| Onderdeel | Waarde |
|---|---|
| Domein en DC | `mfalab.local`, DC op `192.168.10.10` met AD CS |
| CA | `mfalab-WIN-USEK4ELNA6C-CA-1` (root-CA, geldig 21/10/2026 tot 21/10/2031) |
| Kwetsbare template | `Copy of User`, met "Supply in the request" |
| Entra: vertrouwde CA | Root-certificaat van de CA geüpload als Base-64 `.cer`; geen CRL-endpoint ingesteld |
| Entra: CBA | Ingeschakeld voor de groep `MFA3-CBA-groupZ` |
| Entra: Conditional Access | `MFA3-CBA-requireZ`: groep `MFA3-CBA-groupZ`, All resources, Require multifactor authentication |
| Testgebruiker cloud | `MFA3-CBA-user` |

## Commando's

Certificaat voor de domeinbeheerder aanvragen en ermee aanmelden (Certipy v5.1.0):

```
certipy req -u Administrator@mfalab.local -p '<wachtwoord>' -dc-ip 192.168.10.10 -ca mfalab-WIN-USEK4ELNA6C-CA-1 -template "Copy of User" -upn administrator@mfalab.local
certipy auth -pfx administrator.pfx -dc-ip 192.168.10.10 -ldap-shell
```

```
[*] Got certificate with UPN 'administrator@mfalab.local'
[*] Connecting to 'ldaps://192.168.10.10:636'
[*] Authenticated to '192.168.10.10' as: 'u:MFALAB\\Administrator'
```

De certificaten zijn daarnaast aangevraagd in `certmgr.msc`: één met UPN `administrator@mfalab.local` en één met Common name `DitMagAllesZijn` en de UPN van `MFA3-CBA-user`. Met dat tweede certificaat is in een InPrivate-venster aangemeld op `myapps.microsoft.com`.

![certipy auth: aangemeld via LDAPS als MFALAB\Administrator]({{ '/assets/img/pb10-16-certipy-auth.jpg' | relative_url }})

![De browser biedt het vervalste certificaat DitMagAllesZijn aan voor de aanmelding bij Entra ID]({{ '/assets/img/pb10-17-certificaatkeuze-entra.jpg' | relative_url }})

Alle stappen, de volledige uitvoer en de 17 screenshots staan in [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}).

{: .todo }
> Nog aan te vullen door de eigenaar van Pad D: de instellingen van de template en de uitvoer van `certipy find`; het tabblad Configure van Entra CBA (één of twee factoren, welke mapping); bevestiging dat de Conditional Access-policy op On stond en niet op Report-only; het sign-in log van de aanmelding in de cloud; dezelfde aanvraag met een gewone domeingebruiker in plaats van Administrator. Details in [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}).

**Waarom de aanval slaagt.** Het protocol zelf is niet gebroken. Entra ID vertrouwt elk certificaat dat door de geconfigureerde CA is uitgegeven en dat op een account past. De vraag "wie is deze gebruiker" is daardoor verschoven naar "wie mag bij deze CA een certificaat op die naam krijgen". Een fout in één template volstaat om elke gebruiker te imiteren, inclusief het MFA-bewijs.

**Verdediging.** "Supply in the request" uitschakelen of manager-goedkeuring vereisen op templates met clientauthenticatie; inschrijfrechten beperken; sterke certificaatmapping in Entra CBA (op basis van uitgever en serienummer of SKI in plaats van alleen de naam); intrekkingscontrole afdwingen; de CA monitoren als een systeem van het hoogste niveau.


Playbook: [PB-10 ESC1 op CBA]({{ '/playbooks/pb-10-esc1/' | relative_url }}). Theorie: [Protocollen]({{ '/theorie/protocollen/' | relative_url }}).
