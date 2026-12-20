# Cellmatic V3 (CCS10) full-system VHP simulation

*Research journal · rev 7 · 20 December 2026*

| Item | Value |
|---|---|
| Machine | CCS10, all four STACK cabinets plus Instrument Shelf FLO and Instrument Shelf RX, sterilised as one open chamber |
| Model | `Dummy CCS10.step` (Onshape doc `143ebd8d633a9f149274f47c`), air void 5.108 m³ |
| Requirement | ≥ 300 ppm H₂O₂ everywhere, held ≥ 90 min |
| Method | OpenFOAM steady airflow at 15 mm, then an H₂O₂ + water transport solver on that airflow |
| Experiments | 37 in four series: **A1–A8** with the FLO's own fan off, as the test plan assumes; **B1–B5** with it running at the 97 m³/h the machine really moves; **C1–C15** with every Puroxia blower capped at the 10 m³/h it delivers today, C10–C15 asking how few units can do the job; and **D1–D9**, which allow new ports to be drilled and ask whether two units can then treat the whole machine. Each is one change from the last |
| Answer | **2 Puroxia units at the 10 m³/h they deliver today, with one new 31 mm return port drilled into the imager and one into the FLO** (experiment D7), 2.5 then 2.1 mL/min each, supplies at the two stack end walls, four 150 mm circulation fans plus a 60 mm feed fan into the RX and one into the imager, the FLO's backpack fan left running, chamber at 27 °C from 20% RH. Open chamber 696 ppm and **12.1 of the machine's 5,109 litres still below 300** — the imager's lowest cell is 417 ppm. Without drilling, the same result needs **4 units on all eight ports** (experiment C5, 8.7 L short) |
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

Twenty-eight runs, each one change from the last. Every one is read the same way: **the problem it started from, the one thing changed, and what happened.**

Two things separate them. **Series A** has the FLO's own backpack fan off, as the test plan assumes — that turned out to be wrong, so A1–A8 are kept only for their chamber-wide results. **Series B** has it running at the 97 m³/h the machine really moves. **Series C** repeats the work with every Puroxia blower capped at the 10 m³/h the units deliver today, instead of the 50 m³/h series B assumes.

![Every experiment at a glance](figs/scorecard.png)

*Fig. 2 — the whole study on one page. Each square is the mean H₂O₂ in one place after 30 minutes; reds and orange fail the 300 ppm requirement and greens pass. "% low" is how much of that volume is still below 300 even when the mean passes — a green square with a "% low" tag is a place that passes on average and fails in a corner. The two boxed columns are the recommendations. Series A's instrument rows are not valid for the real machine; read them only against each other.*

<!--VIEWER-->

### Series A — with the FLO's own fan off

*These eight ran with no flow through the FLO. Their chamber-wide conclusions hold; their instrument-interior numbers do not.*

### Experiment A1 — the cycle as it runs now

**Problem.** Nobody knows what today's cycle actually achieves across the whole machine.

**Change.** Baseline. One Puroxia, `STL_lo` → `STR_hi`, blower 10 m³/h, 0.7 mL/min for 3000 s then 0.5. No added fans.

**Result.** **183 ppm, and it stays there.** 98% of the open chamber is short and the instruments are untreated — FLO 10 ppm, imager 32, RX 0. Only 1.5 g condenses, which is the tell: 52 m² of internal surface consumes the peroxide as fast as it arrives. This is a balance point, not a slow fill, so a longer dwell cannot help.

![Experiment A1 setup](figs/A_setup.png)
![Experiment A1 airflow](figs/A_flow.png)
![Experiment A1 H2O2](figs/A_ppm.png)

### Experiment A2 — point the one unit somewhere else

**Problem.** Perhaps the single unit is simply aimed badly.

**Change.** Move it to `RX_lo` → `FLO_hi`, so it blows into a bay instead of along the corridor.

**Result.** **No.** 163 ppm, slightly worse. The RX bay rises to 251 but cabinet 1 falls to 93. One unit cannot cover a 4.3 m machine wherever it is pointed.

![Experiment A2 setup](figs/B_setup.png)
![Experiment A2 airflow](figs/B_flow.png)
![Experiment A2 H2O2](figs/B_ppm.png)

### Experiment A3 — two units, circulation fans, more liquid

**Problem.** One unit cannot supply the wall loss, and the 4.3 m corridor is one still room.

**Change.** Two units at the two bays, four 150 mm circulation fans, liquid up to 1.7 / 1.4 mL/min each.

**Result.** The open chamber jumps to **532 ppm** — but the instruments barely move (imager 50) and **78 g condenses**. The extra liquid is not reaching the chamber.

![Experiment A3 setup](figs/F1_setup.png)
![Experiment A3 airflow](figs/F1_flow.png)
![Experiment A3 H2O2](figs/F1_ppm.png)

### Experiment A4 — open the blowers

**Problem.** Where did A3's liquid go?

**Change.** Nothing is added. The two blowers go from 10 to 50 m³/h, same liquid.

**Result.** The imager goes **50 → 373 ppm with no fan anywhere near it**, and condensate falls from 78 to 71 g. The carrier air, not the liquid, was the limit — see section 4's price list below. Open chamber 576, now too rich.

![Experiment A4 setup](figs/F2_setup.png)
![Experiment A4 airflow](figs/F2_flow.png)
![Experiment A4 H2O2](figs/F2_ppm.png)

### Experiment A5 — feed fans instead of carrier air

**Problem.** Is a small fan at an instrument's opening a cheaper substitute for a bigger blower?

**Change.** A 60 mm fan into the imager's rear slot and one into the FLO backpack, blowers deliberately kept at 10 m³/h.

**Result.** **No.** The imager reaches 882 ppm but the open chamber falls to 316 and **130 g condenses, the worst of any run.** A feed fan moves vapour from the bay into one box; it does not make more of it.

![Experiment A5 setup](figs/F3_setup.png)
![Experiment A5 airflow](figs/F3_flow.png)
![Experiment A5 H2O2](figs/F3_ppm.png)

### Experiment A6 — the right blower with the right fans

**Problem.** A4 is too rich, A5 too wet.

**Change.** Blowers at 50 m³/h, feed fans into the FLO and the **RX** rather than the imager, liquid cut to 1.0 / 0.8 mL/min.

**Result.** RX climbs 145 → 240 and condensate drops to 18 g, **but the imager falls 373 → 261**: the RX fan takes the bay air that used to pass the imager's slot. Everything sits near 300 and little of it clears. The liquid was cut too far.

![Experiment A6 setup](figs/F4_setup.png)
![Experiment A6 airflow](figs/F4_flow.png)
![Experiment A6 H2O2](figs/F4_ppm.png)

### Experiment A7 — all four feed fans at once

**Problem.** If one feed fan helps one box, should every box have one?

**Change.** Imager, RX, FLO and a blind-slot fan together, liquid 1.3 / 1.1.

**Result.** **The imager collapses to 167 ppm — worse than with no imager fan at all.** Four fans divide one bay's airflow four ways, and the blind-slot fan caught no air cell at all because the 30 mm gap is narrower than the fan. More fans is not better.

![Experiment A7 setup](figs/F5_setup.png)
![Experiment A7 airflow](figs/F5_flow.png)
![Experiment A7 H2O2](figs/F5_ppm.png)

### Experiment A8 — the liquid put back up

**Problem.** A6 had the right hardware and too little liquid.

**Change.** A6 exactly, with the liquid raised to 1.35 / 1.15 mL/min per unit.

**Result.** Every region's mean clears 300 ppm: open chamber 466, FLO 390, imager 328, RX 304, MW1/MW2 455 / 409, Incubator Side Chamber 371. Condensate 41 g; the sensors read 473 and 398 against a 466 ppm chamber, so they are honest and well below the 1000 ppm cut-out. Corners remain short — 19% of the imager, 16% of the RX.

![Experiment A8 setup](figs/F6_setup.png)
![Experiment A8 airflow](figs/F6_flow.png)
![Experiment A8 H2O2](figs/F6_ppm.png)

**This was the recommendation until the FLO's own airflow was measured, and it is no longer one.** Two parts of it are wrong: the FLO's interior here is a blind pocket fed by a 60 mm fan aimed *into* the backpack, against the direction the machine's own fans move air; and the imager's 328 ppm is earned from a bay flow that does not exist once the FLO is drawing 97 m³/h through cabinet 2. Series B redoes it properly.

### Series B — with the FLO's own fan running

*The machine as it is. Everything from here is valid for the real CCS10.*

### Experiment B1 — the FLO's backpack fan in the model

**Problem.** The FLO's four centrifugal fans push 97 m³/h out of a 300 × 300 mm HEPA cut-out into cabinet 2, and none of it was simulated.

**Change.** Open the FLO's front window into its interior, remove the wrongly aimed FLO feed fan, and make the backpack discharge 97 m³/h. Everything else is A8.

**Result.** The open chamber does not suffer — 471 against 466 — and the FLO's interior reaches 334 ppm, a real number for the first time. **But the imager collapses to 1 ppm.** Air speed inside it falls from 23 to 8 mm/s: the FLO's 97 m³/h drags the RX bay's air *past* the imager's opening instead of through it.

![Experiment B1 setup](figs/G2_setup.png)
![Experiment B1 airflow](figs/G2_flow.png)
![Experiment B1 H2O2](figs/G2_ppm.png)

### Experiment B2 — a feed fan on the imager

**Problem.** The imager now has no flow of its own at all.

**Change.** B1 plus a 60 mm fan at the imager's rear slot, 24 m³/h.

**Result.** Imager 1 → 187 ppm, RX 300 → 329. Still short, so one fan at that flow cannot compete with the FLO's draw. **This reverses A7:** there a fan on the imager stole bay flow, here there is no bay flow left to steal, so the fan can only help.

![Experiment B2 setup](figs/H1_setup.png)
![Experiment B2 airflow](figs/H1_flow.png)
![Experiment B2 H2O2](figs/H1_ppm.png)

### Experiment B3 — the same fan at twice the flow

**Problem.** 24 m³/h is not enough.

**Change.** Run that imager fan at 5 m/s instead of 2.5, about 48 m³/h — a 60 mm fan at full speed rather than throttled.

**Result.** **Every region's mean clears 300 ppm**, and this is the 50 m³/h recommendation: open chamber 470, FLO 318, imager 332, RX 364, MW1/MW2 438 / 397, Incubator Side Chamber 365. Condensate 43 g, sensors 472 and 458. The weak point has moved to the FLO, **34% of whose interior is still short**: air enters its front window at x ≈ −670 and leaves at the backpack at x ≈ −878, so it crosses one slice and the corridor-side half is never swept.

![Experiment B3 setup](figs/H2_setup.png)
![Experiment B3 airflow](figs/H2_flow.png)
![Experiment B3 H2O2](figs/H2_ppm.png)

### Experiment B4 — stir the FLO as well

**Problem.** Half the FLO's interior never moves.

**Change.** B3 plus a 60 mm fan inside the FLO at its corridor-side wall, 48 m³/h.

**Result.** **The FLO is solved — 450 ppm, nothing short — and the RX breaks instead:** 298 ppm with 90% of it below 300, the imager 309, the open chamber 436. Blowing the FLO's air out into cabinet 2 pushes the supply away from the RX bay.

![Experiment B4 setup](figs/H3_setup.png)
![Experiment B4 airflow](figs/H3_flow.png)
![Experiment B4 H2O2](figs/H3_ppm.png)

### Experiment B5 — the same fan, gentler

**Problem.** Is there a setting that keeps both?

**Change.** The FLO stirring fan at 2 m/s instead of 5, about 19 m³/h.

**Result.** **No such setting.** The FLO still comes up (436) and the open chamber recovers (473), but the imager collapses again to 0 and the RX to 284. The imager's feed is the fragile part of this machine: it is a thin stream of bay air that any other fan in cabinet 2 or 3 can divert.

![Experiment B5 setup](figs/H4_setup.png)
![Experiment B5 airflow](figs/H4_flow.png)
![Experiment B5 H2O2](figs/H4_ppm.png)

### Series C — with the blowers capped at 10 m³/h

Series B rests on opening each blower to 50 m³/h. If the real maximum is 10, each unit carries a fifth of the air and every result above has to be earned again. These fifteen runs do that, with the FLO's backpack fan running throughout.

**The short answer: the cap costs nothing, provided four units are used instead of two.**

#### First, what one port can carry

A Puroxia does not inject liquid into the chamber. It vaporises the liquid into its own blower stream, and that stream leaves through a 31 mm port. The concentration in that stream is therefore fixed by arithmetic — liquid rate divided by blower flow, on top of whatever the return hose picked up — and it does not depend on the chamber at all. Past saturation, the surplus has to leave the stream as liquid at the port instead of travelling as vapour.

![What one port can carry](figs/pricelist.png)

*Fig. 3 — the port's capacity is proportional to the blower. Warmer and drier air carries more. Saturation itself is 1184 ppm at 25 °C and 1361 at 27 °C. Both recommendations sit above their line, and both pay for it in condensate.*

**Does the simulation agree?** Partly, and the disagreement is worth stating. The transport solver imposes the stream's concentration at the port face and then lets it mix into a 15 mm cell before testing for condensation, so it **under**-states the loss; the arithmetic ignores the chamber air the jet entrains, so it **over**-states it. The truth is between the two.

What the solver does settle is **where** the liquid goes. In C2 — two units at 1.35 mL/min with the blower at 10 m³/h — 49 g of the 92 g injected came out as film, and **87% of that film lies within 200 mm of the height of the two supply ports**, while the chamber's own humidity never passed 53%. The loss is at the port jets, not the room reaching saturation.

**And it is a price, not a wall.** Pushing past the line still raises the chamber, just inefficiently: 0.6 → 1.35 mL/min per unit took the open chamber from 234 to 446 ppm — 1.9 times the vapour for 2.25 times the liquid.

*C1 and C2 ran at 25 °C from 40% RH, to compare directly with series B. C3 to C9 ran at **27 °C from 20% RH** — the most the instruments allow and the driest sensible start, which buys about half as much again in port capacity.*

### Experiment C1 — two units, blower capped

**Problem.** What does series B's hardware do if the blower can only reach 10 m³/h?

**Change.** B3 exactly — same two units, same five fans — with each blower at 10 instead of 50, and a gentle 0.6 / 0.5 mL/min.

**Result.** **The machine falls apart:** 234 ppm open, imager 55, RX 170, FLO 147. Almost nothing condenses (1 g), which is the point — at this rate everything injected travels, and there is simply not enough of it.

![Experiment C1 setup](figs/C1a_setup.png)
![Experiment C1 airflow](figs/C1a_flow.png)
![Experiment C1 H2O2](figs/C1a_ppm.png)

### Experiment C2 — the same two units, more liquid

**Problem.** Can liquid alone make up for the missing air?

**Change.** Nothing but the rate, up to 1.35 / 1.15 mL/min per unit.

**Result.** **Half.** The open chamber nearly doubles to 446 ppm and the RX reaches 329, but the imager stays at 106 and the FLO at 281, and **49 g of the 92 g injected condenses.** Liquid buys bulk concentration; it does not buy a flow field that reaches inside an enclosure.

![Experiment C2 setup](figs/C1b_setup.png)
![Experiment C2 airflow](figs/C1b_flow.png)
![Experiment C2 H2O2](figs/C1b_ppm.png)

### Experiment C3 — four units, at the rate the arithmetic calls safe

**Problem.** Two feed points are not enough, and the port arithmetic says 0.41 mL/min is the most a 10 m³/h port can carry cleanly.

**Change.** All eight ports in use — `RX_lo`→`STR_hi`, `FLO_lo`→`STL_hi`, `STL_lo`→`RX_hi`, `STR_lo`→`FLO_hi` — four units, 27 °C from 20% RH, 0.41 mL/min each.

**Result.** The imager jumps to 553 and the FLO to 328 from four feed points alone, **but the chamber only reaches 267** and 31 g still condenses, which is the first sign that the arithmetic over-states the port limit. **The RX collapses to 123:** unit 3's return `RX_hi` sits inside the RX bay and extracts the vapour as fast as the feed fan delivers it.

![Experiment C3 setup](figs/C2a_setup.png)
![Experiment C3 airflow](figs/C2a_flow.png)
![Experiment C3 H2O2](figs/C2a_ppm.png)

### Experiment C4 — four units, liquid doubled

**Problem.** The four-unit flow field is right; the rate is too low.

**Change.** The same four units at 0.80 / 0.70 mL/min.

**Result.** Everything comes up — open 503, FLO 614, imager 685, Incubator Side Chamber 518 — **except the two places the RX bay feeds**: RX 232 with 99.7% short, MW1 291 with 58% short. FLO and imager are already far better than B3's, so the cap is clearly survivable.

![Experiment C4 setup](figs/C2c_setup.png)
![Experiment C4 airflow](figs/C2c_flow.png)
![Experiment C4 H2O2](figs/C2c_ppm.png)

### Experiment C5 — four units at the full liquid rate

**Problem.** The RX bay is 70 ppm short of the requirement; everything else has headroom.

**Change.** The same four units at 1.35 / 1.15 mL/min — 5.4 mL/min of solution into the machine against series B's 2.7, though each unit is still well inside its own 3.8 mL/min maximum.

**Result — the series C recommendation.** Open chamber **751 ppm**, FLO 857, imager 846, RX 346, MW2 733, Incubator Side Chamber 773, corridor 749–759, **every one of them with nothing below 300.** The single gap is **MW1: 435 ppm with 9% of its interior short** (tenth percentile 305, lowest cells 196). Sensors hold at 693–765 ppm and 28–31% RH, nowhere near either cut-out. The price is 117 g of the 183 g injected condensing over the half hour.

![Experiment C5 setup](figs/C2b_setup.png)
![Experiment C5 airflow](figs/C2b_flow.png)
![Experiment C5 H2O2](figs/C2b_ppm.png)

### Experiment C6 — the RX feed fan at full speed

**Problem.** C4's RX bay is starved. B2 → B3 fixed the imager by doubling its feed fan; try the same on the RX.

**Change.** C4's rate, RX feed fan from 2.5 to 5.0 m/s, 24 → 48 m³/h.

**Result.** **It fixes the RX and costs the imager.** RX 232 → 388 with nothing short, MW1 291 → 363; imager 685 → 502 with 15.5% short. The two feed fans draw on the same bay air, exactly as in series A. Even so, this beats B3 on the imager — 502 against 332.

![Experiment C6 setup](figs/C4a_setup.png)
![Experiment C6 airflow](figs/C4a_flow.png)
![Experiment C6 H2O2](figs/C4a_ppm.png)

### Experiment C7 — a bigger imager fan

**Problem.** If the two feed fans are competing, give the imager a stronger one.

**Change.** C6, with the imager fan enlarged from 60 mm at 5 m/s to 80 mm at 3 m/s — about a quarter more air at a speed an 80 mm fan can really deliver.

**Result.** **The best open chamber of the whole study, 560 ppm, and the imager empties completely: 3 ppm.** The wider fan no longer blows *into* the rear slot; it blows across it and seals it. The FLO falls to 353 with 15% short and the Incubator Side Chamber to 371 with 17% short. Not the fix — and the reason the recommendation specifies 60 mm.

![Experiment C7 setup](figs/C5a_setup.png)
![Experiment C7 airflow](figs/C5a_flow.png)
![Experiment C7 H2O2](figs/C5a_ppm.png)

### Experiment C8 — three units instead of four

**Problem.** C3 showed that a return port inside a bay robs that bay. What if nothing returns from a bay at all?

**Change.** Drop unit 4 and move unit 3 to `STL_lo`→`STR_lo`, so `RX_hi` and `FLO_hi` are plugged. RX feed fan back at 2.5 m/s, 0.80 / 0.70 mL/min.

**Result.** **Plugging the bay returns does lift the RX — 232 → 307, only 1.8% short — but three units cannot supply the rest:** imager 148, Incubator Side Chamber 242 with 88% short, FLO 296. Four units are needed, and extracting from the bays is a price worth paying for the fourth.

![Experiment C8 setup](figs/C6a_setup.png)
![Experiment C8 airflow](figs/C6a_flow.png)
![Experiment C8 H2O2](figs/C6a_ppm.png)

### Experiment C9 — the recommendation with the RX fan at full speed

**Problem.** C5 leaves 9% of MW1 short, and C6 showed the RX fan can fix that bay.

**Change.** C5's liquid rate on C6's airflow — four units at 1.35 / 1.15 with the RX feed fan at 5.0 m/s.

**Result.** **MW1's gap closes completely** (548 ppm, nothing short) and the RX reaches 594 — **but the imager's gap opens instead**, 656 ppm with 9.3% short and the lowest cells at 66. C5 and C9 trade one 9% gap for the other, which is the clearest statement of the feed-fan competition anywhere in this study. C5 wins because MW1 is a 1.9 L heated box with its own rear fan whose worst cells are 196 ppm, while C9's imager reaches down to 66.

![Experiment C9 setup](figs/C7a_setup.png)
![Experiment C9 airflow](figs/C7a_flow.png)
![Experiment C9 H2O2](figs/C7a_ppm.png)

A fan speed between the two, or a staged cycle that runs the RX feed hard for part of the dwell and gently for the rest, should close both. Neither is simulated yet.

### How few Puroxia units does it take?

Four units treat the machine, but four units is four bottles, four blowers and four pairs of hoses. The next six runs ask the opposite question: **what is the fewest units that still reach 300 ppm everywhere?** Every one of them keeps C5's hardware — the four circulation fans, the RX feed fan, the imager feed fan, the FLO backpack at its real 97 m³/h — at 27 °C from 20% RH with every blower capped at 10 m³/h. Only the number of units, their ports and their liquid rate change.

The single number to compare them on is **how many litres of the machine's 5,109 L of air are still below 300 ppm after 30 minutes.**

| | units | mL/min each | total liquid | litres still short | where |
|---|---|---|---|---|---|
| **C5 (recommended)** | **4** | 1.35 | 5.4 | **8.7 L** | 8.5 L of it the blind slot |
| C12 (best two-unit) | 2 | 2.5 | 5.0 | 34.9 L | imager 11, FLO 8, open 16 |
| C15 | 2 | 2.5 | 5.0 | 50.3 L | imager 36 |
| C11 | 2 | 1.9 | 3.8 | 52.7 L | imager 17, FLO 11, open 25 |
| C14 | 1 | 3.8 | 3.8 | 54.2 L | imager 35 |
| C10 | 2 | 1.9 | 3.8 | 66.4 L | imager 37, FLO 12 |
| C13 | 1 | 3.8 | 3.8 | 195.2 L | FLO 179 |

C12 and C5 inject almost the same liquid — 5.0 against 5.4 mL/min — and C5 leaves **four times less air short**. That is the whole answer in one line: it is the number of feed points, not the number of millilitres, that treats the machine.

### Experiment C10 — two units, more liquid than the ports can carry

**Problem.** If four units is the answer, how far short does two actually fall when it is given as much liquid as it can take?

**Change.** Series B's port layout — `RX_lo`→`STR_hi` and `FLO_lo`→`STL_hi` — two units at 1.9 / 1.6 mL/min, the most a 250 mL bottle sustains over a 30-minute dwell.

**Result.** **66 L short, and 37 L of it is the imager** (143 ppm mean, 99% of it below 300). The open chamber is comfortable at 598 ppm and the RX at 442, so the shortfall is not a lack of peroxide — it is that two supply jets only make two circulation loops, and the imager's rear slot is not on either of them.

![Experiment C10 setup](figs/C10a_setup.png)
![Experiment C10 airflow](figs/C10a_flow.png)
![Experiment C10 H2O2](figs/C10a_ppm.png)

### Experiment C11 — the same two units, pointed through the bays

**Problem.** Can two units be *placed* better rather than fed harder?

**Change.** Same two units and the same rate, but the supply ports moved to the two stack end walls and the returns moved into the bays — `STL_lo`→`RX_hi` and `STR_lo`→`FLO_hi`. Each unit now pushes along the corridor and pulls its return out through a bay, so the bay air has to move.

**Result.** **52.7 L short, down from 66.** The imager more than doubles, 143 → 282 ppm, purely from where the ports are. The Incubator Side Chamber goes the other way (400 → 338, 29% short) because the corridor draught now runs away from cabinet 1.

![Experiment C11 setup](figs/C11a_setup.png)
![Experiment C11 airflow](figs/C11a_flow.png)
![Experiment C11 H2O2](figs/C11a_ppm.png)

### Experiment C12 — the best two-unit setup

**Problem.** C11's layout is right. How far does more liquid take it?

**Change.** C11 with each unit at 2.5 / 2.1 mL/min — well past what a 10 m³/h port carries cleanly, and accepted as a price.

**Result.** **34.9 L short — the best anything with fewer than four units achieved.** Open chamber 704 ppm, FLO 499, RX 390, MW1 655, imager 334. But the imager's mean hides a 29% tail below 300 and cells as low as 17 ppm, the Incubator Side Chamber is 14% short, and **98 g of the 135 g injected condenses.** Two units is a real option; it is not a clean pass.

![Experiment C12 setup](figs/C12a_setup.png)
![Experiment C12 airflow](figs/C12a_flow.png)
![Experiment C12 H2O2](figs/C12a_ppm.png)

### Experiment C13 — one unit, everything it has

**Problem.** Is a single Puroxia worth testing at all?

**Change.** One unit, `STL_lo`→`RX_hi`, at 3.8 / 3.2 mL/min — the machine's maximum injection rate.

**Result.** **195 L short, and 179 L of it is the FLO alone** (283 ppm mean, 66% below 300). Everything the single loop touches is fine — imager 471, RX 407, Incubator Side Chamber 490, corridor 629–673 — and the one instrument that loop does not pass through gets nothing. One feed point treats one path.

![Experiment C13 setup](figs/C13a_setup.png)
![Experiment C13 airflow](figs/C13a_flow.png)
![Experiment C13 H2O2](figs/C13a_ppm.png)

### Experiment C14 — one unit, with the FLO stirred

**Problem.** If the FLO is the only thing C13 misses, can a fan fix it instead of a second unit?

**Change.** C13 plus a 60 mm fan inside the FLO at its corridor-side wall, blowing out into the corridor at 5 m/s.

**Result.** **The FLO clears completely** — 283 → 518 ppm, nothing below 300 — **and the imager breaks instead**, 471 → 214 ppm with 93% of it short. Total 54 L. This is the same trade as B4 and B5: any extra fan in cabinets 2 or 3 steals the air the imager's rear slot depends on. **One unit cannot hold both the FLO and the imager at once, with or without a fan.**

![Experiment C14 setup](figs/C14a_setup.png)
![Experiment C14 airflow](figs/C14a_flow.png)
![Experiment C14 H2O2](figs/C14a_ppm.png)

### Experiment C15 — a second unit dedicated to the FLO

**Problem.** C13's gap is the FLO and nothing else. Give it a unit of its own.

**Change.** Two units: one corridor loop, `STL_lo`→`RX_hi`, and one that both supplies and returns at the FLO, `FLO_lo`→`FLO_hi`, each at 2.5 / 2.1 mL/min.

**Result.** **The FLO is nearly solved — 485 ppm, 1% short, 3.7 L — and the imager collapses to 86 ppm**, 36 L short, total 50 L. A unit that supplies and returns in the same bay recirculates that bay and adds nothing to the corridor the imager breathes from. The open chamber is the best of any two-unit run at 724 ppm, which makes the point sharply: a high chamber average is not a pass.

![Experiment C15 setup](figs/C15a_setup.png)
![Experiment C15 airflow](figs/C15a_flow.png)
![Experiment C15 H2O2](figs/C15a_ppm.png)

## 5. Series D — what new ports buy

Every experiment so far used the eight ports the machine already has. This series allows **new 31 mm holes anywhere**, and asks the hardest version of the question: **can two Puroxia units treat the whole machine, with the blowers still capped at 10 m³/h, and without condensation?**

**The second half of that question has an answer before any simulation runs.** A unit's blower stream saturates at about **0.46 mL/min at 27 °C** from a 20% return — see Fig. 3 — so two units that condense nothing deliver 0.9 mL/min between them. Against 52 m² of wall that is not enough peroxide to hold 300 ppm anywhere, and no port position changes it. D4 below measures exactly that. So the useful question becomes **where to put the ports so that two units cover the machine**, with the film as small as the coverage allows.

Nine runs, all two units, 10 m³/h each, 27 °C from 20% RH, with C5's circulation fans and the FLO backpack running.

| | what is new | litres still below 300 | film |
|---|---|---|---|
| **D7 (recommended for two units)** | **returns drilled into the imager and the FLO themselves** | **12.1 L** | 96 g |
| D9 | D7 at 1.8 mL/min | 24.1 L | 49 g |
| C12 (best existing-port two-unit) | — | 34.9 L | 98 g |
| D3 | new ports as extraction, just outside the enclosures | 52.6 L | 100 g |
| D8 | D7 at 1.35 mL/min | 63.8 L | 22 g |
| D6 | D3 without the imager feed fan | 69.2 L | 98 g |
| D1 | new ports as supplies, aimed at the enclosures | 81.0 L | 112 g |
| D2 | D1 without the feed fans | 84.2 L | 111 g |
| D5 | D3 at 1.35 mL/min | 278.8 L | 7 g |
| D4 | the no-condensation rate, 0.45 mL/min | 5,048 L | 0.7 g |

### Experiment D1 — point a new supply port at each problem

**Problem.** The imager and the FLO are the two enclosures that fail. Put a port where it can blow straight into each.

**Change.** Two new 31 mm holes in the bay outer wall: one at (−1001, 2280, 298), 70 mm behind the imager's rear slot, and one at (−1001, 1170, −80), facing the FLO's window. Both are supplies; the returns stay at the stack end walls. All five fans kept, 2.5 / 2.1 mL/min.

**Result.** **Worse, not better: 81 L short.** The imager falls from 334 ppm (C12) to **74**, with 100% of it below 300. The port jet and the imager feed fan are 100 mm apart and push against each other; between them they deflect the bay flow past the slot instead of into it.

![Experiment D1 setup](figs/D1a_setup.png)
![Experiment D1 airflow](figs/D1a_flow.png)
![Experiment D1 H2O2](figs/D1a_ppm.png)

### Experiment D2 — do the ports replace the feed fans?

**Problem.** If a port blows into the bay, perhaps the 60 mm fans are redundant.

**Change.** D1 with the imager and RX feed fans removed.

**Result.** **No: 84 L short.** Imager 29 ppm, RX 99. A port delivers peroxide *to* a bay at 10 m³/h; a fan drives it *through* an enclosure. They are not substitutes.

![Experiment D2 setup](figs/D2a_setup.png)
![Experiment D2 airflow](figs/D2a_flow.png)
![Experiment D2 H2O2](figs/D2a_ppm.png)

### Experiment D3 — turn the new ports around

**Problem.** A supply jet competes with the bay's airflow. Extraction cannot: whatever leaves through the port has to be replaced by air drawn past the same place.

**Change.** The same two new holes, now both **returns**; supplies move to the two stack end walls, low.

**Result.** **A large step: 52.6 L short.** Open chamber 718 ppm, RX 434, Incubator Side Chamber 513, FLO 405. The imager improves to 266 but 61% of it is still short, because the extraction point is 70 mm *outside* the enclosure and most of the replacement air comes from the open bay rather than through the slot.

![Experiment D3 setup](figs/D3a_setup.png)
![Experiment D3 airflow](figs/D3a_flow.png)
![Experiment D3 H2O2](figs/D3a_ppm.png)

### Experiment D4 — the no-condensation cycle, measured

**Problem.** The arithmetic says two clean units cannot reach 300 ppm. Confirm it.

**Change.** The best existing-port layout (C12) at **0.45 mL/min per unit** — just under the port's saturation rate — for the full 30 minutes.

**Result.** **The machine settles at 180 ppm and stays there. 5,048 of 5,109 litres below 300, with 0.7 g of film.** Nothing is wet and nothing is sterilised. Every per-region number fails: FLO 125, imager 89, RX 97, MW1 165. **"300 ppm everywhere" and "no condensation" cannot both be had with two units at 10 m³/h** — not at any port position, because the limit is the blower, not the layout.

![Experiment D4 setup](figs/D4a_setup.png)
![Experiment D4 airflow](figs/D4a_flow.png)
![Experiment D4 H2O2](figs/D4a_ppm.png)

### Experiment D5 — half liquid on the extraction layout

**Problem.** How much of D3's 100 g of film is avoidable?

**Change.** D3 at 1.35 / 1.15 mL/min.

**Result.** **The film almost vanishes — 7 g — and the coverage collapses: 279 L short**, 199 L of it the FLO. Halving the liquid halves the chamber.

![Experiment D5 setup](figs/D5a_setup.png)
![Experiment D5 airflow](figs/D5a_flow.png)
![Experiment D5 H2O2](figs/D5a_ppm.png)

### Experiment D6 — does the imager fan still earn its place?

**Problem.** With extraction behind the imager, the 60 mm feed fan blows the opposite way. Perhaps it is now harmful.

**Change.** D3 with the imager feed fan removed.

**Result.** **It earns its place: 69 L short, worse than D3's 53.** The FLO gains (405 → 502) and the imager loses almost everything (266 → 96). Extraction outside the box and a fan into the box are both weak; together they are better than either alone.

![Experiment D6 setup](figs/D6a_setup.png)
![Experiment D6 airflow](figs/D6a_flow.png)
![Experiment D6 H2O2](figs/D6a_ppm.png)

### Experiment D7 — put the port *inside* the enclosure

**Problem.** D3 showed extraction is the right idea and that 70 mm outside the box is too far away. Take it the rest of the way.

**Change.** Each unit's **return port is drilled through the enclosure's own back panel**: a 120 mm stub from the cabinet skin into the imager at (−881, 2314, 344), and a 90 mm stub into the FLO at (−911, 994, 44). Supplies stay low at the two stack end walls. All five fans, 2.5 / 2.1 mL/min.

**Result.** **12.1 litres short — two units doing what previously took four.** The unit's entire 10 m³/h now has to leave through the enclosure, so the same 10 m³/h is pulled in through the imager's rear slot and the FLO's window.

| | mean | lowest cell | below 300 |
|---|---|---|---|
| Imager | **532** | 417 | none |
| IS RX | 401 | 383 | none |
| IS FLO | 507 | 98 | 2.4% |
| MW1 / MW2 | 674 / 584 | 641 / 552 | none |
| Incubator Side Chamber | 502 | 55 | 4.3% |
| Open chamber | 696 | 35 | 0.1% |

The imager — the enclosure that has fought every configuration in this study — becomes the cleanest region in the machine. What remains is 6.4 L inside the FLO and 5.6 L of open chamber. The cost is 96 g of film and two holes that have to be drilled through an instrument, not just through the cabinet.

![Experiment D7 setup](figs/D7a_setup.png)
![Experiment D7 airflow](figs/D7a_flow.png)
![Experiment D7 H2O2](figs/D7a_ppm.png)

### Experiment D8 — D7 at the usual rate

**Problem.** 96 g is a lot of film to aerate off. How much of it is the liquid rate rather than the layout?

**Change.** D7's hardware at 1.35 / 1.15 mL/min, the rate series B and C used.

**Result.** **22 g of film, and 64 L short.** The RX falls to 265 ppm with 99.8% of it below 300, the FLO to 336 and the Incubator Side Chamber to 334. A quarter of the film for five times the shortfall.

![Experiment D8 setup](figs/D8a_setup.png)
![Experiment D8 airflow](figs/D8a_flow.png)
![Experiment D8 H2O2](figs/D8a_ppm.png)

### Experiment D9 — the compromise rate

**Problem.** D7 covers the machine and is wet; D8 is dry and does not cover it. Is there a sensible middle?

**Change.** D7's hardware at 1.8 / 1.55 mL/min.

**Result.** **49 g of film, 24.1 L short.** Imager 433 with nothing below 300, RX 325, MW1 548, open chamber 569; what fails is 4.7% of the FLO and 9% of the Incubator Side Chamber. **Take D9 if aeration time is the binding constraint and D7 if coverage is** — there is no setting that is both.

![Experiment D9 setup](figs/D9a_setup.png)
![Experiment D9 airflow](figs/D9a_flow.png)
![Experiment D9 H2O2](figs/D9a_ppm.png)

## 6. Why it fails today, and what fixed it

1. **One unit cannot overcome the wall loss.** 52 m² of surface consumes peroxide as fast as 0.7 mL/min supplies it, which pins the machine at 183 ppm however long the dwell runs. A1 and A2.
2. **The blower, not the liquid rate, is the ceiling.** At 10 m³/h the vapour leaving a 31 mm port is already supersaturated, so extra liquid condenses at the port. Opening the blower to 50 m³/h lifted the imager from 50 to 373 ppm with no other change. A3 and A4.
3. **Feed fans compete for the same bay air.** The RX fan cost the imager 112 ppm; adding an imager fan on top cost it another 94. A5, A6 and A7, and confirmed with the FLO running in B4 and B5.
4. **The FLO's own fan is the largest single airflow in the machine.** 97 m³/h through cabinet 2 ventilates the FLO but drags the RX bay's air past the imager's opening instead of through it, dropping the imager to 1 ppm. B1.
5. **Which way a fan points matters more than that it is there.** The FLO feed fan of A5 to A8 blew against the instrument's own flow and did nothing useful; one 60 mm fan aimed into the imager's rear slot at full speed is worth 331 ppm inside that box. B1 to B3.
6. **A small blower is made up for by more units, not more liquid.** Four units at 10 m³/h treat the machine better than two at 50, because four feed points make a better flow field than two. Liquid rate alone cannot do it: two units at 10 m³/h reach 446 ppm in the open chamber and still leave the imager at 106. C1 to C5.
7. **The blower sets what a port can carry before it condenses.** The saturated liquid rate is proportional to the blower flow — about 0.27 mL/min per unit at 10 m³/h and 1.33 at 50, at 27 °C. Past it, the surplus leaves as film at the port: C5 condensed 117 g of the 183 g injected, and in C2 87% of the film lay within 200 mm of the supply-port height while the chamber stayed at 53% RH. It is a price rather than a wall, and worth paying, but it is the reason a 10 m³/h cycle is wet. C2 to C5.
8. **Feed points, not millilitres.** Two units at 2.5 mL/min and four at 1.35 inject almost the same liquid — 5.0 against 5.4 mL/min — and the four-unit cycle leaves four times less air below 300 ppm (8.7 L against 34.9 L). One unit cannot cover both the FLO and the imager at any rate, with a stirring fan (C14) or with a second unit dedicated to the FLO (C15). C10 to C15.
9. **Extract from inside an enclosure and it ventilates itself.** A supply port aimed at the imager made it worse (74 ppm); the same port used as a return 70 mm outside it reached 266; drilled through the imager's own back panel it reached 532 ppm with its lowest cell at 417, because the unit's whole 10 m³/h then has to enter through the rear slot. D1, D3 and D7.
10. **No port position buys a dry cycle.** Two units that condense nothing deliver 0.9 mL/min between them and the machine settles at 180 ppm. The film is the price of the 10 m³/h blower, not of where the holes are. D4, D5, D8 and D9.

## 7. The recommended setup

**The recommendation is D7: two Puroxia units, and one new port drilled into each of the two enclosures that fail.** Drilling the instruments was confirmed acceptable on 20 December 2026, which settles the choice — two units and two holes treat the machine as well as four units do, with half the hardware to fit and half the liquid to aerate off.

All four setups below use the same five added fans. They differ in how many units there are and where the ports go.

| Setup | Units | New holes | Litres still below 300 ppm |
|---|---|---|---|
| **D7 — recommended** | **2** | **2, into the imager and the FLO** | **12.1 L** |
| C5 — if no hole may be drilled | 4 | none | 8.7 L |
| C12 — two units, no holes | 2 | none | 34.9 L |
| B3 — only if the blower reaches 50 m³/h | 2 | none | 113 L |

### D7 — the recommendation

Each unit's **return port is drilled into the enclosure it has to treat**, so the unit's whole 10 m³/h has to leave through that enclosure, and the same 10 m³/h is drawn in through the imager's rear slot and the FLO's window. Nothing else in this study ventilates a closed instrument that reliably.

| | Value |
|---|---|
| Units | **2** |
| Puroxia 1 | supply `STL_lo` (0, −559, −928) → return **`IMG_in`**, a new 31 mm port through the imager's back panel at (−881, 2314, 344), reached by a 120 mm stub from the cabinet skin |
| Puroxia 2 | supply `STR_lo` (0, 3761, −928) → return **`FLO_in`**, a new 31 mm port through the FLO's rear wall at (−911, 994, 44), a 90 mm stub |
| Existing ports | all eight plugged |
| Blower, each unit | 10 m³/h, as delivered |
| Conditioning | **2.5 mL/min per unit**, 3000 s |
| Dwell | **2.1 mL/min per unit**, at least 5400 s |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | **27 °C, start at 20% RH** |
| Fans | the same five as C5. Both feed fans stay — D6 shows the imager fan still earns its place even with the extraction behind it |
| Cut-outs | 65% RH, 1000 ppm; the sensors settle at 519–528 ppm and 43% RH, so neither trips |

Result at 30 minutes: **12.1 of the machine's 5,109 litres are still below 300 ppm.**

| | mean | lowest cell | below 300 |
|---|---|---|---|
| Imager | **532** | 417 | none |
| IS RX | 401 | 383 | none |
| IS FLO | 507 | 98 | 2.4% |
| MW1 / MW2 | 674 / 584 | 641 / 552 | none |
| Incubator Side Chamber | 502 | 55 | 4.3% |
| Open chamber | 696 | 35 | 0.1% |

**Two things decide whether it works on the real machine.**

**Seal the imager stub to the enclosure's back panel.** The 120 mm run from the cabinet skin to the imager's panel has to be a sealed tube, not an open hole at each end. If it leaks into the bay, the unit extracts bay air instead of imager air and the arrangement becomes D3 — 266 ppm inside the imager and 53 L short, four times worse. The same applies to the FLO's 90 mm stub, although it is shorter and easier to seal.

**Choose the liquid rate against aeration time.** The rate does not change the flow field; it moves the machine along one line between coverage and film.

| Rate per unit | Litres still short | Film after 30 min | Use it when |
|---|---|---|---|
| **2.5 / 2.1 mL/min (D7)** | **12.1 L** | 96 g | coverage matters most — this is the recommendation |
| 1.8 / 1.55 mL/min (D9) | 24.1 L | 49 g | aeration time is the binding constraint; everything still passes except 4.7% of the FLO and 9% of the Incubator Side Chamber |
| 1.35 / 1.15 mL/min (D8) | 63.8 L | 22 g | too dry — the IS RX drops to 265 ppm and fails almost entirely |

There is no setting that is both dry and complete: two units that condense nothing at all would inject 0.9 mL/min between them and hold the machine at 180 ppm (D4). The film is the price of the 10 m³/h blower, not of where the holes are.

### The four-unit alternative, with no drilling — experiment C5

| | Value |
|---|---|
| Units | **4** |
| Puroxia 1 | supply `RX_lo` (−1001, 2519, −321) → return `STR_hi` (0, 3761, 928) |
| Puroxia 2 | supply `FLO_lo` (−1001, 716, −321) → return `STL_hi` (0, −559, 928) |
| Puroxia 3 | supply `STL_lo` (0, −559, −928) → return `RX_hi` (−1001, 2519, 631) |
| Puroxia 4 | supply `STR_lo` (0, 3761, −928) → return `FLO_hi` (−1001, 716, 409) |
| Ports plugged | none — all eight are in use |
| Blower, each unit | **10 m³/h**, as delivered |
| Conditioning | 1.35 mL/min per unit, 3000 s |
| Dwell | 1.15 mL/min per unit, at least 5400 s |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | **27 °C, start at 20% RH** |
| Cut-outs | 65% RH, 1000 ppm (neither comes close: sensors settle at 693–765 ppm and 30% RH) |

Result: **8.7 of the machine's 5,109 litres of air are still below 300 ppm** — 8.5 L of that is one sealed slot, and the rest is a corner of MW1. The costs are two extra units, a drier and slightly warmer start, and a wet cycle — about 117 g of film per half hour of injection, so aeration will take longer than it does today. Run `RX_hi` and `FLO_hi` as **returns**, not supplies: feeding those two high bay pockets instead (case C3, abandoned) put the chamber at 125 ppm and 40 g on the walls within five minutes, because a supply port has to discharge somewhere the air is already moving.

### Two units with no drilling — experiment C12

If neither a third and fourth unit nor a drilled hole is possible: supply `STL_lo` → return `RX_hi` and supply `STR_lo` → return `FLO_hi`, four ports plugged, the same five fans, 2.5 / 2.1 mL/min per unit. **34.9 litres stay below 300 ppm** — about a quarter of the imager's interior, an eighth of the Incubator Side Chamber and 16 L of open chamber — with 98 g of film. Expect the imager and the side chamber to need indicator strips rather than trust.

### If the blower can reach 50 m³/h — experiment B3

| | Value |
|---|---|
| Units | **2** |
| Puroxia 1 | supply `RX_lo` (−1001, 2519, −321) → return `STR_hi` (0, 3761, 928) |
| Puroxia 2 | supply `FLO_lo` (−1001, 716, −321) → return `STL_hi` (0, −559, 928) |
| Other four ports | plugged |
| Blower, each unit | **50 m³/h** |
| Conditioning | 1.35 mL/min per unit, 3000 s |
| Dwell | 1.15 mL/min per unit, at least 5400 s |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | 25 °C, start at 40% RH |
| Cut-outs | 65% RH, 1000 ppm |

Result: **113 litres still below 300 ppm**, 91 of them inside the FLO and 7 inside the imager. Simpler and drier than C5, but it treats much less of the machine.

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

*The five fans to add, and in italics the three the machine already has. The centre is the middle of the fan's cell zone in model coordinates; "blows towards" is the direction the air leaves it.*

Three things about the fans, each learned the hard way:

- **There is no FLO feed fan.** The one proposed in an earlier revision blew into the backpack, against the direction the FLO's own fans move air. Remove it.
- **There is an imager feed fan, and it must run at full speed, and it must be 60 mm.** At half the flow the imager reaches only 187 ppm; with no fan at all, 1 ppm; and with an 80 mm fan in its place (C7) the jet covers the rear slot instead of entering it and the imager drops to 3 ppm.
- **The RX feed fan stays at 2.5 m/s.** Raising it to 5.0 lifts the RX and MW1 but starves the imager, and lowering the imager fan does the reverse. The two draw on the same bay air.

**Leave the FLO's backpack fans running** through the cycle. The test plan says to switch the instrument fans off; for the FLO that is the wrong call, because those fans are the only thing ventilating its interior. Keep the MW1 and MW2 rear fans running too. STACK and RX instrument fans stay off and sealed, as in the present procedure.

## 8. What is still below 300 ppm

The machine holds **5,109 litres** of air. The clearest way to compare the setups is to ask how much of it is still short after 30 minutes:

| Setup | Air still below 300 ppm | Where it is |
|---|---|---|
| Today, one unit (A1) | 5,029 L — **98.4%** | everywhere |
| B3, 2 units at 50 m³/h | 113 L — 2.2% | 91 L inside the FLO, 7 L inside the imager, 14 L in the open chamber |
| C5, 4 units at 10 m³/h | 8.7 L — 0.17% | 8.5 L is one blind slot; 0.2 L is inside MW1 |
| **D7 — recommended, 2 units with ports into the enclosures** | **12.1 L — 0.24%** | **6.4 L inside the FLO, 5.6 L of open chamber** |
| C12, 2 units, existing ports | 34.9 L — 0.68% | imager 11 L, FLO 8 L, open 16 L |

**Under D7 the remainder is 6.4 L inside the FLO** — its corridor-side lower corner, where the lowest cells reach 98 ppm — **and 5.6 L spread through the open chamber**, mostly the blind slot behind the RX bay and the back of the Incubator Side Chamber's middle shelf. The slot needs a vent or a thin tube whichever setup is built; the FLO corner would close with a third feed point, which is the four-unit setup again.

Under C5, then, two places remain:

| Place | Size | Under C5 | What would fix it |
|---|---|---|---|
| **The blind slot at y ≈ 1650** | **8.5 L short** | **a 30 mm gap 600 mm deep behind the RX bay, open only at its top** | **a vent or a thin tube. A fan does not fit, and the cavity literature puts a gap this narrow out of reach without one** |
| MW1 interior | 0.2 L, 9% of its 1.9 L | mean 435, tenth percentile 305, lowest cells 196 | running the RX feed fan at 5.0 m/s closes it completely (C9: 548 ppm, nothing short) but opens a 3.5 L gap in the imager instead. A speed between the two, or a staged cycle that runs the RX feed hard for part of the dwell, should close both. Not yet simulated — the solver carries vapour on one frozen airflow, so a staged cycle needs two fields in sequence |

Under B3 the same three places that series B ended with are still short: the FLO's corridor-side half (34% of 270 L, lowest cells 30 ppm), the lower part of the imager (19% of 37 L) and the back of the Incubator Side Chamber's middle shelf (5% of 43 L). **C5 clears all three outright** — 857, 846 and 773 ppm with nothing below 300 — which is the main result of series C.

## 9. What to check on the real machine

1. **What can the Puroxia blower actually move?** It decides which of the setups in section 7 to build, and nothing else in this study depends on an unmeasured number as much. Measure the flow out of one port with the unit running.
2. **Weigh the bottle.** The gap between the port arithmetic and the solver is the one place where the physics here is genuinely unsettled: at 27 °C and 20% RH the arithmetic says a 10 m³/h port can carry 0.41 mL/min and the solver says 1.35 mL/min still works, inefficiently. Weighing the solution bottle before and after one cycle, and looking for film around the supply ports, settles it in an afternoon.
3. **Where are the real openings** in the imager and the RX? Every interior number is conditional on the assumed ones. The FLO's front window and backpack cut-out are now measured, so those two are not.
4. **What is inside the FLO.** The model treats its interior as one open volume. If there are partitions or large components in the corridor-side half, the 2.4% that is short under D7 will be worse, not better — and the FLO's return stub should be placed where it can actually draw from that half.
5. **One calibration cycle.** A logged ppm trace from the sealed empty chamber would fix the wall-loss coefficient and turn these numbers from comparisons into predictions.
6. **An indicator matched to the cycle**, rather than BT96.
7. **Prove the imager stub is sealed** before trusting the D7 numbers. With the unit running and the chamber open, smoke or a vane at the imager's rear slot should show air moving *into* the enclosure. If the stub leaks to the bay the arrangement quietly degrades to D3, and the imager drops from 532 ppm to 266 with nothing visible from outside.

## 10. Reproducing it

```
JOURNAL.md          this document
index.html          the web version, with the sliceable 3D view (scripts/mkpage.py)
figs/               three figures per experiment, plus the region map
scripts/            voxelisation, meshing, flow setup, transport solver, figures
results/            summary.json and each experiment's history
geometry/, notes/   the air-void surface, the layout figure, the kill-target research
```

`scripts/voxelise15.py` builds the air mask, `scripts/mkbase.py` and `scripts/mkmesh.sh` build the mesh, `scripts/mkflow.py NAME '<json config>'` writes the flow case, `scripts/solve.sh NAME` runs it, and `scripts/vhp_ccs.py case/NAME TIME res/NAME` runs the vapour transport. `scripts/figs.py` redraws the figures, `scripts/export_web.py` the 3D data and `scripts/mkpage.py` the web page. Every experiment's configuration is in `results/summary.json`.
