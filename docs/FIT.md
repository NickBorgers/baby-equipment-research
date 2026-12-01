<!-- GENERATED FILE — do not edit by hand.
     Edit the YAML under candidates/ and household/, then run `make docs`. -->

# Compatibility and fit

18 checks: 12 fit, 2 do not fit, 4 have insufficient data.

An unknown never counts as a fit. See `tools/fit.py` for the method and the `fit-check` skill for how to read this.

## Travel system (car seat on stroller)

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `uppababy-minu-v3` | uppababy-aria-v2 | fits | with adapter: Adapters for Minu V3 (Aria & Mesa), 0904-MMA-WW |
| `uppababy-minu-v3` | uppababy-mesa-v3 | fits | with adapter: Adapters for Minu V3 (Aria & Mesa), 0904-MMA-WW |
| `mockingbird-travel-stroller` | uppababy-aria-v2 | fits | with adapter: FlexConnect strap adapter (included), or QuickConnect UPPAbaby Adapter ($50) |
| `mockingbird-travel-stroller` | uppababy-mesa-v3 | insufficient data | not listed in the stroller's compat |

## Stroller in the trunk

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `uppababy-minu-v3` | 2022 Tesla Model Y trunk | fits | folded size vs. trunk, rotation allowed |
| `mockingbird-travel-stroller` | 2022 Tesla Model Y trunk | fits | folded size vs. trunk, rotation allowed |

## Stroller through the door

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `uppababy-minu-v3` | narrowest doorway | fits | open width vs. door width |
| `mockingbird-travel-stroller` | narrowest doorway | fits | open width vs. door width |

## Stroller in its storage spot

Nothing to check yet.

## Stroller in an overhead bin

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `uppababy-minu-v3` | airline overhead bin | **does not fit** | folded size vs. strictest bin limit; gate check is the fallback |
| `mockingbird-travel-stroller` | airline overhead bin | **does not fit** | folded size vs. strictest bin limit; gate check is the fallback |

## Car seat in the back seat

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `uppababy-aria-v2` | 2022 Tesla Model Y rear seat | insufficient data | rough screen only — the vehicle and seat manuals decide |
| `uppababy-mesa-v3` | 2022 Tesla Model Y rear seat | insufficient data | rough screen only — the vehicle and seat manuals decide |

## Bassinet beside the bed

| Candidate | Against | Result | Detail |
| --- | --- | --- | --- |
| `arms-reach-versatile-co-sleeper` | bedside floor space | fits | footprint vs. floor space |
| `halo-bassinest-swivel-4-0` | bedside floor space | fits | footprint vs. floor space |
| `babybjorn-cradle` | bedside floor space | fits | footprint vs. floor space |
| `chicco-lullago-anywhere` | bedside floor space | fits | footprint vs. floor space |
| `arms-reach-versatile-co-sleeper` | adult bed height | fits | bed height vs. maker's range only; a ledge or frame overhang is not checked |
| `halo-bassinest-swivel-4-0` | adult bed height | insufficient data | bed height vs. maker's range only; a ledge or frame overhang is not checked |

## What blocks a real answer

- halo-bassinest-swivel-4-0 specs.fits_bed_height_in
- household vehicle '2022 Tesla Model Y' rear_seat_width_in
- mockingbird-travel-stroller compat for uppababy-mesa-v3
- uppababy-aria-v2 specs.base_width_in
- uppababy-mesa-v3 specs.base_width_in
