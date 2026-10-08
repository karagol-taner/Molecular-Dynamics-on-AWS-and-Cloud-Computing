# Analysis scripts

* `parse_gromacs_logs.py`: reads a GROMACS log file and returns the version, build, hardware, mdrun layout, thread pinning, task assignment, simulation parameters, throughput and the cycle and time accounting.
* `analyze_benchmarks.py`: `python3 analysis/analyze_benchmarks.py logs <output folder> Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb` parses all files in `logs/Hardware-CHARMM` and `logs/Hardware-Bench`, reads the runs of 10 November 2024 from the output of the notebook given as third argument, and writes Supplementary Tables S1 to S7 as CSV files (hardware, software and mdrun settings of each configuration, every log file, melittin summary, Max Planck Institute systems, wall-time breakdown, cost per 100 ns and build time per session).
* `make_figures.py`: `python3 analysis/make_figures.py <tables folder> <figure folder>` draws Figures 1 and 2 of the paper (PNG, PDF and TIFF).

Requirements: Python 3 with NumPy, pandas, Matplotlib and Pillow.
