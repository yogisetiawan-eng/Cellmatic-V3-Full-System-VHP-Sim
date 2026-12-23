# Cellmatic V3 (CCS10) full-system VHP simulation

Simulation of hydrogen peroxide vapour distribution through the **whole CCS10** — the four-cabinet
STACK frame plus Instrument Shelf FLO and Instrument Shelf RX — treated as one open chamber,
as in the "Integrated VHP" test plan.

**Start here: [the short version](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/)**
— the answer, what to build and what to check, in plain words on one page, with a 3D view you can turn and slice.

Everything behind it, run by run, is in
**[the full journal](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/journal.html)**
([JOURNAL.md](JOURNAL.md) in this repository; the short version is [BRIEF.md](BRIEF.md)).

![](figs/hero.png)

This is a separate study from the single-cabinet IS RX work in
[VHP-Vapor-Distribution-Simulation-](https://github.com/yogisetiawan-eng/VHP-Vapor-Distribution-Simulation-);
nothing here is carried over from it.

## The question

Can a Puroxia cycle hold **at least 300 ppm of hydrogen peroxide vapour for at least 90 minutes
everywhere**, including inside every instrument? If not, what has to change?

ppm means parts per million: how much of the gas is in the air. "Litres short" below means how much of
the machine's 5,109 litres of air is still under 300 ppm.

## The answer

**What to build:** 2 Puroxia units, 6 added fans and 2 new drilled holes, one in the imager and one in
the IS FLO.

**What to decide first:** whether both holes may be drilled. Then three positions need an answer before
any cutting or mounting: the IS FLO hole (the simulated position is inside the FLO's HEPA air outlet),
the FLO bay fan (a 150 mm fan does not fit the gap) and the IS RX feed fan (its position is inside the
IS RX body).

**Result:** every enclosed space averages above 300 ppm for the whole 110-minute cycle, and 14.2 litres
stay short. That run leaves out the autoport tower. With the tower, only the first 30 minutes have been
simulated, and they leave 13.4 litres short.

**If drilling is not allowed:** use 4 Puroxia units on the 8 existing ports. Two units without both holes
do not pass.

| Setup | Litres short after 30 minutes |
|---|---|
| Today: 1 unit, open chamber at 183 ppm | 5,029 |
| **Recommended: 2 units, 2 holes, 6 fans** | **7.7** |
| 4 units, no holes | 8.7 |
| 2 units, imager hole only | 23.6 |
| 2 units, no holes | 34.9 |

**The cycle:** each unit runs 2.5 mL/min for 20 minutes, then 1.9 mL/min for 90 minutes. That uses 221 mL
per unit, so one 250 mL bottle each.

The reasons behind this are the sixteen lessons in
[section 7 of the full journal](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/journal.html#7-why-it-fails-today-and-what-fixed-it).

## The experiments

- **A1 to A8:** the FLO's own fan is off, as the test plan assumes. Their numbers inside the instruments
  are not valid for the real machine.
- **B1 to B5:** the FLO fan is on, and each Puroxia blower gives 50 m³/h.
- **C1 to C15:** the FLO fan is on, and each blower gives 10 m³/h, as today. C10 to C15 ask how few units
  can do the job.
- **D1 to D9:** new holes are allowed. They find where the holes must go for two units to be enough.
- **E1 to E17:** the side chamber fan, fan failures and the full cycle. The recommendation is E4, and E17
  is the same setup run for the whole cycle.
- **S1 to S7:** two units without drilling both instruments.

## Layout

```
JOURNAL.md          the full write-up: requirement, references, every experiment
BRIEF.md            the short version, in plain words
index.html          the web page of the short version, with the 3D view
journal.html        the web page of the full journal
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
