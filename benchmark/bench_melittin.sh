#!/usr/bin/env bash
# Reduced benchmark of the melittin membrane system (22,741 atoms) from
# Karagol T, Karagol A. Benchmarking Source-Compiled GROMACS on Google Colab Runtimes
# for Cloud-Based Molecular Dynamics.
#
# The script prepares one production segment of the CHARMM-GUI protocol (NPT, 2-fs time step,
# same settings as step7_2 in the paper) from the first production segment, runs it REPEATS
# times (default 3) for NSTEPS steps (default 50,000 = 100 ps) with the performance counters
# reset halfway (-resethway), and prints the mean and standard deviation of the throughput.
#
# Run it inside the folder with the CHARMM-GUI GROMACS inputs (charmm-gui-melittin/ in this
# repository), which must contain step7_production.mdp, topol.top, index.ndx, the toppar folder
# and step7_1.gro / step7_1.cpt.
#
# Examples (configurations of Table 1 of the paper):
#   CUDA build, thread-MPI (A100, L4, T4), default mdrun settings:
#       bash bench_melittin.sh
#   CUDA build with Open MPI, one rank (release the default Open MPI binding, see the paper):
#       GMX=gmx_mpi MDRUN="mpirun --allow-run-as-root --bind-to none -np 1 gmx_mpi mdrun" \
#       MDRUN_OPTS="-ntomp 12" bash bench_melittin.sh
#   TPU v2 host, MPI build, 72 ranks x 1 OpenMP thread:
#       GMX=gmx_mpi MDRUN="mpirun --allow-run-as-root --oversubscribe -np 72 gmx_mpi mdrun" \
#       MDRUN_OPTS="-ntomp 1" bash bench_melittin.sh
#   TPU v2 host, MPI build, Open MPI default of one rank per physical core (48 x 2):
#       GMX=gmx_mpi MDRUN="mpirun --allow-run-as-root gmx_mpi mdrun" bash bench_melittin.sh
#   CPU-only runtime, MPI build (4 ranks x 2 OpenMP threads):
#       GMX=gmx_mpi MDRUN="mpirun --allow-run-as-root gmx_mpi mdrun" bash bench_melittin.sh
#   Other settings, e.g. bonded interactions on the GPU (not tested in the paper):
#       MDRUN_OPTS="-bonded gpu" bash bench_melittin.sh
#
# Environment variables: GMX (binary used for grompp, default gmx), MDRUN (mdrun launcher,
# default "$GMX mdrun"), MDRUN_OPTS (extra mdrun options), NSTEPS, REPEATS, START (structure and
# checkpoint to start from, default step7_1).

set -euo pipefail

GMX=${GMX:-gmx}
MDRUN=${MDRUN:-"$GMX mdrun"}
MDRUN_OPTS=${MDRUN_OPTS:-}
NSTEPS=${NSTEPS:-50000}
REPEATS=${REPEATS:-3}
START=${START:-step7_1}

if [[ $MDRUN == mpirun* ]]; then
    # Colab runs as root, and Open MPI refuses to start as root unless this is allowed
    export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
fi

for f in step7_production.mdp topol.top index.ndx "$START.gro" "$START.cpt"; do
    if [[ ! -e $f ]]; then
        echo "Missing $f. Run this script in the CHARMM-GUI gromacs folder that contains $START.gro and $START.cpt." >&2
        exit 1
    fi
done

# Prepared on every run, so that a bench.tpr left by an earlier run with another START or GMX is not reused.
# grompp is a serial program and must not be started through mpirun.
$GMX grompp -f step7_production.mdp -c "$START.gro" -t "$START.cpt" -p topol.top -n index.ndx -o bench.tpr

results=()
for i in $(seq 1 "$REPEATS"); do
    # shellcheck disable=SC2086
    $MDRUN -s bench.tpr -deffnm "bench_rep$i" -nsteps "$NSTEPS" -resethway -noconfout $MDRUN_OPTS
    perf=$(awk '/^Performance:/ {print $2}' "bench_rep$i.log")
    if [[ -z $perf ]]; then
        echo "No Performance line found in bench_rep$i.log" >&2
        exit 1
    fi
    results+=("$perf")
    echo "repeat $i: $perf ns/day"
done

printf '%s\n' "${results[@]}" | awk -v n="$REPEATS" -v opts="$MDRUN $MDRUN_OPTS" '
    { s += $1; ss += $1 * $1 }
    END {
        m = s / n
        # rounding can make the variance of equal values slightly negative, and sqrt of it nan
        v = (n > 1) ? (ss - n * m * m) / (n - 1) : 0
        sd = (v > 0) ? sqrt(v) : 0
        printf "melittin benchmark (%s): mean %.2f ns/day, standard deviation %.2f ns/day, n = %d\n", opts, m, sd, n
    }' | tee -a bench_results.txt

echo "Hardware, task assignment and the cycle and time accounting of each repeat are in bench_rep*.log."
