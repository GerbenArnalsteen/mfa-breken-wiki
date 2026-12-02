---
title: "PB-15 YubiKey: proximity en domain binding"
nav_order: 15
parent: "Playbooks"
---

# PB-15 YubiKey: proximity en domain binding

| | |
|---|---|
| **Pad** | C |
| **Doel** | Aantonen dat een passkey op een USB-dongle (1) pas tekent na een fysieke aanraking en (2) alleen tekent voor het domein waarvoor ze is aangemaakt |
| **Tooling** | Python 3.12, python-fido2 2.2.1, eigen scripts `ctap2_inspect.py`, `proximity_test.py` en `domain_binding_test.py`; `ykman info` |
| **Waar** | Windows 11 rechtstreeks op de host (PowerShell als beheerder, geen VM) |
| **Status** | Getest — beide tests geslaagd op 25/11/2026 |
| **Bevindingen** | B-YK-01 tot B-YK-07 (zie [Pad C]({{ '/paden/pad-c/' | relative_url }}#bevindingen)) |

## Startcondities

| Onderdeel | Waarde |
|---|---|
| Authenticator | YubiKey 5 NFC, firmware 5.1.2 (bevestigd met `ykman info`, figuur 15.1), USB-A, NFC-transport ingeschakeld |
| USB-identificatie | VID 1050 / PID 0407 |
| AAGUID | `fa2b99dc-9e39-4257-8f92-4a30d23c4118` |
| CTAP-versies | `U2F_V2`, `FIDO_2_0` (dus CTAP 2.0, geen 2.1) |
| Opties en extensies | `rk`, `up`, `clientPin` (PIN ingesteld); extensie `hmac-secret`; maximale berichtgrootte 1200 bytes |
| Software | Python 3.12, python-fido2 2.2.1, Windows 11 |
| Scope | Lokale test op CTAP2-niveau, zonder Entra-tenant of Conditional Access-policy. Fictieve labdomeinen en niet-resident credentials: er blijft niets achter op de sleutel |

De firmware van een YubiKey is niet te updaten.

## Scripts

| Script | Wat het doet |
|---|---|
| [`ctap2_inspect.py`]({{ '/assets/pad-c/ctap2_inspect.py' | relative_url }}) | Vraagt met GetInfo de CTAP-versies, de AAGUID, de opties, de extensies en de maximale berichtgrootte op |
| [`proximity_test.py`]({{ '/assets/pad-c/proximity_test.py' | relative_url }}) | Voert `make_credential` twee keer uit: één keer zonder en één keer met aanraking |
| [`domain_binding_test.py`]({{ '/assets/pad-c/domain_binding_test.py' | relative_url }}) | Registreert een credential voor het echte domein en probeert het daarna onder een namaakdomein en onder het echte domein te gebruiken |

Installatie en uitvoering:

```
pip install fido2
python .\ctap2_inspect.py
python .\proximity_test.py
python .\domain_binding_test.py
```

De scripts vragen de FIDO2-PIN van de sleutel. Beide tests gebruiken ES256 (`alg: -7`) en zetten `rk` niet, zodat er geen credential op de sleutel achterblijft.

## Uitvoering

**Test 1 — proximity check (User Presence).** `proximity_test.py` vraagt de sleutel twee keer om een credential aan te maken voor de rpId `proximity-lab.local`:

1. Run 1, zonder aanraking: de sleutel 8 seconden laten knipperen zonder de knop aan te raken. Het script breekt de operatie daarna zelf af.
2. Run 2, met aanraking: de knop aanraken zodra de sleutel knippert.

**Test 2 — domain binding.** `domain_binding_test.py` doet drie stappen met hetzelfde credential:

1. Registreren voor het echte labdomein `login.goeddomein-lab.local`.
2. Aanmelden via het namaakdomein `login.namaak-phishing.local`, zoals een phishingproxy dat zou doen.
3. Aanmelden via het echte domein.

## Resultaat

**Test 1 — proximity check (25/11/2026).**

| Scenario | Resultaat | UP-vlag | UV-vlag | Keepalive `UP_NEEDED` |
|---|---|---|---|---|
| 1. Geen aanraking (8 s) | **Afgebroken**: `0x2D CTAP2_ERR_KEEPALIVE_CANCEL`, geen credential | — | — | Ja, na 0,3 s |
| 2. Wel aanraking | **Geslaagd** | True | True | Ja, na 0,4 s |

Zonder aanraking meldt de sleutel na 0,3 s de keepalive-status `UP_NEEDED` en blijft hij knipperen. Na 8 s breekt de client de operatie af en ontstaat er geen credential. Met aanraking slaagt dezelfde operatie. De authenticator data bevat dan de UP-vlag (bit 0) en de UV-vlag (bit 2): de handtekening bevestigt dat iemand fysiek aanwezig was en dat die persoon de PIN kende.

```
======================================================================
RUN 1  --  GEEN AANRAKING (verwacht: FAALT door timeout)
======================================================================
>>> RAAK DE KNOP NU NIET AAN. De key gaat knipperen; negeer dat 8 seconden.

    [keepalive] UP_NEEDED  ->  de YubiKey knippert en wacht op een aanraking (0.3s)

[+] Operatie AFGEBROKEN zonder resultaat. (CtapError 0x2D (<ERR.KEEPALIVE_CANCEL: 45>))
[+] UP_NEEDED gezien : True

======================================================================
RUN 2  --  WEL AANRAKING (verwacht: SLAAGT, UP-vlag = True)
======================================================================
>>> DRUK NU OP DE GOUDEN KNOP zodra de key knippert.

    [keepalive] UP_NEEDED  ->  de YubiKey knippert en wacht op een aanraking (0.4s)

[+] make_credential GESLAAGD.
[+] UP-vlag (User Presence) : True
[+] UV-vlag (User Verified)  : True
```

**Test 2 — domain binding (25/11/2026).**

| Stap | Domein (rpId) | Resultaat | Aanraking gevraagd? |
|---|---|---|---|
| 1. Registratie | `login.goeddomein-lab.local` | **Geslaagd** | Ja |
| 2. Aanmelden via het namaakdomein | `login.namaak-phishing.local` | **Geweigerd**: `0x2E CTAP2_ERR_NO_CREDENTIALS` | Ja, de sleutel knipperde |
| 3. Aanmelden via het echte domein | `login.goeddomein-lab.local` | **Geslaagd** | Ja |

De rpIdHash was bij de registratie en bij de aanmelding op het echte domein dezelfde, en gelijk aan SHA-256 van het echte domein. Het credential-ID is 64 bytes lang en niet-resident.

```
STAP 1  --  REGISTREER CREDENTIAL VOOR HET ECHTE DOMEIN
Domein (rpId)     : login.goeddomein-lab.local
[+] Registratie geslaagd.
[+] credential-ID (len 64): f7bee77d5141f327d8b8c6b237f058059b9e777ff1b9edb6...
[+] rpIdHash in auth data : 80df6eae47e7f493958cd6489b90935d634761bb47017f24ea62e09de0501787
[+] SHA-256(echte domein) : 80df6eae47e7f493958cd6489b90935d634761bb47017f24ea62e09de0501787
[+] rpIdHash == SHA-256(rpId)? -> True

STAP 2  --  PHISHING-POGING (verkeerd/namaak-domein)
Een AiTM-proxy (bv. Evilginx) zou zich voordoen als: login.namaak-phishing.local
    [keepalive] UP_NEEDED -> raak de knop aan
[+] GEWEIGERD door de YubiKey. (CtapError 0x2E)
    0x2E = CTAP2_ERR_NO_CREDENTIALS: de authenticator vindt geen credential dat bij dit domein hoort.
    Touch nodig geweest? -> True

STAP 3  --  CONTROLE (echt domein, moet SLAGEN)
Domein (rpId) : login.goeddomein-lab.local
[+] Login GESLAAGD voor het echte domein.
[+] rpIdHash in antwoord  : 80df6eae47e7f493958cd6489b90935d634761bb47017f24ea62e09de0501787
[+] rpIdHash == SHA-256(rpId)? -> True
```

De volledige uitvoer van beide runs: [`output_proximity_test.txt`]({{ '/assets/pad-c/output_proximity_test.txt' | relative_url }}) en [`output_domain_binding_test.txt`]({{ '/assets/pad-c/output_domain_binding_test.txt' | relative_url }}).

## Waarom

**Proximity.** Bij een USB-authenticator dwingt CTAP2 nabijheid af met de User-Presence-test: de sleutel rondt `make_credential` of `get_assertion` pas af na een aanraking van de capacitieve knop.

**Domain binding.** Elke authenticator data bevat een rpIdHash, de SHA-256 van de Relying Party ID (het domein). Bij een niet-resident credential is de rpId bovendien mee versleuteld in het credential-ID. Bij een aanmelding leidt de sleutel de privésleutel af uit de rpId die de client meestuurt. Een proxy op een ander domein levert dus een andere rpId aan, en de sleutel vindt geen credential.

**De sleutel vraagt ook bij de phishingpoging eerst een aanraking** en weigert pas daarna (B-YK-04). Dat is bewust: zo kan een aanvaller niet zonder interactie van het slachtoffer aftasten welke credentials op de sleutel staan. Ook mét die aanraking komt er geen handtekening voor het verkeerde domein.

## Kanttekeningen

- **UP bewijst aanwezigheid, geen afstand** (B-YK-05). De test toont dat iemand de knop aanraakt, niet waar die persoon zit ten opzichte van de browser. USB-UP is binair en kent geen afstandsdrempel. Wat dat betekent voor relaying staat in de [relaying-analyse van Pad C]({{ '/paden/pad-c/' | relative_url }}#relaying-analyse-usb-dongle).
- **Bewijs op authenticatorniveau.** De test spreekt de sleutel rechtstreeks aan over CTAP2. In een echte aanmelding bepaalt de browser de rpId uit de echte origin en geeft hij die door in `clientDataJSON`; een proxy kan dat niet beïnvloeden. De praktijkbevestiging in een echte browserflow is de Evilginx-test in [PB-16]({{ '/playbooks/pb-16-authenticator-passkey/' | relative_url }}).
- **CTAP 2.0** (B-YK-06). De sleutel meldt alleen `FIDO_2_0`. In CTAP 2.0 is een pinUvAuthToken niet gebonden aan één rpId of één operatie; in CTAP 2.1 wel, via permissies. Malware die een PIN-token bemachtigt, kan het op deze sleutel dus breder gebruiken. Een aanraking blijft per operatie vereist.

## Wat niet lukte

Niets; beide tests gaven het verwachte resultaat. Eén verwachting klopte niet: vooraf gingen we ervan uit dat de sleutel bij een verkeerd domein meestal geen aanraking vraagt. Op deze sleutel vraagt hij die wel.

## Bewijs

Alle screenshots dateren van 25/11/2026. De video's staan op de pagina [Demo's]({{ '/demos/' | relative_url }}).

![Figuur 15.1 — ykman info: YubiKey 5 NFC, firmware 5.1.2]({{ '/assets/img/pb15-01-ykman-info.png' | relative_url }})

*Figuur 15.1 — `ykman info`: YubiKey 5 NFC, firmware 5.1.2*

**Proximity check.**

![Figuur 15.2 — Proximity-test: versies en run 1 zonder aanraking, afgebroken met 0x2D]({{ '/assets/img/pb15-02-proximity-run1.png' | relative_url }})

*Figuur 15.2 — Versies en run 1: zonder aanraking afgebroken met `0x2D`*

![Figuur 15.3 — Proximity-test: run 2 met aanraking geslaagd, UP en UV True, en de samenvatting]({{ '/assets/img/pb15-03-proximity-run2-samenvatting.png' | relative_url }})

*Figuur 15.3 — Run 2: met aanraking geslaagd, UP en UV True; samenvatting*

**Domain binding.**

![Figuur 15.4 — Domain binding: registratie voor het echte domein en de weigering onder het namaakdomein]({{ '/assets/img/pb15-04-domainbinding-stap1-2.png' | relative_url }})

*Figuur 15.4 — Stap 1 (registratie) en stap 2: geweigerd onder het namaakdomein met `0x2E`*

![Figuur 15.5 — Domain binding: aanmelding onder het echte domein geslaagd, en de samenvatting]({{ '/assets/img/pb15-05-domainbinding-stap3-samenvatting.png' | relative_url }})

*Figuur 15.5 — Stap 3: geslaagd onder het echte domein; samenvatting*
