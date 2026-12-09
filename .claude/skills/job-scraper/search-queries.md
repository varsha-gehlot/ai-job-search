# Search Queries for Job Scraper - India, Legal (Non-Litigation)

This fork searches for **legal-domain roles in India or remote, excluding litigation**, for a candidate with roughly **1-2 years of experience**, plus **internships**. Every rule below serves that target; when the candidate profile in CLAUDE.md is filled in from the resume, use it to sharpen the fit check, but never widen the search beyond the legal domain.

## Target in one glance

| Dimension | Keep | Flag (keep, mark with ⚠) | Drop |
|---|---|---|---|
| Domain | Corporate and commercial law, contracts, in-house legal, compliance and regulatory, legal operations, IP prosecution and filing, legal research and writing, LPO / document review, paralegal | Mixed roles where a minor part touches disputes (in-house "coordinate with external counsel on litigation", "handle legal notices") | Anything outside law (sales, HR, generic admin) even if the title says "legal" |
| Litigation | Non-contentious work | See Flag column | Litigation, disputes, arbitration practice, court practice, chambers of an advocate (see the Litigation filter below) |
| Experience | Internships, freshers, 0-1, 0-2, 0-3, 1-2, 1-3, 2-3 years / PQE | Minimum 3 years ("3-5 yrs") as a stretch | Minimum 4+ years, Senior / Principal Associate, Manager with 5+ yrs, Head, Director, GC, AGC, Partner |
| Location | Any city in India (on-site or hybrid); remote roles open to India, APAC, or worldwide | Remote roles silent on where they hire from | Remote roles restricted to the US, UK, EU or another country; roles needing relocation abroad |
| Qualifications | LLB / BA LLB / BBA LLB / LLM | Requires Bar Council enrolment, CS (ICSI), or a specific certification the profile does not show | Requires a foreign bar (US attorney licence, ABA paralegal certificate, UK SRA) |

## Search Sites

The user's own boards are the primary list. Domains go into WebSearch's `allowed_domains` parameter (see **How to search** below), never into the query text.

### Primary (the user's boards)

| Portal | `allowed_domains` value | Best for | Notes |
|---|---|---|---|
| LinkedIn | `linkedin.com` | In-house and MNC roles, larger law firms | Results are often city pages such as `in.linkedin.com/jobs/legal-associate-jobs-bengaluru`; store only `/jobs/view/` posting URLs. Not fetchable from the cloud. |
| Naukri | `naukri.com` | Indian corporate in-house roles, "Legal Executive / Officer" | The index often surfaces mirror sites (mployee.me) that relabel Naukri postings; store only a `naukri.com/job-listings-...` URL or the employer's own page. |
| Indeed India | `in.indeed.com` | Broad coverage, remote and part-time roles | City and title pages (`/browsejobs/...`, `/<title>-jobs`) are listings, not postings. |
| foundit | `foundit.in` | Experience band is in the title ("with 0 - 3 Years of Experience") | Many results are years old: check the posting date before keeping. |
| LawBhoomi | `lawbhoomi.com` | Law firm jobs and internships, titles carry "Apply by <date>" and "[PQE x-y Yrs]" | A large share are litigation chambers ("Chambers of", "Office of Adv."): apply the Litigation filter strictly. |
| Lawctopus | `lawctopus.com` | Law firm and in-house jobs, internships; titles carry "[0-2 PQE; Corporate Law]" and "Apply by <date>" | The user calls it "lawoctopus". URLs often carry the year. |
| Himalayas | `himalayas.app` | Remote legal roles | Most remote legal roles there are US-only: keep only those open to India, APAC or worldwide. |
| Remote.com | `remote.com` | Remote roles | Same eligibility rule as Himalayas. |
| Glassdoor India | `glassdoor.co.in` | Broad coverage, plus company reviews for fit checks | Listing pages are common; store only posting URLs. |
| CareerHound | *unconfirmed* | - | Could not identify this site on 2026-12-09. Skip it until the user gives its URL, then add its domain here. |

### Secondary (legal-specific boards found useful on 2026-12-09)

Run these on `/scrape broad` and on every daily run (they index well and are legal-only):

| Portal | `allowed_domains` value | Why |
|---|---|---|
| LawSikho opportunities | `lawsikho.com` | PQE band in the URL, many corporate / in-house postings |
| LegalAlphabet | `legalalphabet.com` | India legal-jobs aggregator with deadlines and an India-remote filter |
| LiveLaw job updates | `livelaw.in` | Law firm and in-house vacancies |
| Internshala | `internshala.com` | Legal internships (stipend shown) |

## How to search (read before Step 1c)

1. **Use `allowed_domains`, not `site:`.** The WebSearch tool ignores `site:` written into the query text (checked 2026-12-09: `site:lawctopus.com ...` and `site:naukri.com ...` both returned other domains). Pass the portal's domain in `allowed_domains` and put only plain keywords in `query`. You may pass two domains together when they serve the same purpose (e.g. `["himalayas.app", "remote.com"]`).
2. **The `site:` lines below are for a human or a browser**, not for the WebSearch tool. Keep them as documentation of what each query means.
3. **Recency words help.** Add the current month and year (e.g. `December 2026`) to queries on Lawctopus, LawBhoomi and LawSikho; their titles and URLs carry dates, and the index otherwise favours old posts.
4. **Direct fetch.** If the environment's network allows the job sites (see `SKILL.md` "India legal fork notes"), fetch the listing pages under **Direct listing pages** below with WebFetch first; they are fresher than the search index. If a fetch fails with a DNS or proxy error, the network does not allow that host: fall back to WebSearch for the rest of the run, and do not retry the host.
5. **Browser fallback (local runs only).** When Claude in Chrome tools (`mcp__claude-in-chrome__*`) are available, load the `chrome-browser` skill and use the user's own browser for LinkedIn, Naukri, Indeed, foundit and Glassdoor, which block automated fetches. Read the search results page only; never apply, message, or change settings on the user's accounts. Scheduled cloud runs have no browser: say so in the summary instead of guessing.

## Query Categories

Queries are grouped by **function**, not one exact title: the same work is posted as "Legal Associate", "Legal Executive", "Legal Officer" or "Associate - Legal". English is the working language for all queries.

Each priority has two blocks. **Plain terms** are one search each: pass the term as `query` with the portal domain in `allowed_domains`, and add "India" (or "remote") where the term does not already say it. **Human / browser** blocks show the equivalent `site:` query.

### Priority 1: Corporate and Commercial (law firm transactional and in-house)

#### Plain terms

```
legal associate corporate
corporate associate 0-2 PQE
junior associate corporate commercial
legal executive
legal officer
in-house legal counsel 1-3 years
corporate lawyer
```

#### Human / browser

```
site:lawctopus.com "Associate" "PQE" corporate
site:lawbhoomi.com "Associate" corporate "Apply by"
site:naukri.com "legal executive" OR "legal officer" 1-3 years
site:in.linkedin.com/jobs/view "legal associate" corporate
```

### Priority 2: Contracts and Legal Operations

#### Plain terms

```
contract management associate legal
contract analyst legal
contracts executive drafting review
legal operations associate
CLM contract lifecycle management legal
```

#### Human / browser

```
site:naukri.com "contract management" legal 1-3 years
site:foundit.in "legal executive" contracts
site:in.indeed.com "contract analyst" legal
```

### Priority 3: Compliance, Regulatory and Data Privacy

#### Plain terms

```
compliance associate legal
compliance executive legal LLB
regulatory compliance legal associate
data privacy DPDP legal associate
secretarial compliance legal executive
```

#### Human / browser

```
site:naukri.com "compliance executive" LLB
site:in.linkedin.com/jobs/view "compliance associate" legal
```

### Priority 4: IP (non-contentious), Legal Research and Writing, LPO, Paralegal

#### Plain terms

```
trademark associate prosecution
IP associate trademark filing
legal research associate
legal analyst
legal content writer
legal editor
LPO legal associate
document review legal India
paralegal
```

#### Human / browser

```
site:lawctopus.com "IP" OR "trademark" associate PQE
site:naukri.com "legal analyst" OR "legal research"
```

### Priority 5: Internships

#### Plain terms

```
corporate law internship
in-house legal internship
legal internship
compliance internship law
remote legal internship
```

#### Human / browser

```
site:lawctopus.com "internship" corporate
site:lawbhoomi.com "internship" corporate OR "in-house"
site:internshala.com law internship
```

### Priority 6: Remote (India-based or worldwide)

#### Plain terms

```
remote legal associate India
remote contract manager legal
remote paralegal worldwide
remote legal operations APAC
remote legal analyst India
```

#### Human / browser

```
site:himalayas.app paralegal OR "contract manager" OR "legal operations"
site:remote.com legal
```

## Daily run plan

A daily run (`/scrape daily`, or a scheduled run) should cover every primary portal every day without spending a search per term per portal. Use this rotation, about 25 searches in total:

| Portal (`allowed_domains`) | Queries each day |
|---|---|
| `lawctopus.com` | "JOB POST associate corporate <Month Year>", "internship corporate <Month Year>", "in-house legal <Month Year>" |
| `lawbhoomi.com` | "legal job associate corporate <Month Year>", "internship corporate in-house <Month Year>" |
| `naukri.com` | "legal executive", "legal associate corporate", "contract management legal" |
| `linkedin.com` | "legal associate jobs India", "legal counsel 1-3 years India", "compliance associate legal India" |
| `in.indeed.com` | "legal associate corporate", "legal executive contracts" |
| `foundit.in` | "legal executive 0 - 3 Years", "legal associate" |
| `glassdoor.co.in` | "legal associate", "legal executive" |
| `himalayas.app`, `remote.com` | "remote legal operations contract paralegal", "remote legal counsel India APAC" |
| Secondary: `lawsikho.com`, `legalalphabet.com`, `livelaw.in`, `internshala.com` | one query each: "legal associate PQE 0-2", "legal jobs India remote", "job updates legal associate corporate", "law internship" |

On top of the rotation, take one Priority category per weekday so each category gets a deeper pass every week: Monday P1, Tuesday P2, Wednesday P3, Thursday P4, Friday P5, Saturday P6, Sunday P1.

## Direct listing pages (only when the network allows these hosts)

```
https://www.lawctopus.com/jobs/
https://www.lawctopus.com/internships/
https://lawbhoomi.com/legal-jobs/
https://lawbhoomi.com/internships/
https://himalayas.app/jobs/legal
https://legalalphabet.com/india/jobs
```

## Filters (apply in Step 3, before a job is shown)

### Litigation filter

The user does not want litigation. Decide on the title first, then on the posting text when fetched.

- **Drop** when the title or the role's main duties say: litigation, litigator, litigation associate, disputes / dispute resolution, arbitration (practice or counsel), trial, court practice, court appearances, "appear before" courts or tribunals, criminal practice, civil suits, drafting pleadings / plaints / written statements for court, briefing counsel for hearings, Advocate-on-Record, "Chambers of <advocate>", "Office of Adv.", "Law Offices of Sr. Adv.".
- **Flag ⚠ litigation component** when a mostly non-contentious role mentions a minor contentious part ("Corporate & Disputes practice", "coordinate with external counsel on litigation", "consumer complaints and legal notices"). Keep it, put the flag in the Title cell, and let the user decide.
- An advocate's office or chamber that says "corporate advisory only" or "non-litigation" is kept: the wording on the posting wins over the name.

### Experience filter

- Read the band as written: "PQE 0-2 Yrs", "0 - 3 Years of Experience", "freshers may apply", "1-3 years".
- Keep bands whose minimum is 3 years or less. A minimum of exactly 3 years is a stretch: keep it as Low fit with "⚠ asks 3+ yrs".
- Drop bands whose minimum is 4 years or more, and senior titles (Senior Associate, Principal Associate, Senior Manager, Head, Director, General Counsel, Partner) unless the posting's own band says 0-3 years.
- A posting that states no band is kept and marked "exp. not stated".

### Internship rules

- Keep internships in the legal domain (non-litigation per the filter above).
- Many Indian law internships are only for currently enrolled students. Flag "⚠ students only" when the posting says so; do not drop it, since the user may still qualify.
- Record the stipend when shown (e.g. "₹10,000/month", "unpaid").

### Remote eligibility

- Keep remote roles open to India, APAC, or worldwide / anywhere.
- Drop remote roles limited to another country ("US only", "must reside in the UK", "EU timezone and residency"), or needing a foreign licence (US bar, ABA-approved paralegal certificate).
- A remote role silent on location is kept with "⚠ remote eligibility unclear".

## Location Filter

- **Acceptable:** any city in India, on-site or hybrid (Delhi NCR, Mumbai, Bengaluru, Hyderabad, Pune, Chennai, Kolkata, Jaipur, Ahmedabad and others), and remote roles that hire from India.
- **Home city:** [YOUR_CITY] - not yet given. Once the user names it (or preferred cities), list those first in results and note relocation for the others.
- **Too far:** roles that require relocating outside India.

## Language Filter

Your working languages and levels are in CLAUDE.md's Languages table. When filtering scraped results, apply `04-job-evaluation.md`'s Language Gate: a posting requiring a language you haven't declared at all is excluded; a posting requiring a higher level than you declared in a language you do work in is not excluded, flag it clearly instead (see `job-scraper/SKILL.md`'s Step 3 "Quick Fit Assessment" for how the flag surfaces in `/scrape` output). Postings simply *written* in a language you don't work in, that don't require it on the job, are fine. In India this mostly concerns regional-language requirements (e.g. "Marathi / Kannada / Tamil mandatory"): until the Languages table is filled in, flag such a requirement rather than dropping it.

## Date Filter

Only include jobs posted within the last 14 days, matching `/scrape` Step 1b.3: use a supported recency filter or filter the returned publication dates client-side. A future application deadline does not bypass this discovery window; `/rank` handles deadline expiry and urgency separately after discovery. If a posting date cannot be determined, include it but flag as "date unknown".

India-specific date reading:
- Lawctopus and LawBhoomi titles say "Apply by <Mon DD>" without a year. Read it as the current year unless the URL or post date says otherwise; a date already past means the posting is closed: skip it.
- "Apply Now!" with no date means no stated deadline (`deadline: null`), not an open-ended guarantee: still apply the 14-day posting window.
- foundit and Glassdoor search snippets often show a posting age ("950 days ago"); anything older than 14 days is skipped.

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and also generate 2-3 custom queries for that focus. For example:
- "/scrape contracts" -> Priority 2 terms + "contract drafting associate India", "commercial contracts legal executive"
- "/scrape internships" -> Priority 5 terms on every portal
- "/scrape remote" -> Priority 6 terms plus the Remote eligibility filter
