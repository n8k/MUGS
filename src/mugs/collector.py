"""K0: single-stage depressed collector, energy bookkeeping (MODEL.md §6.2b, §6.5; PROJECT.md R5a).

Energies are booked as TOTAL energy (kinetic + electrostatic potential,
MODEL.md §0.7), measured from the cathode. Every electron leaves the gun with
e·V_acc. In the cavity part of it is space-charge potential (the beam's
kinetic energy there is e(V_acc − V_sc)), and the RF interaction removes ΔE_j
from electron j. In the collector the beam has spread out and its space-charge
potential is neglected, so electron j arrives with kinetic energy

    K_j = e·V_acc − ΔE_j − e·V_dep            (V_dep: collector below the body)

and is collected if K_j > 0, otherwise reflected back towards the body.

    P_beam  = V_acc · I                         beam power from the supply
    P_spent = P_beam − P_rf                     power left in the spent beam
    P_rec   = V_dep · I_collected               returned to the depression supply
    P_heat  = Σ_collected K_j · I/N             heat in the collector wall
    P_refl  = Σ_reflected (e V_acc − ΔE_j) I/N  carried back by reflected electrons
                                                (deposited in the body; loop L7 off)
    P_spent = P_rec + P_heat + P_refl          exactly

The reflection criterion uses all of an electron's kinetic energy. The real
criterion is the energy ALONG the field in the decelerating gap, where the
magnetic field still holds part of the transverse energy, and the gun's
velocity spreads widen the spectrum: both lower the highest safe depression,
so ``max_depression_v`` here is an upper bound.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class CollectorResult:
    power_beam_w: float
    power_spent_w: float
    power_recovered_w: float
    power_heat_w: float
    power_reflected_w: float
    reflected_fraction: float      # of the beam current
    max_depression_v: float        # highest V_dep with no reflected electron
    spent_min_ev: float            # total energy of the slowest spent electron [eV]
    spent_max_ev: float
    spent_energy_ev: np.ndarray    # e·V_acc − ΔE_j per electron [eV]


def collect(voltage_v, current_a, energy_loss_ev, depression_v) -> CollectorResult:
    """Book the spent beam of an ensemble with per-electron RF energy loss ΔE_j [eV]."""
    loss = np.asarray(energy_loss_ev, dtype=float)
    spent = voltage_v - loss                        # total energy, eV (= V for one electron)
    share = current_a / loss.size                  # current carried per macro-electron
    hit = spent > depression_v
    return CollectorResult(
        power_beam_w=voltage_v * current_a,
        power_spent_w=float(spent.sum() * share),
        power_recovered_w=float(depression_v * hit.sum() * share),
        power_heat_w=float((spent[hit] - depression_v).sum() * share),
        power_reflected_w=float(spent[~hit].sum() * share),
        reflected_fraction=float(1 - hit.mean()),
        max_depression_v=float(spent.min()),
        spent_min_ev=float(spent.min()),
        spent_max_ev=float(spent.max()),
        spent_energy_ev=spent,
    )
