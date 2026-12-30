# MUGS: Mostly Unified Gyrotron Simulator

**Try it in your browser: [mugs.n8k.org](https://mugs.n8k.org).** Nothing to install.

## What is MUGS?

The Mostly Unified Gyrotron Simulator (MUGS) is an open-source program that simulates a gyrotron, the device that
heats the plasma in many nuclear fusion experiments with powerful millimetre waves.

Give it a tube's shape, magnetic field and electron beam, and it calculates the frequency, power and efficiency.
It comes with 12 published tubes to start from, and every result can be compared with measurements.

- **Unified:** good programs exist for the separate parts of a gyrotron. MUGS links simple models of the parts, from the electron beam to
  the collector, in one chain. Novarese and others set out how such a simulator should fit together
  [@novarese2025integrated].
- **Mostly:** each part starts with the simplest physics that is still correct and is checked before it gets more detail.
  Some parts, such as the electron gun, are still typed in instead of calculated.
- **Honest about its errors:** the [validation page](https://mugs.n8k.org/validation) shows every comparison with published values, including
  the ones MUGS gets wrong (44 good, 14 fair and 12 poor in version 0.9.7).

MUGS is a learning project. **Do not use it to design a real tube.**

## What is a gyrotron?

A gyrotron turns the energy of a beam of electrons into a powerful beam of millimetre waves, up to a million watts or more.
In fusion experiments the waves heat the plasma, a method called Electron Cyclotron Resonance Heating (ECRH).

![A gyrotron cut open lengthwise, with its eight main parts numbered](docs/figures/gyrotron_parts.png)

*Sketch, not to scale.*

1. **Electron gun:** a hot ring releases electrons, and a high voltage (often about 80 000 volts) speeds them up.
2. **Beam tunnel:** the hollow beam of electrons is squeezed as the magnetic field gets stronger.
3. **Superconducting magnet:** makes the electrons spiral. Its strength sets how fast they go round, and so the frequency of the waves.
4. **Cavity:** a metal tube a few centimetres wide where the waves build up. The electrons give them energy here.
5. **Launcher:** turns the complicated wave pattern of the cavity into a simple beam.
6. **Mirrors:** shape the wave beam and steer it out of the electrons' way.
7. **Diamond window:** lets the waves out and keeps the vacuum in.
8. **Collector:** catches the used electrons. In many tubes a voltage slows them first and recovers part of their energy.

### How do the electrons give up energy?

![Electrons on their orbits at three places in the cavity: evenly spread, gathering on one side, and bunched on smaller orbits](docs/figures/phase_bunching.png)

*Top: the hollow beam seen end on, with a few electrons on each orbit. Bottom: 24 electrons on one orbit, calculated by MUGS. The picture
turns with the wave, and the dashed circle is the orbit they start on. The top row is drawn for a simple ring-shaped wave.*

- **Entering the cavity:** the electrons go round at the same speed but are spread evenly round their orbits. As many gain
  energy from the wave as lose it, so nothing is gained overall.
- **Falling into step:** by Einstein's relativity, an electron that loses energy gets lighter and goes round faster. One that gains
  energy goes round more slowly. So they gather on one side of the orbit.
- **Giving up energy:** the field is set so that this bunch sits where the wave slows it down. Most electrons then lose energy together, their
  orbits shrink, and the wave grows. In this example they give up 63 % of the energy of their circling motion.

## How to install and try the simulator

### Recommended specifications

| Use | Processor cores | Memory | Time |
|---|---|---|---|
| One run, or the web app for one person | 2 | 2 GB | about 15 to 40 seconds a run |
| Batch runs (sweeps, validation) | 6 or more | 8 GB | minutes to hours |
| Several waves competing over time (MUGS-4) | 1 per run | 1 GB per run | 10 minutes to 9 hours a run |

No graphics card is needed. One run used about 200 MB of memory and 15 seconds (Wendelstein 7-X tube) or 41 seconds (Massachusetts Institute of Technology (MIT) tube, 110 gigahertz (GHz))
on a 2.3 GHz server processor.

### Install and run with Nix (recommended)

[Nix](https://nixos.org/download/) installs the exact versions MUGS is tested with. It needs Linux on an Intel, AMD or 64-bit ARM processor, with
[flakes](https://wiki.nixos.org/wiki/Flakes) switched on. On Windows, use Windows Subsystem for Linux.

```bash
nix run github:n8k/MUGS#mugs-web        # the web app: open http://127.0.0.1:8000
```

To work with the code or run it from the command line:

```bash
git clone https://github.com/n8k/MUGS.git && cd MUGS
nix develop                             # a shell with everything MUGS needs
python -m mugs_web                      # the web app
python -m mugs run --out results        # one run, stored in results/
python -m mugs run --tube mit-110-te22-6 --out results     # another tube
pytest                                  # the tests (about 20 to 30 minutes)
```

### Other ways to install (unofficial)

These may work but are not part of the automatic tests.

**Python's own package tools** (Python 3.11 or newer; also the way to try it on macOS):

```bash
git clone https://github.com/n8k/MUGS.git && cd MUGS
python3 -m venv .venv && source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -e ".[web,dev]"
python -m mugs_web
```

Keep the `-e`. Without it the list of tubes is not installed and MUGS cannot start from a preset.

## Components

<details>
<summary><b>What has been built: MUGS-0 to MUGS-4, and the parts around them</b></summary>

### MUGS-0: magnet, beam and wave patterns

- Calculates the magnetic field of a set of coils and follows a single electron through it.
- Works out how the beam is squeezed and how fast it spirals. The ratio of circling to forward speed is called the pitch factor.
- Finds which wave patterns fit in the cavity. They are called Transverse Electric (TE) modes and named by two numbers, such as TE28,8.
- Code: `magnet`, `beam`, `orbit`, `modes`. Try it: `python examples/mugs0_chain.py`

Checked on the 140 GHz tube of the Wendelstein 7-X (W7-X) fusion experiment, which runs in TE28,8:

| Quantity | MUGS-0 | Published |
|---|---|---|
| TE28,8 cutoff for R = 20.48 mm | 140.02 GHz | 140 GHz |
| Pitch factor at cavity (tracked orbit from gun end) | 1.293 | 1.3 (input) |
| Beam guiding-centre radius at cavity (tracked) | 10.10 mm | 10.1 mm |
| First co-rotating coupling maximum | 10.04 mm | beam radius 10.1 mm |

**Read these honestly.** The orbit rows check *self-consistency* (orbit tracking
agrees with adiabatic theory when given the published α and radius), not a
prediction. The magnet geometry is **invented**, just tuned to the published
cavity (5.56 T) and gun (0.237 T) fields, and it has no flat-top over the cavity.
The coupling-maximum row is a genuine independent check: the published beam
radius sits on the first maximum of the computed coupling factor.

![MUGS-0 chain](mugs0_chain.png)

### MUGS-1: the empty cavity

- Finds the frequency at which the cavity rings with no beam in it, and the shape of the wave along it.
- Finds the quality factor (Q): how long the cavity holds on to a wave before it escapes.
- Handles real cavities with sloping and rounded walls, and coaxial cavities (with a metal rod down the middle).
- Code: `cavity`, `coax`. Try it: `python examples/mugs1_cavity.py`

The solver is validated in `tests/test_mugs1.py`: an exact closed resonator
(to 1e-10), an open step cavity solved independently, an energy-balance Q, and
independence from the output-guide length.

Cavity geometry, all published [@dammertz_w7x_kit; @gantenbein_w7x_iaea]:
2.5° linear downtaper over 16.5 mm, 14.5 mm cylindrical part at R = 20.48 mm,
15.0 mm non-linear uptaper starting at 3°, transitions rounded over 4 mm
(input) and 6 mm (output).

| Quantity | MUGS-1 | Published (cold cavity) |
|---|---|---|
| Frequency | 140.201 GHz | 140.3 GHz (short pulse) |
| Diffractive Q | 854 | 855 (cold-cavity calculation) |

**Read these honestly.** Two things are not published and are modelled:
the uptaper's shape after its initial 3° (ending it at 2° or 5° moves Q by
about 1 %), and how "rounded over a length of 4/6 mm" is drawn (here a parabola
centred on each corner). Q depends strongly on the rounding: 950 at 3/5 mm,
758 at 5/7 mm, 1203 with sharp corners. So the Q match supports this reading
of the papers but is not an independent check of it. The frequency is 0.07 %
low; a 15 µm smaller radius would close it (−6.8 MHz per µm), within what the
published 20.48 mm can resolve.

![MUGS-1 cavity](mugs1_cavity.png)

### MUGS-2: the beam in a fixed wave

- Sends the beam through a wave of a given shape and strength and adds up the energy the electrons lose.
- Gives the efficiency at each magnetic field, and the start current: the smallest beam current that makes the wave grow.
- Compares the start currents of neighbouring modes, to see which could start instead.
- Code: `interaction`, `linear`.
- Checked against Danly and Temkin's published efficiencies [@danly1986generalized]: 0.714 against 0.72 at the second harmonic, and within 0.01 at the third to
  fifth. The start current matches their formula to 0.1 %.

### MUGS-3: beam and wave together

- Lets the beam change the wave and the wave change the beam until the two agree. This gives the real output power, frequency and efficiency.
- Follows the energy through the rest of the tube: losses in the walls, launcher, mirrors and window, and what the collector recovers.
- Can use a more exact, fully relativistic model of the electrons.
- Code: `selfconsistent`, `relativistic`, `converter`, `window`, `collector`.
- Checked on W7-X: highest output 1.00 megawatt (MW), against 1.0 MW measured.

### MUGS-4: start-up and competing waves

- Follows the waves through time as the voltage, current or magnetic field changes.
- Lets several modes compete, and shows which one the tube ends up in.
- Can take hours a run, so it runs from the command line and not on the website.
- Code: `timedep`, `modemap`. Try it: `python -m mugs timedep timedep/<file>.toml --out results`
- **Good so far:** with one mode it settles on the same answer as MUGS-3.
- **Not good so far:** it matches 12 of the 42 points in a measured map of the MIT 110 GHz tube, where the target was 70 %.
  Runs with several modes are being repeated after a bug fix in version 0.9.7 (see [`TODO.md`](TODO.md)).

### Around the simulator

- **Web app** (`mugs_web`): run a tube from a form, and see stored results and the validation page. Every run is also available as data
  at `/api/run`.
- **Tube catalogue** (`data/gyrotrons.toml`): 12 published tubes, each with its sources and its assumed values marked.
- **Batch runs:** many settings in one go, each stored with its inputs, results and plots.

```bash
python -m mugs sweep sweeps/w7x_field_current.toml --out results --jobs 6
python -m mugs list results
python -m mugs validate --jobs 6        # MUGS against published values
```

How the batch runs reach the website is described in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`PIPELINE.md`](PIPELINE.md).

</details>

## Roadmap

**Next, as proposed (details in [`docs/PROJECT.md`](docs/PROJECT.md)):**

- **Electron gun:** calculate the beam from the gun's shape and voltages, instead of typing in the pitch factor.
- **Window reflections:** include waves that bounce back into the cavity from the window.
- **Choosing a mode:** suggest which TE mode a new tube should use for a given frequency and power.

**Later, not yet planned:**

- Where the used electrons land in the collector, and how hot it gets.
- The launcher and mirrors in detail.
- How the cavity warms up, changes shape and shifts the frequency.

## Layout

```
src/mugs/       the simulator
src/mugs_web/   the web app
data/           tube catalogue and published measurements
examples/       short scripts to run first
sweeps/         batch runs
timedep/        MUGS-4 runs
tests/          automatic checks
tools/          scripts for single studies and upkeep
research/       notes on each paper and each investigation
docs/           plan (PROJECT), software design (ARCHITECTURE), physics (MODEL), sources (BIBLIOGRAPHY)
deploy/         how the website is run
LEARNING.md     the physics to learn, in order
TODO.md         open work
```

## Sources

All sources are in [`docs/references.bib`](docs/references.bib) and [`docs/inbox/`](docs/inbox). The text cites them by key, such as
`[@novarese2025integrated]`, and each entry records how far it has been checked. [`docs/BIBLIOGRAPHY.md`](docs/BIBLIOGRAPHY.md)
explains how this works.

## Citing

See [`CITATION.cff`](CITATION.cff). Please give the version you used.

## License

Released under the MIT license: see [`LICENSE`](LICENSE).
