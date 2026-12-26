# Research sources

313 built-in sources in 11 categories. `installation/Source-Registry.json` is the same list for the helper and the page. **The list in the workspace wins**: collection `registry`, shown on the page as Research sources. The investor adds, edits, pauses and removes sources there.

## Rules for every run

1. **Read the list at the start of the run**, not from an earlier conversation. `begin` does it for a job. For "Run Deal Discovery Agent" in a chat: `python scripts/deal_discovery_sources.py plan STATE --budget N`. It returns `check`, the sources for this run, and `deferred`, the ones that come first next time. The investor's own new sources come first.
2. **A paused or removed source is not searched.** The mandate, sector shares, scoring and the approval step stay as they are.
3. **Go past the front page.** Follow it to dated articles, posts, tables or reports. Use the source's feed, or a web search limited to its address, if the page itself cannot be read. A source check can count as one of an area's searches when both fit.
4. **A report or a technology blog is a pointer.** Use it to find a named Indian company, a pilot, a customer, a programme or a founder. Check the company on another public page before you create a record. A trend without a company is not a find.
5. **A one-time report is read once.** Kind `report`. Look for a new edition from its publisher instead.
6. **Keep the dates apart.** On the evidence, `pdate` is the day the page was published and `event` the day it happened. `source` is the name of the source exactly as in the list, so that finds can be counted. `url` is the page, not the front page.
7. **Respect access.** Never go around a paywall or a sign-in. Never say you read a report you could not open. For banks and brokers use only public pages, summaries and reports the investor may use.
8. **Never invent an address.** A source without one is looked for by name.
9. **The same story twice is one event**, whoever reports it.

## Record what happened

One line in the pack for each source in the plan:

```json
"sourceLog": [
 {"id": "entrackr", "result": "found", "access": "partly", "pages": [{"url": "https://", "title": "", "date": "2026-12-20"}], "names": ["Company A"], "note": ""},
 {"id": "ubs", "result": "restricted", "note": "Full research needs a client login"}]
```

| `result` | Means |
|---|---|
| `found` | Pages were read and named a company or fact you used |
| `none` | Pages were read, nothing relevant |
| `restricted` | A sign-in or subscription stopped you |
| `failed` | Nothing could be read. Say why |
| `deferred` | You did not try it |

`found` and `none` need at least one page from that source's own site. Without one the helper records `failed`. The date of the last success only moves when pages were read. `access` is `open` or `partly`.

## One source

A job that names `registry/<id>`. **Test:** open the source, follow it to one dated page, write a log with one line, then `python scripts/deal_discovery_sources.py check STATE OUT LOG.json`. Find no companies. **Search:** look for companies in that source only, with the mandate in settings, and save a pack with one `sourceLog` line. Close the job as in `scheduled-runs.md`, section 5.

## Check access

A job that asks for up to 60 sources. `python scripts/deal_discovery_sources.py list STATE` puts the oldest attempt first. Take sources that are on and have an address. For each one read its page, or make one web search limited to its address if it cannot be opened directly. Write one log for all and save it with `check`. If a source moved, put the new address in `note` and leave the entry alone.

## Built-in list

"Read" gives the day someone last read a page there. Sources without a note have **not been checked yet**. Subscription says what is known about paid articles.

### Startup, VC and PE news (22)

- [YourStory](https://yourstory.com)
- [Inc42](https://inc42.com)
- [Entrackr](https://entrackr.com)
- [Indian Startup News](https://indianstartupnews.com)
- [StartupTalky](https://startuptalky.com)
- [Launchbase](https://launchbase.in)
- [StartupFeed](https://startupfeed.in)
- [BW Disrupt](https://www.bwdisrupt.com). Read 2026-12-26
- [FinSMEs](https://www.finsmes.com)
- [TICE News](https://www.tice.news)
- [TechCrunch](https://techcrunch.com). Subscription for some articles
- [Medianama](https://www.medianama.com). Subscription for some articles
- [Pulse 2.0](https://pulse2.com). Subscription for some articles
- [The Ken](https://the-ken.com). Subscription needed
- [The Morning Context](https://themorningcontext.com). Subscription needed
- [VCCircle](https://www.vccircle.com). Subscription needed
- [DealStreetAsia](https://www.dealstreetasia.com). Subscription needed
- [Venture Intelligence](https://ventureintelligence.com). Partly restricted, 2026-12-26. Subscription for some articles. The company page is public. The deal database needs a subscription
- [Venture Intelligence Blog](https://blog.ventureintelligence.com). Read 2026-12-26
- [Tech in Asia](https://www.techinasia.com). Subscription for some articles
- [Crunchbase News](https://news.crunchbase.com). Read 2026-12-26
- [Private Equity International](https://www.privateequityinternational.com). Partly restricted, 2026-12-26. Subscription needed. Headlines and summaries are public. Full articles need a subscription

### Business and financial media (16)

- [Economic Times](https://economictimes.indiatimes.com). Subscription for some articles
- [ETtech](https://economictimes.indiatimes.com/tech). Subscription for some articles
- [Mint](https://www.livemint.com). Subscription for some articles
- [Business Standard](https://www.business-standard.com). Subscription for some articles
- [Financial Express](https://www.financialexpress.com). Subscription for some articles
- [Business Today](https://www.businesstoday.in). Subscription for some articles
- [The Business Times](https://www.businesstimes.com.sg). Subscription for some articles
- [The Hindu BusinessLine](https://www.thehindubusinessline.com). Subscription for some articles
- [Moneycontrol](https://www.moneycontrol.com). Subscription for some articles
- [Forbes India](https://www.forbesindia.com). Subscription for some articles
- [Reuters](https://www.reuters.com). Subscription for some articles
- [Entrepreneur India](https://www.entrepreneur.com/en-in). Subscription for some articles
- [CNBC-TV18](https://www.cnbctv18.com). Subscription for some articles
- [Fortune India](https://www.fortuneindia.com). Subscription for some articles
- [Financial Times](https://www.ft.com). Subscription needed
- [Bloomberg](https://www.bloomberg.com). Subscription needed

### Healthcare and life sciences (32)

- [BioSpectrum India](https://www.biospectrumindia.com). Read 2026-12-26. Healthcare and Life Sciences
- [ETHealthworld](https://health.economictimes.indiatimes.com). Healthcare and Life Sciences
- [Express Healthcare](https://www.expresshealthcare.in). Healthcare and Life Sciences
- [Express Pharma](https://www.expresspharma.in). Healthcare and Life Sciences
- [eHealth Magazine](https://ehealth.eletsonline.com). Healthcare and Life Sciences
- [Medical Dialogues](https://medicaldialogues.in). Subscription for some articles. Healthcare and Life Sciences
- [Pharmabiz](https://www.pharmabiz.com). Subscription for some articles. Healthcare and Life Sciences
- [Healthcare Radius](https://www.healthcareradius.in). Subscription for some articles. Healthcare and Life Sciences
- [MedTech Dive](https://www.medtechdive.com). Subscription for some articles. Healthcare and Life Sciences
- [Fierce Biotech](https://www.fiercebiotech.com). Subscription for some articles. Healthcare and Life Sciences
- [Fierce Pharma](https://www.fiercepharma.com). Subscription for some articles. Healthcare and Life Sciences
- [STAT News](https://www.statnews.com). Subscription for some articles. Healthcare and Life Sciences
- [BioWorld](https://www.bioworld.com). Subscription for some articles. Healthcare and Life Sciences
- [PharmaTimes](https://pharmatimes.com). Subscription for some articles. Healthcare and Life Sciences
- [Apollo Hospitals](https://www.apollohospitals.com/media-contacts). Read 2026-12-26. Healthcare and Life Sciences
- [Narayana Health](https://www.narayanahealth.org/news-media). Read 2026-12-26. Healthcare and Life Sciences
- [Manipal Hospitals](https://www.manipalhospitals.com/media/press-release/). Read 2026-12-26. Healthcare and Life Sciences
- [Fortis Healthcare](https://www.fortishealthcare.com). Healthcare and Life Sciences
- [Max Healthcare](https://www.maxhealthcare.in). Healthcare and Life Sciences
- [AIIMS](https://www.aiims.edu). Healthcare and Life Sciences
- [CMC Vellore](https://www.cmch-vellore.edu). Healthcare and Life Sciences
- [Tata Memorial Centre](https://tmc.gov.in). Healthcare and Life Sciences
- [Clinical Trials Registry India](https://ctri.nic.in). Healthcare and Life Sciences
- [ClinicalTrials.gov](https://clinicaltrials.gov). Healthcare and Life Sciences
- [CDSCO](https://cdsco.gov.in). Healthcare and Life Sciences
- [US FDA databases](https://www.fda.gov). Healthcare and Life Sciences
- [Redcliffe Labs](https://redcliffelabs.com/media). Read 2026-12-26. Healthcare and Life Sciences
- [MedGenome](https://diagnostics.medgenome.com/press/). Read 2026-12-26. Healthcare and Life Sciences
- [Metropolis Healthcare](https://www.metropolisindia.com). Healthcare and Life Sciences
- [Dr Lal PathLabs](https://www.lalpathlabs.com). Healthcare and Life Sciences
- [Thyrocare](https://investor.thyrocare.com). Healthcare and Life Sciences
- Agilus Diagnostics. No public page found. Healthcare and Life Sciences

### Enterprise AI and DeepTech (29)

- [Analytics India Magazine](https://analyticsindiamag.com). AI and Enterprise Technology
- [AIM Research](https://aimresearch.co). Read 2026-12-26. AI and Enterprise Technology
- [SaaSBoomi](https://saasboomi.org). AI and Enterprise Technology
- [The Product Folks](https://www.theproductfolks.com). Subscription for some articles. AI and Enterprise Technology
- [ET CIO](https://cio.economictimes.indiatimes.com). Subscription for some articles. AI and Enterprise Technology
- [VentureBeat](https://venturebeat.com). Subscription for some articles. AI and Enterprise Technology
- [MIT Technology Review](https://www.technologyreview.com). Subscription for some articles. AI and Enterprise Technology
- [Hugging Face company pages](https://huggingface.co). Subscription for some articles. AI and Enterprise Technology
- [GitHub organisation pages](https://github.com). Subscription for some articles. AI and Enterprise Technology
- [Product Hunt](https://www.producthunt.com). Subscription for some articles. AI and Enterprise Technology
- [The Deep Tech](https://thedeeptech.in). DeepTech and Industrial
- [Electronics For You](https://www.electronicsforu.com). DeepTech and Industrial
- [ElectronicsB2B](https://www.electronicsb2b.com). DeepTech and Industrial
- [EE Times](https://www.eetimes.com). DeepTech and Industrial
- [Semiconductor Engineering](https://semiengineering.com). DeepTech and Industrial
- [The Robot Report](https://www.therobotreport.com). DeepTech and Industrial
- [SpaceNews](https://spacenews.com). DeepTech and Industrial
- [World Nuclear News](https://www.world-nuclear-news.org). DeepTech and Industrial
- [Semiconductor Today](https://www.semiconductor-today.com). DeepTech and Industrial
- [IEEE Spectrum](https://spectrum.ieee.org). DeepTech and Industrial
- Robotics Business Review. No public page found. DeepTech and Industrial
- [Robotics 24/7](https://www.robotics247.com). DeepTech and Industrial
- [Automation World](https://www.automationworld.com). DeepTech and Industrial
- [Photonics Media](https://www.photonics.com). DeepTech and Industrial
- [Optics.org](https://optics.org). DeepTech and Industrial
- [Manufacturing Today India](https://www.manufacturingtodayindia.com). DeepTech and Industrial
- [Evertiq](https://evertiq.com). DeepTech and Industrial
- [ESG Today](https://www.esgtoday.com). DeepTech and Industrial
- [Newzino](https://newzino.com). DeepTech and Industrial

### Consulting and industry reports (19)

- [NASSCOM](https://nasscom.in). AI and Enterprise Technology
- [Bain](https://www.bain.com/insights/)
- [BCG](https://www.bcg.com)
- [McKinsey](https://www.mckinsey.com)
- [Deloitte](https://www.deloitte.com/in/en.html)
- [EY](https://www.ey.com/en_in/insights)
- [PwC](https://www.pwc.in)
- [KPMG](https://kpmg.com/in/en)
- [IVCA](https://ivca.in)
- [CII](https://www.cii.in)
- [FICCI](https://ficci.in)
- [Invest India](https://www.investindia.gov.in)
- [IBEF](https://www.ibef.org)
- [Redseer](https://redseer.com). Read 2026-12-26
- [EY PE and VC Monthly Roundup](https://www.ey.com/en_in/industries/private-equity/pe-vc-monthly-roundup). Read 2026-12-26
- [Bain India Private Equity Report 2026](https://www.bain.com/insights/india-private-equity-report-2026/). Read 2026-12-26. One-time report
- [Bain India Private Equity Report 2025](https://www.bain.com/insights/india-private-equity-report-2025/). Read 2026-12-26. One-time report
- [Bain India Venture Capital Report 2025](https://www.bain.com/insights/india-venture-capital-report-2025/). Read 2026-12-26. One-time report
- [EY Private Equity and Venture Capital Trendbook 2026](https://www.ey.com/content/dam/ey-unified-site/ey-com/en-in/insights/private-equity/documents/ey-private-equity-and-venture-capital-trendbook-2026.pdf). Read 2026-12-26. One-time report

### Government and grants (41)

- [Press Information Bureau](https://www.pib.gov.in)
- [Startup India](https://www.startupindia.gov.in)
- [Technology Development Board](https://tdb.gov.in)
- [Atal Innovation Mission](https://aim.gov.in). Read 2026-12-26
- [DPIIT](https://dpiit.gov.in)
- [Department of Science and Technology](https://dst.gov.in)
- [BIRAC](https://birac.nic.in). Read 2026-12-26. Healthcare and Life Sciences
- [Department of Biotechnology](https://dbtindia.gov.in). Healthcare and Life Sciences
- [ICMR](https://www.icmr.gov.in). Healthcare and Life Sciences
- [National Health Mission innovation](https://nhm.gov.in). Healthcare and Life Sciences
- [Google.org](https://www.google.org). Healthcare and Life Sciences
- [IndiaAI Mission](https://indiaai.gov.in). AI and Enterprise Technology
- [MeitY](https://www.meity.gov.in). AI and Enterprise Technology
- [MeitY Startup Hub](https://msh.meity.gov.in). AI and Enterprise Technology
- [India Semiconductor Mission](https://ism.gov.in). DeepTech and Industrial
- Design Linked Incentive scheme. No public page found. DeepTech and Industrial
- [Chips to Startup programme](https://c2s.gov.in). DeepTech and Industrial
- [iDEX](https://idex.gov.in). DeepTech and Industrial
- [Defence India Startup Challenge](https://idex.gov.in). DeepTech and Industrial
- [DRDO commercialisation](https://www.drdo.gov.in). DeepTech and Industrial
- [IN-SPACe](https://www.inspace.gov.in). DeepTech and Industrial
- [ISRO commercialisation](https://www.isro.gov.in). DeepTech and Industrial
- National Quantum Mission. No public page found. DeepTech and Industrial
- Technology Innovation Hubs. No public page found. DeepTech and Industrial
- [Department of Atomic Energy](https://dae.gov.in). DeepTech and Industrial
- Karnataka ELEVATE. No public page found
- [Kerala Startup Mission](https://startupmission.kerala.gov.in)
- [StartupTN](https://startuptn.in)
- [Maharashtra State Innovation Society](https://msins.in)
- Other state startup missions. No public page found. A kind of page, not one address. Runs search for it by name
- [Central Public Procurement Portal](https://eprocure.gov.in)
- [Government e-Marketplace](https://gem.gov.in)
- [Ministry of Health and Family Welfare](https://www.mohfw.gov.in). Healthcare and Life Sciences
- [Ministry of Defence](https://mod.gov.in). DeepTech and Industrial
- [ISRO Press Releases](https://www.isro.gov.in/Press.html). Read 2026-12-26. DeepTech and Industrial
- [India Semiconductor Mission Press Releases](https://www.ism.gov.in/notifications/press-release). Read 2026-12-26. DeepTech and Industrial
- [Mission Startup Karnataka](https://www.missionstartupkarnataka.org). Read 2026-12-26
- [Startup Gujarat](https://startup.gujarat.gov.in). Read 2026-12-26
- [Startup Odisha](https://startupodisha.gov.in)
- [StartInUP](https://startinup.up.gov.in)
- [iStart Rajasthan](https://istart.rajasthan.gov.in)

### Early discovery (56)

- [T-Hub](https://t-hub.co)
- [Indian Institute of Science](https://iisc.ac.in)
- [IIT Madras Incubation Cell](https://incubation.iitm.ac.in)
- [IIT Madras Research Park](https://respark.iitm.ac.in)
- [IIT Bombay SINE](https://sineiitb.org)
- [IIT Delhi FITT](https://fitt-iitd.in)
- [IIT Kanpur SIIC](https://siicincubator.com)
- [IIIT Hyderabad](https://cie.iiit.ac.in)
- IIT Hyderabad. No public page found
- IIT Kharagpur. No public page found
- IIT Roorkee. No public page found
- IIT Guwahati. No public page found
- BITS Pilani incubators. No public page found
- University technology transfer offices. No public page found. A kind of page, not one address. Runs search for it by name
- [CSIR laboratories](https://www.csir.res.in)
- [C-CAMP](https://www.ccamp.res.in). Read 2026-12-26. Healthcare and Life Sciences
- [Venture Center Pune](https://www.venturecenter.co.in). Healthcare and Life Sciences
- [IKP Knowledge Park](https://www.ikpknowledgepark.com). Healthcare and Life Sciences
- [AIC-CCMB](https://aic.ccmb.res.in). Read 2026-12-26. Healthcare and Life Sciences
- NIPER institutions. No public page found. Healthcare and Life Sciences
- [NCBS](https://www.ncbs.res.in). Healthcare and Life Sciences
- inStem. No public page found. Healthcare and Life Sciences
- [JNCASR](https://www.jncasr.ac.in). Healthcare and Life Sciences
- [THSTI](https://thsti.res.in). Healthcare and Life Sciences
- HTIC MedTech Incubator. No public page found. Healthcare and Life Sciences
- AMTZ MediValley. No public page found. Healthcare and Life Sciences
- [Institute for Plasma Research](https://www.ipr.res.in). DeepTech and Industrial
- [Y Combinator](https://www.ycombinator.com)
- [Antler](https://www.antler.co)
- [Entrepreneur First](https://www.joinef.com)
- [Accel Atoms](https://atoms.accel.com)
- [Peak XV Surge](https://www.surgeahead.com)
- [Techstars](https://www.techstars.com)
- [Axilor](https://axilor.com)
- [MedTech Innovator](https://medtechinnovator.org). Healthcare and Life Sciences
- [Villgro](https://villgro.org). Healthcare and Life Sciences
- [Social Alpha](https://www.socialalpha.org). Healthcare and Life Sciences
- [Google Patents](https://patents.google.com)
- [Indian Patent Office](https://ipindia.gov.in)
- [WIPO PATENTSCOPE](https://patentscope.wipo.int)
- [Espacenet](https://worldwide.espacenet.com)
- [LinkedIn public posts](https://www.linkedin.com)
- [Wellfound](https://wellfound.com)
- [Cutshort](https://cutshort.io)
- Company career pages. No public page found. A kind of page, not one address. Runs search for it by name
- [SEMICON India](https://www.semiconindia.org). DeepTech and Industrial
- [Aero India](https://www.aeroindia.gov.in). DeepTech and Industrial
- Bengaluru Tech Summit. No public page found. DeepTech and Industrial
- India Space Congress. No public page found. DeepTech and Industrial
- Medical Fair India. No public page found. Healthcare and Life Sciences
- [BioAsia](https://bioasia.in). Healthcare and Life Sciences
- Global Bio-India. No public page found. Healthcare and Life Sciences
- Startup Mahakumbh. No public page found
- Huddle Global. No public page found
- Accelerator cohorts. No public page found. Each programme publishes its own cohort page. Runs look for the current one
- Research spin-outs. No public page found. Announced by each institute. Runs search the institutes above by name

### Technology companies (21)

- [Google for Startups](https://startup.google.com)
- [Microsoft for Startups](https://www.microsoft.com/startups)
- AWS accelerator programmes. No public page found
- [NVIDIA Inception](https://www.nvidia.com/startups)
- [Google Blog](https://blog.google)
- [Google Research](https://research.google/blog/). Read 2026-12-26
- [Google DeepMind](https://deepmind.google/blog/). Read 2026-12-26
- [Google Cloud](https://cloud.google.com/blog)
- [Microsoft Research](https://www.microsoft.com/en-us/research/blog/). AI and Enterprise Technology, DeepTech and Industrial
- [Microsoft Azure](https://azure.microsoft.com/en-us/blog/). AI and Enterprise Technology, DeepTech and Industrial
- [AWS](https://aws.amazon.com/blogs/aws/). Read 2026-12-26
- [Amazon Science](https://www.amazon.science/blog). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [NVIDIA](https://nvidianews.nvidia.com/). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [NVIDIA Blog](https://blogs.nvidia.com). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [Meta AI](https://ai.meta.com/blog/). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [Apple Machine Learning Research](https://machinelearning.apple.com). AI and Enterprise Technology, DeepTech and Industrial
- [OpenAI](https://openai.com/news/). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [Anthropic](https://www.anthropic.com/news). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [Intel](https://newsroom.intel.com). AI and Enterprise Technology, DeepTech and Industrial
- [Qualcomm](https://www.qualcomm.com/news/onq). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial
- [IBM Research](https://research.ibm.com/blog). Read 2026-12-26. AI and Enterprise Technology, DeepTech and Industrial

### VC and PE investors (53)

- [Accel](https://www.accel.com)
- [Peak XV Partners](https://www.peakxv.com)
- [Nexus Venture Partners](https://nexusvp.com)
- [Elevation Capital](https://elevationcapital.com)
- [Lightspeed](https://lsvp.com)
- [3one4 Capital](https://3one4capital.com)
- [Blume Ventures](https://blume.vc)
- [Stellaris Venture Partners](https://www.stellarisvp.com)
- [Chiratae Ventures](https://www.chiratae.com)
- [Kalaari Capital](https://www.kalaari.com)
- [India Quotient](https://www.indiaquotient.in)
- [Arkam Ventures](https://arkamvc.com)
- [Athera Venture Partners](https://www.atheravp.com)
- [Exfinity Venture Partners](https://www.exfinityventures.com)
- [Z47](https://www.z47.com)
- [Indian Angel Network](https://www.indianangelnetwork.com)
- [Omnivore](https://www.omnivore.vc)
- Capital-A. No public page found
- growX Ventures. No public page found
- [Speciale Invest](https://specialeinvest.com). DeepTech and Industrial
- [pi Ventures](https://www.piventures.in). DeepTech and Industrial
- [Inflexor Ventures](https://www.inflexor.vc). DeepTech and Industrial
- [YourNest](https://www.yournest.in). DeepTech and Industrial
- [Bharat Innovation Fund](https://bharatinnovationfund.com). DeepTech and Industrial
- [Ideaspring Capital](https://www.ideaspringcap.com). DeepTech and Industrial
- [Ankur Capital](https://www.ankurcapital.com). DeepTech and Industrial
- [Avaana Capital](https://avaanacapital.com). DeepTech and Industrial
- [Transition VC](https://www.transitionvc.in). DeepTech and Industrial
- [HealthQuad](https://healthquad.in). Healthcare and Life Sciences
- [HealthKois](https://healthkois.com). Healthcare and Life Sciences
- [Eight Roads Ventures](https://eightroads.com). Healthcare and Life Sciences
- [Andreessen Horowitz](https://a16z.com)
- [Sequoia Capital](https://sequoiacap.com)
- [Founders Fund](https://foundersfund.com)
- [Lux Capital](https://www.luxcapital.com)
- [Khosla Ventures](https://www.khoslaventures.com)
- [DCVC](https://www.dcvc.com)
- [Eclipse](https://eclipse.capital)
- [General Catalyst](https://www.generalcatalyst.com)
- [Bessemer Venture Partners](https://www.bvp.com)
- [Innovation Endeavors](https://www.innovationendeavors.com)
- [Playground Global](https://playground.global)
- [SOSV](https://sosv.com)
- [TDK Ventures](https://tdk-ventures.com)
- Applied Ventures. No public page found
- [Intel Capital](https://www.intelcapital.com)
- NVIDIA NVentures. No public page found
- [General Atlantic](https://www.generalatlantic.com)
- [Warburg Pincus](https://warburgpincus.com)
- [KKR](https://media.kkr.com/). Read 2026-12-26
- [Blackstone](https://www.blackstone.com/news/press/)
- [Advent](https://www.adventinternational.com)
- [Bain Capital](https://www.baincapital.com)

### Databases and private inputs (13)

- [FundUp](https://fundup.ai)
- [Tracxn public page](https://tracxn.com)
- Tracxn export. Brought in by the investor. Subscription needed
- Venture Intelligence export. Brought in by the investor. Subscription needed
- PitchBook export. Brought in by the investor. Subscription needed
- Crunchbase export. Brought in by the investor. Subscription needed
- PrivateCircle export. Brought in by the investor. Subscription needed
- Tofler export. Brought in by the investor. Subscription needed
- Dealroom export. Brought in by the investor. Subscription needed
- TheKredible export. Brought in by the investor. Subscription needed
- Founder meetings. Brought in by the investor
- Referral form. Brought in by the investor
- Added in Claude. Brought in by the investor

### Banks and brokerage research (11)

- [J.P. Morgan](https://www.jpmorgan.com/insights). Subscription for some articles. Public pages, summaries and authorised reports only
- [Bernstein Research](https://www.bernsteinresearch.com). Partly restricted, 2026-12-26. Subscription needed. The public site describes the service. Research is for clients
- [Motilal Oswal](https://www.motilaloswal.com/Institutional-Equities). Subscription for some articles. Public pages, summaries and authorised reports only
- [Morgan Stanley](https://www.morganstanley.com/insights). Subscription for some articles. Public pages, summaries and authorised reports only
- [Goldman Sachs](https://www.goldmansachs.com/insights). Subscription for some articles. Public pages, summaries and authorised reports only
- [Jefferies](https://www.jefferies.com). Subscription for some articles. Public pages, summaries and authorised reports only
- [UBS](https://www.ubs.com/global/en/investment-bank/insights-and-data/research-focus.html). Partly restricted, 2026-12-26. Subscription for some articles. Selected insights are public. Full research is for clients
- [Kotak Institutional Equities](https://kie.kotak.com/kinsite). Restricted, 2026-12-26. Subscription needed. For institutional clients. Only public pages and authorised reports are used
- [ICICI Securities](https://www.icicisecurities.com). Restricted, 2026-12-26. Subscription needed. The research portal needs a client login
- [Nuvama](https://www.nuvama.com). Subscription for some articles. Public pages, summaries and authorised reports only
- [JM Financial](https://www.jmfl.com). Subscription for some articles. Public pages, summaries and authorised reports only
