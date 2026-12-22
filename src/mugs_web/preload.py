"""Imported once by the run forkserver, so every run child starts warm.

Importing the chain and plotting modules is the big saving; drawing one tiny
figure and one integrator step also pays matplotlib's first-draw set-up (font
cache, text layout) and NumPy's first-call costs once instead of per run.
"""

import numpy as np

from mugs import chain, interaction, plots, selfconsistent  # noqa: F401

_fig = plots.plt.figure(figsize=(1, 1))
_fig.gca().plot([0, 1], [0, 1])
_fig.gca().set_yscale("log")
plots.to_svg(_fig)
interaction.efficiency(0.1, 0.5, 1, interaction.gaussian(15.0), n_electrons=4)
del _fig, np
