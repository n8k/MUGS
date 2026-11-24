"""Physical constants (SI), taken from scipy.constants (CODATA)."""

from scipy import constants as _c

C = _c.c                      # speed of light [m/s]
E_CHARGE = _c.e               # elementary charge [C] (positive)
M_E = _c.m_e                  # electron mass [kg]
MU_0 = _c.mu_0                # vacuum permeability [H/m]
EPS_0 = _c.epsilon_0          # vacuum permittivity [F/m]
MC2_EV = M_E * C**2 / E_CHARGE  # electron rest energy [eV] (~510999 eV)

Q_ELECTRON = -E_CHARGE        # electron charge [C] (negative!)
