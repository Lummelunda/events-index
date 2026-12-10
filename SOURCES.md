# Event Sources

*107 sources. Master list for event discovery, not a list of events to evaluate (those go in `urls.txt`).*

Generated from [`sources.json`](sources.json) by `build_sources.py`. Edit the JSON, not this file.

## How to select sources

Filter by **kind**, **region** and **topic**. Values within one filter are OR-ed, different filters are AND-ed:

```bash
python build_sources.py --list --kind organizer,association --region se,uk,nordic --topic unmanned,space
```

**Priority:** Sweden and UK first, then Nordics, then Baltics, rest of Europe, NATO and the US. `global` sources list events worldwide, so filter their results by region when checking.

## Categories

**Kinds**

| Value | Meaning | Sources |
| :--- | :--- | ---: |
| `aggregator` | Calendar or directory that lists many events from many organisers. Visit to find events. | 19 |
| `government` | Official calendars and programmes of governments, NATO, EU and agencies. | 10 |
| `organizer` | Company or body that runs one or more events. Visit to find new editions and sister events. | 52 |
| `association` | Industry association or cluster that runs or lists member events. | 13 |
| `academic` | University or learned-society events. | 4 |
| `thinktank` | Think tanks and policy institutes. Mostly policy forums, usually without an exhibition. | 5 |
| `media` | Trade press and news sites with event calendars or show previews. | 4 |

**Regions**

| Value | Meaning | Sources |
| :--- | :--- | ---: |
| `se` | Sweden | 4 |
| `nordic` | Nordic countries other than Sweden, or Nordic-wide | 5 |
| `baltic` | Baltic states | 3 |
| `uk` | United Kingdom | 37 |
| `eu` | Rest of Europe (EU member states and other European countries) | 49 |
| `us` | United States | 22 |
| `nato` | Other NATO members (e.g. Canada, Turkey) or NATO itself | 5 |
| `global` | Lists events worldwide; filter by region when checking | 23 |

**Topics**

| Value | Meaning | Sources |
| :--- | :--- | ---: |
| `defence` | General defence industry, procurement and capability | 89 |
| `security` | Homeland security, public safety, policing, borders, counter-terror | 21 |
| `land` | Land forces and vehicles | 14 |
| `maritime` | Naval and maritime, including undersea | 13 |
| `air` | Aerospace, air power and airshows | 17 |
| `unmanned` | Drones, uncrewed and autonomous systems, counter-UAS | 6 |
| `space` | Space and satellite, military and commercial | 14 |
| `cyber-c4isr` | Cyber, C4ISR, networks, electronic warfare and IT | 7 |
| `ai-data` | AI, data and analytics | 1 |
| `industrial` | Industrial base, manufacturing, supply chain, infrastructure and logistics | 6 |
| `energy` | Energy and utilities (no sources yet) | 0 |
| `innovation` | Defence-tech, startups, hackathons and innovation programmes | 8 |
| `policy` | Policy, strategy and political forums | 18 |

## Aggregator (19)

Calendar or directory that lists many events from many organisers. Visit to find events.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Adria Defense 2027 Calendar](https://www.adriadefense.com/defense-trade-shows-2027-global-calendar-top-military-exhibitions/) ⚠️ | global | defence | expo | annual | Editorial roundup of major 2027 shows with short descriptions. |
| [atndr Security Events](https://atndr.com/unitedstates/security/today) | us | security | conference, expo | continuous | Rolling security event feed. |
| [Bridge Exhibitions Defence and Aerospace Calendar](https://www.bridgeexhibitions.com/market-intelligence/defence-aerospace-exhibitions-2027/) ⚠️ | global | defence, air | expo, airshow | annual | Stand builder's 2027 calendar. Commercial motive, dates we checked were right. |
| [ConventionGrid Military and Defense Tradeshows](https://conventiongrid.com/military-defense-tradeshows/) | global | defence | expo, expo+conf | continuous | Per-show pages naming the next edition and city. |
| [Defence Agenda](https://defenceagenda.com/defence-aerospace-events) | eu, uk, us, global | defence, air, land, maritime, space, cyber-c4isr, unmanned | expo, expo+conf, airshow, conference | continuous | Editorial calendar with domain tags (Aerospace, Land, Naval, Space, Cyber, Unmanned) linking directly to official show pages. |
| [Defence Industries Events](https://www.defence-industries.com/events) | eu, global | defence | expo, expo+conf | continuous | 2025-2026 global listing with event-type tags. |
| [Defence Jobs EU - Defence Events](https://www.defencejobs.org/defence-events) | eu | defence | expo, conference | continuous | Job board's event list. Occasional unique finds in smaller member states. |
| [DefenceCal (MIKES)](https://defencecal.com/) | eu, uk, us, global | defence | expo, expo+conf, conference | continuous | ~187 curated events, 55 conferences. Carries exhibitor cost bands and registration deadlines, which almost nobody else does. |
| [Defense Advancement Events](https://www.defenseadvancement.com/events/) | eu, uk, us, global | defence | expo, expo+conf, airshow | continuous | Global military expo diary, one page per event. Commercial site, dates unverified. |
| [Defense Matrix Lab Exhibitions Calendar](https://www.defensematrixlab.com/en/defence-exhibitions-calendar) | global | defence | expo | continuous | Month-level only, no exact dates. |
| [DefSec Events Agenda](https://defsec.events/agenda) | eu, global | defence, security | expo, expo+conf, conference | continuous | Bilingual FR/EN directory for 2026-2027, searchable by country and category. |
| [Défense Zone Worldwide Calendar](https://defense-zone.com/en/blogs/news/calendrier-mondial-salons-defense-2027-2028) ⚠️ | eu, uk, us, global | defence | expo, expo+conf, airshow, conference | annual | Interactive globe and chronological list covering 300 events across 65 countries for 2027-2028, tagged as confirmed or TBC across seven themes. Edition-specific URL. |
| [GlobalSecurity.org World Defense Exhibitions](https://www.globalsecurity.org/military/world/industry.htm) | global | defence | expo | irregular | Long-running exhibitions calendar. Frequently stale. |
| [HallBrief Defense Trade Shows](https://hallbrief.com/trade-shows/defense/2027) ⚠️ | global | defence | expo | annual | Year-indexed listing, sometimes with exhibitor lists. |
| [Military Expos](https://www.militaryexpos.com/) | global | defence | expo, expo+conf | continuous | Chronological listing searchable by date, theme and location. |
| [Starbridge Top 100 Defense Conferences](https://starbridge.ai/blog/defense-conferences-2026) ⚠️ | us | defence | conference, expo+conf | annual | Ranked list of 100 US defence conferences with rough attendee numbers. Vendor content, ranking is a useful importance proxy. |
| [Tradefest Defense and Space](https://tradefest.io/en/tag/defense-and-space) | global | defence, space | expo, conference | continuous | Attendee reviews. Dates are user-submitted and frequently wrong. |
| [Warsight Defence Events Calendar](https://warsight.com/calendar/) | eu, uk, us, global | defence | expo, expo+conf, airshow, conference, policy | continuous | About 100 defence events per year across roughly 30 countries, each labelled confirmed or TBC. Has a subscribable .ics feed. |
| [WhoGoes Defense and Government Trade Shows](https://whogoes.co/blog/defense-government-trade-shows-2026) ⚠️ | us | defence | expo, conference | annual | Marketing blog ranking the biggest US shows. Scale check, not dates. |

## Government (10)

Official calendars and programmes of governments, NATO, EU and agencies.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Business Sweden Events Calendar](https://www.business-sweden.com/insights/calendar/) | se, global | industrial, defence | conference, expo | continuous | Swedish export agency. Market-entry briefings and pavilion programmes. |
| [DALO Danish Defence Acquisition](https://www.daloindustrydays.com/) | nordic | defence | expo, conference | annual | Danish acquisition agency industry days in Herning. URL is the Industry Days series site; DALO itself is the acquisition organisation under the Danish MoD. |
| [EUDIS Hackathon](https://eudis-hackathon.eu/) | eu | innovation, defence | conference | annual | EU-funded defence innovation hackathon series across member states. |
| [European Defence Agency Events](https://eda.europa.eu/news-and-events/events) | eu | defence, policy | conference, policy | continuous | Official calendar for EDA Defence Industry Conferences, workshops, and capability development briefings in Brussels. |
| [European Defence Fund / EOA Network](https://edfnetwork.eu/events/) | eu | defence, policy, innovation | conference, policy | continuous | Tracks national EDF Info Days, consortia matchmaking, and EU-level defence innovation conferences. |
| [NATO ACT Industry Forum](https://www.act.nato.int/activities/nato-industry-forum/) | nato, eu | defence, policy | policy, conference | annual | Official NATO industry engagement forum. |
| [NATO Edge](https://www.natoedge.nato.int/) | nato, eu | defence, innovation | conference, expo | annual | NATO's flagship innovation and technology conference with exhibition and demo stream. |
| [NATO Events and Summits](https://www.nato.int/en/news-and-events/events) | nato, eu | defence, policy | policy, conference | continuous | Summit, ministerial meetings and agency events. Mostly policy. Industry-facing events are listed separately at https://www.nato.int/en/work-with-us/business-and-project-opportunities/events. |
| [UK Defence and Security Exports Exhibition Calendar](https://www.gov.uk/government/publications/defence-event-and-exhibition-support/defence-export-exhibition-event-calendar) | uk, global | defence, security, air | expo, expo+conf, airshow | continuous | Official list of DSE-supported exhibitions with explicit start and end dates. Covers many non-UK events. |
| [US Defense Logistics Agency Events](https://www.dla.mil/Working-With-DLA/Events/) | us | defence, industrial | conference, expo | continuous | Official DLA-hosted industry days and supplier events. |

## Organizer (52)

Company or body that runs one or more events. Visit to find new editions and sister events.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [AUSA Meetings](https://www.ausa.org/meet) | us | defence, land | expo | annual | AUSA Annual in Washington DC. Also runs Global Force and LANPAC. |
| [BVV Brno](https://www.bvv.cz/en/idet/) | eu | defence, security | expo | annual | Runs IDET in Brno. |
| [Chief Disruptor](https://www.chiefdisruptor.com/) | uk | innovation, defence | conference | annual | Runs Future of Warfare Conference and DAIC Connect. Innovation framing, not procurement. |
| [Clarion Events Defence Portfolio](https://clarionevents.com/sectors/defence-and-security) | uk, eu, global | defence, maritime, security | expo, expo+conf | continuous | Runs DSEI UK, DSEI Germany, DSEI Japan, IT2EC, UDT. One relationship covers five records. |
| [Coges Events (Eurosatory)](https://www.cogesevents.com/) | eu | defence, land | expo | biennial-even | Runs Eurosatory (even years). Confirm the next edition's dates on the official site. |
| [Corinium CDAO Defence UK](https://cdao-defence-uk.coriniumintelligence.com/) | uk | ai-data, defence | conference | annual | Chief Data and Analytics Officer Defence UK. Senior data and AI leadership. |
| [Defence Disrupted](https://www.defence-disrupted.co.uk/) | uk | innovation, defence | conference | annual | UK defence innovation conference. |
| [Defence Expo Sweden](https://www.defenceexpo.se/) | se | defence | expo | annual | Swedish defence exhibition. |
| [Defence in Space](https://defenceinspace.com/) | uk | space, defence | conference | annual | UK military space conference. |
| [Defence iQ / IQPC](https://www.defenceiq.com/) | uk, eu, us | defence, land, maritime, air, unmanned, cyber-c4isr | conference, expo+conf | continuous | Runs IAV, Future Artillery, Military Helicopter, Maritime ISR, Uncrewed and Autonomous Systems, Counter-UAS Homeland, C4ISR Global and Full Spectrum Air Defence. |
| [Defence Leaders](https://defenceleaders.com/) | uk, eu | defence, land, maritime | conference, expo+conf | continuous | Runs Future Land Forces, Combat Engineer and Logistics, Combined Naval Event. |
| [DPRTE](https://www.dprte.co.uk/) | uk | defence | expo+conf | annual | UK MOD-facing procurement and export event, strong SME attendance. Separate Defence Summit strand. |
| [DroneX](https://dronexpo.co.uk/) | uk | unmanned | expo, expo+conf | annual | UK drone and uncrewed systems expo, co-located with security shows. |
| [DSEI Germany](https://www.dsei-germany.com/) | eu | defence, land, maritime, air, security | expo | annual | German edition of DSEI, held in Hannover. |
| [DSEI UK](https://www.dsei.co.uk/) | uk, global | defence, land, maritime, air, security | expo | biennial-odd | Biennial defence and security exhibition at ExCeL London (odd years). |
| [DVD Defence Vehicle Dynamics](https://www.dvdshow.co.uk) | uk | land, defence | expo | biennial-even | Biennial even years at Millbrook Proving Ground. |
| [Enforce Tac](https://www.enforcetac.com/en) | eu | security | expo | annual | Sits immediately before IWA OutdoorClassics at the same venue. |
| [Estonian Defence Week](https://edw.ee/en/estonian-defence-week/) | baltic | defence, policy | conference, expo | annual | Week-long programme including a symposium and industry days. One 'event' that is really several. |
| [EuroDefense Tech](https://eurodefense.tech/) | uk, eu | innovation, defence | conference, expo | annual | Defence-tech conference series with a London edition. Startup and VC oriented. |
| [Euronaval](https://www.euronaval.com/) | eu | maritime | expo | biennial-even | Even years at Le Bourget. |
| [Exponaut](https://ssdexpo.com/) | baltic | defence, security | expo | annual | Runs SSD in Riga. Organiser is based in Tallinn; earlier editions were held there, the next is in Riga. |
| [Farnborough International](https://farnborough.com/) | uk | air, defence | airshow | biennial-even | Runs the airshow and the Farnborough exhibition centre used by IAV. The airshow is biennial (even years, no show in odd years); its own site is https://www.farnboroughairshow.com/. |
| [FISA](https://www.bedex.brussels/en/) | eu | defence | expo | annual | Runs BEDEX in Brussels. Young show (first edition 2026): verify it is still running each cycle. Official BEDEX site (Brussels European Defence Exhibition & Conference). |
| [FMUK Events](https://fmuk-online.co.uk/) | uk | industrial | conference | continuous | Facilities management events including Defence Estates Infrastructure. |
| [Fundacion FEINDEF](https://feindef.com/) | eu | defence | expo | biennial-odd | Runs FEINDEF at IFEMA Madrid. Blocks plain HTTP clients (403); open in a browser or use a scraper. |
| [Future Forces Exhibition and Conference](https://future-forces.org/?lang=en) | eu | defence, security | expo+conf | biennial-even | Prague. CBRN, medical and military technology. Even years. |
| [International Security Expo](https://www.internationalsecurityexpo.com) | uk | security, cyber-c4isr | expo, expo+conf | annual | London, Olympia. Counter-terror, borders, cyber and protective security. |
| [IT2EC](https://www.itec.co.uk/) | uk, eu | defence | expo+conf | annual | Rebranded IT2EC. Military training and simulation expo and conference in London. |
| [Marine Corps Association / Modern Day Marine](https://marinemilitaryexpos.com/) | us | defence, land | expo, expo+conf | annual | Primary organiser site for Modern Day Marine in Washington, D.C. |
| [Messe Duesseldorf](https://www.xponential-europe.com/) | eu | unmanned | expo | annual | Runs XPONENTIAL Europe with AUVSI. URL is the XPONENTIAL Europe show site. |
| [Messe Essen — EURO DEFENCE EXPO (EUDEX)](https://www.eurodefenceexpo.de/) | eu | defence, security | expo, expo+conf | unknown | Co-located with security essen in Germany; covers civil-military security and defence industry. Replaces stale/squatted euro-defence-eu domain. |
| [Military International Drone Racing Tournament (MIDRT)](https://www.midrt.org/) | global | unmanned | conference | unknown | Competitive military drone pilot tournament involving international partner nations. Niche competition rather than a traditional expo. |
| [MSPO Kielce](https://www.targikielce.pl/en/mspo) | eu | defence, land | expo | annual | Large Polish defence expo in Kielce, held in late summer. |
| [Navy League of the United States](https://navyleaders.com/) | us | maritime, defence | expo, conference | annual | Runs Sea-Air-Space and Sea-Air-Space Europe. Association site, not the show domain. |
| [Nordic Defence Summit](https://nordicdefensesummit.no/) | nordic | defence, policy | conference, policy | annual | Norwegian-hosted Nordic defence conference. |
| [Nordic Space Defence Summit](https://thingstockholm.confetti.events/nordic-space-defence-summit-2027) ⚠️ | se, nordic | space, defence | conference | annual | Stockholm. The ticketing-platform URL is edition-specific and will rot; find the series page. |
| [NuernbergMesse](https://www.nuernbergmesse.de/en/events/portfolio-of-events) | eu | security, cyber-c4isr | expo, expo+conf | annual | Runs it-sa and IWA. Enforce Tac has its own record now. it-sa has its own site at https://www.itsa365.de/. |
| [Omega Conferences](https://omconf.com/) | uk, eu | defence, land | conference | continuous | Runs Future Indirect Fires and related fires conferences. |
| [RAF Charitable Trust Enterprises RIAT](https://www.airtattoo.com/) | uk | air | airshow | annual | Official RIAT site with display and ticket info. |
| [Resilience Media](https://resiliencemedia.co/events/resilience-conference/) | uk | security, policy | conference | annual | Resilience Conference. Civil contingencies and national resilience framing. |
| [ROTA Exhibitions](https://defea.gr/) | eu | defence | expo | biennial-odd | Runs DEFEA in Athens. URL is the DEFEA show site. |
| [SAE Media Group Defence Conferences](https://www.smgconferences.com/defence) | uk, eu, us | defence, unmanned, maritime, air, land, space | conference | continuous | One portfolio page covering roughly 15 UK conferences: UAV Technology, Future Soldier Technology, Airborne ISR, Air and Missile Defence, Global MILSATCOM, Loitering Munitions, FAV Survivability, Maritime Reconnaissance, Robotic and Autonomous Systems, Counter-UAS Europe, MilSpace, Defence Safety. |
| [SecD-Day](https://secd-day.messukeskus.com/) | nordic | defence, security, space | expo | annual | Finnish security and defence expo. |
| [SIAE Paris Air Show](https://www.siae.fr/en/the-show/) | eu | air, space, defence | airshow | biennial-odd | Odd years at Le Bourget. |
| [SOF Week](https://sofweek.org/) | us | defence, security | expo+conf | annual | SOF Week in Tampa. Same operator runs GSOF Symposium Europe and SAWS. |
| [Space Foundation](https://spacesymposium.org/) | us | space | expo+conf | annual | Runs Space Symposium at The Broadmoor. URL is the Space Symposium site. Blocks plain HTTP clients (403); open in a browser or use a scraper. |
| [Space Tech Expo Europe](https://www.spacetechexpo-europe.com/) | eu | space, industrial | expo, expo+conf | annual | Bremen, November. Commercial and institutional space supply chain. |
| [Specialist Defence & Security Convention UK (SDSC UK)](https://www.sdsc-uk.co.uk/) | uk | defence, security, cyber-c4isr | expo+conf, conference | annual | 2-day UK MOD/tech-scout event focused on modernization, cyber, and emergency response. |
| [TAFF Turkish Armed Forces Foundation](https://idef.com.tr/) | nato | defence | expo | biennial-odd | Runs IDEF in Istanbul. URL is the IDEF show site; TAFF itself is at tskgv.org.tr. Not verified: TLS certificate-chain error when fetched from our environment. |
| [Tehnopol](https://www.tehnopol.ee/en/) | baltic | innovation, defence | conference, expo | continuous | Estonian tech park. Runs Defence Innovation Day and Baltic defence-tech events. |
| [TNT Productions / ASDA](https://adriaticseadefense.com/) | eu | defence, air, maritime | expo | unknown | Primary organiser for Adriatic Sea Defense & Aerospace (ASDA) in Zagreb. Not verified: named as the official site in a directory listing, but the connection was reset when fetched from our environment. |
| [UDT Undersea Defence Technology](https://www.udt-global.com/) | uk, eu | maritime, defence | expo+conf | annual | Rotating European host city. |

## Association (13)

Industry association or cluster that runs or lists member events.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [ADS Group Events](https://www.adsgroup.org.uk/events/) | uk | defence, air, space, security | expo, expo+conf, conference | continuous | UK aerospace, defence, security and space association. Co-owner of DSEI. Runs pavilions and bilateral conferences. |
| [AFCEA Europe](https://europe.afcea.org/) | eu, uk | cyber-c4isr, defence | expo+conf, conference | continuous | Runs TechNet Europe (TNE26) plus national chapters including Bonn Fachausstellung. |
| [ASD Europe](https://www.asd-europe.org/) | eu | air, space, defence, policy | conference, policy | continuous | Runs the annual ASD Convention and major European industrial policy gatherings. |
| [Association of Old Crows](https://crows.org/events/annual-convention-symposium/) | us, eu | defence, cyber-c4isr | expo+conf, conference | annual | Electronic warfare association. Runs AOC International (US) and AOC Europe. |
| [BDLI German Aerospace Industries Association](https://www.bdli.de/) | eu | air, space, defence | airshow, expo | continuous | Publishes DSEI Germany dates. Co-organiser of ILA Berlin with Messe Berlin. |
| [CADSI](https://www.defenceandsecurity.ca/en/events-/events) | nato | defence, security | expo | annual | Runs CANSEC in Ottawa. |
| [Defense Valley](https://defensevalley.tech/) | nordic | innovation, defence | conference, expo | continuous | Nordic defence-tech cluster and event organiser. |
| [GICAN](https://gican.asso.fr/) | eu | maritime, defence | expo | continuous | French naval industry group. Co-organiser of Euronaval. |
| [GICAT](https://gicat.com/) | eu | land, defence | expo, conference | continuous | French land defence association. Co-organiser of Eurosatory, publishes French pavilion lists. |
| [Make UK Defence Summit](https://www.makeuk.org/defence-summit) | uk | industrial, defence, policy | conference, policy | annual | Manufacturers' association summit on supply chain and industrial strategy. |
| [NDIA Calendar of Events](https://www.ndia.org/events) | us | defence, industrial | conference, expo+conf, expo | continuous | Dozens of US events a year plus I/ITSEC via NTSA. Separate exhibitions page shows which have a floor. |
| [NIDV](https://www.nidv.eu/) | eu | defence | expo | annual | Runs NEDS in Rotterdam with the Dutch MoD. |
| [SOFF Swedish Security and Defence Industry](https://soff.se/) | se | defence, security, policy | expo, conference, policy | continuous | Runs ENDR European Young Professionals Defence Summit and NDIS, plus outbound delegation trips. Delegation pages are travel logistics, not public events. |

## Academic (4)

University or learned-society events.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [AIAA Events and Forums](https://aiaa.org/events-learning/events/) | us | air, space, defence | conference | continuous | AIAA DEFENSE Forum (JHU/APL, Maryland) plus other technical forums. Some sessions are classified. |
| [CERGE-EI: The Price of War](https://the-price-of-war.org/) | eu | policy | policy | unknown | One-day academic and economic symposium in Prague ('Understanding Conflict Economics in a Volatile World'). |
| [Cranfield University at Shrivenham](https://www.cranfield.ac.uk/events/symposia/ewtc) | uk | defence | conference | continuous | Runs the Electromagnetic Warfare Technology Conference and Close Combat Symposium at the Defence Academy. URL is the EWTC page; check Cranfield's events section for sister events. |
| [Royal Aeronautical Society Events](https://www.aerosociety.com/events) | uk | air, space, policy | conference, policy | continuous | Learned society with a dense lecture and conference programme. |

## Thinktank (5)

Think tanks and policy institutes. Mostly policy forums, usually without an exhibition.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [London Defence Conference](https://londondefenceconference.com/) | uk | policy, defence | policy | annual | UK policy conference, typically May. Ministerial and industry attendance. No exhibition floor. |
| [Munich Security Conference](https://securityconference.org/en/msc/) | eu | policy | policy | annual | Munich Security Conference. Invitation only, no exhibition floor. |
| [Reagan National Defense Forum](https://www.reaganfoundation.org/reagan-institute/programs/reagan-national-defense-forum/) | us | policy | policy | annual | Annual US defence policy forum at the Reagan Library, typically early December. Redirects to a newer page path. |
| [RUSI Events](https://my.rusi.org/events/) | uk | policy, defence | policy, conference | continuous | Dense programme, mostly free. RUSI Military Technology Conference, UK PONI, plus single-speaker lectures. Lecture pages are ephemeral; record the series URL. |
| [Warsaw Security Forum](https://warsawsecurityforum.org/) | eu | policy, security | policy | annual | Major Central European security forum, early October. No exhibition floor. |

## Media (4)

Trade press and news sites with event calendars or show previews.

| Source | Regions | Topics | Events | Cadence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Defence Online](https://www.defenceonline.co.uk/) | uk | defence | conference | continuous | Trade publication. Posts MOD and Army industry engagement announcements. Article pages, not an event database. |
| [Defense News Events](https://conference.defensenews.com/) | us, global | defence, policy | conference, policy | continuous | Runs its own conferences and covers major shows. Events are run by Sightline Media Group; more at https://events.defensenews.com/. |
| [Janes](https://www.janes.com/company/events) | global | defence | conference | continuous | Defence intelligence publisher. Show previews and daily reporting. |
| [Shephard Media Event Calendar and Show News](https://businessinfo.shephardmedia.com/show-news) | eu, uk, us, global | defence, air, land, maritime | expo, expo+conf, airshow | continuous | Per-show news portals plus a running calendar. Editorial with reporters on the floor. |

⚠️ = the URL points at one year or edition and must be replaced when the next one is published.

