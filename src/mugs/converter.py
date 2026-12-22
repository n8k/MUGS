"""Q0: the internal quasi-optical converter as a stated loss map (MODEL.md §4.5; PROJECT.md R5c).

The launcher and mirrors turn the cavity's TE_{m,p} output into a Gaussian
beam towards the window. Q0 does not model them: it takes the power leaving
the uptaper and applies stated fractions,

    P_window = (1 − loss) P_in                 power reaching the window
    P_stray  = stray · P_in                    radiated into the tube (relief
                                               window, absorbers), part of loss
    P_qo_ohmic = (loss − stray) P_in           launcher and mirror wall losses
    P_gaussian = gaussian_content · P_window   the useful (Gaussian) part

The fractions are ASSUMPTIONS: no converter data are published for the
TH1507, so the defaults are the TH1507U design values of [@avramidis_towards15mw]
(Table 2 and text): about 5 percent loss between uptaper and window, of which
1.65 percent stray radiation, and 99 percent Gaussian content. The Gaussian
content is reported, not booked as a loss: the non-Gaussian part still passes
the window and counts in the output power.
"""

from __future__ import annotations

from dataclasses import dataclass

LOSS = 0.05
STRAY = 0.0165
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
