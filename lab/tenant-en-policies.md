---
title: "Tenant en policies"
nav_order: 3
parent: "Lab"
---

# Tenant en policies

## 3.4 Configuratie van de tenant

De volgende instellingen zijn in Entra ID en Intune gezet. Ze zijn in deze volgorde nodig om de victim op te bouwen.

| Instelling | Pad in het beheercentrum | Waarde en reden |
|---|---|---|
| MDM-gebruikersbereik | Intune | Stond al op "All"; niet gewijzigd wegens de gedeelde tenant |
| Temporary Access Pass | Entra → Protection → Authentication methods | Ingeschakeld; eenmalige MFA-bootstrap voor de eerste WHFB-inschrijving |
| Lokale adminrechten | Entra → Devices → Device settings → Local administrator settings | Rol "Microsoft Entra Joined Device Local Administrator" voor `28_tu_whbf`; werkt pas na volledig af- en aanmelden |
| WHFB-policy | Intune → Endpoint security → Account protection | WHFB ingeschakeld, TPM vereist, PIN minimaal 4 en maximaal 127; toegewezen aan `28_grp_padB` |
| Defender-exclusies | Intune → Endpoint security → Antivirus | Vier paden (zie hieronder); toegewezen aan `28_grp_padB` |

De Defender-exclusies waren nodig omdat AADInternals-Endpoints helper-programma's met een willekeurige naam aanmaakt, en omdat Tamper Protection lokale aanpassingen aan Defender blokkeert, ook voor een lokale beheerder.

| Uitgesloten pad | Reden |
|---|---|
| `C:\Program Files\PowerShell\Modules\AADInternals-Endpoints` | Modulemap van PowerShell 7 |
| `C:\Program Files\WindowsPowerShell\Modules\AADInternals-Endpoints` | Modulemap van PowerShell 5.1 |
| `C:\Users\28_tu_whbf\AppData\Local\Temp` | Tijdelijke helper-programma's van de gebruiker |
| `C:\Windows\Temp` | Systeembrede tijdelijke bestanden |

## 3.5 Conditional Access-policies voor de verdedigingstests

Deze drie policies zijn aangemaakt voor hoofdstuk 8. Ze zijn alleen op de eigen testaccounts gescopeerd.

| Policy | Gebruikers | Doel (target) | Voorwaarden | Controle |
|---|---|---|---|---|
| `28-CA-TokenProtection` | `28_tu_token`, `28_tu_whbf` | Exchange Online, SharePoint Online | Platform Windows; client apps "Mobile apps and desktop clients" | Session: Require token protection for sign-in sessions |
| `28-CA-BlockUnknownPlatform` | `28_tu_token` | Exchange Online | Platform: alle behalve Windows | Grant: Block access |
| `28-CA-DeviceRegMFA` | `28_tu_token` | User action: Register or join devices | — | Grant: Require multifactor authentication |
| `28-CA-BlockDeviceCode` | `28_tu_whbf` | All resources | Authentication flows: Device code flow | Grant: Block access |

De laatste policy is toegevoegd op 22/11/2026 voor de protocoltest van OAuth 2.0 ([PB-12]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }})).

## 3.6 Instellingen voor de AiTM-tests (Pad A)

De tenant dwong voor iedereen certificaat-eerst af (CBA). Via de proxy breekt die flow op `certauth.login.microsoftonline.com`, zodat SMS en push niet te bereiken waren. Voor de tests van [Pad A]({{ '/paden/pad-a/' | relative_url }}) zijn daarom twee dingen ingesteld, allebei alleen voor de eigen testaccounts.

| Instelling | Waarde | Reden |
|---|---|---|
| CBA-eis | Tenant-breed: certificaat-eerst voor alle gebruikers | Bestond al; niet door ons ingesteld |
| Uitsluiting van de CBA-eis | De security-groep `12-MFA4-PadA` met de testaccounts (`12-leerling-01`, `12-leerling-02`, `12-leerling-03`) | Zonder uitsluiting loopt elke aanmelding via `certauth` en komt de proxy niet tot bij SMS of push |
| Conditional Access-policy voor de testgroep | Gebruikers: `12-MFA4-PadA`. Grant: Require multifactor authentication. Session: Sign-in frequency = Every time | Vangt de MFA-eis op die door de uitsluiting kan wegvallen, en dwingt bij elke aanmelding een verse MFA-stap af |
| Conditional Access-policy voor de test met phishing-resistente MFA | Op `12-leerling-02`, dat ook SMS en push had. Grant: Require authentication strength "Phishing-resistant MFA" | Toont dat de terugval op een zwakke methode dan wegvalt ([PB-21]({{ '/playbooks/pb-21-aitm-evilginx/' | relative_url }})) |

**Een uitsluiting van de CBA-policy kan onbedoeld de hele MFA-eis wegnemen.** Daarom staat er een aparte policy die gewone MFA vereist. De instelling Sign-in frequency = Every time lost ook het probleem op dat er geen nieuwe pushmelding kwam omdat de MFA "previously satisfied" was (valkuil 28).


De victim van Pad A is een aparte Windows 11-VM: niet Entra-joined en zonder aangemeld account, zodat een PRT of SSO de test niet beïnvloedt. De CA van Evilginx (`/root/.evilginx/crt/ca.crt`) staat in de Trusted Root van die VM.

{: .todo }
> Door de eigenaar van Pad A: de namen van de twee Conditional Access-policies, en hun target resources.
