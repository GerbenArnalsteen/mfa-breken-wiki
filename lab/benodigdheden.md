---
title: "Benodigdheden en bouwvolgorde"
nav_order: 2
parent: "Lab"
---

# Benodigdheden en bouwvolgorde

Wat je nodig hebt om het lab na te bouwen, en in welke volgorde. Deze pagina komt uit ons opzetdocument van het begin van het project; waar we er in de praktijk van afweken, staat dat erbij.

## Vier beperkingen die het ontwerp bepalen

| Beperking | Gevolg voor het lab |
|---|---|
| De Entra-tenant is een clouddienst en is niet te isoleren | Het lab is niet air-gapped: elke authenticatietest heeft uitgaand internet naar Microsoft nodig. Isolatie betekent netwerksegmentatie, alleen testaccounts en de phishingproxy niet publiek blootstellen |
| De gratis Microsoft 365 Developer E5-sandbox is sinds februari 2024 niet meer vrij aan te vragen | Er is geen betrouwbaar gratis alternatief voor een eigen tenant. De schooltenant is de hoofdroute |
| Een vTPM in VMware vereist VM-encryptie | De victim-VM moet versleuteld worden. Het wachtwoord moet veilig én gedeeld bewaard worden: wie het kwijt is, kan de VM niet meer gebruiken |
| FIDO2 via USB-doorgifte naar een gast-VM is onbetrouwbaar | De tests met de YubiKey en de smartphone draaien op de host, niet in een VM |

Gebruik één hypervisor voor het hele lab. Hyper-V en VMware op dezelfde host geven conflicten en prestatieverlies.

## Hardware

**De lab-laptop.**

| Onderdeel | Vereiste | Opmerking |
|---|---|---|
| RAM | 32 GB | Je hebt nooit alle VM's tegelijk nodig; zie het budget hieronder |
| CPU | Recente x64 met VT-x of AMD-V aan in BIOS/UEFI | Nodig voor 64-bit gasten |
| Schijf | Minstens 250 GB vrije SSD-ruimte | Twee Windows-VM's, een server en Kali nemen samen 180 tot 210 GB, plus snapshots |
| Besturingssysteem | Windows met VMware Workstation Pro | Een vTPM in VMware werkt op een Windows-host |
| USB | Minstens één vrije poort | Voor de YubiKey en een hardware-OTP-token |

**Fysieke testhardware.**

| Hardware | Waarvoor | Gebruikt? |
|---|---|---|
| FIDO2-sleutel (YubiKey 5 NFC) | Passkey met hardware dongle | Ja ([PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }})) |
| Smartphone (iOS 17+ of Android 14+) | Authenticator-push en passkey in Authenticator | Ja: iPhone 15. Een Android 13-toestel kon geen passkey bewaren ([PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }})) |
| Tweede FIDO2-sleutel van een andere leverancier (bv. Feitian) | Verschillen in attestation vergelijken | Nee |
| Hardware-OATH-token (Feitian of Token2) | MFA met hardware-OTP | Nee; hardware-OTP is niet getest |
| BLE-sniffer (bv. Nordic nRF Sniffer) | Het Bluetooth-verkeer van de passkey op de telefoon bekijken | Nee; de opdrachtgever bevestigde dat de analyse volstaat |
| NFC-apparatuur (Proxmark3, Chameleon) | Relaying van de dongle over NFC | Nee; alleen geanalyseerd |

## Software en bestanden

**Hypervisor en besturingssystemen.**

| Bestand | Bron | Opmerking |
|---|---|---|
| VMware Workstation Pro (26H1u1 of nieuwer) | Broadcom Support Portal, gratis account vereist | Sinds november 2024 gratis, zonder licentiesleutel |
| Windows 11 Enterprise Evaluation (ISO) | Microsoft Evaluation Center | 90 dagen geldig; voor de victim en de Attacker Windows |
| Windows Server 2022 of 2025 Evaluation (ISO) | Microsoft Evaluation Center | Alleen voor de DC met AD CS (Pad D) |
| Kali Linux (kant-en-klare VMware-image) | kali.org/get-kali | Attacker Linux |

**Tooling.** Installeer aanvalstools alleen op de attacker-VM's, nooit op de host.

| Tool | Bron | Installatie | Waar | Gebruikt in |
|---|---|---|---|---|
| Evilginx 3.x | GitHub `kgretzky/evilginx2` | `git clone`, daarna `go build` | Attacker Linux | [Pad A]({{ '/paden/pad-a/' | relative_url }}); wij draaiden 3.3.0 met `-developer` |
| ROADtools / roadtx | GitHub `dirkjanm/ROADtools` | `py -3.12 -m pip install roadtx` | Attacker Windows | PB-01, PB-04 tot PB-07, PB-11 tot PB-14, PB-19 |
| AADInternals en AADInternals-Endpoints | PowerShell Gallery | `Install-Module AADInternals -Scope AllUsers` | Attacker Windows en tijdelijk de victim | PB-02, PB-03, PB-05 |
| TokenTacticsV2 | GitHub `f-bader/TokenTacticsV2` | ZIP uitpakken, `Unblock-File`, `Import-Module` | Attacker Windows | Geprobeerd in PB-04; werkte niet met het token van roadtx |
| Certipy | GitHub `ly4k/Certipy` | `pip install certipy-ad` | Attacker Linux | [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}); wij draaiden v5.1.0 |
| python-fido2 | Yubico, PyPI | `pip install fido2` | Host | [PB-15]({{ '/playbooks/pb-15-yubikey-passkey/' | relative_url }}); versie 2.2.1 |
| YubiKey Manager (`ykman`) | Yubico | Installer | Host | Firmware van de sleutel uitlezen |
| Flask, PyJWT, requests, cryptography | PyPI | `py -3.12 -m pip install -r requirements.txt` | Host | [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}) |
| OBS Studio of de schermopname van Windows | obsproject.com | Installer | Host | Schermopnames voor de [demo's]({{ '/demos/' | relative_url }}) |

De installatiecommando's met hun valkuilen staan op [Attacker-VM's]({{ '/lab/attacker-vms/' | relative_url }}) en [Commando's]({{ '/naslag/commandos/' | relative_url }}).

**Voorzien maar niet gebruikt.** Mimikatz (als alternatief voor de extractie van de PRT; AADInternals volstond), Wireshark met USB- en BLE-capture (voor Pad C; de tests liepen via python-fido2 en via de telefoon zelf), asciinema en draw.io.

## Tooling die we overwogen

Bij de start hebben we per aanvalsoppervlak de beschikbare tools naast elkaar gelegd.

| Domein | Gekozen | Overwogen alternatieven | Waarom deze keuze |
|---|---|---|---|
| AiTM-proxy | Evilginx3 | Modlishka, Muraena, EvilGoPhish (Evilginx met GoPhish), EvilNoVNC | Evilginx is de referentie, met kant-en-klare phishlets voor Entra. De alternatieven zijn algemener of vragen meer onderdelen om af te schermen |
| Tokendiefstal | roadtx en AADInternals | TokenTacticsV2, PRTremote en aad-bofs, Mimikatz | roadtx handelt de getekende aanvraag met de sessiesleutel van de PRT zelf af; AADInternals dekt de kant van de victim |
| CBA en PKI | Certipy | Handmatige review van de CA-configuratie | Certipy dekt de ESC-reeks, inclusief ESC1 |
| Passkeys | python-fido2 met eigen scripts | Wireshark met usbmon, BLE-sniffer, Proxmark3, NFCGate | Eigen scripts tonen de vlaggen en foutcodes van CTAP2 rechtstreeks; relaying is geanalyseerd, niet uitgevoerd |
| Verdediging en detectie | Sign-in logs, Conditional Access, Token Protection, Continuous Access Evaluation | Microsoft Sentinel met KQL | De logs en policies volstonden om "geblokkeerd: ja of nee" te bepalen |

SIM-swapping en SS7-onderschepping tegen SMS zijn niet legaal uit te voeren binnen een schoolproject; die zijn alleen theoretisch beschreven. De demo tegen SMS is de AiTM-proxy.

## Controlelijst vóór de eerste labdag

- VMware Workstation Pro geïnstalleerd; virtualisatie aan in BIOS/UEFI.
- De ISO van Windows 11 Enterprise Evaluation opgehaald; die van Windows Server alleen als AD CS in scope zit.
- De Kali-image opgehaald.
- Minstens 250 GB vrije SSD-ruimte.
- Toegang tot de schooltenant bevestigd, met het licentieniveau en of Intune erbij zit.
- De YubiKey en de andere hardware liggen klaar.
- Met de lector afgesproken dat AiTM- en tokentests op de testaccounts mogen.
- De bronnen van de tooling verzameld.

## Bouwvolgorde

De volgorde dekt de grootste risico's eerst af.

| Stap | Wat | Details |
|---|---|---|
| 0 | Host voorbereiden | VMware installeren, virtualisatie aanzetten, het NAT-netwerk (VMnet8) klaarzetten |
| 1 | YubiKey valideren | Eerst op de host een passkey registreren en een gewone aanmelding testen. Dit is bewust de eerste stap: FIDO2-doorgifte is het meest fragiele onderdeel |
| 2 | Victim Windows 11 bouwen | Zie [Victim-VM]({{ '/lab/victim-vm/' | relative_url }}) |
| 3 | Attacker Linux bouwen | Kali-image importeren, aan het NAT-segment koppelen, Evilginx installeren, snapshot |
| 4 | Attacker Windows bouwen | Zie [Attacker-VM's]({{ '/lab/attacker-vms/' | relative_url }}) |
| 5 | DC met AD CS bouwen | Alleen voor Pad D: Windows Server installeren, promoveren tot DC, de rol AD CS toevoegen, Certipy op de Attacker Linux |
| 6 | Tenant en testgebruikers inrichten | Zie [Tenant en policies]({{ '/lab/tenant-en-policies/' | relative_url }}) |
| 7 | Certificaat en DNS voor AiTM | Zie hieronder |

## RAM en schijf

Met 32 GB RAM kom je ruim toe, omdat nooit alle VM's tegelijk draaien.

| Werkset | Host | Draaiende VM's | Totaal |
|---|---|---|---|
| Pad A — AiTM | ongeveer 8 GB | Victim (8) en Attacker Linux (4) | ongeveer 20 GB |
| Pad B — tokendiefstal | ongeveer 8 GB | Victim (8) en Attacker Windows (4) | ongeveer 20 GB |
| Pad D — AD CS | ongeveer 8 GB | DC met AD CS (4) en client (6) | ongeveer 18 GB |
| Alles tegelijk | ongeveer 8 GB | Victim, Linux, Windows en DC | ongeveer 28 GB: krap maar werkbaar |

Richtwaarden voor de schijf: 40 tot 60 GB per Windows-VM, ongeveer 40 GB voor de server en 25 tot 30 GB voor Kali.

## VMware-instellingen

| Onderwerp | Instelling |
|---|---|
| vTPM | Een TPM-apparaat toevoegen kan pas na VM-encryptie. Kies "Only the files needed to support TPM are encrypted" |
| Netwerk | NAT (VMnet8) voor Pad A en Pad B, zodat de cloud bereikbaar is; host-only voor wat afgeschermd moet blijven |
| Snapshots | Vóór elke destructieve test: de TPM-lockout, een wijziging aan de CA, een toestelregistratie |
| Biometrie | Gezicht en vingerafdruk bestaan niet in een VM; alleen de PIN. Voor de vraag PIN tegenover wachtwoord is dat geen probleem |
| YubiKey doorgeven aan een VM | In het `.vmx`-bestand `usb.generic.allowHID = "TRUE"` en `usb.generic.allowLastHID = "TRUE"` zetten (soms ook `usb.generic.allowCCID = "TRUE"`), en via VM → Removable Devices het niet-gedeelde apparaat verbinden. Wij hebben dit niet gebruikt: de tests met de YubiKey draaiden op de host |

## Netwerk en certificaten voor AiTM

| Onderdeel | Ontwerp |
|---|---|
| Segment | Eén NAT-segment, gescheiden van het schoolnetwerk; uitgaand internet nodig, niets inkomend |
| DNS | Het phishingdomein via het hosts-bestand van de victim naar de proxy laten wijzen |
| Certificaat, optie A | Een echt eigen domein met Let's Encrypt. Het meest realistisch, maar het is echte phishinginfrastructuur |
| Certificaat, optie B | Een eigen CA, waarvan je het rootcertificaat op de victim installeert |

**Wat we deden.** Optie B, in de eenvoudigste vorm: Evilginx 3.3.0 gestart met `-developer` maakt zelf een CA aan, en die vertrouwen we op de victim. Het traject met DuckDNS en Let's Encrypt bleek niet nodig ([Pad A]({{ '/paden/pad-a/' | relative_url }}), valkuil 29).

## Risico's waar we rekening mee hielden

- **FIDO2-doorgifte** ligt op het kritieke pad van meerdere onderdelen. Daarom is de YubiKey als eerste gevalideerd, en draaien die tests op de host.
- **Het encryptiewachtwoord van de victim-VM.** Kwijt betekent VM onbruikbaar.
- **Fraudedetectie van Microsoft** kan testaccounts blokkeren bij een AiTM-aanval tegen een echte tenant. Daarom vooraf afgestemd met de lector.
- **Phishlets voor Entra breken** door wijzigingen aan de aanmeldpagina. Dat is ook gebeurd: de eerste phishlet liep vast na de gebruikersnaam (valkuil 24).
- **Tools veranderen snel.** Microsoft haalde in februari 2026 de familiestatus (FOCI) van Azure CLI weg; een commando dat vandaag werkt, kan over enkele weken falen. In onze test gedroeg Azure CLI zich inderdaad als een client buiten de familie ([PB-13]({{ '/playbooks/pb-13-foci/' | relative_url }})).
- **De omvang.** Vier protocollen, acht MFA-methoden, tokendiefstal, verdediging en quantum, met vier studenten in twaalf weken. Daarom de indeling in vier paden.

## Samenwerken op één lab

Het lab staat op één laptop. De basis-VM's zijn als OVF te exporteren, zodat teamleden ze op hun eigen laptop kunnen draaien voor tests die geen fysieke hardware vragen (Pad A, B en D). Er is één YubiKey, dus de FIDO2-tests staan na elkaar in de planning en niet naast elkaar.
