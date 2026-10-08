#!/usr/bin/env python3
"""Revision 1 analysis: GROMACS on Google Colab (Karagol and Karagol).

Reads the GROMACS log files written during the original benchmarks (September and
November 2024) and produces every number and table used in the revised manuscript
and in Supplementary_Information.xlsx (figures: make_figures.py). Nothing is re-simulated.

usage:  python3 analyze_benchmarks.py <folder with Hardware-CHARMM and Hardware-Bench> <out_dir> [TPUv2_Gromacs_MPI_72_Bench.ipynb]
        In the repository: python3 analysis/analyze_benchmarks.py logs tables Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb
"""
import os, re, sys, glob, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parse_gromacs_logs import parse  # noqa: E402

ROOT = sys.argv[1]
OUT = sys.argv[2]
NB_BENCH = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------- metadata
BUILD = {
    "cuda":    "GROMACS 2024.3 source build, CUDA, thread-MPI",
    "cudampi": "GROMACS 2024.3 source build, CUDA + Open MPI",
    "apt":     "GROMACS 2021.4 Ubuntu package, CPU only",
    "mpi72":   "GROMACS 2024.3 source build, Open MPI, 72 ranks × 1 thread",
    "mpi48":   "GROMACS 2024.3 source build, Open MPI, 48 ranks × 2 threads",
    "mpi96":   "GROMACS 2024.3 source build, Open MPI, 96 ranks × 1 thread",
    "mpi":     "GROMACS 2024.3 source build, Open MPI, 4 ranks × 2 threads",
    "m3":      "GROMACS 2024.3 source build, CPU only (OpenMP)",
}
# folder in Hardware-CHARMM -> (runtime, build key, session)
CHARMM = [
    ("A100-CUDA", "A100", "cuda", "s1"), ("A100-MPI", "A100", "cudampi", "s1"),
    ("A100-MPI-1", "A100", "cudampi", "s2"), ("A100-def", "A100", "apt", "s1"),
    ("L4-CUDA", "L4", "cuda", "s1"), ("L4-MPI", "L4", "cudampi", "s1"),
    ("L4-MPI-1", "L4", "cudampi", "s2"), ("L4-def", "L4", "apt", "s1"),
    ("T4-CUDA", "T4", "cuda", "s1"), ("T4-MPI", "T4", "cudampi", "s1"),
    ("T4-MPI-1", "T4", "cudampi", "s2"), ("T4-def", "T4", "apt", "s1"),
    ("TPUv2-MPI-72", "TPU v2 host", "mpi72", "s1"),
    ("TPUv2-MPI-def", "TPU v2 host", "mpi48", "s1"),
    ("TPUv2-def", "TPU v2 host", "apt", "s1"),
    ("CPU-MPI", "CPU", "mpi", "s1"), ("CPU", "CPU", "apt", "s1"),
    ("Apple M3", "Apple M3 laptop", "m3", "s1"),
]
STAGE = {"step6.1_equilibration": "eq1", "step6.2_equilibration": "eq2",
         "step7_1": "prod1", "step7_2": "prod2"}
BENCH = [("A100-CUDA", "A100", "cuda"), ("L4-CUDA", "L4", "cuda"),
         ("T4-CUDA", "T4", "cuda"), ("TPUv2-old-gro", "TPU v2 host", "apt"),
         ("CPU-old-gro", "CPU", "apt"), ("Apple M3", "Apple M3 laptop", "m3")]

rows = []


def add(d, **kw):
    r = dict(d)
    r.update(kw)
    acc = r.pop("acc", {}) or {}
    for k, v in acc.items():
        r["acc_" + k] = v
    rows.append(r)


for folder, runtime, bkey, sess in CHARMM:
    for f in sorted(glob.glob(os.path.join(ROOT, "Hardware-CHARMM", folder, "step*.log"))):
        stem = os.path.basename(f)[:-4]
        if stem not in STAGE:
            continue
        d = parse(f)
        add(d, system="melittin", runtime=runtime, build_key=bkey, build=BUILD[bkey],
            session=sess, config=folder, stage=STAGE[stem], source="log")

# 96-rank attempt: only a combined simulation.log was kept
sim96 = os.path.join(ROOT, "Hardware-CHARMM", "TPUv2-MPI-96", "simulation.log")
if os.path.isfile(sim96):
    cur = None
    for L in open(sim96, errors="replace"):
        m = re.search(r"gmx_mpi mdrun .*-deffnm (\S+)", L)
        if m:
            cur = m.group(1)
        m = re.match(r"Performance:\s+([\d.]+)\s+([\d.]+)", L)
        if m and cur in STAGE:
            add({"file": sim96, "ns_day": m.group(1), "version": "2024.3",
                 "mpi_ranks": "96", "omp": "1"},
                system="melittin", runtime="TPU v2 host", build_key="mpi96",
                build=BUILD["mpi96"], session="s1", config="TPUv2-MPI-96",
                stage=STAGE[cur], source="simulation.log (combined console output)")

for folder, runtime, bkey in BENCH:
    for f in sorted(glob.glob(os.path.join(ROOT, "Hardware-Bench", folder, "**", "bench*.log"),
                              recursive=True)):
        name = os.path.basename(f)[:-4]
        m = re.match(r"bench(MEM|RIB|PEP-h|PEP)-(\d)", name)
        if not m:
            continue
        sysname = {"MEM": "benchMEM", "RIB": "benchRIB", "PEP-h": "benchPEP-h",
                   "PEP": "benchPEP"}[m.group(1)]
        d = parse(f)
        variant = "default mdrun settings"
        if d.get("cmd") and "-ntomp" in d["cmd"] and "-c" in d["cmd"].split():
            variant = "CPU only (GPU not detected)"
        if d.get("cmd") and "-bonded gpu" in d["cmd"]:
            variant = "-pme gpu -update gpu -bonded gpu"
        add(d, system=sysname, runtime=runtime, build_key=bkey, build=BUILD[bkey],
            session="s1", config=folder, stage="run" + m.group(2), variant=variant,
            source="log")

# TPU v2 host MPI runs of the MPI-NAT systems: console output of the public notebook
# Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb (10 Nov 2024); log files not retained.
NB = "notebook output, Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb (10 Nov 2024)"
for sysname, nsd, wall in [("benchMEM", 53.406, 16.181), ("benchRIB", 3.814, 906.131),
                           ("benchPEP-h", 0.328, 5262.045), ("benchPEP", 0.329, 5254.531)]:
    add({"ns_day": nsd, "wall": wall, "mpi_ranks": "72", "omp": "1", "version": "2024.3",
         "nsteps": "5000" if sysname == "benchMEM" else "10000"},
        system=sysname, runtime="TPU v2 host", build_key="mpi72", build=BUILD["mpi72"],
        session="s2", config="TPUv2-MPI-72 (bench)", stage="run1",
        variant="default mdrun settings", source=NB)
for sysname, nsd, wall in [("benchMEM", 18.908, 45.704), ("benchRIB", 3.490, 990.333),
                           ("benchPEP-h", 0.397, 4354.947), ("benchPEP", 0.396, 4361.279)]:
    add({"ns_day": nsd, "wall": wall, "mpi_ranks": "48", "omp": "2", "version": "2024.3",
         "nsteps": "5000" if sysname == "benchMEM" else "10000"},
        system=sysname, runtime="TPU v2 host", build_key="mpi48", build=BUILD["mpi48"],
        session="s2", config="TPUv2-MPI-48 (bench)", stage="run2",
        variant="default mdrun settings", source=NB)

runs = pd.DataFrame(rows)
for c in ["ns_day", "wall", "dt", "nsteps", "steps_stat", "atoms", "mpi_ranks", "omp"]:
    if c in runs:
        runs[c] = pd.to_numeric(runs[c], errors="coerce")
runs["steps_per_s"] = runs["steps_stat"] / runs["wall"]
cmd_n = runs["cmd"].fillna("").str.extract(r"-nsteps\s+(\d+)")[0]
runs["steps_run"] = pd.to_numeric(cmd_n, errors="coerce").fillna(runs["nsteps"])
runs.loc[runs.source == "log", "pinning"] = runs.loc[runs.source == "log", "pinning"].fillna(
    "none reported (threads not pinned)")
runs["file"] = runs["file"].str.replace(ROOT + os.sep, "", regex=False)
runs.to_csv(os.path.join(OUT, "S2_all_runs.csv"), index=False)

# ----------------------------------------------------------- melittin summary
mel = runs[runs.system == "melittin"].copy()
ORDER = [("A100", "cuda"), ("A100", "cudampi"), ("A100", "apt"),
         ("L4", "cuda"), ("L4", "cudampi"), ("L4", "apt"),
         ("T4", "cuda"), ("T4", "cudampi"), ("T4", "apt"),
         ("TPU v2 host", "mpi72"), ("TPU v2 host", "mpi48"), ("TPU v2 host", "mpi96"),
         ("TPU v2 host", "apt"), ("CPU", "mpi"), ("CPU", "apt"),
         ("Apple M3 laptop", "m3")]
summ = []
for rt, bk in ORDER:
    g = mel[(mel.runtime == rt) & (mel.build_key == bk)]
    if g.empty:
        continue
    eq = g[g.stage.isin(["eq1", "eq2"])]
    pr = g[g.stage.isin(["prod1", "prod2"])]
    rec = {"runtime": rt, "build_key": bk, "build": BUILD[bk],
           "n_eq": len(eq), "eq_mean": eq.ns_day.mean(),
           "eq_values": "; ".join("%.3f" % v for v in eq.ns_day),
           "n_prod": len(pr), "prod_mean": pr.ns_day.mean(),
           "prod_sd": pr.ns_day.std(ddof=1) if len(pr) > 1 else np.nan,
           "prod_values": "; ".join("%.3f" % v for v in pr.ns_day),
           "eq_steps_per_s": eq.steps_per_s.mean(), "prod_steps_per_s": pr.steps_per_s.mean()}
    rec["prod_cv_pct"] = 100 * rec["prod_sd"] / rec["prod_mean"]
    summ.append(rec)
summ = pd.DataFrame(summ)
summ.to_csv(os.path.join(OUT, "S3_melittin_summary.csv"), index=False)

# ------------------------------------------------------------ MPI-NAT summary
bench = runs[(runs.system != "melittin")].copy()
bench.to_csv(os.path.join(OUT, "S4_mpinat_runs.csv"), index=False)

# ---------------------------------------------------- wall-time breakdown
GROUPS = [
    ("CPU force computation", ["Force"]),
    ("CPU waiting for GPU", ["Wait GPU NB local", "Wait GPU state copy", "Wait PME GPU gather"]),
    ("GPU task launch", ["Launch PP GPU ops.", "Launch PME GPU ops."]),
    ("Update, constraints, buffer operations",
     ["Update", "Constraints", "NB X/F buffer ops.", "Vsite constr.", "Vsite spread",
      "Reduce GPU PME F"]),
    ("Neighbour search", ["Neighbor search"]),
]


def breakdown(r):
    a = {k[4:]: v for k, v in r.items() if isinstance(k, str) and k.startswith("acc_")
         and pd.notna(v)}
    top = ["Neighbor search", "Launch PP GPU ops.", "Force", "PME GPU mesh",
           "Wait GPU NB local", "Wait GPU state copy", "NB X/F buffer ops.", "Write traj.",
           "Update", "Constraints", "Rest", "Vsite constr.", "Vsite spread"]
    total = sum(a.get(k, 0.0) for k in top)
    out = {}
    used = 0.0
    for name, keys in GROUPS:
        v = sum(a.get(k, 0.0) for k in keys)
        out[name] = v
        used += v
    out["Other"] = max(total - used, 0.0)
    return out, total


bd_rows = []
SEL = [("melittin", ["prod1", "prod2"]), ("benchRIB", ["run1"]), ("benchPEP-h", ["run1"])]
for sysname, stages in SEL:
    for rt in ["A100", "L4", "T4"]:
        g = runs[(runs.system == sysname) & (runs.runtime == rt) & (runs.build_key == "cuda")
                 & (runs.stage.isin(stages))]
        if sysname != "melittin":
            g = g[g.variant == "default mdrun settings"]
        parts = [breakdown(r) for _, r in g.iterrows()]
        if not parts:
            continue
        rec = {"system": sysname, "runtime": rt, "ns_day": g.ns_day.mean(),
               "n_logs": len(parts)}
        for name in [n for n, _ in GROUPS] + ["Other"]:
            rec[name] = float(np.mean([p[0][name] for p in parts]))
        rec["sum_check"] = float(np.mean([p[1] for p in parts]))
        bd_rows.append(rec)
bd = pd.DataFrame(bd_rows)
bd.to_csv(os.path.join(OUT, "S5_wall_time_breakdown.csv"), index=False)

# ----------------------------------------------------------------- cost
RATE = {"A100": 11.77, "L4": 4.82, "T4": 1.84, "TPU v2 host": 1.76, "CPU": 0.13}  # CU/h, Sep 2024
USD_PER_CU = 9.99 / 100.0
# setup = minutes from the start of the GROMACS source download (wget timestamp in the
# notebook output) to the start of the first mdrun (log file), same virtual machine clock
SETUP = [
    ("A100", "cuda", "A100_Gromacs_CUDA_CHARMM.ipynb", "2024-09-22 16:57:05", "2024-09-22 17:19:02"),
    ("L4", "cuda", "L4_Gromacs_CUDA_CHARMM.ipynb", "2024-09-22 17:36:14", "2024-09-22 17:53:01"),
    ("T4", "cuda", "T4_Gromacs_CUDA_CHARMM.ipynb", "2024-09-22 17:36:54", "2024-09-22 17:53:02"),
    ("A100", "cuda", "A100_Gromacs_CUDA_latest.ipynb", "2024-09-22 11:54:26", "2024-09-22 12:06:11"),
    ("L4", "cuda", "L4_Gromacs_CUDA_latest.ipynb", "2024-09-22 09:15:07", "2024-09-22 09:25:37"),
    ("T4", "cuda", "T4_Gromacs_CUDA_latest.ipynb", "2024-09-22 08:49:32", "2024-09-22 09:05:15"),
    ("A100", "cudampi", "A100_Gromacs_CUDA_MPI_CHARMM.ipynb", "2024-09-24 16:03:25", "2024-09-24 16:29:39"),
    ("L4", "cudampi", "L4_Gromacs_CUDA_MPI_CHARMM.ipynb", "2024-09-24 16:04:53", "2024-09-24 16:31:10"),
    ("T4", "cudampi", "T4_Gromacs_CUDA_MPI_CHARMM.ipynb", "2024-09-24 16:08:29", "2024-09-24 16:31:26"),
    ("L4", "cudampi", "L4_Gromacs_CUDA_all_CHARMM.ipynb", "2024-09-23 05:38:09", "2024-09-23 05:54:39"),
    ("T4", "cudampi", "T4_Gromacs_CUDA_all_CHARMM.ipynb", "2024-09-23 05:38:38", "2024-09-23 05:55:02"),
    ("TPU v2 host", "mpi72", "TPUv2_Gromacs_MPI_72_CHARMM.ipynb", "2024-09-24 15:27:04", "2024-09-24 15:38:43"),
    ("TPU v2 host", "mpi48", "TPUv2_Gromacs_MPI_CHARMM.ipynb", "2024-09-24 13:08:10", "2024-09-24 13:14:30"),
    ("CPU", "mpi", "CPU_Gromacs_MPI_CHARMM.ipynb", "2024-09-24 13:20:00", "2024-09-24 13:33:58"),
]
st = pd.DataFrame(SETUP, columns=["runtime", "build_key", "notebook", "download_start",
                                  "first_mdrun_start"])
st["build_min"] = (pd.to_datetime(st.first_mdrun_start) - pd.to_datetime(st.download_start)
                   ).dt.total_seconds() / 60.0
st.to_csv(os.path.join(OUT, "S7_build_times.csv"), index=False)

cost = []
for rt, bk in [("A100", "cuda"), ("L4", "cuda"), ("T4", "cuda"), ("TPU v2 host", "mpi72"),
               ("TPU v2 host", "mpi48"), ("CPU", "mpi"), ("A100", "apt"), ("TPU v2 host", "apt"),
               ("CPU", "apt")]:
    s = summ[(summ.runtime == rt) & (summ.build_key == bk)].iloc[0]
    pr = mel[(mel.runtime == rt) & (mel.build_key == bk) & (mel.stage.isin(["prod1", "prod2"]))]
    # production throughput: simulated time of both stages divided by their combined wall time;
    # the simulated time is nsteps * dt from the log, so the result does not inherit the
    # rounding of the ns/day that GROMACS prints
    sim_ns = pr.nsteps * pr.dt / 1000.0
    if sim_ns.notna().all() and len(sim_ns):
        ns_total = float(sim_ns.sum())
    else:
        ns_total = float((pr.ns_day * pr.wall / 86400.0).sum())
    wall_total = float(pr.wall.sum())
    tput = ns_total / wall_total * 86400.0
    hours = 100.0 / tput * 24.0
    cu = RATE[rt] * hours
    stp = st[(st.runtime == rt) & (st.build_key == bk)].build_min
    build_min = stp.mean() if not stp.empty else np.nan
    build_cu = RATE[rt] * build_min / 60.0 if pd.notna(build_min) else np.nan
    cost.append({"runtime": rt, "build_key": bk, "build": BUILD[bk], "CU_per_h": RATE[rt],
                 "prod_ns_day_combined": tput, "prod_ns_day_mean": s.prod_mean,
                 "hours_per_100ns": hours, "CU_per_100ns": cu, "USD_per_100ns": cu * USD_PER_CU,
                 "ns_per_24h_after_build": tput * (24.0 - (build_min / 60.0 if pd.notna(build_min) else 0.0)) / 24.0,
                 "build_min_mean": build_min, "build_CU": build_cu,
                 "build_USD": build_cu * USD_PER_CU if pd.notna(build_cu) else np.nan,
                 "build_share_of_100ns_pct": 100 * build_cu / cu if pd.notna(build_cu) else np.nan})
cost = pd.DataFrame(cost)
cost.to_csv(os.path.join(OUT, "S6_cost.csv"), index=False)

# ------------------------------------------------------------- hardware table
hw = []
lg = runs[runs.source == "log"].copy()
lg["group"] = np.where(lg.system == "melittin", "melittin", "Max Planck Institute systems")
lg["variant"] = lg["variant"].fillna("default mdrun settings")


def field(g, col):
    vals = g.groupby("system", sort=False)[col].first()
    uniq = sorted(set(str(v) for v in vals.dropna().values))
    if len(uniq) <= 1:
        return uniq[0] if uniq else None
    return "; ".join("%s: %s" % (k, v) for k, v in vals.items() if pd.notna(v))


for (rt, bk, cfg, grp, var), g in lg.groupby(["runtime", "build_key", "config", "group", "variant"], sort=False):
    r = g.iloc[0]
    hw.append({"runtime": rt, "build_key": bk, "config": cfg, "group": grp,
               "system": ", ".join(sorted(set(g.system))), "variant": var,
               "gromacs": r.get("version"), "mpi_library": r.get("mpi_lib"),
               "gpu_support": r.get("gpu_support"), "simd": r.get("simd"),
               "cuda_compiler": r.get("cuda_compiler"), "cuda_driver": r.get("cuda_driver"),
               "cuda_runtime": r.get("cuda_runtime"), "c_compiler": r.get("ccomp"),
               "node": r.get("running_on"), "cpu_brand": r.get("cpu_brand"),
               "cpu_family_model": r.get("cpu_fms"), "gpu": "; ".join(r.get("gpus") or []) if isinstance(r.get("gpus"), list) else r.get("gpus"),
               "ranks": field(g, "mpi_ranks"), "omp_threads": field(g, "omp"),
               "gpu_tasks": field(g, "gpu_map"), "pp_on_gpu": field(g, "pp_gpu"),
               "update": field(g, "update"), "pme": field(g, "pme_gpu"),
               "separate_pme_ranks": field(g, "pme_ranks"), "pinning": field(g, "pinning"),
               "hosts": ", ".join(sorted(set(str(h).rstrip(":") for h in g.host.dropna()))),
               "command_line": r.get("cmd"), "source": "log files"})

# runs without log files
hw.append({"runtime": "TPU v2 host", "build_key": "mpi96", "config": "TPUv2-MPI-96", "group": "melittin",
           "system": "melittin", "variant": "default mdrun settings", "gromacs": "2024.3",
           "mpi_library": "MPI (Open MPI 4.1.2)", "ranks": "96", "omp_threads": "1",
           "pinning": "none reported in the console output",
           "command_line": "mpirun --allow-run-as-root --oversubscribe -np 96 gmx_mpi mdrun -ntomp 1 -v -deffnm <stage>",
           "source": "Hardware-CHARMM/TPUv2-MPI-96/simulation.log (console output; hardware as for TPUv2-MPI-72)"})
if NB_BENCH and os.path.isfile(NB_BENCH):
    nb = json.load(open(NB_BENCH))
    txt = []
    for c in nb["cells"]:
        for o in c.get("outputs", []):
            t = o.get("text") or o.get("data", {}).get("text/plain", [])
            txt.append("".join(t) if isinstance(t, list) else t)
    T = "\n".join(txt)
    info = {}
    for m in re.finditer(r"Command line:\s+gmx_mpi mdrun (.*?-deffnm (bench\S+?)-(\d))(.*?)(?=Command line:|\Z)", T, re.S):
        lay = "mpi72" if m.group(3) == "1" else "mpi48"
        body = m.group(4)
        sysname = m.group(2)
        pme = re.search(r"Using (\d+) separate PME ranks", body)
        host = re.search(r"Hardware detected on host (\S+)", body)
        aff = "Non-default thread affinity set, disabling internal thread affinity" if "Non-default thread affinity" in body else "none reported (threads not pinned)"
        d = info.setdefault(lay, {"pme": {}, "host": set(), "aff": set(), "cmd": "gmx_mpi mdrun " + m.group(1)})
        if pme:
            d["pme"][sysname] = pme.group(1)
        if host:
            d["host"].add(host.group(1).rstrip(":"))
        d["aff"].add(aff)
    for lay, ranks, omp in [("mpi72", "72", "1"), ("mpi48", "48", "2")]:
        if lay not in info:
            continue
        d = info[lay]
        hw.append({"runtime": "TPU v2 host", "build_key": lay,
                   "config": "TPUv2-MPI-%s (bench)" % ranks, "group": "Max Planck Institute systems",
                   "system": "benchMEM, benchPEP, benchPEP-h, benchRIB", "variant": "default mdrun settings",
                   "gromacs": "2024.3", "mpi_library": "MPI (Open MPI 4.1.2)", "ranks": ranks, "omp_threads": omp,
                   "separate_pme_ranks": "; ".join("%s: %s" % kv for kv in sorted(d["pme"].items())),
                   "pinning": "; ".join(sorted(d["aff"])), "hosts": ", ".join(sorted(d["host"])),
                   "command_line": ("mpirun --allow-run-as-root --oversubscribe -np 72 " if lay == "mpi72" else "mpirun --allow-run-as-root ") + d["cmd"],
                   "source": "log files printed in the notebook TPUv2_Gromacs_MPI_72_Bench.ipynb (10 November 2024)"})
hw = pd.DataFrame(hw)
hw.to_csv(os.path.join(OUT, "S1_hardware_software.csv"), index=False)

print(summ[["runtime", "build_key", "eq_mean", "prod_mean", "prod_sd", "prod_cv_pct",
            "eq_steps_per_s", "prod_steps_per_s", "prod_values"]].to_string())
print()
print(bd.round(1).to_string())
print()
print(cost.round(2).to_string())
print()
print(st.round(2).to_string())
