# Cellmatic V3 (CCS10) full-system VHP — the short version

## 1. The answer

**What to build:** 2 Puroxia units, 6 added fans and 2 new drilled holes, one in the imager and one
in the IS FLO.

**What to decide first:** whether both holes may be drilled. Then three positions need an answer:
the IS FLO hole, the FLO bay fan and the IS RX feed fan ([section 4](#4-decide-these-before-cutting-or-mounting)).

**Result:** in the simulation, every enclosed space averages above the 300 ppm target for the whole
110-minute cycle. A small part, 14.2 of 5,109 litres of air, stays below it.

**If drilling is not allowed:** use 4 Puroxia units on the 8 existing ports. Two units without both
holes do not pass.

![](figs/hero.png)

*Fig. 1 — ppm in each part of the machine after 30 minutes. Green passes, red and orange fail. Left:
the cycle as it runs today. Right: the recommended setup. In the "today" run the IS FLO's own fan was
off, so its numbers inside the instruments are only a guide. The 183 ppm for the open chamber is
solid.*

### Words used on this page

| Word | Meaning |
|---|---|
| **VHP** | hydrogen peroxide vapour, the gas that kills the germs |
| **Puroxia** | the machine that makes the vapour and blows it into the chamber |
| **ppm** | parts per million: how much of that gas is in the air. The target is at least 300 ppm everywhere for 90 minutes |
| **Litres short** | how much of the machine's 5,109 litres of air is still below 300 ppm. Lower is better |
| **IS FLO, IS RX** | the two instrument shelves, in cabinets 2 and 3 |
| **Imager** | a closed box in the IS RX bay |
| **INC side chamber** | the space beside the incubator that holds its active door and the autoport tower, the lift that hands over plates. The figures call it "Incubator Side Chamber" |
| **STACK corridor** | the long open space where the STACK arm moves, through all four cabinets |
| **Supply, return** | gas enters through a supply port and goes back to the Puroxia through a return port |

## 2. Why today's cycle fails, and what fixes it

Today one Puroxia unit runs the whole machine. The open chamber settles at 183 ppm and stays there.
No part of it reaches 300 ppm.

1. **One unit is not enough.** The walls (52 m²) absorb the gas as fast as one unit makes it. Running
   longer does not help. Feeding the gas in at more places does.
2. **The gas does not get inside closed boxes by itself.** The imager and the IS FLO are boxes inside
   the chamber. Drilling a hole in each box and using it as the return pulls fresh gas through the
   whole box.
3. **The gas spreads in the first ten minutes.** The next 90 minutes give it time to kill, not more
   reach. What limits a longer cycle is the 250 mL bottle and the liquid film that forms.

## 3. What to build

| # | Part | What to do |
|---|---|---|
| 1 | **Imager** | Drill one 31 mm hole through the back panel at (−881, 2314, 344). Run a **sealed** 120 mm tube from it out through the cabinet skin. This is the most important change, and the tube must not leak |
| 2 | **IS FLO** | One 31 mm hole through the rear wall, with a 90 mm sealed tube. Simulated at (−911, 994, 44). **Do not drill there yet**, see section 4 |
| 3 | **Existing ports** | Keep `STL_lo` and `STR_lo`, low on the two end walls, as the supplies. Plug the other six |
| 4 | **Four 150 mm fans** | Two in the STACK corridor, one blowing into each instrument bay. Positions are in the [fan table](journal.html#85-the-fans-where-each-one-goes-and-which-way-it-blows) |
| 5 | **One 60 mm fan for the IS RX** | If this fan stops, the IS RX fails. It is the only added fan like that, so make the cycle stop when it stops |
| 6 | **One 60 mm fan in the INC side chamber** | In the mouth, in the lowest 90 mm, blowing up, 32 m³/h. It goes in front of the autoport tower, not behind it |
| 7 | **Fans already in the machine** | Keep the FLO backpack fans and the two media warmer fans running. Switch off and seal the STACK and IS RX instrument fans, as today |

The imager does not need its own fan. The drilled hole does that job.

| Puroxia setting | Value |
|---|---|
| Units | 2, each with its blower at 10 m³/h, as today |
| Unit 1 | supply `STL_lo`, return from the imager hole |
| Unit 2 | supply `STR_lo`, return from the IS FLO hole |
| Step 1, fill the chamber | **2.5 mL/min per unit for 20 min**. The profile limit is 2 mL/min, so raise it for this step. The pump can reach 3.8 |
| Step 2, hold the level | **1.9 mL/min per unit for 90 min**. This is inside the limit |
| Liquid used | **221 mL per unit**, so one 250 mL bottle each and no change during the cycle |
| Total time | 110 min |
| Other settings | 35% H₂O₂, vaporiser at 125 °C, chamber at 27 °C, starting from 20% humidity |
| Safety limits | 65% humidity and 1000 ppm. The simulation stays below both |

**Where the 14.2 litres are:** 8.3 in the lower corner of the IS FLO on the corridor side, and 5.9 in
the open chamber. About 322 g of the vapour turns back into liquid film.

**What this run leaves out:** the autoport tower. With the tower, only the first 30 minutes have been
simulated. They leave 13.4 litres short.

## 4. Decide these before cutting or mounting

1. **May both the imager and the IS FLO be drilled?** If not, plan for four Puroxia units.
2. **Where can the IS FLO hole go?** The simulated position is inside the FLO's filtered air outlet
   (HEPA). It needs a new position and a new simulation.
3. **Which fan fits the FLO bay?** The 150 mm fan is too big for the gap, which is about 110 mm wide.
   Use a narrower fan with the same 104 m³/h, or find a new position and simulate it again.
4. **Where does the IS RX feed fan go, and which way does it blow?** The simulated position is inside
   the IS RX body, and from there it blows out of the front slot, not into it.

## 5. Other options

These numbers are after 30 minutes, so compare them with each other and not with the 14.2 litres of
the full cycle.

| Option | Units | Holes drilled | Litres short | Verdict |
|---|---|---|---|---|
| **Recommended** | **2** | imager and IS FLO | **7.7** | **build this** |
| No drilling | 4 | none | 8.7 | works, but needs two more units |
| One hole | 2 | imager only | 23.6 | the IS FLO stays short |
| Four fans instead of six | 2 | imager and IS FLO | 31.9 | does not pass |
| Drill only the STACK frame | 2 | two in the roof | 34.6 | no better than no holes |
| Two units, no drilling | 2 | none | 34.9 | does not pass |

So the choice is **two units with two holes, or four units with no holes.** The other ports all open
into air that already passes. None of them reaches inside the imager.
[More detail](journal.html#612-two-units-without-drilling-the-instrument-shelves).

## 6. See it in 3D

Start with **Experiment E17**, the recommended setup over the whole cycle. **Experiment A1** is today's
cycle. **Experiment C5** is four units with no drilling.

<!--VIEWER-->

## 7. Check these on the real machine

The simulation is a best case. It has no leaks, and the rate at which the walls absorb the gas has
not been measured. Trust the comparison between setups more than the exact ppm.

1. **Measure the Puroxia blower airflow.** The simulation assumes 10 m³/h, and everything depends
   on it.
2. **Check that the imager tube does not leak.** Air at the imager's rear slot must move into the box.
   With a leak, the imager drops from 532 to 266 ppm and nothing shows from outside.
3. **Weigh the bottle, and look for liquid at the supply ports.** Expect about 322 g of film.
4. **Put an indicator (a test strip or spore sample) behind the autoport tower,** on the floor of the
   INC side chamber. It is the coldest spot. Also confirm that the tower stands at the back and the
   door is shut.
5. **Use an indicator made for this cycle.** BT96 is made for 1,500 ppm at 50 °C. At 300 ppm and 27 °C
   the same kill takes about an hour. That may be why strips and spore tests have disagreed.

The other seven checks are in the [full journal](journal.html#10-what-to-check-on-the-real-machine).

## 8. Where to find the details

| To learn about | Read |
|---|---|
| Why the target is 300 ppm | [1. What has to be achieved](journal.html#1-what-has-to-be-achieved) |
| The machine and its eight ports | [2. The machine](journal.html#2-the-machine) |
| How the simulation works | [3. How the simulation works](journal.html#3-how-the-simulation-works) |
| Every run, one change at a time | [4. The experiments](journal.html#4-the-experiments) |
| What new holes add | [5. Series D](journal.html#5-series-d-what-new-ports-buy) |
| The INC side chamber, the full cycle, the number of fans | [6. Series E](journal.html#6-series-e-the-side-chamber-and-the-rate-the-machine-allows) |
| The sixteen lessons in one list | [7. Why it fails, and what fixed it](journal.html#7-why-it-fails-today-and-what-fixed-it) |
| All build options and the fan table | [8. The recommendation](journal.html#8-the-recommendation) |
| Which spots are still short | [9. What is still below 300 ppm](journal.html#9-what-is-still-below-300-ppm) |
| All the checks | [10. What to check](journal.html#10-what-to-check-on-the-real-machine) |
| The scripts | [11. Reproducing it](journal.html#11-reproducing-it) |
