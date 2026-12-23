# Cellmatic V3 (CCS10) full-system VHP simulation

Simulation of hydrogen peroxide vapour distribution through the **whole CCS10** — the four-cabinet
STACK frame plus Instrument Shelf FLO and Instrument Shelf RX — treated as one open chamber,
as in the "Integrated VHP" test plan.

**Start here: [the short version](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/)**
— the answer, what to build, and how to check it, on one page, with a 3D view you can turn and slice.

Everything behind it, run by run, is in
**[the full journal](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/journal.html)**
([JOURNAL.md](JOURNAL.md) in this repository; the short version is [BRIEF.md](BRIEF.md)).

![](figs/hero.png)

This is a separate study from the single-cabinet IS RX work in
[VHP-Vapor-Distribution-Simulation-](https://github.com/yogisetiawan-eng/VHP-Vapor-Distribution-Simulation-);
nothing here is carried over from it.

## The question

Can a Puroxia cycle hold **≥ 300 ppm for ≥ 90 min everywhere**, including inside every instrument,
and if not, what has to change?

## The answer, in short

| | |
|---|---|
| Today (1 unit, 0.7 mL/min, blower ~10 m³/h) | the whole chamber settles near **183 ppm** and stays there however long the dwell runs |
| **Recommended (experiment E4)** | **2 Puroxia units at the 10 m³/h they deliver today, with one new 31 mm return port drilled into the imager and one into the FLO** — a 120 mm sealed stub from the cabinet skin to the imager's back panel and a 90 mm stub into the FLO — supplies at the two stack end walls, 2.5 mL/min for 20 min then 1.9 for 90 min each (221 mL per unit, one bottle), six added fans (four 150 mm circulation fans, the 60 mm IS RX feed fan and a 60 mm fan low in the mouth of the Incubator Side Chamber, offset 45 mm to one side, at 32 m³/h — the drilled return makes an imager feed fan unnecessary), chamber at 27 °C from 20% RH |
| Result at 30 min | imager **567 ppm**, IS RX 418, IS FLO 460, MW1 648, MW2 642, Incubator Side Chamber 570, open chamber 703; **10.0 of 5,109 litres still below 300 ppm** and the imager's lowest cell is 439. 98 g of film, or run 2.0 / 1.8 mL/min — inside the stock profile's Max Flowrate — for 62 g and 20 L short |
| Without drilling (experiment C5) | **4 Puroxia units on all eight ports, blowers at the 10 m³/h they deliver today**, 1.35 / 1.15 mL/min each, chamber at 27 °C from 20% RH, four 150 mm circulation fans, a 60 mm feed fan into the RX and a 60 mm feed fan at full speed into the imager, and **the FLO's own backpack fans left running** |
| Result at 30 min | open chamber **751 ppm** mean; of the machine's 5,109 litres of air, **8.7 L are still below 300 ppm** — 8.5 L of that one sealed slot behind the RX bay |
| If the blowers can be opened to 50 m³/h | 2 units suffice (experiment B3): open chamber 470 ppm, but 113 L still short, 91 of them inside the FLO |

Eight findings drive it:

1. One unit cannot overcome the wall loss — 52 m² of internal surface consumes peroxide as fast as
   0.7 mL/min supplies it.
2. **The blower, not the liquid rate, is the ceiling.** At 10 m³/h the stream leaving a 31 mm port is
   already supersaturated, so extra liquid condenses at the port instead of reaching the chamber.
3. Enclosed instruments are served only by the bay airflow passing their opening, and feed fans
   divide that airflow rather than adding to it.
4. **The FLO's own fans are the largest airflow in the machine** — 97 m³/h, measured at the backpack
   HEPA, not the 0.5 sccm the test plan assumes. They ventilate the FLO and starve the imager, which
   is why the imager needs a fan of its own.
5. **A small blower is made up for by more units, not more liquid.** Four units at 10 m³/h treat the
   machine better than two at 50, because four feed points make a better flow field than two.
6. **Extraction from inside an enclosure ventilates it.** A supply port aimed at the imager made it worse (74 ppm); the same hole used as a return just outside the box gave 266; drilled through the box's own back panel it gave 532 ppm with the lowest cell at 417 (D1, D3, D7).
7. **Raise every fan together, or none.** 1.5× flow on all of them takes the machine from 7.7 to 1.3 litres short, and 0.5× takes it to 34.8 (E6, E7). Raising one fan alone only changes which way the corridor air divides.
8. **Only one of the five added fans is single-point critical, and it is the smallest.** Lose the 60 mm IS RX feed fan and the IS RX reaches 130 ppm, 99.5% of it below target, while every other enclosure still passes. Lose either corridor fan or the RX bay fan and nothing fails at all. Monitor that one fan's tachometer and abort the cycle if it stops (E9–E12).
9. **There is no passive version of this fix.** Two shapes of airflow deflector were cut into the geometry in place of the side-chamber fan. Both made the pocket *worse* than leaving it bare — 321 and 168 ppm against 377 — because a vane can only redirect momentum that already passes it, and the corridor stream at the pocket's mouth is 0.12 m/s. The fan adds momentum: it moves the air inside the shelf forty times faster (E13, E14).
10. **The side chamber has one opening, and the autoport tower decides which side of it the fan is on.** With the tower standing at the back against the closed door, a fan in the 71 mm slot at the mouth leaves the chamber at 570 ppm. With the tower set forward and the fan sealed behind it, the floor of the chamber falls to 165 ppm — the back of it to 107 — and the IS FLO loses eleven litres (6.9).
11. **No port position buys a dry cycle.** Two units that condense nothing deliver 0.9 mL/min between them and the machine settles at 180 ppm (D4). The film is the price of the 10 m³/h blower, not of where the holes are.
12. **It is the number of feed points, not the millilitres.** Two units at 2.5 mL/min and four at
   1.35 inject nearly the same liquid, and the four-unit cycle leaves four times less air below
   300 ppm (8.7 L against 34.9 L). The best two-unit cycle at 10 m³/h is C12, 34.9 L short; one
   unit cannot cover the FLO and the imager at once, at any rate (C13 to C15).
13. **A longer cycle does not improve coverage — it buys exposure time.** The full 110-minute cycle leaves the same places short as the first 30 minutes did; the pattern settles in about ten minutes. What binds instead is solution: at the originally written rates each unit needs 323 mL against a 250 mL bottle, and about four fifths of everything injected condenses as film. At 2.5 mL/min for 20 min then 1.9 for 90 the cycle fits one bottle at 221 mL and every enclosure still holds above 300 ppm (E15, E16, E17).
14. **Six fans, not four.** Dropping the second corridor fan and the RX bay fan together costs the IS FLO twenty litres — 31.9 against 7.7 machine-wide — even though neither is critical on its own.
15. **Two Puroxia units without drilling the instrument shelves is not available.** Four port layouts on the eight existing ports, and two new ports drilled through the STACK frame's roof into the top plenum, all leave the machine 35 to 60 litres below 300 ppm, against 7.7 for the recommendation. Every port a frame can carry opens into air that already passes; the imager is a closed box the frame does not touch. If one hole is allowed, make it the imager's (23.6 L). If none is, the answer is four units, not two (8.7 L) (6.12).


The experiments come in three series: **A1–A8** have the FLO's fan off, as the test plan assumes, and
their instrument-interior numbers are not valid for the real machine; **B1–B5** have it running at
50 m³/h per blower; **C1–C15** have it running with every blower capped at 10 m³/h, and the
recommendation comes from those; C10–C15 ask how few units can do the job; and **D1–D9** allow new
ports to be drilled and find where they have to go for two units to be enough.

## Layout

```
JOURNAL.md          the full write-up: requirement, references, architecture, 22 experiments
index.html          the web version of the journal, with the sliceable 3D view
viewer.js, lib/     the 3D view and its copy of three.js
data/               the 30 mm ppm and air-speed volumes the 3D view reads
figs/               every figure - setup, airflow and H2O2 map for each experiment
scripts/            geometry, meshing, flow setup, transport solver, figure generators
geometry/           the air-void surface and the layout section figure
results/            summary.json plus each experiment's history
notes/              the 300 ppm / 90 min kill-target research
```

## Method

Geometry is voxelised from the Onshape export at 15 mm (1.51 M fluid cells, 5.108 m³ of air).
Airflow is solved once per configuration with OpenFOAM `simpleFoam` (steady RANS, k-ω SST), then a
custom frozen-flow transport solver carries H₂O₂ and water on that field with a wall-decomposition
sink, a per-unit injection controller reading its own return port, and condensation above
saturation. Assumptions are stated in section 3.4 of the journal — in particular the wall-loss
coefficient has not been calibrated, so comparisons between experiments are solid while absolute
ppm values are not.
