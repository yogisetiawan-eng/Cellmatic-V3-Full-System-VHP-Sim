# Cellmatic V3 (CCS10) full-system VHP simulation

*Research journal · rev 10 · 21 December 2026*

| Item | Value |
|---|---|
| Machine | CCS10, all four STACK cabinets plus Instrument Shelf FLO and Instrument Shelf RX, sterilised as one open chamber |
| Model | `Dummy CCS10.step` (Onshape doc `143ebd8d633a9f149274f47c`), air void 5.108 m³ |
| Requirement | ≥ 300 ppm H₂O₂ everywhere, held ≥ 90 min |
| Method | OpenFOAM steady airflow at 15 mm, then an H₂O₂ + water transport solver on that airflow |
| Experiments | 40 in five series: **A1–A8** with the FLO's own fan off, as the test plan assumes; **B1–B5** with it running at the 97 m³/h the machine really moves; **C1–C15** with every Puroxia blower capped at the 10 m³/h it delivers today, C10–C15 asking how few units can do the job; **D1–D9**, which allow new ports to be drilled and ask whether two units can then treat the whole machine; and **E1–E3**, which close the last pocket and check the cycle against Puroxia's own profile limits. Each is one change from the last |
| Answer | **2 Puroxia units at the 10 m³/h they deliver today, with one new 31 mm return port drilled into the imager and one into the FLO** (experiment E4, run as a full cycle in E17), 2.5 mL/min for 20 min then 1.9 for 90 min each — 221 mL per unit, one bottle — supplies at the two stack end walls, four 150 mm circulation fans plus a 60 mm feed fan into the IS RX and a 60 mm fan low in the mouth of the side chamber (no imager feed fan — the drilled return replaces it), the FLO's backpack fan left running, chamber at 27 °C from 20% RH. Open chamber 707 ppm and **7.7 of the machine's 5,109 litres still below 300** — the imager's lowest cell is 420 ppm. Without drilling, the same result needs **4 units on all eight ports** (experiment C5, 8.7 L short) |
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

### What the real cycles have already shown

Three single-module cycles were run on the machine before this study, and they agree with the model closely enough to be worth stating:

| Cycle | Result | What the model says |
|---|---|---|
| STACK frame, third attempt | **passed** at 1.5 mL/min × 3600 s then 1.0 × 5400 s | the open corridor is the easy part; it is above 300 ppm in almost every setup here |
| IS RX, 29 Oct 2026 | **failed at one point only — the indicator inside the IMAGER.** Open points in the bay and the media-warmer strip read weaker than the rest | the imager is the single hardest enclosure in this study and the reason the recommendation drills a return port into it |
| IS FLO, 28 Oct 2026 | **failed at 3 of 4 points**: the deck's inner corner, the top corner near the STACK access, and behind the FLO near its HEPA. Every strip read "less exposure" | the FLO's corridor-side corner is the one volume still short under the recommendation, and the backpack end is where its own 97 m³/h sweeps past rather than through |

Labware storage also showed condensation at 1 mL/min, which is the same port-condensation effect section 4 measures. **Nothing in the simulation contradicts a real cycle, and the two failures it predicts are the two that happened.**

## 3. How the simulation works

1. **Geometry.** The STEP file is voxelised at 15 mm into 1,513,523 air cells (1,513,923 in series B, which opens the FLO's front window). The five instrument shells are hollowed and given their openings.
2. **Airflow.** OpenFOAM `simpleFoam`, steady RANS with k-ω SST, 800 iterations. Each Puroxia is a pair of patches, supply and return. Each added fan is a small cell zone with a fixed velocity.
3. **Vapour.** A transport solver carries H₂O₂ and water on that frozen airflow: wall decomposition as a sink, condensation wherever the mixture passes saturation, and each Puroxia metering liquid against the concentration at its own return port, exactly as the real controller does.
4. **Reported at 30 minutes into the cycle**, which is where the pattern has stopped changing. Note what that is and is not: 30 minutes is inside the *conditioning* phase, so every experiment in sections 4 to 6 runs at its conditioning rate throughout and none of them reaches the dwell. The full cycle — conditioning then dwell, end to end — is in section 6.10.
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

**Change.** B3 exactly — same two units, same six fans — with each blower at 10 instead of 50, and a gentle 0.6 / 0.5 mL/min.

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

The single number to compare them on is **how many litres of the machine's 5,109 L of air are still below 300 ppm 30 minutes into the cycle.**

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

**Change.** Two new 31 mm holes in the bay outer wall: one at (−1001, 2280, 298), 70 mm behind the imager's rear slot, and one at (−1001, 1170, −80), facing the FLO's window. Both are supplies; the returns stay at the stack end walls. All six fans kept, 2.5 / 2.1 mL/min.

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

**Change.** Each unit's **return port is drilled through the enclosure's own back panel**: a 120 mm stub from the cabinet skin into the imager at (−881, 2314, 344), and a 90 mm stub into the FLO at (−911, 994, 44). Supplies stay low at the two stack end walls. **Five fans — the four circulation fans and the RX feed fan, with no imager feed fan**, because the extraction now does that fan's job. 2.5 / 2.1 mL/min.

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

## 6. Series E — the side chamber, and the rate the machine allows

Experiment D7 left 12.1 of the machine's 5,109 litres below 300 ppm. **some of those litres are in the Incubator Side Chamber**, the pocket beside the FLO partition in cabinet 1 that holds the incubator's active door and its autoport. This series closes that gap, and then checks the whole recommendation against the limits written into Puroxia's own operating profiles.

### 6.1 What the side chamber actually is

> **Corrected 21 December 2026.** An earlier revision of this section described the chamber as three
> sealed shelves. That came from the simplified CCS10 dummy model and is wrong. What follows is
> measured from the real INC V6 assembly, and the experiments below have been re-run on it.

![What is inside the Incubator Side Chamber](figs/side_chamber_parts.png)

*Fig. — panels 1 and 2 are the real parts, measured out of the INC V6 assembly. Panels 3 and 4 place
the autoport tower inside the CCS10 chamber, the two ways it can stand.*

The chamber is **the electronic active door and the autoport**, not storage. It holds:

- **the active door** — a motor-driven sliding leaf, 231 × 584 × 37 mm, insulated with a glasswool
  blanket, gasketed, with its own heater and open and close switch flags. It slides sideways on three
  rail guides. **It stays shut through the VHP cycle on purpose**: it is what isolates the
  incubator's inner chamber, so the peroxide sterilises this chamber and never enters the incubator.
  For the simulation it is simply the chamber's back wall;
- **the autoport** — a three-stage vertical lift, tower 146 × 304 × 430 mm, carrying a handoff nest
  that travels about 300 mm to present a plate to the STACK arm.

Two consequences matter.

**It is one open volume, 375 mm deep, 195 mm wide and 690 mm tall, with no divisions in it.** It
opens on its front face alone, into the STACK corridor.

**The tower fills most of it.** 304 of the 375 mm of depth and 146 of the 195 mm of width, which
leaves a slot of about 71 mm either in front of the tower or behind it, depending on where it
stands. That slot is the only place a fan can go.

### 6.1a Why the chamber needs anything at all

Simulated as the open volume it is, with the recommended five fans and no fan of its own:

| Part of the chamber | ppm | Lowest cell | Below 300 |
|---|---|---|---|
| **Bottom third** | **267** | **40** | **65.5%** |
| — its back half | **189** | 40 | **99.4%** |
| Middle third | 494 | 309 | 0% |
| Top third | 491 | 299 | 0% |

5.7 of the chamber's 43 litres are short, and the machine total is 16.1 L. A tall shaft with a single
opening in its side stratifies: fresh vapour exchanges across the mouth, and the floor sits still.
This is **worse** than the old shelved model suggested, because artificial shelves had been giving
each box its own share of the exchange.

### 6.2 Experiment E1 — a 60 mm fan low in the chamber

**Problem.** The chamber's floor is still. Air there moves at a few mm/s, and the bottom third sits at 267 ppm.

**Change.** A 60 mm fan low in the chamber, blowing in, at 32 m³/h. That is **about half duty on a 60 mm PWM fan**, not full speed. Everything else is D7 unchanged.

**Result.** **The chamber is fixed and nothing else pays for it.** On the real open geometry the bottom third goes from 267 ppm to **648**, its lowest cell from 40 to 637, and the chamber's shortfall from 5.7 L to **0.09 L**. The machine total falls from 16.1 L to **7.9 L**, so this one 4.8 W fan is worth 8.2 litres. The usual worry — that another fan starves an instrument — does not apply here, because the chamber is in cabinet 1 and the instruments are in cabinets 2 and 3: the imager ends at 491 ppm, the IS RX at 412, the IS FLO at 536, all unchanged within the run-to-run spread.

*The figures below are from the earlier run on the simplified geometry. The conclusion is the same and the numbers quoted above are the corrected ones.*

![Experiment E1 setup](figs/E1_setup.png)
![Experiment E1 airflow](figs/E1_flow.png)
![Experiment E1 H2O2](figs/E1_ppm.png)

### 6.3 Experiment E2 — the same fan at full speed

**Problem.** If 32 m³/h fixes the bottom compartment, surely 65 m³/h is safer still.

**Change.** The same fan in the same place, at full duty: 65 m³/h.

**Result, and a withdrawal.** On the simplified three-compartment geometry this run was clearly worse: the bottom shelf was fixed as before (616 ppm) but the top compartment fell from 565 to 395 ppm, and the machine total rose to 13.0 L against E1's 10.0. **That result depended on the compartments being sealed from each other, and they are not** — see 6.1. With one open volume there is no second compartment to starve, so the finding does not carry over and is withdrawn.

What stands: **32 m³/h is measured and sufficient**, and full duty on the real geometry has not been tested. Run the fan at about half duty, which is what the recommendation calls for, until there is a reason and a run to justify more.

![Experiment E2 setup](figs/E2_setup.png)
![Experiment E2 airflow](figs/E2_flow.png)
![Experiment E2 H2O2](figs/E2_ppm.png)

### 6.4 Experiment E3 — inside the profile's own flow limit

**Problem.** Every profile in Puroxia's operating document caps **Max Flowrate at 2 mL/min** (1.5 for `stack_frame`). The recommendation conditions at 2.5 for 20 minutes and then dwells at 1.9, which is inside the cap; only those first 20 minutes exceed it. That limit is a profile field rather than a pump limit — the pump reaches 3.8 — but it has to be raised deliberately, and someone has to decide to do it.

**Change.** E1 exactly, at **2.0 then 1.8 mL/min** per unit.

**Result.** **It still works.** Every enclosure clears 300 ppm on its mean — imager 495, IS RX 363, IS FLO 401, MW1 566, MW2 560, side chamber 497 — and the condensed film falls from 98 g to **62 g**. The price is paid entirely by the FLO, whose corridor-side corner grows from 7 to **15 litres** below 300; the machine total goes from 10.0 L to 20.1 L. So: **raise the profile limit to 2.5 if Puroxia will allow it, and if not, run at 2.0 and place a biological indicator deliberately in the FLO's corridor-side corner.**

![Experiment E3 setup](figs/E1q2_setup.png)
![Experiment E3 airflow](figs/E1q2_flow.png)
![Experiment E3 H2O2](figs/E1q2_ppm.png)

### 6.5 Where exactly does the side-chamber fan go?

Three places a 60 mm fan can sit in the chamber were solved in full. These runs were made on the
simplified geometry; what they establish — which way the fan must blow, and that offsetting it to one
side helps — does not depend on the shelves, and the clearance argument is unchanged.

![The side chamber and the three fan positions](figs/side_chamber.png)

*Fig. — the chamber in section and in plan, with the three positions. The dotted line is the opening; the STACK corridor is to the right of it.*

| | Where it sits | Side chamber short | IS FLO short | Machine short |
|---|---|---|---|---|
| **E4 — best** | in the mouth, pushed to one side, blowing in | 0.00 L | 4.8 L | **7.7 L** |
| E1 | in the middle of the mouth, blowing in | 0.00 L | 7.3 L | 10.0 L |
| E5 | against the back wall, blowing out | 0.03 L | 11.6 L | 18.5 L |

All three clear the pocket. They differ in what they do to the rest of the machine: **the fan has to blow into the pocket, not out of it**, and offsetting it 45 mm to one side of the opening leaves the other side free as a return path, which is worth a further 2.3 litres. Turning it round and putting it at the back (E5) pushes the pocket's air into the corridor and costs the FLO 7 litres.

**Clearance.** The STACK corridor runs from x = −228 mm to x = +207 mm over the full height of the machine. All three positions sit *behind* x = −228: the fan's nearest face is 16 mm inside the chamber, and nothing projects into the corridor, so the arm's travel is untouched.

**But the chamber is not empty.** The autoport tower takes 304 of its 375 mm of depth and the
handoff nest sweeps about 300 mm of its height, so the fan has to live in the roughly 71 mm slot the
tower leaves. Which end of the chamber that slot is at decides the result. Section 6.9 settles it.

### 6.6 How much does any of this have to be right?

Three things were varied away from the recommendation, each with a full flow solve and a full cycle.

| | What changed | Machine short | Worst region |
|---|---|---|---|
| E6 | every added fan at **1.5×** its flow | **1.3 L** | FLO 1.2 L |
| E1 | the recommendation | 10.0 L | FLO 7.3 L |
| E7 | every added fan at **half** its flow | 34.8 L | FLO 22.6 L, open 12.2 L |
| E8 | bay fans moved 300 mm, side fan moved up one shelf | 18.8 L | bay FLO 7.5 L, bay RX 5.8 L |

Three things follow.

1. **More airflow is better, up to a point.** Running every added fan 50% faster takes the machine from 10.0 L short to 1.3 L. Running them at half speed triples the shortfall. The fans are not oversized; if anything the recommendation is conservative.
2. **That is not a licence to turn one fan up on its own.** Raising a single fan changes which way the corridor air divides rather than how much of it there is; the gain came from raising them together. Raise them together or not at all.
3. **Position matters about as much as flow.** Moving four fans 300 mm — a plausible build tolerance if nobody is told where they go — nearly doubles the shortfall, and it does so in the bays, where the moved fans no longer reach the back corners. **Fit the fans where section 8.5 says, to about ±50 mm.** No enclosure fails in any of these four cases; what moves is how much of the open chamber is short.

### 6.7 What if one of the fans stops?

Each added fan was switched off in turn, one at a time, with everything else at the recommendation.

| Fan that fails | Machine short | What goes short | Does any instrument fail? |
|---|---|---|---|
| none (E1) | 10.0 L | FLO corner | no |
| Corridor fan 2 (E10) | 12.6 L | RX bay 9.4 L | no |
| RX bay fan (E11) | 15.5 L | open chamber 11.3 L | no |
| Corridor fan 1 (E9) | 23.0 L | RX bay 11.2 L, side chamber top shelf 5.7 L | no, but the pocket's top shelf falls to 361 ppm with 37% of it below 300 |
| **RX feed fan (E12)** | 20.2 L | **the IS RX itself, 10.3 L** | **yes — the IS RX falls to 130 ppm, 99.5% of it below 300** |

**Only one of the five fans is single-point critical, and it is the smallest one.** The 60 mm feed fan at the IS RX front slot is what pushes bay air through that instrument; without it the IS RX is not sterilised at all, while everything else still passes. The four large fans degrade the cycle but break nothing: lose either corridor fan or the RX bay fan and every enclosure still clears 300 ppm on its mean.

That gives a clear rule for the machine:

- **The IS RX feed fan must be monitored.** Use the tachometer wire — the part in 8.5 has one — and abort the cycle if it stops. A failed cycle that looks normal is the dangerous outcome.
- The other four can be confirmed by their tachometers after the run; if one stopped, the cycle is still likely to have worked, but repeat it.
- The side-chamber fan was not failed on its own because its failure is already measured: it is experiment D7, the configuration without it, at 12.1 L short with 1.9 L of that inside the pocket.

### 6.8 Could a passive deflector do it instead of a fan?

A vane costs nothing to run, needs no power inside the chamber and cannot fail. It is the right thing to try before accepting a fan. Two shapes were cut into the geometry and solved in full, both **without** the side-chamber fan, everything else at the recommendation.

![What each option does to the air inside the bottom compartment](figs/deflector.png)

*Fig. — looking down on the bottom compartment. Colour is air speed on a log scale. The dotted line is the pocket opening; the STACK corridor is to its right.*

| | What it is | Air inside the shelf | Bottom shelf | Pocket short | Machine short |
|---|---|---|---|---|---|
| D7 | nothing — the bare pocket | 0.013 m/s | 377 ppm | 1.9 L | 12.1 L |
| **E13** | a flat vane angled inside the pocket, nothing in the corridor | 0.015 m/s | **321 ppm** | **6.6 L** | 16.6 L |
| **E14** | a solid wedge with a 30 mm lip reaching into the corridor | 0.024 m/s | **168 ppm** | **8.7 L** | 18.0 L |
| E1 | the 60 mm fan at 32 m³/h | **0.98 m/s** | **625 ppm** | **0.0 L** | 10.0 L |

**Both deflectors make the pocket worse than leaving it alone.** The wedge is the worse of the two: it takes the bottom shelf from 377 ppm to 168, with every cell of the back half below 300.

The reason is in the first column. A deflector can only redirect momentum that is already passing it, and there is almost none at the mouth: the corridor stream beside cabinet 1 runs at 0.12 m/s and most of it passes more than 100 mm out from the opening. The best either vane managed was to lift the air inside the shelf from 13 mm/s to 24 — still a dead volume. Meanwhile the vane occupies part of the pocket's **only** opening, so the slow exchange that the bare pocket did have is reduced. The fan does not redirect anything; it adds momentum, and it moves the air inside the shelf forty times faster.

A deflector big enough to turn a useful share of the corridor stream would have to stand well out into the corridor — the 30 mm lip of E14 already does, and it was not enough — which is exactly the space the STACK arm needs for its handover at the autoport. **There is no passive version of this fix. Fit the fan.**

The same argument does not rule deflectors out everywhere: it rules them out *here*, in a 43-litre pocket with one opening in the slowest corner of the machine. Anywhere a real stream already passes — the corridor itself, the mouths of the two bays — a vane would have something to work with. None of those places is short of peroxide, so none of them needs one.

### 6.9 The fan position with the autoport tower in the way

Section 6.5 established the direction; this one establishes the place. The auto loadport tower is
304 mm deep in a chamber 375 mm deep, so wherever it stands it leaves a slot about **71 mm** wide,
and a 60 mm fan has exactly two homes: at the mouth or behind the tower. The tower was cut into the
geometry as a solid, 304 × 146 × 430 mm standing on the chamber floor, and both placements were
solved in full with the fan at 32 m³/h.

![The two tower placements](figs/tower_ppm.png)

*Fig. — a vertical cut through the chamber at 1800 s, with the tower drawn in as a solid. Grey is metal.*

| Tower | Fan | Side chamber | Below 300 | Chamber short | Bottom of the chamber | IS FLO short | Machine short |
|---|---|---|---|---|---|---|---|
| A — at the back | none | 382 ppm | 20.1% | 5.50 L | 231 ppm (back of it **1 ppm**) | 0.9 L | 13.0 L |
| **A — at the back** | **in the slot at the mouth, blowing up** | **570 ppm** | **7.7%** | **2.10 L** | **633 ppm** | 6.4 L | 13.4 L |
| A — at the back | the same fan aimed inward instead | 415 ppm | 12.3% | 3.36 L | 544 ppm | 5.7 L | 13.9 L |
| B — set forward | none | 323 ppm | 35.6% | 9.44 L | 130 ppm (back of it 11) | 2.8 L | 14.9 L |
| B — set forward | in the slot behind the tower | 437 ppm | 21.0% | 5.59 L | 165 ppm (back of it 107) | 17.9 L | 24.2 L |

**Put the fan at the mouth, and stand the tower at the back against the closed door.** The reason is
the same one that runs through all of section 6: the chamber has exactly one opening, its front
face. In A the fan sits in that opening and pushes corridor air in. In B the tower itself blocks the
opening and the fan is sealed behind it, stirring air that is never replaced — the back of the floor
sits at 107 ppm with every cell below 300. B also costs the IS FLO fifteen litres, because the air
it does move leaves by the mouth and crosses the FLO bay instead of entering the chamber.

**The tower makes the chamber harder, and the fan is what answers it.** With no fan at all the back
of the chamber floor sits at 1 ppm — the tower turns a tall shaft with one side opening into two
dead corners. The fan takes the chamber from 5.50 litres short to 2.10 in placement A, and from
9.44 to 5.59 in B.

**Which way it points, inside the slot.** A 71 mm slot is a duct, so the fan was tried both ways:
blowing straight up it, and aimed inward at the tower's face 6 mm away. **Up is better** — 2.10
litres short against 3.36, and 7.7% of the chamber below 300 against 12.3%. Aimed inward the jet
hits the tower and splits, filling the floor well enough but leaving the air beside the tower at
371 ppm; blowing up, the slot behaves as a chimney and the air returns across the whole chamber.

**What it costs.** In placement A the machine total barely moves: 13.0 litres without the fan, 13.4
with it blowing up, 13.9 aimed inward. What the chamber gains, the IS FLO loses — 0.9 litres short
without the fan, 6.4 with it — and the cost is the same whichever way the fan points, so it comes
from having a fan in cabinet 1 at all, not from the jet. That trade is worth making: without the
fan the chamber has cells at 1 ppm, which no indicator strip will pass, while the FLO's loss is in
a corner that is already the machine's known weak point and is covered by check 3 in section 10.

**Clearance.** The fan box is the lowest 90 mm of the slot, z = 119 to 179 mm above the chamber
floor, blowing straight up. The plate handover happens at nest height, roughly 200 to 500 mm above
the tower's base, so the fan is below the arm's working volume in either placement, and — as in
section 6.5 — nothing projects past x = −228 into the corridor.

**The caveat to carry.** The tower here is a solid block of the right size in the right place, not
the real lift. The rails, the nest and the gaps through it will let some air past that this model
stops. That makes these numbers pessimistic for the air behind the tower, which is the direction
that matters: placement A wins by more in the model than it will in the machine, but it still wins,
because the argument is about which side of the tower the only opening is on.

### 6.10 The whole cycle, conditioning and dwell

Every experiment up to here was stopped 30 minutes in, which is inside the conditioning phase. That is
enough to compare layouts — the pattern settles in about ten minutes and then holds — but it says
nothing about what the machine does over a real cycle, and it hides the two things that only a long
run shows: how much solution is used, and how much of it ends up as film.

![The whole cycle](figs/cycle.png)

*Fig. — H₂O₂ in each enclosure over the whole cycle, for three injection schedules. The dashed line is where the dwell rate takes over.*

| | Conditioning | Dwell | Per unit | Machine short | Film | Peak RH | Verdict |
|---|---|---|---|---|---|---|---|
| E15 | 2.5 mL/min, 50 min | 2.2 mL/min, 90 min | **323 mL** | **7.7 L** | 503 g | 46% | passes, but needs a second bottle |
| **E17 — use this** | 2.5 mL/min, 20 min | **1.9 mL/min, 90 min** | **221 mL** | **14.2 L** | 322 g | 51% | **passes, inside one bottle** |
| E16 | 2.5 mL/min, 20 min | 1.5 mL/min, 100 min | 200 mL | 34.1 L | 273 g | 57% | **fails** — IS RX 278 ppm |

**A longer cycle does not improve coverage, and it is not meant to.** E15 ends 7.7 litres short, the
same figure the 30-minute run gave. Nothing new is reached after the first ten minutes; what the
90-minute dwell buys is the **exposure time** the kill target asks for — 300 ppm held for 90 minutes —
which the short run never delivered. Every enclosure holds right through it: imager 520 ppm, IS RX
368, side chamber 542 with no cell below 300, MW1 597, MW2 594. Only the FLO's corridor-side corner
stays short, the same 4.8 litres as before.

**Humidity is not the limit.** The sensors peak at 46% RH against the profile's 70% ceiling for the
instrument shelves, and neither unit ever reaches a cut-out.

**Solution is the limit.** Over the full cycle each unit injects 323 mL against a **250 mL bottle**, so
the schedule as written needs a bottle change in the middle of a cycle. And **503 g of what goes in
condenses** — about four fifths of all the liquid injected. That is the 10 m³/h blower again (section
7, lesson 2): the vapour leaving a 31 mm port is already supersaturated, so most of the liquid never
becomes useful gas. At 30 minutes that film was 97 g and easy to miss.

**Simply turning the dwell down does not work.** E16 fits one bottle at 1.5 mL/min, and the IS RX
settles at 278 ppm and stays there for the whole dwell, 99% of it below target. The dwell rate is not
a spare margin: it is what holds the level against the wall loss, and the IS RX is the enclosure with
the least to spare.

**The schedule that does fit is E17: 2.5 mL/min for 20 minutes, then 1.9 for 90.** That is **221 mL
per unit**, inside a 250 mL bottle with room to spare, and a 110-minute cycle. Every enclosure holds
for the whole dwell — imager 471 ppm with its lowest cell at 349, **IS RX 332 with its lowest at 317**,
MW1 540, MW2 537, side chamber 489 with 0.1% below 300. The machine ends **14.2 litres short**
against E15's 7.7, and the whole of that difference is margin, not new failure: 8.3 litres in the
FLO's corridor-side corner and 5.9 in the open chamber, in the same places that were already short.
The film falls from 503 g to 322 g.

**A second, quieter gain: E17's dwell rate is inside the stock profile.** Every Puroxia profile caps
Max Flowrate at 2 mL/min, and 1.9 is under it. Only the 20-minute conditioning at 2.5 needs that
limit raised, instead of the whole 140 minutes — see check 7 in section 10.

**Which to run.** Take E17 unless you are willing to change a bottle mid-cycle. E15 is the better
cycle on paper and it is the one to use if a 500 mL supply per unit becomes available; E17 is the one
the machine can run today, and it still clears 300 ppm in every enclosure.

### 6.11 Could it be done with four fans instead of six?

Section 6.7 showed that losing the second corridor fan or the RX bay fan on its own does not make the
cycle fail — 12.6 and 15.5 litres short against 7.7. That invites the obvious question: if neither is
critical, can both be left out?

**No.** With those two gone the machine ends **31.9 litres short**, and almost all of it is in one
place: the IS FLO, 19.8 litres with 7.3% of its interior below 300 ppm. Two enclosures actually
improve — the IS RX reaches 562 ppm with no bay fan competing for the same air, and the side chamber
601 — but cabinet 2 loses the circulation that carried vapour into the FLO's bay in the first place.

This is the same lesson as the single-fan failures read the other way round. A fan that is not
critical *on its own* is not thereby redundant: the fans share the work, and the one that takes over
when another stops is itself doing a job the rest of the time. **Six fans.**

### 6.12 Two units without drilling the instrument shelves

The recommendation drills two holes, one through the imager's back panel and one through the IS FLO's
wall. That is the part of it people most want to avoid, so the question was put plainly: can two
Puroxia units do the whole machine if the **only** part allowed to be drilled is the STACK frame, with
the eight existing ports — the IS FLO's two, the IS RX's two and the frame's four — free to be used
however helps?

Six configurations were run, all on the same mesh, the same six added fans plus the imager feed fan
where there is no drilled imager return, and the same first 30 minutes of the cycle.

| What is drilled | Ports used | Below 300 ppm | Where it is short |
|---|---|---|---|
| Nothing | supply at the frame, return low in each bay (S1) | 60.2 L | imager 37.3, open 15.2, FLO 7.7 |
| Nothing | return high in each bay (S5) | 55.0 L | imager 36.9, open 15.8, FLO 2.3 |
| Nothing | supply into each bay, return at the frame (S2) | 47.0 L | imager 37.0, open 6.2, FLO 3.8 |
| Nothing | the published two-unit option, C12 | 34.9 L | open 16.1, imager 10.8, FLO 8.0 |
| **STACK frame** | two new roof ports into the top plenum (S3) | **34.6 L** | imager 20.0, open 8.9, FLO 5.7 |
| Imager only | one hole, the IS FLO left intact (S7) | 23.6 L | FLO 17.3, open 6.3 |
| Imager and IS FLO | the recommendation, E4 | 7.7 L | FLO 4.8, open 2.9 |
| Nothing, four units | C5 | 8.7 L | open 8.5 |

![](figs/stackframe.png)

*Fig. 18 — Top: a plan cut at the imager's height after 30 minutes, with the imager's outline dashed.
Bottom: how much air is still below 300 ppm in each configuration, split by where it sits.*

**The answer is no, and the reason is geometric.** Every one of the eight existing ports, and every
hole that can be put in the STACK frame, opens into air that is *already* above 600 ppm — the
corridor, the bays, the top or bottom plenum. None of them can open into the imager, because the
imager is a closed box standing inside the IS RX's bay, and the STACK frame does not touch it. Moving
the ports about therefore redistributes vapour between places that already pass, and the imager stays
where it was.

That is why the new roof ports were worth so little. Drilling the roof puts a supply directly above
cabinet 2 and cabinet 3 and sends a draught down through each bay, which is the best thing a port can
do for the imager from outside: the imager rises from 137 ppm to 273. It is still short, and the whole
machine ends 34.6 litres below 300 — the same as the published no-drilling option, 34.9 litres,
reached a different way. **Drilling the STACK frame buys nothing.**

**The imager's feed is also fragile enough to cost you the side chamber.** The published two-unit
option gets the imager to 334 ppm with a 60 mm feed fan blowing at its rear slot, but it has no fan in
the Incubator Side Chamber, which is then 5.9 litres short. Add that fan (S5) and the imager collapses
from 334 to 145 ppm. Without a hole of its own, the imager survives only as long as nothing else in
the machine competes for air — which is not a condition a cycle should depend on.

**If one hole is allowed, make it the imager's.** With the imager drilled and the IS FLO left
untouched, the machine is 23.6 litres short and the imager itself is done — 438 ppm, 0.03 litres below
300. The remaining shortfall moves wholly into the IS FLO, 17.3 litres. So of the recommendation's two
holes, the imager's is the one that cannot be substituted and the FLO's is worth about 16 litres.

**If no hole at all is allowed, the answer is four units, not two.** Four units on the eight existing
ports (C5) end 8.7 litres short with every named enclosure above 300 ppm — as good as the
two-unit-plus-two-holes recommendation's 7.7 litres. The trade is therefore one of hardware against
sheet metal, and it is a clean one:

- **Two units and two 31 mm holes** — 7.7 L short, 221 mL of solution per unit.
- **Four units and no holes** — 8.7 L short, and four bottles, four blowers and four port pairs to set up.

There is no third answer in between. Two units and no holes does not exist at any port arrangement
tried here.

## 7. Why it fails today, and what fixed it

1. **One unit cannot overcome the wall loss.** 52 m² of surface consumes peroxide as fast as 0.7 mL/min supplies it, which pins the machine at 183 ppm however long the dwell runs. A1 and A2.
2. **The blower, not the liquid rate, is the ceiling.** At 10 m³/h the vapour leaving a 31 mm port is already supersaturated, so extra liquid condenses at the port. Opening the blower to 50 m³/h lifted the imager from 50 to 373 ppm with no other change. A3 and A4.
3. **Feed fans compete for the same bay air.** The RX fan cost the imager 112 ppm; adding an imager fan on top cost it another 94. A5, A6 and A7, and confirmed with the FLO running in B4 and B5.
4. **The FLO's own fan is the largest single airflow in the machine.** 97 m³/h through cabinet 2 ventilates the FLO but drags the RX bay's air past the imager's opening instead of through it, dropping the imager to 1 ppm. B1.
5. **Which way a fan points matters more than that it is there.** The FLO feed fan of A5 to A8 blew against the instrument's own flow and did nothing useful; one 60 mm fan aimed into the imager's rear slot at full speed is worth 331 ppm inside that box. B1 to B3.
6. **A small blower is made up for by more units, not more liquid.** Four units at 10 m³/h treat the machine better than two at 50, because four feed points make a better flow field than two. Liquid rate alone cannot do it: two units at 10 m³/h reach 446 ppm in the open chamber and still leave the imager at 106. C1 to C5.
7. **The blower sets what a port can carry before it condenses.** The saturated liquid rate is proportional to the blower flow — about 0.27 mL/min per unit at 10 m³/h and 1.33 at 50, at 27 °C. Past it, the surplus leaves as film at the port: C5 condensed 117 g of the 183 g injected, and in C2 87% of the film lay within 200 mm of the supply-port height while the chamber stayed at 53% RH. It is a price rather than a wall, and worth paying, but it is the reason a 10 m³/h cycle is wet. C2 to C5.
8. **Feed points, not millilitres.** Two units at 2.5 mL/min and four at 1.35 inject almost the same liquid — 5.0 against 5.4 mL/min — and the four-unit cycle leaves four times less air below 300 ppm (8.7 L against 34.9 L). One unit cannot cover both the FLO and the imager at any rate, with a stirring fan (C14) or with a second unit dedicated to the FLO (C15). C10 to C15.
9. **Extract from inside an enclosure and it ventilates itself.** A supply port aimed at the imager made it worse (74 ppm); the same port used as a return 70 mm outside it reached 266; drilled through the imager's own back panel it reached 532 ppm with its lowest cell at 417, because the unit's whole 10 m³/h then has to enter through the rear slot. D1, D3 and D7.
10. **Only one added fan is single-point critical, and it is the smallest.** Lose the 60 mm IS RX feed fan and that instrument reaches 130 ppm; lose either corridor fan or a bay fan and every enclosure still passes. E9 to E12.
11. **A passive deflector cannot replace a fan in a dead pocket.** A vane redirects momentum that is already passing it; at the side chamber's mouth there is 0.12 m/s to redirect, and the vane also blocks part of the pocket's only opening. Both shapes tried left the bottom shelf worse than bare. E13, E14.
12. **An obstacle matters by which side of the opening it is on, not by how much room it takes.** The autoport tower fills 304 of the side chamber's 375 mm either way, but standing at the back it leaves the fan in the chamber's only opening and the chamber reaches 570 ppm; standing forward it seals the fan behind itself and the floor falls to 165 ppm. 6.9.
13. **A longer cycle buys exposure time, not coverage.** The pattern settles in about ten minutes and the full cycle leaves the same places short. What binds a long cycle is solution and film, not distribution. 6.10.
14. **A fan that is not critical on its own is not redundant.** Losing either the second corridor fan or the RX bay fan is survivable; losing both costs the IS FLO twenty litres. 6.7 and 6.11.
15. **No port position buys a dry cycle.** Two units that condense nothing deliver 0.9 mL/min between them and the machine settles at 180 ppm. The film is the price of the 10 m³/h blower, not of where the holes are. D4, D5, D8 and D9.
16. **A port can only help where a port can reach.** Every existing port, and every hole the STACK frame can take, opens into air that already passes. The imager is a closed box inside the IS RX's bay that the frame does not touch, so no rearrangement of ports reaches it: four layouts on the existing ports and two new roof ports all leave the machine 35 to 60 litres short, against 7.7 for the recommendation. The choice is two units with two holes, or four units with none. 6.12.

## 8. The recommendation

Four build options, and two near-misses kept in the table because they are the ones people ask for. **Option 1 is the recommendation.** Each block below is self-contained: what to change on the machine, what to set on the Puroxia, and what every sub-instrument ends up at. The added fans are listed once in 8.5.

| | Units | What has to be changed on the machine | Litres still below 300 ppm |
|---|---|---|---|
| **1. E4 — recommended** | **2** | **2 new ports drilled into the imager and the FLO (used as the two returns, with 2 existing ports as the supplies), + 6 fans** | **7.7 L** |
| 2. C5 — no drilling | 4 | 6 fans; all 8 existing ports used | 8.7 L |
| 3. C12 — no drilling, 2 units | 2 | 6 fans only | 34.9 L — does not pass |
| 3a. S3 — only the STACK frame drilled, 2 units | 2 | 2 new ports through the roof into the top plenum, + 7 fans | 34.6 L — does not pass (6.12) |
| 3b. S7 — one hole, in the imager only | 2 | 1 new port in the imager, the IS FLO left intact, + 6 fans | 23.6 L — does not pass (6.12) |
| 4. B3 — only if the blower reaches 50 m³/h | 2 | 6 fans only | 113 L — does not pass |

### 8.1 Option 1 (recommended) — experiment E4

**Add or modify**

| # | Component | Change |
|---|---|---|
| 1 | **Imager enclosure** | drill a 31 mm port through its back panel at (−881, 2314, 344) and run a **sealed** 120 mm stub out through the cabinet skin. This is the one part that must not leak — check 7 in section 10 |
| 2 | **IS FLO enclosure** | drill a 31 mm port through its rear wall at (−911, 994, 44), a 90 mm sealed stub out through the skin |
| 3 | The 8 existing ports | **keep `STL_lo` (0, −559, −928) and `STR_lo` (0, 3761, −928) in use as the two supplies**; plug the other six — `FLO_lo`, `FLO_hi`, `RX_lo`, `RX_hi`, `STL_hi`, `STR_hi`. Each unit therefore uses one existing port in and one new port out |
| 4 | Fans | add the **six** fans listed in 8.5 — four 150 mm circulation fans, the 60 mm IS RX feed fan and the 60 mm side-chamber fan. **No imager feed fan is needed**: the drilled return draws air through the imager's rear slot far harder than that fan did (simulated without it, and the imager still reaches 567 ppm) |
| 5 | **Incubator Side Chamber** | fit the 60 mm fan **in the mouth of the chamber, low down** — the lowest 90 mm above the chamber floor, 16 mm behind the opening — **offset about 45 mm towards the FLO side** rather than centred, and run it at **32 m³/h** (experiments E1, E4, E5 and 6.9). With the autoport tower standing at the back against the closed door it fits the 71 mm slot the tower leaves at the mouth; **do not put it behind the tower** (6.9). It sits entirely inside the chamber, 16 mm clear of the STACK corridor, and is below the height at which the arm takes a plate |
| 6 | FLO backpack fans, MW1 and MW2 rear fans | leave running through the cycle |
| 7 | STACK and RX instrument fans | off and sealed, as today |

**Puroxia settings**

| | Value |
|---|---|
| Units | 2 |
| Unit 1 | supply `STL_lo` (0, −559, −928) → return the imager port |
| Unit 2 | supply `STR_lo` (0, 3761, −928) → return the FLO port |
| Blower | 10 m³/h each, as delivered |
| Conditioning | **2.5 mL/min per unit for 20 min (1200 s)** — above the 2 mL/min Max Flowrate written in every stock profile, so that limit has to be raised for these 20 minutes (the pump reaches 3.8). At 2.0 the cycle still works: see experiment E3 |
| Dwell | **1.9 mL/min per unit for 90 min (5400 s)** — inside the profile's 2 mL/min cap |
| Solution per unit | **221 mL — one 250 mL bottle per unit, no change mid-cycle.** Simulated end to end as experiment E17 (section 6.10) |
| Cycle length | 110 min. The 90-minute dwell is what the kill target needs; coverage itself settles in the first ten minutes |
| Solution, vaporiser | 35% H₂O₂, 125 °C |
| Chamber | 27 °C, start at 20% RH |
| Cut-outs | 65% RH, 1000 ppm — sensors settle at 519–528 ppm and 43% RH, so neither trips |

**Result after 30 minutes**

| Sub-instrument | Mean ppm | Lowest cell | Below 300 |
|---|---|---|---|
| Imager | 567 | 420 | — |
| IS RX | 402 | 384 | — |
| IS FLO | 518 | 94 | 1.8% |
| MW1 | 652 | 598 | — |
| MW2 | 647 | 614 | — |
| Incubator Side Chamber | 592 | 255 | 0.0% |
| Open chamber | 707 | 45 | 0.1% |

**Total still short: 7.7 of 5,109 litres. Film: 97 g.** Sensors read 555 and 525 ppm at 42% RH, so neither cut-out trips.

Two settings trade coverage against how wet the cycle is. Pick one deliberately:

| | Litres short | Film | Solution per unit | Where it is short |
|---|---|---|---|---|
| **2.5 for 20 min / 1.9 for 90 min** (recommended, E17, full cycle) | **14.2 L** | 322 g | **221 mL — one bottle** | 8 L in the FLO's corridor-side corner, 6 L open |
| 2.5 for 50 min / 2.2 for 90 min (E15, full cycle) | 7.7 L | 503 g | 323 mL — two bottles | 5 L in the same FLO corner, 3 L open |
| 2.5 / 1.5 (E16, full cycle) | 34.1 L | 273 g | 200 mL | **fails** — the IS RX sits at 278 ppm |
| 2.0 / 1.8 (E3, 30 min, inside the stock profile limit) | 20.1 L | 62 g | — | 15 L in the same FLO corner |
| 1.8 / 1.55 (D9, 30 min, without the side-chamber fan) | 24.1 L | 49 g | — | the FLO and the side chamber |

The first three rows are full cycles; the last two were stopped 30 minutes in and are kept only to compare rates against each other.

### 8.2 Option 2, no drilling — experiment C5

**Add or modify**

| # | Component | Change |
|---|---|---|
| 1 | Puroxia units | **four**, not two |
| 2 | The 8 existing ports | all in use, none plugged |
| 3 | Fans | add the six fans of 7.5 |
| 4 | FLO backpack fans, MW1 and MW2 rear fans | leave running |

**Puroxia settings**

| | Value |
|---|---|
| Unit 1 | supply `RX_lo` (−1001, 2519, −321) → return `STR_hi` (0, 3761, 928) |
| Unit 2 | supply `FLO_lo` (−1001, 716, −321) → return `STL_hi` (0, −559, 928) |
| Unit 3 | supply `STL_lo` (0, −559, −928) → return `RX_hi` (−1001, 2519, 631) |
| Unit 4 | supply `STR_lo` (0, 3761, −928) → return `FLO_hi` (−1001, 716, 409) |
| Blower | 10 m³/h each |
| Conditioning / dwell | 1.35 then 1.15 mL/min per unit |
| Chamber | 27 °C, start at 20% RH |

**Result after 30 minutes**

| Sub-instrument | Mean ppm | Lowest cell | Below 300 |
|---|---|---|---|
| Imager | 846 | 666 | — |
| IS RX | 346 | 321 | — |
| IS FLO | 857 | 595 | — |
| MW1 | 435 | 196 | 9.0% |
| MW2 | 733 | 717 | — |
| Incubator Side Chamber | 773 | 522 | — |
| Open chamber | 751 | 0 | 0.2% |

**Total still short: 8.7 of 5,109 litres — 8.5 L of it the blind slot behind the RX bay. Film: 117 g.** The bay ports `RX_hi` and `FLO_hi` must be **returns**: feeding them instead (C3, abandoned) put the chamber at 125 ppm and 40 g on the walls within five minutes.

### 8.3 Option 3, two units and no drilling — experiment C12

Six fans, no new holes. Unit 1 supply `STL_lo` → return `RX_hi`; unit 2 supply `STR_lo` → return `FLO_hi`; the other four ports (`FLO_lo`, `RX_lo`, `STL_hi`, `STR_hi`) plugged; 2.5 then 2.1 mL/min each, 27 °C from 20% RH.

| Sub-instrument | Mean ppm | Lowest cell | Below 300 |
|---|---|---|---|
| Imager | 334 | 17 | **28.9%** |
| IS RX | 390 | 373 | — |
| IS FLO | 499 | 25 | 3.0% |
| MW1 | 655 | 632 | — |
| MW2 | 633 | 605 | — |
| Incubator Side Chamber | 398 | 50 | **13.7%** |
| Open chamber | 704 | 0 | 0.3% |

**34.9 litres short, 98 g of film. This does not pass** — a quarter of the imager and an eighth of the side chamber stay under 300. Use it only if neither drilling nor two more units is possible, and test those two places with indicator strips.

### 8.4 Option 4, if the blower turns out to reach 50 m³/h — experiment B3

Two units, no new holes, supply `RX_lo` → return `STR_hi` and supply `FLO_lo` → return `STL_hi`, the other four ports (`FLO_hi`, `RX_hi`, `STL_lo`, `STR_lo`) plugged, 1.35 then 1.15 mL/min, 25 °C from 40% RH, six fans.

| Sub-instrument | Mean ppm | Lowest cell | Below 300 |
|---|---|---|---|
| Imager | 332 | 106 | **19.3%** |
| IS RX | 364 | 349 | — |
| IS FLO | 318 | 30 | **33.8%** |
| MW1 | 438 | 407 | — |
| MW2 | 397 | 370 | — |
| Incubator Side Chamber | 365 | 213 | 4.6% |
| Open chamber | 470 | 113 | 0.3% |

**113 litres short, 43 g of film. This does not pass either**, but it is the driest cycle of the four and needs no change beyond the fans.

### 8.5 The fans: where each one goes and which way it blows

![Where every fan sits and which way it blows](figs/fans_where.png)

Four of these fans blow in depth, so a front view alone cannot show their direction. The figure gives both views: looking down on the machine, and looking at its front. Green is a fan the proposal adds, blue one the machine already has, the arrow is the direction air leaves the fan, and a circle means that fan's arrow is in the other panel.

| # | Fan | Size | Centre (x, y, z) | Blows towards | Speed | Delivered |
|---|---|---|---|---|---|---|
| 1 | Corridor fan 1 | 150 mm | (0, −340, −840) | +y, up the corridor from the cabinet 1 end | 3.0 m/s | 156 m³/h |
| 2 | Corridor fan 2 | 150 mm | (0, 3560, 760) | −y, back down the corridor from the cabinet 4 end | 3.0 m/s | 156 m³/h |
| 3 | FLO bay fan | 150 mm | (−300, 1510, −270) | −x, corridor into the FLO bay | 3.0 m/s | 104 m³/h |
| 4 | RX bay fan | 150 mm | (−300, 2460, −190) | −x, corridor into the RX bay | 3.0 m/s | 156 m³/h |
| 5 | RX feed fan | 60 mm | (−650, 2260, −122) | +x, into the IS RX front slot | 2.5 m/s | 24 m³/h |
| 6 | Side-chamber fan | 60 mm | (−270, 349, 149) | into the chamber at its mouth, low down — upwards where the tower leaves only the 71 mm slot (6.9) | 2.5–3.3 m/s | 32 m³/h |
| — | Imager feed fan (**options 2–4 only**) | 60 mm | (−930, 2280, 298) | +x, into the imager's rear slot | 5.0 m/s | 48 m³/h |

The two corridor fans sit at opposite ends and opposite heights, so between them they turn the 3.4 m³ corridor into one slow loop instead of two stalled halves. The two bay fans push corridor air sideways into the FLO and RX bays. The two 60 mm fans are short-range: each has to move air through one opening into one enclosure.

*Options 2, 3 and 4 use fans 1–5 plus the imager feed fan. **Option 1 uses fans 1–6 and no imager feed fan** — with the imager's return port drilled in, that fan is not needed. The centre is the middle of the fan's cell zone in model coordinates; "blows towards" is the direction the air leaves it. Below, the three fans the machine already has, which must keep running.*

| *Fan already in the machine* | *Size* | *Centre* | *Blows towards* | *Delivered* |
|---|---|---|---|---|
| *MW1 rear fan* | *60 mm* | *(−599, 1783, 540)* | *+x, into MW1* | *16 m³/h* |
| *MW2 rear fan* | *60 mm* | *(−599, 1970, 540)* | *+x, into MW2* | *16 m³/h* |
| *FLO backpack fans* | *4 centrifugal* | *(−878, 1070, 40)* | *−x, out of the HEPA cut-out into cabinet 2* | *97 m³/h* |

Three rules about the fans, each learned the hard way:

- **No FLO feed fan.** The one proposed in an earlier revision blew into the backpack, against the direction the FLO's own fans move air.
- **Where the imager feed fan is used at all, it must be 60 mm and run at full speed.** At half the flow the imager reaches 187 ppm; with no fan, 1 ppm; with an 80 mm fan in its place the jet covers the rear slot instead of entering it and the imager drops to 3 ppm. Option 1 drops this fan entirely, because the drilled return replaces it.
- **The RX feed fan stays at 2.5 m/s.** Raising it to 5.0 lifts the RX and MW1 but starves the imager; the two draw on the same bay air.
- **The side-chamber fan is specified at 32 m³/h, about half of the part's free-air maximum.** That setting is the one that has been simulated and it works. Running it faster has *not* been tested on the real chamber geometry — an earlier warning against full speed came from the simplified model with its false dividers and has been withdrawn (6.3).

**A part that fits fan 6.** Sanyo Denki **9RA0648P4J001** — 48 V, 60 × 60 × 25 mm, ball bearing, 4-wire with PWM input and a tachometer, 1.09 m³/min free air, 4.8 W, −20 to 70 °C, UL and TÜV. It is the same family and the same 48 V rail as the media-warmer fans already in the machine, so it runs from the spare PWM channel with no new supply, and 32 m³/h is roughly half of its free-air maximum. Stocked by [Digi-Key](https://www.digikey.com/en/products/detail/sanyo-denki-america-inc/9RA0648P4J001/15668154), [Farnell](https://au.element14.com/sanyo-denki/9ra0648p4j001/dc-axial-fan-60mm-38-8cfm-0-1a/dp/3886248) and [RS](https://uk.rs-online.com/web/p/axial-fans/2368460).

## 9. What is still below 300 ppm

The machine holds **5,109 litres** of air. The clearest way to compare the setups is to ask how much of it is still short after 30 minutes:

| Setup | Air still below 300 ppm | Where it is |
|---|---|---|
| Today, one unit (A1) | 5,029 L — **98.4%** | everywhere |
| B3, 2 units at 50 m³/h | 113 L — 2.2% | 91 L inside the FLO, 7 L inside the imager, 14 L in the open chamber |
| C5, 4 units at 10 m³/h | 8.7 L — 0.17% | 8.5 L is one blind slot; 0.2 L is inside MW1 |
| D7, the same without the side-chamber fan | 12.1 L — 0.24% | 6.4 L inside the FLO, 5.6 L of open chamber |
| E1, the same with the side-chamber fan centred in the mouth | 10.0 L — 0.20% | 7.3 L inside the FLO, 2.7 L of open chamber |
| **E4 — recommended, 2 units with ports into the enclosures and the side-chamber fan offset in the mouth** | **7.7 L — 0.15%** | **4.8 L inside the FLO, 2.9 L of open chamber** |
| E3, the same at 2.0 / 1.8 mL/min | 20.1 L — 0.39% | 15.0 L inside the FLO, 5.1 L of open chamber |
| C12, 2 units, existing ports | 34.9 L — 0.68% | imager 11 L, FLO 8 L, open 16 L |

**Under E4 the remainder is 4.8 L inside the FLO** — its corridor-side lower corner, where the lowest cells reach 94 ppm — **and 2.9 L of open chamber**, nearly all of it the blind slot behind the RX bay. The side-chamber fan closed that pocket outright (1.87 L → 0.01 L). The slot needs a vent or a thin tube whichever setup is built; the FLO corner would close with a third feed point, which is the four-unit setup again.

Under C5, then, two places remain:

| Place | Size | Under C5 | What would fix it |
|---|---|---|---|
| **The blind slot at y ≈ 1650** | **8.5 L short** | **a 30 mm gap 600 mm deep behind the RX bay, open only at its top** | **a vent or a thin tube. A fan does not fit, and the cavity literature puts a gap this narrow out of reach without one** |
| MW1 interior | 0.2 L, 9% of its 1.9 L | mean 435, tenth percentile 305, lowest cells 196 | running the RX feed fan at 5.0 m/s closes it completely (C9: 548 ppm, nothing short) but opens a 3.5 L gap in the imager instead. A speed between the two, or a staged cycle that runs the RX feed hard for part of the dwell, should close both. Not yet simulated — the solver carries vapour on one frozen airflow, so a staged cycle needs two fields in sequence |

Under B3 the same three places that series B ended with are still short: the FLO's corridor-side half (34% of 270 L, lowest cells 30 ppm), the lower part of the imager (19% of 37 L) and the back of the Incubator Side Chamber's middle shelf (5% of 43 L). **C5 clears all three outright** — 857, 846 and 773 ppm with nothing below 300 — which is the main result of series C.

## 10. What to check on the real machine

1. **What can the Puroxia blower actually move?** It decides which of the setups in section 7 to build, and nothing else in this study depends on an unmeasured number as much. Measure the flow out of one port with the unit running.
2. **Weigh the bottle.** The gap between the port arithmetic and the solver is the one place where the physics here is genuinely unsettled: at 27 °C and 20% RH the arithmetic says a 10 m³/h port can carry 0.41 mL/min and the solver says 1.35 mL/min still works, inefficiently. Weighing the solution bottle before and after one cycle, and looking for film around the supply ports, settles it in an afternoon.
3. **Where are the real openings** in the imager and the RX? Every interior number is conditional on the assumed ones. The FLO's front window and backpack cut-out are now measured, so those two are not.
4. **What is inside the FLO.** The model treats its interior as one open volume. If there are partitions or large components in the corridor-side half, the 2.4% that is short under D7 will be worse, not better — and the FLO's return stub should be placed where it can actually draw from that half.
5. **One calibration cycle.** A logged ppm trace from the sealed empty chamber would fix the wall-loss coefficient and turn these numbers from comparisons into predictions.
6. **An indicator matched to the cycle**, rather than BT96.
7. **Raise the profile's Max Flowrate for the conditioning phase.** Every stock profile caps it at 2 mL/min (1.5 for `stack_frame`) while the recommendation conditions at 2.5 for its first 20 minutes. The dwell at 1.9 is already inside the cap. It is a profile field, not a pump limit — the pump reaches 3.8 — but someone has to raise it deliberately. At 2.0 / 1.8 the cycle still passes on every mean and leaves more in the FLO's corridor-side corner. Either way, put a biological indicator there.
7a. **Weigh what comes out, not just what goes in.** The full cycle condenses **322 g of film** (503 g on the longer schedule) — most of the liquid injected. Plan for where that liquid sits and how it is aerated out, and check the two supply ports for pooling.
8. **Check there is wrench clearance for the new ports.** The chamber's ports are threaded camlock fittings turned with a 65 mm flat, not bare holes. The 31 mm bore is what the simulation models and that part is right, but the two drilled stubs need room for the same fitting at the imager's back panel and the FLO's rear wall.
9. **The model is perfectly sealed and the real chamber is taped.** Nothing here can show a leak, so treat every number as the best case for a chamber that is taped properly.
10. **Where does the autoport tower stand, and is the active door really shut?** The whole of 6.9 turns on the chamber having exactly one opening, its front face, with the tower on the far side of the fan. Confirm on the machine that the tower sits at the back against the door and that the door's gasket closes for the cycle; if the tower is forward instead, the fan has to move to the back slot and the chamber will not pass.
11. **Put an indicator at the back of the chamber floor, behind the tower.** It is the single coldest spot in every run of section 6 — 1 ppm with no fan — and it is out of sight.
12. **Prove the imager stub is sealed** before trusting the D7 numbers. With the unit running and the chamber open, smoke or a vane at the imager's rear slot should show air moving *into* the enclosure. If the stub leaks to the bay the arrangement quietly degrades to D3, and the imager drops from 532 ppm to 266 with nothing visible from outside.

## 11. Reproducing it

```
JOURNAL.md          this document
index.html          the web version, with the sliceable 3D view (scripts/mkpage.py)
figs/               three figures per experiment, plus the region map
scripts/            voxelisation, meshing, flow setup, transport solver, figures
results/            summary.json and each experiment's history
geometry/, notes/   the air-void surface, the layout figure, the kill-target research
```

`scripts/voxelise15.py` builds the air mask, `scripts/mkbase.py` and `scripts/mkmesh.sh` build the mesh, `scripts/mkflow.py NAME '<json config>'` writes the flow case, `scripts/solve.sh NAME` runs it, and `scripts/vhp_ccs.py case/NAME TIME res/NAME` runs the vapour transport. `scripts/figs.py` redraws the figures, `scripts/export_web.py` the 3D data and `scripts/mkpage.py` the web page. Every experiment's configuration is in `results/summary.json`.
