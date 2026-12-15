"""Run all remaining Track B computation in one go, logging each step's time and exit status.

Steps (in this order; priority per plan.md: R1, R2, R5 first):
  r1 r2 r5 r3 r4 r6   robustness checks       -> results/r*.json
  fig2                phi* vs c figure        -> figures/fig_phi_vs_c.pdf
  fig3                robustness panel        -> figures/fig_robustness_m1.pdf, _m2.pdf
  slow                full test suite including the 5-minute B2 rescan (RUN_SLOW=1)

Usage (from the repo root):
  python3 final/track_b/code/run_remaining.py                 # everything
  python3 final/track_b/code/run_remaining.py r1 r2 fig3      # some steps
  python3 final/track_b/code/run_remaining.py --quick         # smoke run of every step into results/quick/
A step that fails is logged and the run moves on. The log is results/run_log.json (results/quick/ with --quick).
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RESULTS = os.path.join(HERE, "..", "results")
STEPS = ["r1", "r2", "r5", "r3", "r4", "r6", "fig2", "fig3", "slow"]


def command(step, quick, out_dir):
    py = [sys.executable, "-u"]
    q = ["--quick"] if quick else []
    if step in ("r1", "r2", "r3", "r4", "r6"):
        return py + [os.path.join(HERE, "robustness.py"), step, "--out", out_dir] + q, {}
    if step == "r5":
        return py + [os.path.join(HERE, "r5_cycles.py"), "--out", out_dir] + q, {}
    if step == "fig2":
        fig = os.path.join(out_dir, "fig_phi_vs_c.pdf") if quick else os.path.join(HERE, "..", "figures",
                                                                                     "fig_phi_vs_c.pdf")
        return py + [os.path.join(HERE, "fig_phi_vs_c.py"), "--out-fig", fig, "--out-dir", out_dir], {}
    if step == "fig3":
        cmds = []
        for m in (1, 2):
            out = (os.path.join(out_dir, f"fig_robustness_m{m}.pdf") if quick else
                   os.path.join(HERE, "..", "figures", f"fig_robustness_m{m}.pdf"))
            cmds.append(py + [os.path.join(HERE, "fig_robustness.py"), "--m", str(m), "--results", out_dir,
                              "--out", out])
        return cmds, {}
    if step == "slow":
        tests = os.path.join(HERE, "..", "tests")
        return py + ["-m", "pytest", tests, "-q"], ({} if quick else {"RUN_SLOW": "1"})
    raise ValueError(step)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="*", metavar="step", help=" ".join(STEPS))
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    unknown = [s for s in a.steps if s not in STEPS]
    if unknown:
        ap.error(f"unknown steps {unknown}; choose from {STEPS}")
    out_dir = os.path.join(RESULTS, "quick") if a.quick else RESULTS
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, "run_log.json")
    log = []
    if os.path.exists(log_path):                  # keep the log of steps that are not being rerun
        with open(log_path) as fh:
            log = [s for s in json.load(fh)["steps"] if s["step"] not in (a.steps or STEPS)]
    for step in a.steps or STEPS:
        cmds, env = command(step, a.quick, out_dir)
        cmds = cmds if isinstance(cmds[0], list) else [cmds]
        t0, status = time.time(), 0
        print(f"=== {step} ===", flush=True)
        for cmd in cmds:
            status = status or subprocess.call(cmd, cwd=REPO, env={**os.environ, **env})
        log.append(dict(step=step, status=status, seconds=round(time.time() - t0, 1),
                        finished=time.strftime("%Y-%m-%d %H:%M:%S")))
        print(f"=== {step}: {'ok' if status == 0 else f'FAILED ({status})'} in {log[-1]['seconds']} s ===",
              flush=True)
        with open(log_path, "w") as fh:
            json.dump(dict(quick=a.quick, steps=log), fh, indent=1)
    bad = [s["step"] for s in log if s["status"]]
    print("all steps ok" if not bad else f"failed: {bad}", f"(log: {log_path})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
