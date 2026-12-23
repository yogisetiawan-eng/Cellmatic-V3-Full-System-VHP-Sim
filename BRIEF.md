# Cellmatic V3 (CCS10) full-system VHP — the short version

## 1. The answer

**The cycle the machine runs today does not sterilise it.** One Puroxia unit at the 10 m³/h its
blower delivers puts the whole machine at 183 ppm and holds it there. Nothing — not the corridor,
not one instrument — reaches the 300 ppm the kill needs.

**Two units, two drilled return ports and six added fans put every part of it above 300 ppm.**

![](figs/hero.png)

*Fig. 1 — every named part of the machine, 30 minutes into the cycle. Green is at or above the
300 ppm requirement. Left, the cycle as it runs now; right, the recommendation. The "today" column
was run with the IS FLO's own backpack fan off, as the test plan assumes, so treat its instrument
interiors as indicative; the chamber-wide 183 ppm is the solid number.*

Three facts carry the whole study:

1. **One unit cannot win against the walls.** 52 m² of surface absorbs peroxide as fast as a single
   unit supplies it. More time does not help; more feed points do.
2. **A closed instrument is only reached through a hole in it.** The imager and the IS FLO are boxes
   inside the chamber. Vapour swirling past their openings does not ventilate them; a port drilled
   through their own wall, used as the Puroxia's *return*, makes their whole interior the flow path.
3. **Coverage is set in the first ten minutes.** The 90-minute dwell buys the exposure time the kill
   needs, not better reach. What limits a long cycle is the 250 mL bottle and the condensed film.

## 2. What to build

| # | Part | Change |
|---|---|---|
| 1 | **Imager enclosure** | one 31 mm port through its back panel at (−881, 2314, 344), with a **sealed** 120 mm stub out through the cabinet skin. This is the single most important change, and the one that must not leak |
| 2 | **IS FLO enclosure** | one 31 mm port through its rear wall at (−911, 994, 44), 90 mm sealed stub |
| 3 | **Existing ports** | keep `STL_lo` and `STR_lo`, the two stack end walls, as the supplies. Plug the other six |
| 4 | **Four 150 mm circulation fans** | two in the STACK corridor, one into each bay — see the fan table in the [full journal](journal.html#85-the-fans-where-each-one-goes-and-which-way-it-blows) |
| 5 | **One 60 mm feed fan into the IS RX** | the only added fan that is critical on its own |
| 6 | **One 60 mm fan in the Incubator Side Chamber** | in the mouth, in the lowest 90 mm, offset ~45 mm to the FLO side, 32 m³/h, blowing up the slot the autoport tower leaves. Not behind the tower |
| 7 | **Leave running** | the FLO's backpack fans and the two media-warmer rear fans. STACK and RX instrument fans off and sealed, as today |

**No imager feed fan.** The drilled return pulls air through the imager's rear slot far harder than
that fan ever did.

| Puroxia | Value |
|---|---|
| Units | 2, each at the 10 m³/h blower it has today |
| Unit 1 | supply `STL_lo` → return the imager port |
| Unit 2 | supply `STR_lo` → return the FLO port |
| Conditioning | **2.5 mL/min per unit for 20 min** — above the 2 mL/min written in every stock profile, so that field has to be raised for these 20 minutes (the pump reaches 3.8) |
| Dwell | **1.9 mL/min per unit for 90 min** — inside the stock cap |
| Solution | **221 mL per unit: one 250 mL bottle, no change mid-cycle** |
| Cycle | 110 min, 35% H₂O₂, vaporiser 125 °C, chamber 27 °C from 20% RH |
| Cut-outs | 65% RH and 1000 ppm are never approached — the sensors settle near 520 ppm at 43% RH |

**Result:** open chamber 707 ppm, every named enclosure above 300, and **7.7 of the machine's 5,109
litres still below 300 ppm** — a corner of the IS FLO. Run end to end as a full cycle it is 14.2 L.
Condensed film 322 g.

## 3. The options people ask for

| | Units | Drilling | Still below 300 ppm | |
|---|---|---|---|---|
| **The recommendation** | **2** | imager + IS FLO | **7.7 L** | **build this** |
| No drilling at all | 4 | none | 8.7 L | works, costs two more units |
| One hole only | 2 | imager | 23.6 L | the IS FLO is then short |
| Only the STACK frame drilled | 2 | two roof ports | 34.6 L | no better than drilling nothing |
| Two units, nothing drilled | 2 | none | 34.9 L | does not pass |
| Four fans instead of six | 2 | imager + IS FLO | 31.9 L | does not pass |

The choice is really **two units and two holes, or four units and no holes.** There is nothing in
between: every port the chamber can carry opens into air that already passes, and none of them
reaches inside the imager. [Why, in detail](journal.html#612-two-units-without-drilling-the-instrument-shelves).

## 4. See it in 3D

<!--VIEWER-->

## 5. Before you trust these numbers

Five things decide whether the simulation matches the machine. The other seven are in the
[full journal](journal.html#10-what-to-check-on-the-real-machine).

1. **Measure what the Puroxia blower actually moves.** Nothing else in the study rests on an
   unmeasured number as heavily.
2. **Prove the imager stub is sealed.** With the unit running, air should visibly move *into* the
   enclosure at its rear slot. If it leaks to the bay, the imager quietly falls from 532 to 266 ppm
   with nothing to see from outside.
3. **Weigh the bottle, and look for film at the supply ports.** The cycle condenses about 322 g.
4. **Put an indicator at the back of the side-chamber floor, behind the autoport tower** — the
   coldest spot in every run — and confirm the tower really stands at the back with the door shut.
5. **Use an indicator matched to this cycle.** BT96 is made for 1,500 ppm at 50 °C; at 300 ppm and
   27 °C the same kill takes about an hour, which is a likely reason strips and BIs have disagreed.

The model is perfectly sealed and the real chamber is taped, so every number here is the best case
for a chamber taped properly. The wall-loss coefficient has never been calibrated against a real
cycle, so comparisons between runs are solid and absolute ppm are not.

## 6. Where the detail is

| Go here for | Section |
|---|---|
| What 300 ppm is based on, and the warning about BT96 | [1. What has to be achieved](journal.html#1-what-has-to-be-achieved) |
| The machine, its eight ports, the FLO's own airflow | [2. The machine](journal.html#2-the-machine) |
| Mesh, solver, assumptions, how to read the figures | [3. How the simulation works](journal.html#3-how-the-simulation-works) |
| All 40 runs, one change at a time | [4. The experiments](journal.html#4-the-experiments) |
| What new drilled ports buy | [5. Series D](journal.html#5-series-d-what-new-ports-buy) |
| The side chamber, the whole cycle, fan count, drilling limits | [6. Series E](journal.html#6-series-e-the-side-chamber-and-the-rate-the-machine-allows) |
| **The sixteen lessons, in one list** | [7. Why it fails, and what fixed it](journal.html#7-why-it-fails-today-and-what-fixed-it) |
| All four build options in full, and the fan table | [8. The recommendation](journal.html#8-the-recommendation) |
| What is still short, and why | [9. What is still below 300 ppm](journal.html#9-what-is-still-below-300-ppm) |
| All twelve checks | [10. What to check](journal.html#10-what-to-check-on-the-real-machine) |
| Scripts, cases, how to re-run it | [11. Reproducing it](journal.html#11-reproducing-it) |
