# Bassinet

A standalone sleep bassinet for the first months of night sleep: freestanding
or bedside. A bassinet that clips onto a stroller is NOT in this category; it
is a stroller accessory.

## Decisions

[0006](../../decisions/0006-buy-the-halo-bassinest-4-0.md): we bought the HALO
BassiNest Swivel 4.0 Signature, direct from HALO. A home test at our bed is
in the [home-test note](../../research/notes/2026-12-07-halo-bassinest-4-0-home-test.md).

## Candidates

First round 2026-12-01: the Arm's Reach Versatile and the HALO BassiNest
4.0 (ledge fit unknown on paper), and two freestanding fallbacks, the
BabyBjörn Cradle and the Chicco LullaGo Anywhere. By 2026-12-07 we had
bought the HALO 4.0; the other three are now marked rejected. Four bedside models are recorded as rejected
because their manuals rule out a bed like ours
([bedside note](../../research/notes/2026-12-01-bedside-sleepers-platform-beds.md)).
See [`candidates/items/bassinet.yaml`](../../candidates/items/bassinet.yaml)
and the generated [`docs/COMPARISON.md`](../../docs/COMPARISON.md).

## What fits what

A bassinet is checked against the floor space beside the bed and, for
bedside models, against the mattress-top height. See
[`docs/FIT.md`](../../docs/FIT.md).

Our bed is a queen on an upholstered **platform frame that sticks out past
the mattress**, forming a ledge. A bedside bassinet has to sit flush with
the mattress despite that ledge, which is a safety issue, not only a fit
issue. Prefer designs made for platform beds or ledges. The HALO 4.0 we
bought does not attach: its manual claims ASTM F2194, the bassinet
standard, not the bedside sleeper rule, and at our bed its deck stands
about 7 in from the mattress
([standards note](../../research/notes/2026-12-01-bassinet-bedside-sleeper-standards.md),
[bedside note](../../research/notes/2026-12-01-bedside-sleepers-platform-beds.md),
[home-test note](../../research/notes/2026-12-07-halo-bassinest-4-0-home-test.md)). Nick's example lead:
the Arm's Reach Versatile Co-Sleeper (evaluated 2026-12-01: ledge fit
unknown, see its [note](../../research/notes/2026-12-01-arms-reach-versatile-co-sleeper.md)).
Several current manuals label a bed whose frame sticks out past the mattress
"UNACCEPTABLE" for bedside use. The fit check does not test the ledge, so a
bed-height "fits" is not a ledge fit (open question 57). The ledge geometry
lives in `household.yaml` (`home.bed_ledge_*`, `home.bed_frame_floor_gap_in`).
Open question 19 tracked it until the HALO 4.0 was bought (closed
2026-12-07).

## What to judge

A recommendation covers every row below, or lists the rows it skipped
(AGENTS.md rules 8 and 9). This list is a starting point. It is not yet
based on reviews.

- **What it is:** footprint, height range, child limit, the safety
  standard it meets, ledge fit against our bed (open question 19, closed by the HALO home test).
- **Getting it right:** whether it stays flush against the mattress with
  no gap, how easy the height and attachment are to set, how you can tell
  they are set correctly, and the mattress fit at the edges.
- **Daily friction:** lifting the baby in and out at night, lowering a
  side, cleaning the cover and mattress, moving it around the room.
- **Sources:** see "Usability research" in [`AGENTS.md`](../../AGENTS.md).

## Safety notes for whoever picks this up

Safe-sleep claims need primary sources: CPSC, the bassinet standard, AAP
guidance and the manufacturer's manual. Marketing copy for smart bassinets
is not evidence.

## Open questions

See `research/open-questions.md` items 7, 12, 15, 17 and 53-59. Items 6,
11 and 19 are answered.
