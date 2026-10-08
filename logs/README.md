# GROMACS log files of the paper

`Hardware-CHARMM/<configuration>/step6.1_equilibration.log`, `step6.2_equilibration.log`, `step7_1.log`, `step7_2.log` (and the minimization logs): the two equilibration and two production stages of the melittin system for every configuration, for example `A100-CUDA` (CUDA build with thread-MPI), `A100-MPI` and `A100-MPI-1` (CUDA builds with Open MPI, two sessions), `A100-def` (Ubuntu package), `TPUv2-MPI-72`, `TPUv2-MPI-def` (48 ranks), `TPUv2-MPI-96`, `TPUv2-def`, `CPU`, `CPU-MPI` and `Apple M3`.

`Hardware-CHARMM/A100-MPI/step6.0_minimization.log` is an incomplete log of the minimization in the L4 session and is not used in the analysis. `Hardware-CHARMM/TPUv2-MPI-96/simulation.log` is the console output of the 96-rank run, the only record of that run.

`Hardware-Bench/<configuration>/bench*.log`: the runs of benchMEM, benchRIB, benchPEP-h and benchPEP. The MPI runs of these systems on the TPU v2 host (10 November 2024) are printed in the output of `Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb`.

Each log file records the GROMACS version and build (SIMD level, CUDA and MPI library), the hardware detected on the runtime, the numbers of ranks and OpenMP threads, thread pinning, the tasks assigned to the GPU, the simulation parameters, the cycle and time accounting and the throughput in ns/day. `python3 analysis/analyze_benchmarks.py logs tables Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb` writes Supplementary Tables S1 to S7 from these files, and `python3 analysis/make_figures.py tables figures` draws Figures 1 and 2.
