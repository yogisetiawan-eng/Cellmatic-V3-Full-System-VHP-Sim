# VHP kill target for the CCS10 study (2026-12-18)

- EPA label, STERIS Vaprox (Reg. 58779-4): sterilant / sporicide / bactericide / virucide / fungicide claim at >=250 ppm for 90 min, or >=400 ppm for 30 min, sealed enclosures up to 4000 ft3. https://www3.epa.gov/pesticides/chem_search/ppls/058779-00004-20060925.pdf
- Bionova BT96 (the BI used in the CCS10 tests): G. stearothermophilus ATCC 7953, ~1.3e6 spores, D = 88 s (1.47 min) at 2 mg/L VH2O2, 50 C (lot A50508). Kill time = (log N + 4) x D ~ 15 min at those conditions. Made for STERRAD / V-PRO type sterilisers. https://www.terragene.com/wp-content/uploads/COA-BT96.05-A50508_.pdf
- 2 mg/L ~ 1400-1600 ppm. At ~300 ppm and 25 C, D is several times longer (rate roughly scales with concentration; estimate, not measured).
- Unger-Bimczok 2008 (10.1007/s12247-008-9027-1, abstract only): higher H2O2 and higher humidity speed kill; sub-visible micro-condensation is needed for short kill times.
- Unger-Bimczok 2011 (10.1007/s12247-011-9097-3, abstract only): cavities need entrance >=6 mm and depth <=30 mm; smaller cavities need ~800 ppm and longer cycles.
- Pflug 2008, PDA J 62(2):85 (abstract only): D 0.48 min at 2500 ppm, 0.22 min at 7500 ppm in steam + H2O2.

Working target used in the simulation: every location >=300 ppm (floor 250) held for >=90 min of dwell, i.e. cumulative dose >=22,500 ppm.min; 400 ppm x 30 min as the alternative short-cycle point.
