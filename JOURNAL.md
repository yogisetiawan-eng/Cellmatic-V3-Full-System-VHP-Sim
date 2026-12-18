# Cellmatic V3 (CCS10) full-system VHP simulation

*Research journal · rev 3 · 18 December 2026*

| Item | Value |
|---|---|
| Machine | CCS10, all four STACK cabinets plus Instrument Shelf FLO and Instrument Shelf RX, sterilised as one open chamber |
| Model | `Dummy CCS10.step` (Onshape doc `143ebd8d633a9f149274f47c`), air void 5.108 m³ |
| Requirement | ≥ 300 ppm H₂O₂ everywhere, held ≥ 90 min |
| Method | OpenFOAM steady airflow at 15 mm, then an H₂O₂ + water transport solver on that airflow |
| Experiments | 13 in two series: **A1–A8** with the FLO's own fan off, as the test plan assumes, and **B1–B5** with it running at the 97 m³/h the machine really moves. Each is one change from the last |
| Answer | 2 Puroxia units with their blowers opened to 50 m³/h, four 150 mm circulation fans, a 60 mm feed fan into the RX and a stronger one into the imager, and the FLO's own backpack fan left running. Open chamber 470 ppm, every instrument above 300 |
| Today's cycle | one unit, 10 m³/h: the whole machine settles at 183 ppm and stays there |
| Code and data | [`scripts/`](scripts/), [`results/`](results/), [web version with the 3D view](https://yogisetiawan-eng.github.io/Cellmatic-V3-Full-System-VHP-Sim/) |

---

## 1. What has to be achieved

**Every part of the chamber, inside the instruments included, must hold at least 300 ppm of H₂O₂ for at least 90 minutes.** That is roughly 22,500 ppm·min at every point.

| Source | What it says |
|---|---|
| [EPA Reg. No. 58779-4](https://www3.epa.gov/pesticides/chem_search/ppls/058779-00004-20060925.pdf), the Vaprox label | sterilant and sporicide claims at ≥ 250 ppm for 90 min, or ≥ 400 ppm for 30 min |
| [Bionova BT96 certificate](https://www.terragene.com/wp-content/uploads/COA-BT96.05-A50508_.pdf) | 1.3 × 10⁶ *G. stearothermophilus* ATCC 7953, D = 1.47 min at 2 mg/L and 50 °C |
| [Unger-Bimczok 2008](https://doi.org/10.1007/s12247-008-9027-1) (abstract only) | humidity and a thin condensation film speed the kill up |
| [Unger-Bimczok 2011](https://doi.org/10.1007/s12247-011-9097-3) (abstract only) | a gap under ~6 mm or a cavity deeper than ~30 mm needs about 800 ppm and a longer cycle |

300 ppm for 90 min sits above the EPA label with margin, so it is the target used throughout.

**A warning about the indicator.** BT96 is made for STERRAD and V-PRO cycles at 2 mg/L (about 1,500 ppm) and 50 °C — five times the concentration and twice the temperature of this cycle. At 300 ppm and 25 °C the same kill takes on the order of an hour rather than 15 minutes. That mismatch is a likely reason why strips and BIs have disagreed in the CCS10 tests, and an indicator meant for room decontamination would be a better match.

## 2. The machine

The chamber is one connected volume of 5.108 m³. Coordinates are the model's own, in millimetres: **y** runs along the four cabinets, **x** is depth (0 at the corridor centre, negative towards the instrument shelves), **z** is height.

![Named regions](figs/regions.png)

*Fig. 1 — the regions used throughout this journal, and where they sit in the machine.*

| Region | Volume | What it is |
|---|---|---|
| Open chamber | 4,733 L | the STACK corridor, both bays, the plenums — everything not inside an instrument |
| Inside FLO | 270 L | Instrument Shelf FLO, fed through its front inlet and the backpack HEPA opening |
| Inside imager | 37 L | fed through a rear slot, front gaps and a small top opening |
| Inside RX | 10 L | fed through the front slot |
| MW1, MW2 | 1.9 L, 2.2 L | media warmers, each with its own rear fan |
| Incubator Side Chamber | 43 L | the three-shelf pocket beside the FLO partition, cabinet 1 side |
| RX blind slot | 9 L | a 30 mm vertical gap, 600 mm deep, open only at its top |

### The eight ports

All eight are 31 mm through-holes and any of them can be a supply or a return.

| Port | Where | Position (x, y, z) |
|---|---|---|
| `FLO_lo` | FLO bay wall, low | −1001, 716, −321 |
| `FLO_hi` | FLO bay wall, high | −1001, 716, 409 |
| `RX_lo` | RX bay wall, low | −1001, 2519, −321 |
| `RX_hi` | RX bay wall, high | −1001, 2519, 631 |
| `STL_lo` | left end wall, low | 0, −559, −928 |
| `STL_hi` | left end wall, high | 0, −559, 928 |
| `STR_lo` | right end wall, low | 0, 3761, −928 |
| `STR_hi` | right end wall, high | 0, 3761, 928 |

### What the test plan says the machine does today

All STACK, IS RX and IS FLO fans off, the waste storage opening sealed, the FLO still running under negative pressure with its exhaust on the backpack HEPA. Past single-module tests: STACK frame passed, Instrument Shelf FLO failed twice ("inlet and outlet position is blocked by FLO"), Instrument Shelf RX failed and then passed only with extra tubing.

### The FLO's own airflow

The test plan puts the FLO's exhaust at 0.5 sccm, which is 3 × 10⁻⁵ m³/h and would take about a year to change the FLO's 270 L of air once. The machine does not behave that way. Four centrifugal fans inside the FLO draw its air through a HEPA panel and discharge it back into cabinet 2 through a 300 × 300 mm cut-out in the backpack, and air is drawn in again through the window in the FLO's front face. Measured at the four corners of that cut-out, the face velocity averages **0.299 m/s**, which over 0.09 m² is **97 m³/h** — one air change of the FLO every ten seconds, and the same order as one of the circulation fans proposed below.

**This splits the experiments into two series.** Series **A** (A1–A8) was run before the measurement, with the FLO's front window modelled as a blind pocket and no flow through the instrument at all — in effect a "FLO fan off" machine, which is what the test plan describes but not what the hardware does. Series **B** (B1–B5) opens that window and runs the backpack fan at 97 m³/h.

**Series A is kept for one reason only: it is where the Puroxia sizing was settled, and those conclusions are chamber-wide and survive.** Every number it gives for the inside of an instrument is void, and the recommendation comes from series B.

## 3. How the simulation works

1. **Geometry.** The STEP file is voxelised at 15 mm into 1,513,523 air cells (1,513,923 in series B, which opens the FLO's front window). The five instrument shells are hollowed and given their openings.
2. **Airflow.** OpenFOAM `simpleFoam`, steady RANS with k-ω SST, 800 iterations. Each Puroxia is a pair of patches, supply and return. Each added fan is a small cell zone with a fixed velocity.
3. **Vapour.** A transport solver carries H₂O₂ and water on that frozen airflow: wall decomposition as a sink, condensation wherever the mixture passes saturation, and each Puroxia metering liquid against the concentration at its own return port, exactly as the real controller does.
4. **Reported** at 30 minutes of dwell, which is where the pattern has stopped changing.
5. **Fans the machine already has** — the two media-warmer rear fans and, in series B, the FLO's backpack fan — are in the model alongside the ones a proposal adds.

**Five assumptions, stated plainly.** They are the reason to read the comparisons between experiments and not the absolute ppm.

- The wall-loss coefficient is 5 × 10⁻⁴ m/s, assumed, never calibrated against a real cycle. It sets the level of every number here.
- The instrument openings are assumed; the dummy CAD has none. The FLO's front window is the exception: its size and the flow through it come from the measurement above.
- Flow is frozen: the vapour does not change the airflow.
- Buoyancy is not modelled.
- Fans are modelled as a forced velocity in a block of cells, not as blades.

### How to read the figures

Each experiment has three. The **setup** drawing shows the ports (magenta = supply, cyan = return, grey = plugged), each Puroxia as a coloured box with its two hoses, and every added fan as a green square with an arrow for its direction. The **airflow** figure shows air speed on a log scale with white streamlines. The **H₂O₂** figure shows concentration at 30 minutes on the same 0–600 ppm scale in every experiment, with a cyan mark at 300 ppm on the colour bar. Both are cut twice: through the instrument shelves at x = −600 mm, and through the STACK corridor at x = 0. **On the instrument-shelf cut each enclosure is named on the figure** — IS FLO, IMAGER, IS RX, MW1, MW2 and the Incubator Side Chamber — so you can see which block is which.

In every drawing, **green means a fan the proposal adds and blue a fan the machine already has** — the two media-warmer rear fans.

The web version adds a **3D view** of the same data with three ways to look at it: a solid cut-away block with one corner removed, three movable flat cuts, and a "only below 300 ppm" view that hides everything that passes and leaves the failing pockets as solid blobs. Its colours run in six steps, red and orange below 300 ppm and green above.

## 4. The experiments

Every experiment carries one parameter that the earlier revision of this journal did not: **whether the FLO's own backpack fan is running.** It is the largest single airflow in the machine, so it is what separates the two series.

#### Series A — FLO fan off

The machine the test plan describes, and the one this study assumed until the fan was measured. **The instrument-interior columns below are not valid for the real machine**; they are kept because A1–A8 are where the number of Puroxia units, the blower setting and the liquid rate were decided, and those are chamber-wide results that series B confirms.

| # | Case | Change | Open chamber | Inside FLO | Inside imager | Inside RX | Incubator Side Chamber |
|---|---|---|---|---|---|---|---|
| A1 | A | the cycle as it runs now | 183 | *10* | *32* | *0* | 26 |
| A2 | B | feed a bay instead of the corridor | 163 | *15* | *28* | *16* | 12 |
| A3 | F1 | 2 units, 4 circulation fans, more liquid | 532 | *170* | *50* | *146* | 384 |
| A4 | F2 | blowers opened 10 → 50 m³/h | 576 | *236* | *373* | *145* | 470 |
| A5 | F3 | feed fans, blowers back at 10 m³/h | 316 | *319* | *882* | *78* | 326 |
| A6 | F4 | FLO and RX feed fans, 50 m³/h, less liquid | 368 | *306* | *261* | *240* | 293 |
| A7 | F5 | all four feed fans at once | 448 | *369* | *167* | *249* | 302 |
| A8 | F6 | A6 with the liquid raised | 466 | *390* | *328* | *304* | 371 |

#### Series B — FLO fan running, 97 m³/h

The machine as it actually runs. **The recommendation comes from here.**

| # | Case | Change | Open chamber | Inside FLO | Inside imager | Inside RX | Incubator Side Chamber |
|---|---|---|---|---|---|---|---|
| B1 | G2 | A8's hardware, with the FLO's backpack fan running | 471 | 334 | 1 | 300 | 302 |
| B2 | H1 | a 60 mm feed fan on the imager, 24 m³/h | 470 | 317 | 187 | 329 | 312 |
| B3 | **H2** | **the same fan at 48 m³/h** | **470** | **318** | **332** | **364** | **365** |
| B4 | H3 | and a stirring fan inside the FLO, 48 m³/h | 436 | 450 | 309 | 298 | 459 |
| B5 | H4 | the same stirring fan at 19 m³/h | 473 | 436 | 0 | 284 | 436 |

*Table 2 — mean ppm at 30 minutes. Bold is the recommendation. Figures in italics are from a configuration the machine never runs in; read them only as a comparison within series A.*

<!--VIEWER-->

### Series A — with the FLO's own fan off

*These eight ran with no flow through the FLO. Their chamber-wide conclusions hold; their instrument-interior numbers do not.*

### Experiment A1 — the cycle as it runs now

**Setup.** One Puroxia, supply `STL_lo`, return `STR_hi`, blower 10 m³/h, 0.7 mL/min for 3000 s then 0.5 mL/min. No added fans.

| Unit | Supply (IN) | Return (OUT) | Blower |
|---|---|---|---|
| Puroxia 1 | `STL_lo` (0, −559, −928) | `STR_hi` (0, 3761, 928) | 10 m³/h |

![Experiment A1 setup](figs/A_setup.png)
![Experiment A1 airflow](figs/A_flow.png)
![Experiment A1 H2O2](figs/A_ppm.png)

**Result.** The chamber settles at **183 ppm** and stays there: 98% of the open volume is below 300 ppm, and the instruments are essentially untreated — FLO 10 ppm, imager 32, RX 0. Only 1.5 g condenses. The vapour is consumed by 52 m² of internal surface as fast as it arrives, so a longer dwell cannot help: this is a balance point, not a slow fill.

### Experiment A2 — feed a bay instead of the corridor

**Change.** Same single unit, moved to `RX_lo` → `FLO_hi` so that it blows into a bay rather than along the corridor.

![Experiment A2 setup](figs/B_setup.png)
![Experiment A2 airflow](figs/B_flow.png)
![Experiment A2 H2O2](figs/B_ppm.png)

**Result.** Slightly worse overall, 163 ppm. The RX bay rises to 251 ppm but cabinet 1 falls to 93. One unit cannot cover a 4.3 m machine wherever it is pointed, which settles the question of port choice alone.

### Experiment A3 — two units, four circulation fans, more liquid

**Change.** Two Puroxia units at opposite ends, four 150 mm fans added, liquid raised to 1.7 / 1.4 mL/min per unit. Blowers still 10 m³/h.

| Unit | Supply (IN) | Return (OUT) | Blower |
|---|---|---|---|
| Puroxia 1 | `RX_lo` (−1001, 2519, −321) | `STR_hi` (0, 3761, 928) | 10 m³/h |
| Puroxia 2 | `FLO_lo` (−1001, 716, −321) | `STL_hi` (0, −559, 928) | 10 m³/h |

![Experiment A3 setup](figs/F1_setup.png)
![Experiment A3 airflow](figs/F1_flow.png)
![Experiment A3 H2O2](figs/F1_ppm.png)

**Result.** The open chamber jumps to 532 ppm and the Incubator Side Chamber to 384. But the instruments barely move — imager 50 ppm — and **78 g of liquid condenses**, most of it as a film at the two ports. The extra liquid is not reaching the chamber.

### Experiment A4 — open the blowers

**Change.** Nothing added. The two blowers go from 10 to 50 m³/h, same liquid.

![Experiment A4 setup](figs/F2_setup.png)
![Experiment A4 airflow](figs/F2_flow.png)
![Experiment A4 H2O2](figs/F2_ppm.png)

**Result.** The imager goes **50 → 373 ppm** with no fan added anywhere near it, and condensate falls from 78 to 71 g. The carrier air, not the liquid, was the limit: at 10 m³/h the stream leaving a 31 mm port is already past saturation, so the extra liquid condenses at the port instead of travelling. Open chamber 576 ppm — now too rich, which A6 to A8 trade back for less condensation.

### Experiment A5 — feed fans with the blowers left low

**Change.** A 60 mm fan into the imager's rear slot and one into the FLO backpack, blowers deliberately kept at 10 m³/h to separate the two effects.

![Experiment A5 setup](figs/F3_setup.png)
![Experiment A5 airflow](figs/F3_flow.png)
![Experiment A5 H2O2](figs/F3_ppm.png)

**Result.** The imager reaches 882 ppm and the FLO 319, but the open chamber falls to 316 and **130 g condenses** — the worst of any experiment. A feed fan moves vapour from the bay into one box; it does not make more of it. Fans and blower are not interchangeable.

### Experiment A6 — the right blower with the right fans

**Change.** Blowers at 50 m³/h, feed fans into the FLO and the **RX** (not the imager), liquid reduced to 1.0 / 0.8 mL/min.

| Fan | Size | Centre (x, y, z) | Blows | Speed | Flow | Cells |
|---|---|---|---|---|---|---|
| Corridor fan 1 | 150 mm | (0, −340, −840) | +y | 3.0 m/s | 156 m³/h | 512 |
| Corridor fan 2 | 150 mm | (0, 3560, 760) | −y | 3.0 m/s | 156 m³/h | 512 |
| FLO bay fan | 150 mm | (−300, 1510, −270) | −x | 3.0 m/s | 104 m³/h | 352 |
| RX bay fan | 150 mm | (−300, 2460, −190) | −x | 3.0 m/s | 156 m³/h | 512 |
| RX feed fan | 60 mm | (−650, 2260, −122) | +x | 2.5 m/s | 24 m³/h | 36 |
| FLO feed fan | 60 mm | (−965, 1070, 42) | +x | 2.5 m/s | 24 m³/h | 36 |

![Experiment A6 setup](figs/F4_setup.png)
![Experiment A6 airflow](figs/F4_flow.png)
![Experiment A6 H2O2](figs/F4_ppm.png)

**Result.** RX climbs 145 → 240 ppm and condensate drops to 18 g, but the imager falls 373 → 261: the RX fan takes the bay air that used to pass the imager's slot. Everything is close to 300 but little of it clears it. The liquid was cut too far.

### Experiment A7 — all four feed fans at once

**Change.** Imager, RX, FLO and a blind-slot fan, all together, liquid 1.3 / 1.1 mL/min.

![Experiment A7 setup](figs/F5_setup.png)
![Experiment A7 airflow](figs/F5_flow.png)
![Experiment A7 H2O2](figs/F5_ppm.png)

**Result.** The imager collapses to **167 ppm** — worse than with no imager fan at all. Four fans divide one bay's airflow four ways. The blind-slot fan caught no air cell at all (the 30 mm gap is narrower than the fan), so it did nothing. This experiment is the proof that more fans is not better.

### Experiment A8 — everything above 300, with the FLO's fan off

**Change.** A6's hardware exactly, with the liquid raised to 1.35 / 1.15 mL/min per unit.

![Experiment A8 setup](figs/F6_setup.png)
![Experiment A8 airflow](figs/F6_flow.png)
![Experiment A8 H2O2](figs/F6_ppm.png)

**Result.** Every region mean clears 300 ppm.

| Region | Mean | Minimum | Share below 300 ppm |
|---|---|---|---|
| Open chamber | 466 | 77 | 0.2% |
| Corridor, cabinets 1–4 | 444 / 468 / 478 / 477 | 220 | 0% |
| Inside FLO | 390 | 180 | 2.5% |
| Inside imager | 328 | 89 | 19% |
| Inside RX | 304 | 283 | 16% |
| MW1 / MW2 | 455 / 409 | 427 / 382 | 0% |
| Incubator Side Chamber | 371 | 254 | 4.3% |

Condensate 41 g over the chamber's 52 m², and the two Puroxia sensors read 473 and 398 ppm against a 466 ppm chamber — honest, with room below the 1000 ppm cut-out.

**This was the recommendation until the FLO's own airflow was measured, and it is no longer one.** Two parts of it are wrong. The FLO's interior here is a blind pocket fed by a 60 mm fan aimed *into* the backpack, which is against the direction the machine's own fans move air; and the imager's 328 ppm is earned from a bay flow that does not exist once the FLO is drawing 97 m³/h through cabinet 2. Series B redoes it properly.

### Series B — with the FLO's own fan running

*The machine as it is. Everything from here is valid for the real CCS10.*

### Experiment B1 — the FLO's backpack fan in the model

**Change.** The FLO's front window is opened into its interior, the wrongly aimed FLO feed fan is removed, and the backpack discharges 97 m³/h back into cabinet 2 — the machine as it actually runs. Everything else is A8.

![Experiment B1 setup](figs/G2_setup.png)
![Experiment B1 airflow](figs/G2_flow.png)
![Experiment B1 H2O2](figs/G2_ppm.png)

**Result.** The open chamber does not suffer: 471 ppm against 466, and the corridor, both bays and the media warmers all hold. The FLO's interior reaches 334 ppm, which is a real number for the first time rather than an artefact of a sealed pocket.

**The imager collapses to 1 ppm.** Not low — effectively nothing. The air speed inside the imager falls from 23 mm/s in A8 to 8 mm/s: the FLO's 97 m³/h drags the RX bay's air past the imager's opening instead of through it, and the 60 mm RX feed fan cannot compete with it. With no air crossing the box, no peroxide arrives.

### Experiment B2 — a feed fan on the imager

**Change.** B1 plus a 60 mm fan at the imager's rear slot, 24 m³/h, the same size used elsewhere.

![Experiment B2 setup](figs/H1_setup.png)
![Experiment B2 airflow](figs/H1_flow.png)
![Experiment B2 H2O2](figs/H1_ppm.png)

**Result.** The imager goes from 1 to 187 ppm and the RX gains too, 300 to 329. Still well short of 300 inside the imager, so one fan of that size is not enough against the FLO's draw.

This reverses the conclusion of A7. There, a fan on the imager made it worse by stealing bay flow; here the imager has no bay flow left to lose, so the fan can only help.

### Experiment B3 — the same fan at twice the flow

**Change.** The imager feed fan run at 5 m/s instead of 2.5, about 48 m³/h — a 60 mm fan at full speed rather than throttled.

![Experiment B3 setup](figs/H2_setup.png)
![Experiment B3 airflow](figs/H2_flow.png)
![Experiment B3 H2O2](figs/H2_ppm.png)

**Result.** Every region mean clears 300 ppm.

| Region | Mean | Minimum | Share below 300 ppm |
|---|---|---|---|
| Open chamber | 470 | 113 | 0% |
| Corridor, cabinets 1–4 | 470 / 472 / 476 / 476 | 113 | 0% |
| Inside FLO | 318 | 30 | **34%** |
| Inside imager | 332 | 106 | 19% |
| Inside RX | 364 | 349 | 0% |
| MW1 / MW2 | 438 / 397 | 407 / 370 | 0% |
| Incubator Side Chamber | 365 | 213 | 5% |

Condensate 43 g, sensors 474 and 460 ppm against a 470 ppm chamber.

The RX is now comfortable rather than marginal, and the imager is back where A8 claimed it was. The weak point has moved to the FLO: its mean passes, but a third of its interior does not. Air enters the front window at about x = −670 and leaves at the backpack at x = −878, so it crosses one slice of the cabinet and the half nearer the corridor is never swept.

### Experiment B4 — stir the FLO as well

**Change.** B3 plus a 60 mm fan inside the FLO at its corridor-side wall, 48 m³/h, pushing the stagnant half towards the window-to-backpack stream.

![Experiment B4 setup](figs/H3_setup.png)
![Experiment B4 airflow](figs/H3_flow.png)
![Experiment B4 H2O2](figs/H3_ppm.png)

**Result.** The FLO is solved — 450 ppm with nothing below 300 — and the Incubator Side Chamber rises to 459. But the RX falls to 298 with 90% of its volume short, the imager to 309, and the open chamber to 436. Blowing the FLO's air out into cabinet 2 pushes the supply away from the RX bay.

### Experiment B5 — the same fan, gentler

**Change.** The FLO stirring fan at 2 m/s instead of 5, about 19 m³/h, looking for a setting that keeps both.

![Experiment B5 setup](figs/H4_setup.png)
![Experiment B5 airflow](figs/H4_flow.png)
![Experiment B5 H2O2](figs/H4_ppm.png)

**Result.** No such setting. The FLO still comes up (436) and the open chamber recovers (473), but the imager collapses again to 0 and the RX to 284. The imager's feed is the fragile part of this machine: it depends on a thin stream of bay air that any other fan in cabinet 2 or 3 can divert.

## 5. Why it fails today, and what fixed it

1. **One unit cannot overcome the wall loss.** 52 m² of surface consumes peroxide as fast as 0.7 mL/min supplies it, which pins the machine at 183 ppm however long the dwell runs. A1 and A2.
2. **The blower, not the liquid rate, is the ceiling.** At 10 m³/h the vapour leaving a 31 mm port is already supersaturated, so extra liquid condenses at the port. Opening the blower to 50 m³/h lifted the imager from 50 to 373 ppm with no other change. A3 and A4.
3. **Feed fans compete for the same bay air.** The RX fan cost the imager 112 ppm; adding an imager fan on top cost it another 94. A5, A6 and A7, and confirmed with the FLO running in B4 and B5.
4. **The FLO's own fan is the largest single airflow in the machine.** 97 m³/h through cabinet 2 ventilates the FLO but drags the RX bay's air past the imager's opening instead of through it, dropping the imager to 1 ppm. B1.
5. **Which way a fan points matters more than that it is there.** The FLO feed fan of A5 to A8 blew against the instrument's own flow and did nothing useful; one 60 mm fan aimed into the imager's rear slot at full speed is worth 331 ppm inside that box. B1 to B3.

## 6. The recommended setup

### Puroxia

| | Value |
|---|---|
| Units | **2** |
| Puroxia 1 | supply `RX_lo` (−1001, 2519, −321) → return `STR_hi` (0, 3761, 928) |
| Puroxia 2 | supply `FLO_lo` (−1001, 716, −321) → return `STL_hi` (0, −559, 928) |
| Other four ports | plugged |
| Blower, each unit | **50 m³/h** (today about 10) |
| Conditioning | 1.35 mL/min per unit, 3000 s |
| Dwell | 1.15 mL/min per unit, at least 5400 s |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | 25 °C, start at 40% RH |
| Cut-outs | 65% RH, 1000 ppm |

### Fans

| Fan | Size | Centre (x, y, z) | Blows towards | Speed | Delivered |
|---|---|---|---|---|---|
| Corridor fan 1 | 150 mm | (0, −340, −840) | +y, along the corridor | 3.0 m/s | 156 m³/h |
| Corridor fan 2 | 150 mm | (0, 3560, 760) | −y, along the corridor | 3.0 m/s | 156 m³/h |
| FLO bay fan | 150 mm | (−300, 1510, −270) | −x, corridor into the FLO bay | 3.0 m/s | 104 m³/h |
| RX bay fan | 150 mm | (−300, 2460, −190) | −x, corridor into the RX bay | 3.0 m/s | 156 m³/h |
| RX feed fan | 60 mm | (−650, 2260, −122) | +x, into the RX front slot | 2.5 m/s | 24 m³/h |
| **Imager feed fan** | **60 mm** | **(−930, 2280, 298)** | **+x, into the imager's rear slot** | **5.0 m/s** | **48 m³/h** |
| *MW1 rear fan* | *60 mm* | *(−599, 1783, 540)* | *+x, into MW1* | *already in the machine* | *16 m³/h* |
| *MW2 rear fan* | *60 mm* | *(−599, 1970, 540)* | *+x, into MW2* | *already in the machine* | *16 m³/h* |
| *FLO backpack fans* | *4 centrifugal* | *(−878, 1070, 40)* | *−x, out of the HEPA cut-out into cabinet 2* | *0.30 m/s over 300 × 300 mm* | *97 m³/h* |

*Table 3 — the five fans to add, and in italics the three the machine already has. The centre is the middle of the fan's cell zone in model coordinates; "blows towards" is the direction the air leaves it.*

Two changes from the earlier revision of this journal:

- **There is no FLO feed fan.** The one proposed before blew into the backpack, against the direction the FLO's own fans move air. Remove it.
- **There is an imager feed fan, and it must run at full speed.** At half that flow the imager reaches only 187 ppm, and with no fan at all it reaches 1 ppm.

**Leave the FLO's backpack fans running** through the cycle. The test plan says to switch the instrument fans off; for the FLO that is the wrong call, because those fans are the only thing ventilating its interior. Keep the MW1 and MW2 rear fans running too. STACK and RX instrument fans stay off and sealed, as in the present procedure.

## 7. What is still below 300 ppm

| Place | Size | Under B3 | What would fix it |
|---|---|---|---|
| **FLO interior, corridor-side half** | **34% of 270 L** | **mean 318, lowest cells 30 ppm** | **stirring it works (B4: 450 ppm, nothing short) but costs the RX. The way out is to stage it: run the stirring fan for part of the dwell and the RX feed for the rest, so each gets its turn. Not yet simulated — the solver carries vapour on one frozen airflow, so a staged cycle needs two fields in sequence** |
| Imager interior, lower part | 19% of 37 L | mean 332, lowest cells 106 | depends entirely on where the real openings are |
| RX blind slot, y ≈ 1650 | 9 L, 3.7 L short | a 30 mm gap 600 mm deep, open only at its top | a vent or a thin tube; a fan does not fit, and the cavity literature puts a gap this narrow outside reach |
| Incubator Side Chamber, back of the middle shelf | 5% of 43 L | 213–299 ppm | aim corridor fan 1 into the opening, or add a fifth 150 mm fan at y ≈ 350. Not yet simulated |

## 8. What to check on the real machine

1. **Can the Puroxia blower reach 50 m³/h?** The whole recommendation rests on it. If the maximum is lower, a third unit substitutes for the missing carrier air.
2. **Where are the real openings** in the imager and the RX? Every interior number is conditional on the assumed ones. The FLO's front window and backpack cut-out are now measured, so those two are not.
3. **What is inside the FLO.** The model treats its interior as one open volume. If there are partitions or large components in the corridor-side half, the 34% that is short will be worse, not better.
4. **One calibration cycle.** A logged ppm trace from the sealed empty chamber would fix the wall-loss coefficient and turn these numbers from comparisons into predictions.
5. **An indicator matched to the cycle**, rather than BT96.

## 9. Reproducing it

```
JOURNAL.md          this document
index.html          the web version, with the sliceable 3D view (scripts/mkpage.py)
figs/               three figures per experiment, plus the region map
scripts/            voxelisation, meshing, flow setup, transport solver, figures
results/            summary.json and each experiment's history
geometry/, notes/   the air-void surface, the layout figure, the kill-target research
```

`scripts/voxelise15.py` builds the air mask, `scripts/mkbase.py` and `scripts/mkmesh.sh` build the mesh, `scripts/mkflow.py NAME '<json config>'` writes the flow case, `scripts/solve.sh NAME` runs it, and `scripts/vhp_ccs.py case/NAME TIME res/NAME` runs the vapour transport. `scripts/figs.py` redraws the figures, `scripts/export_web.py` the 3D data and `scripts/mkpage.py` the web page. Every experiment's configuration is in `results/summary.json`.
