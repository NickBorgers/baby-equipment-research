---
question: What does the CPSC recall search find on 2026-12-01 for the bassinet candidates' brands, using the method from the stroller recall note?
date: 2026-12-01
category: bassinet
confidence: medium
candidates: [arms-reach-versatile-co-sleeper, halo-bassinest-swivel-4-0, babybjorn-cradle, chicco-lullago-anywhere]
---

# CPSC recall check for the bassinet candidates

## Question

Open question 17, bassinet side. Using the
[stroller recall method](2026-11-28-stroller-recall-check-method.md), what
recalls exist for the bassinet candidates' brands and models on
2026-12-01?

## Sources

- [CPSC Recalls API](https://www.saferproducts.gov/RestWebServices/Recall?format=json)
  — primary, queried by the main session 2026-12-01 with curl and a browser
  User-Agent. Newest `RecallDate` in the API: 2026-11-25.
- [cpsc.gov Recalls listing](https://www.cpsc.gov/Recalls) — primary, read
  with Firecrawl 2026-12-01. Newest listing dated November 25, 2026.
- [CPSC recall 11-187, Arm's Reach Original and Universal](https://www.cpsc.gov/Recalls/2011/Arms-Reach-Concepts-Recalls-Infant-Bed-Side-Sleepers-Due-to-Entrapment-Suffocation-and)
  — primary, record read through the API.
- [CPSC recall 26-342, AirClub](https://www.cpsc.gov/Recalls/2026/AirClub-Convertible-Bassinets-Recalled-Due-to-Risk-of-Serious-Injury-or-Death-from-Fall-Hazard-Violates-Mandatory-Standard-for-Bedside-Sleepers)
  and [27-027, Papablic](https://cpsc.gov/Recalls/2027/Papablic-of-USA-Recalls-Convertible-Bedside-Sleepers-Due-to-Risk-of-Serious-Injury-or-Death-from-Entrapment-Suffocation-and-Fall-Hazards-Violate-Mandatory-Standard-for-Play-Yards)
  — primary, records read through the API (context, not candidates).

## Findings

### Method used

As in the stroller note: each brand queried in `RecallTitle`,
`RecallDescription`, `ProductName`, `Manufacturer`, `Importer` and
`Distributor`, union by recall number, then hits filtered by reading the
title. Then the cpsc.gov listing checked for anything newer than the API.
Also queried `RecallTitle` for "Bassinet", "Bedside" and "Co-Sleeper".

Brands queried: "Arm's Reach", "Arms Reach", "BabyBjorn", "Baby Bjorn",
"Björn", "Chicco", "Halo", plus "babybay", "Baby Delight", "Maxi-Cosi",
"Newton", "Graco", "Lotus", "Guava" for the products considered and
rejected.

### Results

| Brand | Sleep-product recalls found | Affects a candidate? |
| --- | --- | --- |
| Arm's Reach | [11-187](https://www.cpsc.gov/Recalls/2011/Arms-Reach-Concepts-Recalls-Infant-Bed-Side-Sleepers-Due-to-Entrapment-Suffocation-and) (2011-04-05): "all Arm's Reach Original and Universal styles with manufacture dates between September 1997 and December 2001", entrapment, suffocation and fall hazards | no: older models |
| HALO | only wearable blankets (2013) and "Magic Sleepsuits" (2026-03-05); no bassinet | no |
| BabyBjörn | carriers, bouncer, feeding spoons; no cradle | no |
| Chicco | a 1988 crib toy; no bassinet | no |
| babybay | 18-741 (2018): Tobi "Babynest Crib Bumpers … Sold Exclusively Online at babybay.us" — a different firm's product | no |
| Baby Delight, Maxi-Cosi, Newton, Lotus, Guava | no sleep-product recall | no |

No bassinet or bedside sleeper recall appears on cpsc.gov between the API's
newest date and the listing's newest (both 2026-11-25).

### Recent bedside sleeper recalls by other firms (context)

- 26-342 (2026-03-26), AirClub QX-831: "the mechanism used to attach the
  product to the adult bed creates an opening between the bedside sleeper
  and mattress, posing a deadly fall hazard".
- 27-027 (2026-10-15), Papablic PAPA03001AI: the mattress "can become
  displaced", and "the latching and locking mechanism can fail".

## Confidence

- **High** for each recall listed (API records with CPSC URLs).
- **Medium** that the search is complete, for the reasons in the stroller
  note: results depend on the field queried, and records can be
  mislabelled.

## Candidate impact

All four live bassinet candidates: `safety.checked_on: "2026-12-01"`,
`recalls: []`. On `arms-reach-versatile-co-sleeper`, a note that the 2011
recall covered older Arm's Reach models, not the Versatile.

## Open questions

- Health Canada and the SaferProducts.gov incident reports were not
  searched for bassinets.
- The same open point as strollers: is the API-plus-listing search accepted
  as equal to CPSC's own per-product lookup?
