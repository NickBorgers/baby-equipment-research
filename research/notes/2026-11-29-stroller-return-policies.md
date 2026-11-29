---
question: Which sellers let us open the Minu V3 and its Aria V2 adapters, try them, and return them if there is a problem?
date: 2026-11-29
category: stroller
confidence: medium
candidates: [uppababy-minu-v3, mockingbird-travel-stroller]
---

# Return policies for trying a stroller at home

## Question

Nick, 2026-11-29: a store visit is not practical, so the plan is to order,
try at home, and return if there is a problem. Which sellers accept an
opened, tried stroller?

## Sources

Seen 2026-11-29 with Firecrawl. Each is the seller's own policy page
(primary for that seller's terms) unless noted. Pages marked "snippet
only" were seen in search results, not opened.

- [UPPAbaby Ordering Info and Returns Policy](https://uppababy.com/ordering-info-and-returns-policy/) (full page, read 2026-11-29)
- [Target "What's the return policy?"](https://www.target.com/help/article/000061980) (snippet only)
- [Babylist "What is your return policy?"](https://help.babylist.com/hc/en-us/articles/217912798-What-is-your-return-policy) (snippet only)
- [Nordstrom Returns & Exchanges](https://www.nordstrom.com/browse/services/return-policy) (full page)
- Nordstrom product pages, seen in search results only:
  [Minu V3 Stroller](https://www.nordstrom.com/s/minu-v3-stroller/8136355),
  [Car Seat Adapters for Minu V3](https://www.nordstrom.com/s/car-seat-adapters-for-minu-v3-mesa-mesa-v2-mesa-max-aria/8161052),
  [MESA Infant Car Seat Adapters for MINU Stroller](https://www.nordstrom.com/s/uppababy-mesa-infant-car-seat-adapters-for-minu-stroller/7076761) — retail
- Mockingbird trial terms: [Mockingbird usability note](2026-11-28-mockingbird-travel-stroller-usability.md)

## Findings

| Seller | Opened item? | Window | Notes |
| --- | --- | --- | --- |
| UPPAbaby.com | No: "All items cannot be assembled and repackaged once the original branded packaging has been opened"; "items must be returned new and unused" | 60 days from order confirmation | Restocking fee "up to 30%" if return requirements are not met. Needs prior authorization. Shipping not refunded. |
| Target | "Items that are opened or damaged … may be denied a refund or exchange" | 90 days for most unopened items | Opened is at Target's discretion. |
| Babylist Shop | "We can't accept returns for used or opened items." | 9 months | Returns are free. |
| Nordstrom | Yes, case by case: "There are no time limits for returns or exchanges." "We'll do our best … From time to time we may not accept a return." | None stated | No restocking fees. Free returns in store or by mail. **Exception: "Car seats and bases can only be returned in their original, unopened boxes."** |
| Mockingbird | Yes: "standard 30-day try-at-home"; 60 days for Black Friday orders | 30 or 60 days | From the 2026-11-28 note. |

Nordstrom lists the Minu V3 Stroller ($499.99 in a search snippet) and
"Car Seat Adapters for Minu V3" (Aria and Mesa). It also lists older
"MESA Infant Car Seat Adapters for MINU Stroller". The Minu note says
older Minu adapters do not fit the V3.

## What follows (inference)

- The Aria V2 is already chosen (ADR 0004), so we expect to keep it. But
  ADR 0004 plans a test install in our car, with the Mesa V3 as fallback.
  Once its box is opened, that fallback means buying a second seat, not a
  swap (open question 52).
- The Minu V3 + Aria V2 bundle puts the car seat and the stroller in one
  purchase. UPPAbaby.com, Babylist and Nordstrom take back car seats only
  unopened; Target may refuse opened items.
  Buying the three items separately, the stroller from Nordstrom, might
  keep the stroller returnable, at Nordstrom's discretion.
- Nordstrom is the only UPPAbaby seller found that accepts opened strollers
  by stated policy, and that acceptance is discretionary.

## Confidence

- **High:** UPPAbaby's and Nordstrom's policy text (full pages, read
  2026-11-29). UPPAbaby's page adds: items "must be in new and unused
  condition; including all parts, accessories, manuals, product tags, and
  in original UPPAbaby branded packaging".
- **Low:** Target's and Babylist's terms (snippet only).
- **Low:** that Nordstrom will accept a tried Minu V3. This is an
  inference from a policy that says "case by case".
- **Not checked:** Amazon, Pottery Barn Kids, Crate & Kids, local stores;
  Nordstrom's price for the V3 adapters.

## Candidate impact

- `uppababy-minu-v3`: add a note: UPPAbaby.com accepts only unopened
  returns; Nordstrom accepts opened returns case by case. Add this note to
  `research_notes`.
- `mockingbird-travel-stroller`: add this note to `research_notes`. Its
  30-day trial is already recorded.

## Open questions

- Will Nordstrom accept a stroller that has been opened and pushed
  outside? Its policy says case by case. A call to 1.888.282.6060 before
  ordering would confirm.
