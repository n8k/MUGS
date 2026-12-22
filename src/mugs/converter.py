"""Q0: the internal quasi-optical converter as a stated loss map (MODEL.md §4.5; PROJECT.md R5c).

The launcher and mirrors turn the cavity's TE_{m,p} output into a Gaussian
beam towards the window. Q0 does not model them: it takes the power leaving
the uptaper and applies stated fractions,

    P_window = (1 − loss) P_in                 power reaching the window
    P_stray  = stray · P_in                    radiated into the tube (relief
                                               window, absorbers), part of loss
    P_qo_ohmic = (loss − stray) P_in           launcher and mirror wall losses
    P_gaussian = gaussian_content · P_window   the useful (Gaussian) part

Defaults from the TH1507 prototype's calorimetric power budget (Table 3 of
[@dammertz_w7x_kit], 922 kW pulse): of 972 ± 48 kW generated, 37 ± 5 kW ohmic
(cavity, launcher and mirrors together), 13 ± 4 kW internal stray radiation,
0.4 kW in the window. The ohmic share of the cavity alone is not given; with
MUGS's ideal-copper cavity loss (1.3 % of the generated power at W7-X) the
converter takes the rest: 3.8 percent of what leaves the uptaper, of which
1.35 percent stray. With a real-copper cavity (about 1.8x ideal) the split
moves, the sum does not. Gaussian content 99 percent is the TH1507U design value
[@avramidis_towards15mw]; it is reported, not booked as a loss: the
non-Gaussian part still passes the window and counts in the output power.
(Before chain 0.4.2: the TH1507U design values, 5 and 1.65 percent.)
"""

from __future__ import annotations

from dataclasses import dataclass

LOSS = 0.038
STRAY = 0.0135
GAUSSIAN_CONTENT = 0.99


@dataclass
class ConverterResult:
    to_window_w: float
    stray_w: float
    ohmic_w: float
    gaussian_w: float


def convert(power_in_w, loss=LOSS, stray=STRAY, gaussian_content=GAUSSIAN_CONTENT) -> ConverterResult:
    if not 0 <= stray <= loss < 1:
        raise ValueError("need 0 <= stray <= loss < 1")
    if not 0 <= gaussian_content <= 1:
        raise ValueError("need 0 <= gaussian_content <= 1")
    to_window = (1 - loss) * power_in_w
    return ConverterResult(
        to_window_w=to_window,
        stray_w=stray * power_in_w,
        ohmic_w=(loss - stray) * power_in_w,
        gaussian_w=gaussian_content * to_window,
    )
