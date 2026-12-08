---
title: "PB-17 WHFB als passkey: proximity en domain binding"
nav_order: 17
parent: "Playbooks"
---

# PB-17 WHFB als passkey: proximity en domain binding

| | |
|---|---|
| **Pad** | C, op de victim-VM van Pad B |
| **Doel** | De twee passkey-eigenschappen van WHFB nagaan: is de sleutel aan het toestel gebonden, en werkt ze alleen voor het echte domein? |
| **Tooling** | `Get-Tpm`, browser, webauthn.io |
| **Waar** | Entra-joined victim-VM met vTPM (Pad B) |
| **Status** | Getest — 26/11/2026 |
| **Bevindingen** | B-WHFB-01 tot B-WHFB-03 (zie [Pad C]({{ '/paden/pad-c/' | relative_url }}#bevindingen)) |

WHFB is een platform-authenticator: de privésleutel wordt aangemaakt in de TPM van het toestel en verlaat die nooit. De gebruiker ontgrendelt hem met een lokaal Windows Hello-gebaar (PIN, gezicht of vingerafdruk).

## Afbakening

- **De onderzoeksvraag (PIN van 4 cijfers tegenover wachtwoord van 12 tekens, TPM-lockout) hoort bij Pad B** en staat in [PB-08]({{ '/playbooks/pb-08-tpm-lockout/' | relative_url }}), [PB-09]({{ '/playbooks/pb-09-smart-lockout/' | relative_url }}) en [PIN tegenover wachtwoord]({{ '/resultaten/onderzoeksvraag/' | relative_url }}). Dit playbook neemt dat niet over.
- **Dit playbook test alleen proximity en domain binding**, zodat WHFB te vergelijken is met de YubiKey ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }})) en de Authenticator-passkey ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }})).

## Startcondities

- Entra-joined victim-VM met vTPM van Pad B, waarop WHFB al geprovisioneerd is.
- Account: `28_tu_whbf`.
- Datum: 26/11/2026.

**Waarom niet op de eigen laptop.** De testlaptop van Pad C is een persoonlijk toestel; een Entra-join met de schooltenant is bewust vermeden. Windows Hello was er bovendien geblokkeerd ("deze pincode werkt niet voor de bronnen van uw organisatie", afkomstig van een los gekoppeld AP-account). Zonder werkende Hello kan er geen platform-passkey gemaakt worden.

- Join-type: Entra-joined. Dit is dezelfde VM als in de tests van Pad B; bij de opbouw is dat gecontroleerd met `dsregcmd /status` (`AzureADJoined: YES`, `AzureADPRT: YES`, `NgcSet: YES`), zie [Victim-VM]({{ '/lab/victim-vm/' | relative_url }}).
- Policies: voor `28_tu_whbf` bestaan `28-CA-TokenProtection` (Exchange Online en SharePoint Online) en `28-CA-BlockDeviceCode`. Geen van beide raakt de twee tests hier: de aanmelding bij Windows en een aanvraag van webauthn.io.

{: .todo }
> Een screenshot van `dsregcmd /status` op de dag van de test toevoegen, en noteren of de twee policies op 26/11/2026 aan- of uitstonden.

## Uitvoering

1. Aanmelden op de VM als `28_tu_whbf` en noteren wat Windows vraagt.
2. De TPM-status opvragen:

   ```
   Get-Tpm
   ```

3. In de browser naar webauthn.io gaan en "Authenticate" kiezen. Noteren welke authenticator Windows aanbiedt.

## Resultaat

**Proximity.**

| Observatie | Bewijs |
|---|---|
| Aanmelden als `28_tu_whbf` vereist een lokale Windows Hello-PIN op de VM. Geen QR-code, geen Bluetooth, geen tweede toestel | Figuur 17.1 |
| `Get-Tpm` geeft `TpmPresent = True` en `TpmReady = True`: de sleutel is aan de TPM gebonden | Figuur 17.2 |

**Domain binding.**

| Test | Resultaat | Bewijs |
|---|---|---|
| webauthn.io → Authenticate | Windows biedt de Hello-passkey **niet** aan en vraagt een USB-beveiligingssleutel | Figuur 17.3 |
| `login.microsoft.com` (Windows-aanmelding) | Lukt met het Hello-gebaar; WHFB levert een PRT | Figuur 17.1 |

## Waarom

**Proximity.** De nabijheid bij WHFB is dat de gebruiker fysiek aan de machine zit en ze ontgrendelt. Omdat de privésleutel de TPM niet verlaat, kan het credential niet naar een ander toestel gekopieerd of gerelayd worden. Dat is een sterkere vorm van nabijheid dan bij de YubiKey (een aanraking, maar de dongle is verplaatsbaar) of de Authenticator-passkey (geldig binnen BLE-bereik).

**Domain binding.** Het WHFB-credential is gebonden aan de Relying Party `login.microsoft.com`. Een site op een ander domein krijgt het niet aangeboden. Een AiTM-proxy op een vreemd domein kan WHFB dus evenmin gebruiken als de andere passkeys.

## Kanttekeningen

- **De sleutel is beschermd, het gebruik ervan niet.** Pad B toonde dat code in de gebruikerssessie via BrowserCore toch een bruikbaar token kan laten uitgeven ([PB-03]({{ '/playbooks/pb-03-browsercore/' | relative_url }})). Een gecompromitteerd toestel is niet beschermd.
- **Getest op een VM met vTPM**, niet op fysieke hardware.

## Bewijs

Screenshots van 26/11/2026. Van deze test zijn er geen video's.

![Figuur 17.1 — Vergrendelscherm van de victim-VM: aanmelden als 28_tu_whbf vraagt de Windows Hello-PIN]({{ '/assets/img/pb17-01-proximity-hello-pin-28-tu-whbf.png' | relative_url }})

*Figuur 17.1 — Vergrendelscherm van de victim-VM: aanmelden als `28_tu_whbf` vraagt de Windows Hello-PIN*

![Figuur 17.2 — Get-Tpm: TpmPresent en TpmReady zijn True]({{ '/assets/img/pb17-02-get-tpm-present-ready.webp' | relative_url }})

*Figuur 17.2 — `Get-Tpm`: TpmPresent en TpmReady zijn True*

![Figuur 17.3 — webauthn.io: Windows biedt de Hello-passkey niet aan en vraagt een USB-beveiligingssleutel]({{ '/assets/img/pb17-03-domainbinding-webauthn-geen-passkey.png' | relative_url }})

*Figuur 17.3 — webauthn.io: Windows biedt de Hello-passkey niet aan en vraagt een USB-beveiligingssleutel*
