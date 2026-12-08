---
title: "Protocollen"
nav_order: 1
parent: "Theorie"
---

# Protocollen

De vier protocollen doen niet hetzelfde. CBA bewijst identiteit met een certificaat. SAML en OIDC regelen aanmelding bij applicaties. OAuth 2.0 regelt toegang voor applicaties. In Entra ID hangen ze samen: Entra is de identiteitsprovider, spreekt SAML of OIDC met applicaties, geeft onderliggend OAuth 2.0-tokens uit en aanvaardt CBA als sterke primaire factor.

| Protocol | Wat het doet | Belangrijkste zwakte | Phishing-resistent? |
|---|---|---|---|
| CBA | Identiteit bewijzen met een X.509-certificaat | De PKI erachter: wie mag certificaten uitgeven? | Ja, er is geen deelbaar geheim |
| SAML | Web-SSO met een ondertekende XML-assertion | Handtekeningvalidatie en Golden SAML | Nee, hangt af van de factor |
| OAuth 2.0 | Autorisatie: toegang voor een app, via tokens | Tokendiefstal en consent phishing | Nee, hangt af van de factor |
| OIDC | Authenticatie bovenop OAuth, via een ID-token | Zwakke tokenvalidatie; erft de OAuth-zwaktes | Nee, hangt af van de factor |

## 4.1 Certificate-based authentication (CBA)

**Werking.** De gebruiker of het toestel bezit een X.509-certificaat met een privésleutel, liefst opgeslagen in een TPM of smartcard. Bij het aanmelden bewijst de client het bezit van de privésleutel met een cryptografische challenge. De server controleert het certificaat tegen een vertrouwde certificeringsinstantie (CA). In Entra ID kan CBA als primaire, wachtwoordloze factor dienen, en afhankelijk van de configuratie telt het certificaat als één of als twee factoren.

**Aanvalsoppervlak.**

- *Zwakke of misbruikte PKI.* Wie te veel rechten heeft op de CA of op een certificaattemplate, kan certificaten laten uitgeven op naam van anderen. De ESC-reeks van SpecterOps beschrijft deze misconfiguraties in Active Directory Certificate Services.
- *Diefstal van de privésleutel.* Een sleutel die in software exporteerbaar is, kan gekopieerd en elders gebruikt worden.
- *Fouten in mapping en validatie.* Een te losse koppeling tussen certificaat en account, of ontbrekende intrekkingscontrole (CRL/OCSP).

**Uitgevoerde aanval: ESC1 (Pad D) — Getest.** De aanval misbruikt een certificaattemplate waarin "Supply in the request" aanstaat: de aanvrager kiest dan zelf op welke naam het certificaat wordt uitgegeven.

| Stap | Wat er gebeurt |
|---|---|
| 1 | Kwetsbare template in AD CS vinden: "Supply in the request" staat aan |
| 2 | Certificaat aanvragen op een zelfgekozen naam: voor de domeinbeheerder en voor een Entra-testgebruiker |
| 3 | Aanmelden met dat certificaat: on-prem met Certipy, in de cloud via de browser |

Resultaat: geslaagd on-prem; in de cloud aangemeld met het vervalste certificaat.

- **On-prem:** aangemeld als Administrator via LDAPS op de domain controller.
- **Cloud:** aangemeld met het vervalste certificaat, zonder dat de Authenticator-app nodig was. Entra ID telde het certificaat als MFA: het sign-in log toont een MFA-claim in het token. Of daarmee een afgedwongen MFA-policy is omzeild, is nog niet sluitend aangetoond (zie het sign-in log in PB-10).

{: .todo }
> Nog aan te vullen door de eigenaar van Pad D: uit het sign-in log de gebruiker, het tabblad Authentication details en het tabblad Conditional Access, zodat vaststaat dat een policy met Require MFA is toegepast (het log toont nu "Single-factor authentication"); welke policy gold voor `MFA3-CBA-user` (`MFA3-CBA-requireZ` of `12-MFA4-CBA-require`); `certipy auth` met het certificaat dat als `testuser` is aangevraagd. Nog niet uitgevoerd: de controletest met de verdediging aan en de intrekkingstest. Details in [PB-10]({{ '/playbooks/pb-10-esc1/' | relative_url }}).

**Waarom de aanval slaagt.** Het protocol zelf is niet gebroken. Entra ID vertrouwt elk certificaat dat door de geconfigureerde CA is uitgegeven en dat op een account past. De vraag "wie is deze gebruiker" is daardoor verschoven naar "wie mag bij deze CA een certificaat op die naam krijgen". Een fout in één template volstaat om elke gebruiker te imiteren, inclusief het MFA-bewijs.

**Verdediging.** "Supply in the request" uitschakelen of manager-goedkeuring vereisen op templates met clientauthenticatie; inschrijfrechten beperken; sterke certificaatmapping in Entra CBA (op basis van uitgever en serienummer of SKI in plaats van alleen de naam); intrekkingscontrole afdwingen; de CA monitoren als een systeem van het hoogste niveau.

**Phishing-resistance.** Hoog: er is geen geheim dat een gebruiker in een nagemaakte pagina kan intikken. De zwakte zit in de keten die certificaten uitgeeft.

**Quantum.** Certificaten steunen op RSA of ECC. Beide zijn te breken met het algoritme van Shor zodra er een voldoende krachtige quantumcomputer bestaat. Zonder migratie naar post-quantum handtekeningen is CBA op termijn kwetsbaar (hoofdstuk 9).

## 4.2 SAML

**Werking.** SAML 2.0 regelt web-SSO tussen een identiteitsprovider (IdP) en een serviceprovider (SP). De gebruiker meldt aan bij de IdP. Die stuurt een digitaal ondertekende XML-assertion via de browser naar de SP, die de handtekening vertrouwt en de gebruiker aanmeldt.

**Aanvalsoppervlak.**

- *Zwakke handtekeningvalidatie.* Bij XML Signature Wrapping manipuleert de aanvaller de structuur van het document zodat de SP een niet-ondertekend deel aanvaardt.
- *Golden SAML.* Wie de ondertekeningssleutel van de IdP bemachtigt, maakt zelf geldige assertions voor elke gebruiker. Dat is krachtig en moeilijk te detecteren, want er is geen aanmelding bij de IdP meer nodig.
- *Slecht gevalideerde velden.* Ontbrekende controle op `Audience`, `Recipient`, tijdsvensters of hergebruik.
- *AiTM.* De flow loopt door de browser, dus een reverse proxy kan de sessie onderscheppen.

**Uitwerking — Analyse.** SAML is in dit project niet met een eigen test-SP gedemonstreerd. De AiTM-zwakte is dezelfde als bij OIDC en wordt via Pad A aangetoond. Golden SAML is theoretisch uitgewerkt: het vereist de ondertekeningssleutel, wat in een cloud-only Entra-tenant neerkomt op beheerdersrechten op de federatie-instellingen.

{: .todo }
> Te beslissen door het team: blijft SAML bij analyse (met OIDC als live-demo), of wordt er nog een test-SP gebouwd? Pas deze alinea aan volgens de beslissing en het antwoord van de opdrachtgever.

**Phishing-resistance.** Het protocol beschermt niet tegen een proxy. De weerstand komt van de factor die de IdP gebruikt.

**Quantum.** De handtekeningen steunen op RSA of ECDSA en zijn dus post-quantum kwetsbaar. SAML is bovendien een ouder protocol dat traag evolueert.

## 4.3 OAuth 2.0

**Werking.** OAuth 2.0 is een autorisatiestandaard (RFC 6749). Een applicatie krijgt namens de gebruiker toegang tot gegevens zonder het wachtwoord te kennen. Er zijn vier rollen: de resource owner (gebruiker), de client (applicatie), de authorization server (Entra ID) en de resource server (de API). De aanbevolen flow is de Authorization Code flow met PKCE: de applicatie krijgt via de browser een tijdelijke code en wisselt die op de achtergrond in voor een access-token en meestal een refresh-token. OAuth zegt niets over wie de gebruiker is; het regelt alleen wat een applicatie mag.

**Aanvalsoppervlak.** We onderscheiden vijf clusters.

| Aanval | Grijpt in bij | Omzeilt MFA? | Kernverdediging |
|---|---|---|---|
| Device code phishing | Start van de flow | Ja, op tokenniveau | Device-code-flow blokkeren via Conditional Access |
| AiTM (Evilginx) | Aanmelding en sessie | Ja bij phishbare MFA, niet bij phishing-resistente | Phishing-resistente MFA en Token Protection |
| Code-onderschepping | Redirect en token-endpoint | Indirect | Exacte `redirect_uri`, verplichte PKCE en `state` |
| Tokenlekken en te ruime scopes | Na tokenuitgifte | N.v.t. | Veilige opslag, minimale scopes, token binding |
| Consent phishing | Toestemmingsscherm | Ja, raakt de authenticatie niet | App-consent-policies en monitoring |

*Device code phishing* is de enige flow waarbij de aanvaller de flow start namens het slachtoffer. Het slachtoffer meldt aan op de echte Microsoft-pagina met eigen wachtwoord en MFA; de aanvaller, die het token-endpoint bevraagt, ontvangt de tokens. *Consent phishing* vraagt nooit om een wachtwoord: het slachtoffer geeft zelf toestemming aan een kwaadaardige applicatie, die daarna met `offline_access` langdurig toegang houdt.

**De flows.** OAuth kent meerdere flows (grant types). Welke toegelaten zijn, bepaalt mee het aanvalsoppervlak.

| Flow | Waarvoor | Status |
|---|---|---|
| Authorization Code met PKCE | Webapps, mobiele apps, single-page apps | Aanbevolen; de standaardkeuze |
| Client Credentials | Machine naar machine, zonder gebruiker | Prima voor dat doel |
| Device Authorization Grant (device code) | Toestellen met beperkte invoer; de gebruiker keurt goed op een tweede toestel | Bruikbaar, maar misbruikt voor phishing (PB-11) |
| Refresh Token | Een nieuw access-token zonder opnieuw aan te melden | Standaardonderdeel |
| Implicit | Oude flow die het token in de browserredirect teruggaf | Afgeraden; verdwijnt in OAuth 2.1 |
| Resource Owner Password Credentials (wachtwoord-flow) | De applicatie neemt zelf het wachtwoord aan | Afgeraden; verdwijnt in OAuth 2.1 (PB-14) |

**De maatstaf: RFC 9700.** In januari 2025 publiceerde de IETF RFC 9700, de best current practice voor de beveiliging van OAuth 2.0 en de basis van OAuth 2.1. De kernpunten: PKCE verplicht voor elke authorization-code-flow; de implicit flow en de wachtwoord-flow afgeschaft; exacte vergelijking van de redirect-URI; bescherming tegen mix-up-aanvallen via de `iss`-parameter; en tokens die aan de afzender gebonden zijn (via mTLS of DPoP), zodat een gestolen bearer-token alleen niet volstaat. Bij elke aanval hieronder is aan te wijzen welke aanbeveling ze had voorkomen.

**Uitgevoerde aanvallen — Getest.** OAuth is op twee manieren getest. De tokenkant is in Pad B aangetoond: tokens verkrijgen met enkel een wachtwoord, een refresh-token hergebruiken en een PRT inwisselen voor access-tokens (hoofdstuk 5). Daarnaast is het protocol zelf getest, los van een MFA-methode, op 22/11/2026 met roadtx en rechtstreekse aanvragen aan het token-endpoint.

| Test | Wat het toont | Resultaat | Playbook |
|---|---|---|---|
| Device code phishing | De tokens gaan naar wie de flow startte, niet naar wie aanmeldt | Geslaagd | [PB-11]({{ '/playbooks/pb-11-device-code-phishing/' | relative_url }}) |
| Device-code-flow blokkeren | Conditional Access op de authenticatieflow | Aanval geblokkeerd | [PB-12]({{ '/playbooks/pb-12-device-code-blokkeren/' | relative_url }}) |
| Familietokens (FOCI) | Een refresh-token van één client werkt bij een andere client | Geslaagd van Teams naar Office; geweigerd met Azure CLI | [PB-13]({{ '/playbooks/pb-13-foci/' | relative_url }}) |
| Wachtwoord-flow en tokeninhoud | ROPC, scopes van een publieke client, ID-token | Wachtwoord-flow geblokkeerd door een platformpolicy | [PB-14]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}) |

*Device code phishing.* De aanvaller startte de flow met roadtx; het slachtoffer voerde de code in op de echte Microsoft-pagina en meldde aan. De aanvaller kreeg een access-token en een refresh-token op naam van het slachtoffer, riep daarmee Microsoft Graph aan en haalde met het refresh-token een nieuw access-token op. In de test werd alleen een wachtwoord gevraagd (`amr: pwd`); dat ook een phishing-resistente factor de aanval niet stopt, volgt uit het ontwerp van de flow maar is hier niet aangetoond.

Twee vaststellingen maken de aanval sterker dan verwacht:

- *De aanvaller kiest de client.* Met Azure CLI las het slachtoffer "Microsoft Azure Cross-platform Command Line Interface"; met Teams stond er "Microsoft Teams". Met de client veranderen ook de scopes: Azure CLI geeft beheer van gebruikers, groepen en applicaties, Teams geeft mail, bestanden, agenda en chat. Het slachtoffer krijgt die rechten nooit te zien.
- *Het spoor in het log is beperkt.* De aanmelding staat in het sign-in log met de browser van het slachtoffer. De aanvaller wordt pas zichtbaar bij het gebruik van het refresh-token, als user agent `python-requests`. Entra onthoudt wel dat de sessie uit de device-code-flow komt en markeert ze als ongebonden.

Microsoft heeft remmen in de flow gebouwd: de codepagina waarschuwt voor codes uit onbetrouwbare bronnen, en een goedkeuringsscherm noemt de applicatie en de locatie van het andere toestel en raadt af goed te keuren bij een onverwachte code. Beide leggen de beslissing bij de gebruiker.

*Blokkeren met Conditional Access.* Een policy met de voorwaarde Authentication flows → Device code flow en Grant: Block stopte de aanval na de aanmelding, met foutcode 53003. De aanvaller kreeg geen tokens en geen foutmelding; een gewone aanmelding van hetzelfde account bleef werken. Dit is de enige geteste verdediging die niet van de gebruiker afhangt.

*Familietokens.* Volgens de standaard hoort een refresh-token bij één client (RFC 6749, sectie 6). Het refresh-token van Teams bleek een familietoken (`foci: 1` in het tokenantwoord) en leverde zonder nieuwe aanmelding een access-token van Office op, met de bredere scopes van Office. Het slachtoffer keurde alleen "Microsoft Teams" goed. Een client buiten de familie werd geweigerd (`AADSTS70000`). Azure CLI gedroeg zich in deze tenant ook als een client buiten de familie, hoewel de literatuur die client als lid vermeldt; de reden is niet vastgesteld.

*Wachtwoord-flow.* De wachtwoord-flow (Resource Owner Password Credentials) heeft geen aanmeldpagina en kan dus geen MFA vragen; RFC 9700 raadt ze af. Op 12/11/2026 werkte ze in de tenant voor een account zonder MFA-eis. Op 22/11/2026 werd ze geblokkeerd door de platformpolicy uit hoofdstuk 8, omdat roadtx geen besturingssysteem meldt. Opvallend is dat die policy alleen op Exchange Online gericht is en toch een aanvraag voor Microsoft Graph blokkeerde; de verklaring is niet geverifieerd.

*Niet getest.* Consent phishing en de tests op `redirect_uri`, PKCE en `state` vragen een eigen app-registratie en zijn nog niet uitgevoerd (zie het [Testplan protocollen]({{ '/naslag/protocoltesten/' | relative_url }})). Wel vastgesteld bij de OIDC-test van 02/12/2026: gebruikerstoestemming staat uit in de tenant, zodat een nieuwe applicatie admin-consent nodig heeft ([PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }})). De verdediging tegen consent phishing staat dus al aan.

**Verdediging.** De device-code-flow blokkeren met Conditional Access voor iedereen die ze niet nodig heeft; platformen en clients beperken; sign-in logs bewaken op "Device code flow" en op een wissel van user agent binnen één sessie; gebruikers leren dat een onverwachte code nooit ingevoerd of goedgekeurd wordt. Token Protection bindt de sessie aan het toestel, maar gold in de test niet voor deze flow.

**Phishing-resistance.** Niet inherent aanwezig. OAuth beschermt niet tegen een gebruiker die vrijwillig toestemming geeft of tegen een proxy.

**Quantum.** OAuth-tokens zijn meestal bearer-tokens. De handtekening op JWT's (RS256) en de onderliggende TLS steunen op asymmetrische cryptografie. Het protocol is algoritme-onafhankelijk; de migratie zit in de gebruikte cryptografie.

## 4.4 OpenID Connect (OIDC)

**Werking.** OIDC is een dunne authenticatielaag bovenop OAuth 2.0. Na de authorization-code-flow krijgt de applicatie naast het access-token een ID-token: een ondertekende JWT met claims over de gebruiker en de aanmelding. De belangrijkste zijn `iss` (de uitgever), `aud` (voor welke applicatie), `sub` (de gebruiker), `exp` (de geldigheid) en `nonce` (gekoppeld aan één aanmeldverzoek). De applicatie, de relying party (RP), gebruikt het ID-token als bewijs dat de gebruiker is aangemeld. Entra ID gebruikt OIDC als het moderne SSO-protocol.

**Aanvalsoppervlak.** Entra geeft een correct ondertekend ID-token. De zwakte zit bij de applicatie die het token moet valideren.

| Zwakte in de applicatie | Gevolg |
|---|---|
| Handtekening niet gecontroleerd | Een vervalst token wordt aanvaard |
| `alg: none` aanvaard | Een token zonder handtekening wordt aanvaard |
| `aud` niet gecontroleerd | Een token voor een andere applicatie wordt aanvaard |
| `iss` niet gecontroleerd | Een token van een vreemde uitgever wordt aanvaard |
| `exp` niet gecontroleerd | Een verlopen token wordt aanvaard |
| `nonce` niet gecontroleerd | Hergebruik en injectie van een token uit een andere aanmelding |
| ID-token en access-token verward | Het verkeerde token dient als identiteitsbewijs |

Daarnaast erft OIDC de zwaktes van OAuth (redirect-manipulatie, consent phishing, tokendiefstal), en is de browser-flow via een reverse proxy te onderscheppen.

**Uitgevoerde aanvallen — Getest.** Op 02/12/2026 getest met een eigen relying party in twee standen, sterk en bewust zwak, en een harnas dat vervormde tokens aanbiedt. De volledige uitwerking staat in [PB-18]({{ '/playbooks/pb-18-oidc-idtokenvalidatie/' | relative_url }}).

| Test | Wat het toont | Sterke RP | Zwakke RP |
|---|---|---|---|
| Verkeerde handtekening, `alg: none` | De applicatie vertrouwt de header of controleert de handtekening niet | Geweigerd | Aanvaard |
| Verkeerde `aud`, verkeerde `iss` | Een token van een andere applicatie of uitgever | Geweigerd | Aanvaard |
| Verlopen token (`exp`) | Geen controle op de geldigheid | Geweigerd | Aanvaard |
| `nonce` ontbreekt of is fout | Hergebruik of injectie van een token | Geweigerd | Aanvaard |
| ID-token aanbieden aan Microsoft Graph | Het ID-token is geen sleutel voor een API | HTTP 401, `InvalidAuthenticationToken` | — |
| Access-token aanbieden aan de RP | Het access-token is geen identiteitsbewijs | Geweigerd | — |

De sterke RP aanvaardde alleen een echt, geldig token. Het echte Entra-token werd aanvaard met de juiste `aud` en geweigerd zodra de RP een andere `aud` verwachtte. De zwakke RP slaat elke controle over en aanvaardde daardoor elk vervormd token; dat toont het gevolg van ontbrekende validatie, niet een fout in een bestaande applicatie.

Het ID-token zelf heeft geen bescherming tegen hergebruik: de sterke RP aanvaardde hetzelfde geldige token twee keer. Wat hergebruik in de flow tegenhoudt, is de `nonce`.

Eerder, op 22/11/2026, is het ID-token uit een device-code-aanmelding met roadtx bekeken in [PB-14]({{ '/playbooks/pb-14-tokens-en-scopes/' | relative_url }}). Dat token was niet ondertekend (`alg: none`), had de client-ID van de applicatie als `aud` en bevatte geen `nonce`.

*Niet getest.* De controle op `state`, een test tegen een externe OIDC-bibliotheek en het uitwisselen van tokens tussen twee echte applicaties. De zwakke stand is alleen in het harnas getest; er is geen vervalst token in de draaiende applicatie geïnjecteerd.

OIDC is ook het protocol waarover de AiTM-aanval van Pad A loopt: de proxy onderschept de sessiecookie en tokens na een geldige aanmelding. Die aanval test de MFA-methode, niet het protocol.

{: .todo }
> Door de eigenaar van Pad A: het resultaat van de AiTM-demo over OIDC (welke cookies en tokens zijn onderschept, hoe is de sessie hergebruikt), met screenshots.

**Verdediging.** Een beproefde OIDC-bibliotheek gebruiken met de validatie van handtekening en claims (`aud`, `iss`, `exp`) aan, het toegelaten algoritme vastleggen, en de `nonce` controleren. In onze tenant vroeg de testapp bovendien om admin-consent, omdat gebruikerstoestemming uitstaat: een gebruiker kan niet zelf een applicatie toestemming geven. Dat is de verdediging tegen consent phishing (zie 4.3).

**Phishing-resistance.** OIDC is zelf geen verdediging tegen phishing; de sterkte hangt af van de gebruikte factor en van Conditional Access met token binding. De binding van het ID-token aan `aud` en `nonce` voorkomt wel dat een token voor een andere applicatie of een andere aanmelding wordt hergebruikt.

**Quantum.** Entra ondertekent het ID-token met RS256, asymmetrische cryptografie die kwetsbaar is voor Shor. De validatie van de claims blijft dezelfde; alleen het handtekeningalgoritme moet op termijn post-quantum worden. OIDC evolueert actief, waardoor die overstap realistischer is dan bij SAML.

**Bevinding.** Protocollen krijgen een bevinding, geen cijfer. OIDC is solide aan de kant van de uitgever; de beveiliging in de praktijk hangt af van correcte validatie van het token in de applicatie. Een RP die handtekening, `aud`, `iss`, `exp` en `nonce` controleert, weerstond alle geteste aanvallen.
