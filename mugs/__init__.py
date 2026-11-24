"""MUGS - Mostly Unified Gyrotron Simulator.

A learning-first, open attempt at chaining gyrotron subsystem models together:
magnet -> electron beam -> cavity -> (later) output and collector.

MUGS-0 modules:
    constants  physical constants
    reference  published benchmark parameters (W7-X 140 GHz gyrotron)
    magnet     coil fields and flux from current loops
    beam       relativistic kinematics and adiabatic beam compression
    orbit      single-electron tracking (relativistic Boris pusher)
    modes      cavity TE-mode cutoff, caustic and beam coupling
"""

__version__ = "0.0.1"
