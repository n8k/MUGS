"""M9 item 4: what errors in alpha and spread do to the mode that wins (221 runs, three tubes).

    python tools/alpha_mode_batch.py OUTDIR [--workers 6] [--list]

First FZK 140 GHz (7 runs) and W7-X SN6 (4), one text file each, then five mode maps of the MIT
110 GHz tube (42 points each, one CSV each): two with other noise only, alpha 10 percent lower and
higher, 6 percent spread. Compare the maps with research/figures/mit_modemap_097_2026-12-30.csv,
which is the preset's beam with the standard noise. About 8 hours on 6 cores. Run the same command
again to go on after a stop: finished runs are kept. Writes OUTDIR/DONE when all runs are there.

Fixed before the runs (2027-01-01): alpha counts for the MIT map only if it changes the winner at
clearly more points than the noise does; the presets keep their alpha whichever map scores best.
"""

import argparse
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALPHA = 1.45                    # the map's anchor (EGUN); the probe reads 1.33
MAP_POINTS = 42

SINGLE = {f"w7x_sn6_alpha{s}": ["sn6_mode_switch.py", "slow", "--from", "80", "--to", "96", "--rate",
                                "20", "--alpha-scale", s] for s in ("0.90", "0.95", "1.05", "1.10")}
SINGLE |= {f"fzk_{b}T_alpha{s}": ["multimode_checks.py", "fzk", "--b", b, "--depression", "0",
                                  "--spread", "--alpha-scale", s]
           for b, s in [(b, s) for b in ("5.60", "5.62", "5.64") for s in ("0.90", "1.10")]
           + [("5.64", "1.00")]}
MAPS = {"mit_map_draw1": ["--draw", "1"], "mit_map_draw2": ["--draw", "2"],
        "mit_map_alpha0.90": ["--alpha", f"{0.9 * ALPHA:.4f}"],
        "mit_map_alpha1.10": ["--alpha", f"{1.1 * ALPHA:.4f}"],
        "mit_map_spread6": ["--spread", "0.06"]}


def single(out: Path, name: str, cmd) -> bool:
    """One run, its text in NAME.txt once it has finished (NAME.part until then)."""
    done, part = out / f"{name}.txt", out / f"{name}.part"
    if done.exists():
        return True
    extra = ["--csv", str(out / f"{name}.csv")] if cmd[0].startswith("sn6") else []
    with part.open("w") as f:
        code = subprocess.run([sys.executable, str(HERE / cmd[0]), *cmd[1:], *extra], stdout=f,
                              stderr=subprocess.STDOUT).returncode
    if code == 0:
        part.rename(done)
    print(f"{name}: {'done' if code == 0 else f'FAILED, see {part}'}", flush=True)
    return code == 0


def mode_map(out: Path, name: str, opts, workers: int) -> bool:
    path = out / f"{name}.csv"
    with (out / f"{name}.log").open("a") as f:
        subprocess.run([sys.executable, str(HERE / "mit_modemap.py"), str(path), "--workers",
                        str(workers), *opts], stdout=f, stderr=subprocess.STDOUT)
    n = 0
    if path.exists():
        with path.open() as f:
            n = len(list(csv.DictReader(f)))
    print(f"{name}: {n} of {MAP_POINTS} points", flush=True)
    return n == MAP_POINTS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--list", action="store_true", help="print the runs and stop")
    a = ap.parse_args(argv)
    if a.list:
        for name, cmd in [*SINGLE.items(), *((n, ["mit_modemap.py", *o]) for n, o in MAPS.items())]:
            print(f"{name}: {' '.join(cmd)}")
        return
    os.environ["OMP_NUM_THREADS"] = "1"         # one core a run
    a.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex:
        ok = list(ex.map(lambda kv: single(a.out, *kv), SINGLE.items()))
    ok += [mode_map(a.out, n, o, a.workers) for n, o in MAPS.items()]
    if not all(ok):
        raise SystemExit(f"{ok.count(False)} parts are not finished: run the same command again")
    (a.out / "DONE").write_text("all runs finished\n")


if __name__ == "__main__":
    main()
