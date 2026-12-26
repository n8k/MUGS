# Ponomarenko et al. 2024 — TH1507U commissioning at W7-X

**Citation key:** `ponomarenko2024edl`

S. Ponomarenko et al., "Experimental Results of the Novel 1.5-MW-Class
140-GHz Continuous-Wave Gyrotron for the Wendelstein 7-X Stellarator," *IEEE
Electron Device Lett.* 45(12), 2550–2553 (2024), doi 10.1109/LED.2024.3484218.
CC BY 4.0 (short quotes with attribution allowed). Read 2026-12-21; its main
results are in the `th1507u` catalogue entry. This note adds what the entry
does not hold (re-read 2026-12-26).

- **Neutralisation time scale:** the frequency moves rapidly in the first
  about 20 ms of a long pulse, which the authors attribute to neutralisation;
  the slower drift after that (under 350 MHz over 360 s) is thermal expansion
  of the cavity. Example: 140.346 GHz at 20 ms for 77 kV, 40 A, 737 kW in the
  load. No neutralised fraction is given.
- **Power without the body voltage:** in the 1 ms short-pulse tests the body
  voltage pulse sits in the middle of a 3 ms cathode pulse; outside it the
  tube still radiates 15 kW (40 A), 60 kW (50 A) and 150 kW (60 A).
- **Losses above 50 A:** mirror-box and relief-load losses double compared
  with the low-current regime, together with the saturation near 1.3 MW;
  parasitics at 122.6 and 134.9 GHz show from about 55 A. The authors leave
  open whether they come from the cavity or the beam tunnel (compare the
  cavity backward waves of avramidis2021multifaceted and the beam-tunnel
  account of gantenbein2010parasitic).
- **Test stand:** position D5, CW supply to 100 A; single-stage depressed
  collector (negative cathode, positive body, grounded collector); 5.6 T
  cryogen-free Cryomagnetics magnet (WO11660), magnetic axis aligned to the
  bore to better than 0.1 mm; field in the resonator 5.49–5.53 T and pitch
  factor 1.1–1.35 over the TE28,10 region (66–80 kV, 85–86 A main coil,
  2.5–3.6 A gun coil).
- Mode-recovery system: when the mode is lost the voltage is ramped down
  and back up; recovery typically within 1 ms (Fig. 3).
