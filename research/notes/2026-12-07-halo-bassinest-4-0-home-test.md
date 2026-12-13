---
question: How does the HALO BassiNest Swivel 4.0 Signature fit our platform bed with its ledge, as set up and used at home?
date: 2026-12-07
category: bassinet
confidence: high
candidates: [halo-bassinest-swivel-4-0]
---

# HALO BassiNest 4.0 Signature: home test against our bed

## Question

Open questions 19 and 56 asked whether the HALO 4.0 fits our bed. Our
bed has a 6 in padded ledge, a frame flat on the floor with a curved
undercut, and a tilted mattress (28.5-30 in). The maker's figures could not
answer it ([bedside note](2026-12-01-bedside-sleepers-platform-beds.md)).
The household bought one and set it up beside the bed. This note records
what they found.

## Sources

- Nick, home setup of a HALO BassiNest Swivel 4.0 **Signature**, bought
  direct from HALO — measured here. First report 2026-12-07 (rough
  figures); follow-up with measurements 2026-12-13.

No web source was read for this note. Maker facts it refers to come from the
[bedside note](2026-12-01-bedside-sleepers-platform-beds.md).

## Findings

All points are Nick's report, in his words where quoted.

- **Variant, seller, price:** Signature model, bought retail direct from
  the manufacturer, for $279.99.
- **Where it stands:** beside the long side of the bed, "pretty much in
  the middle right now". The final spot is settled once it is in use.
  Nick: "It works close to the pillows end, as close as we'd want it to
  the nightstand."
- **Legs under the ledge:** the legs go into the curved pocket under the
  ledge, "though not super far". Follow-up: "The feet tips went about 3
  inches under our bedframe curve."
- **Nest to mattress:** "The baby deck is about 7 inches from the
  mattress." First report: "The edge of the bassinet base is a few inches
  from the mattress but not too far."
- **Deck height:** "The deck for the baby is 28.25 inches above the floor."
  Nick: "We lowered the deck so it would have worker for a taller mattress
  easily." Nick corrected the first report's "almost halfway" on
  2026-12-13: "I didn't lower it almost halfway, but we lowered it a bit."
- **Wall:** first report: "this bassinet doesn't drop its wall completely
  anyway." Nick's reading of the design, not checked against the manual:
  "I don't think they intend for you to leave the wall down, I think you
  press it down when retrieving or returning baby and it is supposed to
  pop back up."

### Comparison with our bed and HALO's figures

These are arithmetic on recorded numbers, not new measurements.

- Our mattress top is 28.5 in at the foot end and 30 in at the head end
  (`household.yaml`). A 28.25 in deck is 0.25-1.75 in below it, depending
  on where along the bed the nest sits. In the middle, about 1 in below,
  if the tilt is even along the bed (inference). Near the pillows, about
  1.75 in below.
- HALO's dimension image gives 20.5-28.75 in from the floor to the bottom
  of the sleep area
  ([bedside note](2026-12-01-bedside-sleepers-platform-beds.md)). A
  28.25 in deck is near the top of that range, which fits "we lowered it
  a bit". Nick's deck and HALO's sleep-area bottom may not be the same
  point, so this is a rough check.
- Our ledge sticks out 6 in past the mattress. A 7 in gap between the
  deck and the mattress means the deck does not reach the mattress. The
  nest's outer edge may overhang part of the ledge; that was not
  measured.
- The feet reach about 3 in under the curve. Our earlier estimate was
  about 2-4 in, depending on foot thickness (`household.yaml`).

## Confidence

High for what was observed and measured at our bed: the feet go about
3 in under the curve, the deck is 28.25 in high and about 7 in from the
mattress, and the price paid. "About" figures are Nick's own. Low for the
wall's intended use: that is Nick's reading, not the manual. Low for the
comparison with HALO's range, since the measured points may differ.

## Candidate impact

`candidates/items/bassinet.yaml`, item `halo-bassinest-swivel-4-0`:

- `status` → `owned`; `decision` → `"0006"`.
- Replace the "legs" and "height fit" cons, which said the fit was unknown,
  with the measured results above.
- Add a con: the deck stands about 7 in from the mattress, so the nest
  does not sit over or against our mattress.
- `specs.fits_bed_height_in` stays `null`. The home test gives one deck
  height, not a maker range.
- `price_usd` stays 279.99; it matches the price paid.
- Add this note to `research_notes`.

## Open questions

- Where the nest ends up for good: it stands in the middle now and works
  near the pillows. That is settled once in use, and so is how far
  the deck sits below the mattress top there.
- What the HALO 4.0 manual says about the lowerable wall: whether it is
  meant to spring back up after a transfer, as Nick reads it. Not re-read
  for this note.
- Daily use over weeks: lifting the baby out at night, swivel, cleaning.
  Not reported.
