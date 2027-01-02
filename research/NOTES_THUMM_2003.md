# Notes on Thumm et al. 2003: frequency step-tunable 1 MW gyrotrons in D-band

**Citation key:** `thumm2003dband`

M. Thumm, A. Arnold, E. Borie, G. Dammertz, O. Drumm, R. Heidinger, M. V. Kartikeyan, K. Koppenburg, A. Meier,
B. Piosczyk, D. Wagner, X. Yang (FZK IHM and IMF I, Univ. Karlsruhe IHE, IPP Garching), "Development of frequency
step tunable 1 MW gyrotrons in D-band", Proc. 4th IEEE Int. Vacuum Electronics Conf. (IVEC 2003), Seoul, pp. 30–31
(venue, year and pages from KITopen record 1000001331; the text is the FZK library's HTML version,
https://fzk.bibliothek.kit.edu/zb/veroeff/53878.htm).
- **Licence:** not stated; treated as all rights reserved. Paraphrased, numbers only.
- **Read 2027-01-02** (Nate's pointer). One page, no figures in the HTML version. Its HTML metadata carries a
  wrong title ("Microwave Deicing-System"), an artefact of the library's Word conversion.
- Tube: the FZK 105–140 GHz programme for ASDEX Upgrade; the second tube is `kit-dband-140-te22-8`.

## What it reports

- **Step-tunable TE22,6 tube (recap of refs. 1 and 3):** up to 1.6 MW in 1–5 ms pulses at 48–60 percent with a
  single-stage depressed collector over the whole mode series from 114 to 166 GHz; step tuning at MW level
  between five modes, TE20,6 at 132.6 GHz to TE24,6 at 147.4 GHz, in 1 s steps.
- **ASDEX Upgrade system:** four 1 MW, 10 s tubes with SDC (4 MW). The first is being built by GYCOM-N and works
  at 140 GHz in TE22,10 and at 104 GHz in TE18,7 (the 20.30 mm alternative of borie2002multifrequency), with a
  conventional CVD-diamond window resonant at both frequencies. The second, step-tunable tube is designed for
  TE17,6 at 105 GHz and TE22,8 at 140 GHz (Borie's 17.96 mm cavity) with a CVD-diamond Brewster window.
- **Converter:** dimpled-wall (Denisov-type) launcher and three mirrors, optimised for nine modes from TE17,6 to
  TE23,8 (FZK with IAP). Borie 2002 designed a helical Vlasov cut for nine modes; this is the later choice.
- **Brewster window disk:** a CVD-diamond test disk 1.923 mm thick and 120 mm across has tan δ of about 2e-5 to
  8e-5, median 3.6e-5, uniform over the elliptical area the Brewster window uses. The window needs 120–140 mm;
  a 140 mm disk is in development at Element Six.
- Not stated for the new tubes: voltage, current, field, cavity or beam radius, gun, efficiency.

## For MUGS

- Confirms which of Borie's two cavities went where: TE22,10/TE18,7 for the first (GYCOM) tube, TE22,8/TE17,6
  for the step-tunable one, which matches the catalogue's `kit-dband-140-te22-8`.
- The 3.6e-5 loss tangent is a measured room-temperature value for one disk; not compared with the catalogue's
  window inputs. The Brewster geometry is not modelled (`window.slab` is normal incidence).
- Nothing to run: no new tube parameters.
