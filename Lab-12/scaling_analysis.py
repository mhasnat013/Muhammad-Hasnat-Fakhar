
import sys
import matplotlib
matplotlib.use("Agg") # write files; no window needed
import matplotlib.pyplot as plt

def read(name):
    runs = {}
    with open(name) as f:
        for line in f:
            part = line.strip().split(",")
            if len(part) >= 4 and part[0] == "csv":
                p = int(part[1])
                total = float(part[3])
                serial = float(part[4]) if len(part) > 4 else 0.0
                parallel = float(part[5]) if len(part) > 5 else 0.0
                runs[p] = (total, serial, parallel)
    return dict(sorted(runs.items()))

def amdahl(f, p):
    return 1.0 / (f + (1.0 - f) / p)

# Filter out Jupyter notebook arguments (like -f /root/.local/...)
args = [arg for arg in sys.argv[1:] if not arg.startswith('-f') and not arg.endswith('.json')]

out = "analysis"
if "-o" in args:
    i = args.index("-o")
    out = args[i + 1]
    del args[i:i + 2]

# Ensure there is an input file before running
if len(args) > 0:
    fixed = read(args[0])
    scaled = read(args[1]) if len(args) > 1 else None
    # ---- strong scaling: speedup, efficiency, Karp-Flatt ----
    t1 = fixed[1][0]
    ps = list(fixed)
    speedup = {p: t1 / fixed[p][0] for p in ps}
    eff = {p: speedup[p] / p for p in ps}
    print("p T(p) ms S(p) E(p) Karp-Flatt e")
    for p in ps:
        kf = (1.0 / speedup[p] - 1.0 / p) / (1.0 - 1.0 / p) if p > 1 else float("nan")

        # Air University | Dept. of Computer Science | CS426L Lab 12: Performance Analysis, Metrics & Amdahl's Law
        # Page 7 of

        print(f"{p:<4d} {fixed[p][0]:8.1f} {speedup[p]:6.2f} {eff[p]:7.2f} {kf:10.4f}")
    # ---- serial fraction: from the phase times at p = 1, and fitted to the speedups ----
    f_phase = fixed[1][1] / fixed[1][0] if fixed[1][1] > 0 else None
    best_f, best_err = 0.0, float("inf")
    for k in range(0, 10001): # least-squares fit of S(p) = 1 / (f + (1 - f) / p)
        f = k / 10000.0
        err = sum((amdahl(f, p) - speedup[p]) ** 2 for p in ps if p > 1)
        if err < best_err:
            best_f, best_err = f, err
    if f_phase is not None:
        print(f"serial fraction from the phase times at p=1 : f = {f_phase:.4f} "
              f"(limit 1/f = {1 / f_phase:.1f})")
    limit_fit = 1 / max(best_f, 1e-9)
    print(f"serial fraction fitted to the speedups : f = {best_f:.4f} "
          f"(limit 1/f = {limit_fit:.1f})")
    pmax = max(ps)
    grid = [1 + k * (pmax - 1) / 200.0 for k in range(201)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    a1.plot(ps, [speedup[p] for p in ps], "o-", label="measured")
    a1.plot(grid, grid, "k--", alpha=0.5, label="ideal S = p")
    if f_phase is not None:
        a1.plot(grid, [amdahl(f_phase, p) for p in grid],
                label=f"Amdahl, f = {f_phase:.3f} (phases)")
    a1.plot(grid, [amdahl(best_f, p) for p in grid], label=f"Amdahl, f = {best_f:.3f} (fit)")
    a1.set_xlabel("p (threads / processes)")
    a1.set_ylabel("speedup S(p)")
    a1.set_title("Speedup")
    a1.legend()
    a1.grid(True, alpha=0.3)
    a2.plot(ps, [eff[p] for p in ps], "o-", label="measured")
    a2.plot(grid, [amdahl(best_f, p) / p for p in grid], label="Amdahl (fit)")
    a2.axhline(1.0, color="k", linestyle="--", alpha=0.5)
    a2.set_xlabel("p (threads / processes)")
    a2.set_ylabel("efficiency E(p) = S(p) / p")
    a2.set_ylim(0, 1.1)
    a2.set_title("Efficiency")
    a2.legend()
    a2.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out + "_strong.png", dpi=150)
    print("wrote", out + "_strong.png")
    # ---- weak scaling: Gustafson ----
    if scaled and f_phase is not None:
        s1, q1 = fixed[1][1], fixed[1][2] # serial and parallel time of the p = 1 run
        alpha = s1 / (s1 + q1)
        sp = list(scaled)
        # scaled speedup = estimated one-processor time (s1 + p * q1) / measured time on p workers
        sg = {p: (s1 + p * q1) / scaled[p][0] for p in sp}
        weak = {p: scaled[1][0] / scaled[p][0] for p in sp}
        print(f"\nGustafson: serial fraction at p=1 alpha = {alpha:.4f}")
        print("p rows-scale T_scaled ms scaled S Gustafson weak efficiency")
        for p in sp:
            pred = p - alpha * (p - 1)
            print(f"{p:<4d} {p:9d} {scaled[p][0]:12.1f} {sg[p]:9.2f} {pred:10.2f} {weak[p]:12.2f}")
        fig, a = plt.subplots(figsize=(6, 4.2))
        a.plot(sp, [sg[p] for p in sp], "o-", label="measured scaled speedup")
        a.plot(sp, [p - alpha * (p - 1) for p in sp], label=f"Gustafson, alpha = {alpha:.3f}")
        a.plot(sp, [speedup.get(p, float("nan")) for p in sp], "s-",
               label="fixed-size speedup (Amdahl)")
        a.plot(sp, sp, "k--", alpha=0.5, label="ideal S = p")
        a.set_xlabel("p (threads / processes)")
        a.set_ylabel("speedup")
        a.set_title("Scaled speedup (Gustafson)")
        a.legend()
        a.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(out + "_scaled.png", dpi=150)
        print("wrote", out + "_scaled.png")
else:
    print("Please provide input file arguments (e.g., fixed.txt) if running as a script.")