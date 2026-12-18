# Cellmatic V3 (CCS10) full-system VHP simulation

How hydrogen peroxide vapour spreads through the whole CCS10 when all four cabinets are sterilised as one chamber, which places it fails to reach, and what to change so that it reaches them.

Written for a reader who has not run a CFD code. Every number comes from a simulation in this repository; nothing is illustrative.

Last updated 18 December 2026.

---

## 1. The requirement

**Every part of the enclosure, including the inside of every instrument, must hold at least 300 ppm of hydrogen peroxide vapour for at least 90 minutes of dwell.** That is a dose of about 22,500 ppm·min per location.

Where that comes from:

- The EPA label for STERIS Vaprox hydrogen peroxide sterilant grants its sterilant, sporicide, bactericide, virucide and fungicide claims at **at least 250 ppm for 90 minutes**, or **at least 400 ppm for 30 minutes**, in a sealed enclosure ([EPA Reg. No. 58779-4](https://www3.epa.gov/pesticides/chem_search/ppls/058779-00004-20060925.pdf)). 300 ppm for 90 minutes sits above the first of those with margin.
- The biological indicator used in the CCS10 tests, Bionova BT96, carries about 1.3 × 10⁶ *Geobacillus stearothermophilus* ATCC 7953 spores with a D-value of 1.47 minutes at 2 mg/L H₂O₂ and 50 °C ([certificate](https://www.terragene.com/wp-content/uploads/COA-BT96.05-A50508_.pdf)). Its kill time at those conditions is about 15 minutes. 2 mg/L is roughly 1,400–1,600 ppm, so at 300 ppm and 25 °C the same kill takes far longer — on the order of an hour. That last step is an extrapolation from the concentration ratio, not a measured value.
- Humidity and a thin, invisible film of condensation both speed the kill up, and short kill times depend on that film ([Unger-Bimczok et al. 2008](https://doi.org/10.1007/s12247-008-9027-1), abstract only).
- Narrow cavities are the hard case: an entrance gap below about 6 mm, or a depth beyond about 30 mm, needs roughly 800 ppm and a longer cycle ([Unger-Bimczok et al. 2011](https://doi.org/10.1007/s12247-011-9097-3), abstract only). This matters for the module interiors and for the blind slot described in section 3.

A note on the indicator: BT96 is built for STERRAD and V-PRO style sterilisers running at 2 mg/L and 50 °C, which is much harsher than a room-temperature 300 ppm cabinet cycle. That mismatch is a plausible reason why strips and BIs have disagreed in the CCS10 tests. An indicator intended for room decontamination would be a better match.

## 2. What the machine does today

From the test plan document, "Integrated VHP" section: during a VHP cycle all STACK frame fans and all IS RX and IS FLO fans are switched off, the waste storage opening is sealed with its cover, and the FLO itself keeps running under negative pressure with its exhaust on the backpack HEPA. Eight ports are available, two on IS RX, two on IS FLO and four on the STACK frame, each a 31 mm through-hole that can serve as an inlet or an outlet.

Past single-module results in the same document:

| Module | Outcome | Note recorded |
|---|---|---|
| STACK frame (4 cabinets) | pass | 40% RH, 1.5 mL/min × 3600 s then 1.0 mL/min × 5400 s |
| Labware storage | pass with a note | condensation inside the chamber |
| Instrument Shelf FLO | fail, twice | "the inlet and outlet position is blocked by FLO" |
| Instrument Shelf RX | fail, then pass with extra tubing | imager and media warmer under-exposed on the first try |

The simulation reproduces exactly this split, and section 5 explains why.

## 3. Simulation architecture

### 3.1 Geometry

Built from `Dummy CCS10.step` (Onshape export). The air inside the machine is the model: 4.8 m³ in the CAD as drawn, 5.1 m³ after the instrument interiors are opened up. It is one connected volume; nothing is fully sealed.

Axes, in millimetres: **y** runs along the four cabinets (−559 to 3759, partitions near 520, 1600 and 2660), **x** is depth (the STACK corridor is x −210…+220, the instrument bays reach back to x −1010), **z** is height (−1074 to 1074).

![Named regions](figs/regions.png)

| Region | Volume | What it is |
|---|---|---|
| STACK corridor | 3.41 m³ | the robot-arm corridor, 4.3 m long, continuous through all four cabinets; 70% of the air |
| top and bottom plenums | 0.35 m³ | thin ducts running the full length above and below the corridor |
| IS FLO bay | 0.50 m³ | cabinet 2, sticks 800 mm back from the corridor |
| IS RX bay | 0.53 m³ | cabinet 3, same depth |
| inside FLO | 270 L | one large enclosure with a front inlet and a backpack exhaust |
| inside IMAGER | 37 L | rear slot, front gaps, top vents |
| inside RX | 10 L | front slot |
| inside MW1, MW2 | 1.9 and 2.2 L | each with its own fan |
| Incubator Side Chamber | 43 L | three stacked compartments beside the FLO partition on the cabinet 1 side |
| RX blind slot | 9 L | a 30 mm vertical gap at y ≈ 1650, open only at the top |

Modules are identified by the text embossed on the model (FLO, MW1, MW2, FAN, IMAGER, DISLODGER, RX). The block in front of the imager and the block beside the RX are shuffling decks; the box beside the RX is the source drawer and is excluded from the assessment.

### 3.2 The eight ports, as found in the CAD

| Name used here | Wall | y (mm) | z (mm) |
|---|---|---|---|
| `FLO_lo` | IS FLO side wall | 716 | −321 |
| `FLO_hi` | IS FLO side wall | 716 | 409 |
| `RX_lo` | IS RX side wall | 2519 | −321 |
| `RX_hi` | IS RX side wall | 2519 | 631 |
| `STL_lo`, `STL_hi` | left end wall | −559 | −928, +928 |
| `STR_lo`, `STR_hi` | right end wall | 3759 | −928, +928 |

All 31 mm. Any can be a supply or a return, and unused ones are plugged.

### 3.3 Mesh and solver

- 15 mm cubic voxels, **1,513,523 fluid cells**. Internal surface area 52.3 m², which turns out to be the number that governs everything.
- Airflow: OpenFOAM v1912 `simpleFoam`, steady RANS, k-ω SST, solved once per hardware configuration (about 40 minutes on four cores).
- Vapour: a purpose-written transport solver (`scripts/vhp_ccs.py`) running on the frozen flow field. It carries hydrogen peroxide and water separately, with turbulent diffusion from the flow solution, a first-order decomposition sink on every wall, condensation wherever the combined relative saturation exceeds 1, and one independent injection controller per Puroxia unit, each reading the vapour at its own return port and honouring the RH and ppm cut-outs. 5-second steps, 30 simulated minutes, about 45 minutes of wall time.
- Fans, both the built-in MW fans and any added fan, are modelled as a small box of cells where the velocity is fixed in a chosen direction. This sets the flow a fan drives; it does not model the blade or the fan curve.

### 3.4 Assumptions, stated plainly

1. **The wall-loss coefficient is assumed**, k_w = 5 × 10⁻⁴ m/s, and has never been calibrated against a measurement. Comparisons between experiments are solid. Absolute ppm is not: if the real surfaces consume vapour faster, every number here is optimistic by the same factor.
2. **The module openings are assumed.** The dummy CAD draws the instruments as solid blocks with no vents, so each was hollowed and given openings taken from the earlier IS RX study: FLO front inlet 99 cm² and backpack 225 cm²; imager rear slot 225 cm², front gap 90 cm², top 60 cm²; MW fan hole 36 cm² and front gap 30 cm²; RX front slot 36 cm². Every interior number is conditional on these.
3. **The model is isothermal.** No buoyancy, no hot vaporiser plume, no cold surfaces. Vapour does not sink because it is heavy; the gradients in these results come from loss per pass, not from density.
4. **The Puroxia supply hose is treated as lossless.** A real unheated hose condenses vapour inside it.
5. The FLO's own 0.5 sccm exhaust is negligible next to everything else and is not modelled separately; the FLO interior is instead connected through its front inlet and backpack opening.

### 3.5 How to read the figures

Every experiment has three figures in the same views and on the same scales.

- **Setup**: where the ports and fans are. Magenta = supply, cyan = return, grey = plugged, green = an added fan with an arrow for its direction (a cross means it blows in the depth direction, into or out of the page).
- **H₂O₂ at 30 minutes**: two slices, one through the instrument shelves at x = −600 mm and one down the middle of the STACK corridor. Always 0–600 ppm on the same colour map, with the 300 ppm requirement marked on the colour bar. Grey is solid material.
- **Airflow**: the same two slices, speed on a logarithmic scale with the streamlines drawn on top. Dark blue means nearly still air, which is where vapour fails to arrive.

---

## 4. The experiments

All values are region means at 30 simulated minutes, in ppm, unless marked otherwise. "Blower" is the air each Puroxia unit circulates. "Liquid" is millilitres per minute of 35% H₂O₂ solution per unit, conditioning then dwell. "ISC" is the Incubator Side Chamber. "Film" is the total condensate at that moment.

| # | Setup in one line | Blower | Liquid | Open chamber | FLO | Imager | RX | MW1/MW2 | ISC | Film |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | one unit, corridor end to end — as run today | 10 | 0.7 / 0.5 | 183 | 10 | 32 | 0 | 149 / 140 | 26 | 2 g |
| 2 | one unit, RX bay to FLO bay | 10 | 0.7 / 0.5 | 163 | 15 | 28 | 16 | 165 / 180 | 12 | 1 g |
| 3 | two units, four circulation fans, more liquid | 10 | 1.7 / 1.4 | 532 | 170 | 50 | 146 | 509 / 495 | 384 | 78 g |
| 4 | same, blowers opened to 50 m³/h | 50 | 1.7 / 1.4 | 576 | 236 | **373** | 145 | 537 / 527 | 470 | 71 g |
| 5 | feed fans into imager and FLO, blower left at 10 | 10 | 1.7 / 1.4 | 316 | 319 | **882** | 78 | 287 / 273 | 326 | 130 g |
| 6 | feed fans into FLO and RX, blower 50, less liquid | 50 | 1.0 / 0.8 | 368 | 306 | 261 | 240 | 359 / 324 | 293 | 18 g |
| 7 | all four feed fans at once | 50 | 1.3 / 1.1 | 448 | 369 | 167 | 249 | 416 / 359 | 302 | 36 g |
| **8** | **experiment 6 hardware, liquid raised** | **50** | **1.35 / 1.15** | **466** | **390** | **328** | **304** | **455 / 409** | **371** | **41 g** |

### Experiment 1 — the cycle as it runs now

**Setup.** One Puroxia, blower about 10 m³/h, supplying the lower left STACK port and returning at the upper right STACK port. IS FLO profile: 0.7 mL/min for 3000 s, then 0.5 mL/min. 25 °C, starting at 40% RH. MW fans running. No other fans.

![Experiment 1 setup](figs/A_setup.png)
![Experiment 1 airflow](figs/A_flow.png)
![Experiment 1 H2O2](figs/A_ppm.png)

**Result.** The chamber reaches 183 ppm and stops rising after about 15 minutes. Longer dwell changes nothing. The corridor runs 158 to 236 ppm from cabinet 1 to cabinet 4. Inside the instruments: FLO 10, imager 32, RX 0. The media warmers reach 149 and 140 only because their own fans pull chamber air through them. The Incubator Side Chamber sits at 26 ppm — a 30-minute dose of 592 ppm·min against a target near 22,500, which is to say untreated. 98% of the open chamber is below 300 ppm. Condensate is negligible at 2 g.

**Why it stops at 183 ppm.** 52.3 m² of internal surface consumes peroxide continuously. At the assumed loss rate that is equivalent to about 94 m³/h of air being stripped clean every hour. The level settles where injection equals that loss, and 0.7 mL/min balances out at roughly 180 ppm. Dwelling longer cannot move a balance point.

**What it leads to.** This reproduces the field pattern: the corridor-like STACK frame does best, every enclosed instrument fails. Two separate questions follow — how to raise the whole chamber, and how to get vapour inside the boxes.

### Experiment 2 — feed a bay instead of the corridor

**Setup.** As experiment 1, but the single unit supplies the IS RX lower port and returns at the IS FLO upper port.

![Experiment 2 setup](figs/B_setup.png)
![Experiment 2 airflow](figs/B_flow.png)
![Experiment 2 H2O2](figs/B_ppm.png)

**Result.** The RX bay rises to 251 ppm and cabinet 3 to 239, but cabinets 1 and 2 fall to 93 and 108, and the FLO bay to 57. The chamber mean drops slightly, to 163. The Incubator Side Chamber halves, to 12 ppm.

**What it leads to.** Moving the feed point moves the problem rather than solving it. The corridor is 4.3 m of one connected room and vapour thins out along it. Two conclusions: more than one unit is needed, and the corridor needs stirring.

### Experiment 3 — two units, four circulation fans, more liquid

**Setup.** Two Puroxia units. Unit 1 supplies the IS RX lower port and returns at the far right STACK port; unit 2 supplies the IS FLO lower port and returns at the far left STACK port. Four added 150 mm circulation fans at about 300 m³/h: one near each end of the corridor blowing along it, one in each bay blowing from the corridor into the bay. Liquid raised to 1.7 / 1.4 mL/min per unit. Blowers still 10 m³/h.

![Experiment 3 setup](figs/F1_setup.png)
![Experiment 3 airflow](figs/F1_flow.png)
![Experiment 3 H2O2](figs/F1_ppm.png)

**Result.** The open chamber is even along its whole length for the first time: 518 to 558 ppm in every cabinet. But **78 g of liquid has condensed**, and the imager interior has barely moved, from 32 to 50 ppm.

**What it leads to.** Most of the extra liquid is not reaching the chamber as vapour. The suspicion is the port itself: 1.7 mL/min pushed through 10 m³/h of carrier air leaves the 31 mm hole far above saturation, so it condenses on the spot. The next experiment tests that directly.

### Experiment 4 — open the blowers

**Setup.** Identical to experiment 3 except that each unit's blower is opened from about 10 to **50 m³/h**.

![Experiment 4 setup](figs/F2_setup.png)
![Experiment 4 airflow](figs/F2_flow.png)
![Experiment 4 H2O2](figs/F2_ppm.png)

**Result.** Two things change at once. The chamber rises to 576 ppm with the same liquid, and **the imager interior jumps from 50 to 373 ppm** with no fan added to it. Condensate is still high at 71 g, but now because the chamber itself is near saturation at 576 ppm, not because of the port.

**What this proves.** The blower, not the injection rate, sets the ceiling. More carrier air both delivers the peroxide instead of condensing it and drives enough bay flow to push through the imager's own rear slot. This is the single most important finding in the study, and it explains why raising the liquid rate has never worked on the real machine.

**Still short.** FLO 236, RX 145. Both are enclosures whose openings face away from the bay flow.

### Experiment 5 — feed fans, blower deliberately left low

**Setup.** Experiment 3's layout plus two 60 mm feed fans, one at the imager rear slot blowing in, one at the FLO backpack opening blowing in. Blower deliberately left at 10 m³/h to isolate the fans' effect.

![Experiment 5 setup](figs/F3_setup.png)
![Experiment 5 airflow](figs/F3_flow.png)
![Experiment 5 H2O2](figs/F3_ppm.png)

**Result.** The fans do exactly what they should: the imager interior reaches **882 ppm**, higher than the chamber around it, and the FLO reaches 319. The whole chamber becomes extremely uniform, 312 to 327 ppm everywhere. But **130 g has condensed**, the worst of any run, the relative humidity has collapsed to 7% because the water went into the film, and the RX, which has no fan of its own here, has fallen to 78 ppm.

**What it leads to.** Confirms experiment 4 from the other side: at 10 m³/h most of the liquid is lost at the port no matter what the fans do. It also shows a feed fan can over-serve its own box. And the RX dropping to 78 is the first sign that fans compete with each other.

### Experiment 6 — the right blower with the right fans, less liquid

**Setup.** Blowers at 50 m³/h. Four circulation fans plus a feed fan into the FLO backpack and a feed fan into the RX front slot. No imager fan, since experiment 4 showed the imager is served by the bay flow once the blower is open. Liquid reduced to 1.0 / 0.8 mL/min per unit, to see how low the level can go.

![Experiment 6 setup](figs/F4_setup.png)
![Experiment 6 airflow](figs/F4_flow.png)
![Experiment 6 H2O2](figs/F4_ppm.png)

**Result.** Condensate falls to 18 g, which is the first genuinely dry run at this concentration. RX rises to 240 and FLO to 306. But the chamber sits at 368 ppm, and **the imager has fallen back to 261** — lower than experiment 4's 373 with the same blower and no feed fans at all.

**What it leads to.** The RX feed fan takes bay airflow that previously went through the imager's rear slot. The hardware is right; the liquid rate is simply too low. That is experiment 8.

### Experiment 7 — all four feed fans at once

**Setup.** Experiment 6 plus an imager feed fan and a fan aimed at the blind slot, at 1.3 / 1.1 mL/min. The slot fan turned out to land entirely in solid material and did nothing, which is itself the answer for that slot. This case also needed a restart with gentler under-relaxation, because eight velocity-forced zones made the first solve diverge.

![Experiment 7 setup](figs/F5_setup.png)
![Experiment 7 airflow](figs/F5_flow.png)
![Experiment 7 H2O2](figs/F5_ppm.png)

**Result.** FLO 369 and RX 249 both improve, but **the imager falls again, to 167**, its worst value in any high-blower run.

**What this proves.** Module feed fans compete for the same bay airflow. The imager went 373 → 261 → 167 as fans were added around it, while the boxes with fans improved. There is only so much air to divide, so the fan set has to be chosen as a set, not accumulated.

### Experiment 8 — the recommendation

**Setup.** Experiment 6's hardware exactly, with the liquid raised to **1.35 / 1.15 mL/min** per unit.

![Experiment 8 setup](figs/F6_setup.png)
![Experiment 8 airflow](figs/F6_flow.png)
![Experiment 8 H2O2](figs/F6_ppm.png)

**Result.** Every region mean clears 300 ppm.

| Region | mean | minimum | share below 300 ppm |
|---|---|---|---|
| Open chamber | 466 | 77 | 0.2% |
| Corridor, cabinets 1–4 | 450 / 473 / 483 / 482 | | |
| Inside FLO | 390 | 180 | 2% |
| Inside imager | 328 | 89 | 16% |
| Inside RX | 304 | 283 | 5% |
| Inside MW1 / MW2 | 455 / 409 | 432 / 387 | 0% |
| Incubator Side Chamber | 371 | 254 | 4% |

Condensate 41 g at 30 minutes, against 71 to 130 g in the low-blower runs. Both Puroxia sensors read 473 and 398 ppm against a 466 ppm chamber mean, so the reading is honest and the 1000 ppm cut-out will not trip early.

---

## 5. Why the machine fails today, in three sentences

1. **One unit cannot overcome the wall loss.** 52 m² of internal surface consumes peroxide as fast as a single Puroxia at 0.7 mL/min supplies it, which pins the whole cabinet near 183 ppm however long the dwell runs.
2. **The blower, not the liquid rate, is the ceiling.** At about 10 m³/h the vapour leaving a 31 mm port is already far above saturation, so additional liquid condenses at the port instead of reaching the chamber — 78 to 130 g of film in the experiments that tried it.
3. **Enclosed instruments are served only by whatever bay airflow passes their opening**, and feed fans divide that airflow between them rather than adding to it.

## 6. Recommended configuration

| Item | Value |
|---|---|
| Puroxia units | **2** |
| Unit 1 | supply `RX_lo` (y 2519, z −321), return `STR_hi` (right end wall, z +928) |
| Unit 2 | supply `FLO_lo` (y 716, z −321), return `STL_hi` (left end wall, z +928) |
| Other four ports | plugged |
| Blower, each unit | **50 m³/h** (presently about 10) |
| Conditioning | 1.35 mL/min per unit, 3000 s |
| Dwell | 1.15 mL/min per unit, at least 5400 s |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | 25 °C, start at 40% RH |
| RH / ppm cut-outs | 65% / 1000 ppm |
| Circulation fans | 4 × 150 mm, about 300 m³/h: one at each end of the corridor blowing along it, one in each bay blowing from the corridor into the bay |
| Feed fans | 1 × 60 mm into the FLO backpack opening; 1 × 60 mm into the RX front slot |
| Imager | **no fan** — it is served by the bay flow once the blower is open, and a fan makes it worse |
| MW1, MW2 | keep their own fans running |
| STACK, RX and FLO instrument fans | off and sealed, as in the current procedure |

## 7. What is still below 300 ppm

| Place | Volume | Status under experiment 8 | What would fix it |
|---|---|---|---|
| RX blind slot, y ≈ 1650 | 9 L, 3.7 L of it short | a 30 mm vertical gap, 600 mm deep, open only at its top | a vent or a thin tube; nothing else fits, and the cavity literature puts a gap this narrow and deep outside reach |
| Imager interior, lower part | 16% of 37 L | bottom 5% at 246 ppm | depends entirely on where the real openings are |
| Incubator Side Chamber, back of the middle shelf | 4% of 43 L | 254–299 ppm | aim the cabinet 1 corridor fan into the opening, or add a fifth 150 mm fan at y ≈ 350 blowing into it. Not yet simulated |
| Cabinet 1 recess and thin layers at the back of the RX bay | about 2 L | just under 300 | likely covered by the fan change above |

## 8. What to verify on the real machine

1. **Can the Puroxia blower run at 50 m³/h?** The whole recommendation rests on it. If the maximum is lower, a third unit substitutes for the missing airflow, since the limit is carrier air rather than liquid capacity.
2. **Where are the real openings** in the FLO, imager and RX? The dummy CAD has none, so every interior number is conditional on an assumption.
3. **A wall-loss measurement.** One cycle in the sealed empty chamber with a logged ppm trace would calibrate k_w and convert every absolute number here from a comparison into a prediction.
4. **An indicator suited to the cycle.** BT96 is a 2 mg/L, 50 °C indicator; a room-decontamination H₂O₂ BI would match a 300 ppm cycle better and may resolve the strip-versus-BI disagreement.

## 9. Repository layout

```
JOURNAL.md          this document
docs/               the same thing as a web page (GitHub Pages)
figs/               every figure, three per experiment plus the region map
scripts/            geometry, meshing, flow setup, transport solver, figures
results/            summary.json plus the per-experiment history
```

To reproduce one experiment: `scripts/voxelise15.py` builds the air mask, `scripts/mkbase.py` and `scripts/mkmesh.sh` build the mesh, `scripts/mkflow.py NAME '<json config>'` writes the flow case, `scripts/solve.sh NAME` runs it, and `scripts/vhp_ccs.py case/NAME TIME res/NAME` runs the vapour transport. The configuration of every experiment is in `results/summary.json`.
