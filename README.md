# Molecular Dynamics on Cloud Computing

Molecular Dynamics on Google Compute Engine, AWS (Amazon Web Services), and other Cloud Computing services

This repository accompanies our paper in the *Journal of Computer-Aided Molecular Design*, [*Benchmarking Source-Compiled GROMACS on Google Colab Runtimes for Cloud-Based Molecular Dynamics*](https://doi.org/10.1007/s10822-026-00988-y), which benchmarks GROMACS on the GPU, TPU, and CPU runtimes of Google Colab; the section [Reproducing the benchmarks of the paper](#reproducing-the-benchmarks-of-the-paper) describes the files that belong to it.

DOI/Cite:

[Karagöl, T., & Karagöl, A. (2026). Benchmarking Source-Compiled GROMACS on Google Colab Runtimes for Cloud-Based Molecular Dynamics. *Journal of Computer-Aided Molecular Design*, 41(1), 7.](https://doi.org/10.1007/s10822-026-00988-y)

Full-text view (Springer Nature SharedIt): [https://rdcu.be/ptoSzBNEzxha](https://rdcu.be/ptoSzBNEzxha)

Behind the Paper (Springer Nature Research Communities): [Opening Molecular Dynamics to Any Lab with a Browser: Benchmarking Source-Compiled GROMACS on Google Colab](https://communities.springernature.com/posts/opening-molecular-dynamics-to-any-lab-with-a-browser-benchmarking-source-compiled-gromacs-on-google-colab)

or 

[![DOI](https://zenodo.org/badge/761850636.svg)](https://zenodo.org/doi/10.5281/zenodo.10751372)

#### Latest update (Oct 18, 2025) : 
You can also check our gmx_MMPBSA workflow for Jupyter notebooks: [gmx_MMPSA_conda_Jupyter_colab on GitHub](https://github.com/karagol-taner/gmx_MMPSA_conda_Jupyter_colab)

## Overview
Molecular dynamics (MD) simulations are a powerful computational tool used in various fields of science, including chemistry, biology, and materials science. GROMACS is a widely used open-source molecular dynamics simulation software designed for biochemical molecules.

Molecular Dynamics simulations traditionally relied on costly on-premises infrastructure like supercomputers or clusters for High-Performance Computing (HPC). However, in recent years, there's been a significant shift towards utilizing computing resources provided by commercial cloud providers. This shift is driven by the flexibility and accessibility these platforms offer, irrespective of an organization's financial capacity. 

Popular platforms such as Google Compute Engine and AWS now provide scalable computing infrastructure. Researchers can harness these cloud resources to conduct Molecular Dynamics simulations efficiently, without the constraints of traditional on-premises setups. This transition empowers researchers with greater flexibility and cost-effectiveness in their computational work. Monitoring and managing usage is crucial for optimizing costs, and cloud providers often offer tools and calculators to help users estimate expenses based on their specific requirements.This repository demonstrates how to use compute engine resources like AWS cloud computing and Google Compute Engine to accelerate molecular dynamics simulations, enabling researchers to tackle larger and more complex systems while optimizing costs and scalability. 

Another alternative to these platforms is Google Colab, which offers GPU and TPU resources in an easily accessible, cloud-based environment. Colab’s simplicity makes it a game-changer for students, educators, and researchers, democratizing access to computational resources. This repository shows how to run GROMACS simulations on Google Colab with GROMACS compiled from source with CUDA support, which ran our 22,741-atom membrane benchmark 16 to 26 times faster than the Ubuntu package. It addresses Colab-specific challenges, such as session timeouts and GPU availability, by running simulations inside Google Drive folders, from which interrupted runs are resumed. It also describes CUDA and MPI builds of GROMACS and compares the GPU runtimes with the TPU v2 runtime, whose host CPUs GROMACS can use but not its TPU.

## Instructions
- **For Google Compute Engine (Google Cloud): [Instructions for Google Compute Engine](instructions_for_gce.md)**
- **For AWS: [Instructions for AWS ](instructions_for_aws.md)**
- **For Google Colab: [Instructions for Colab](instructions_for_colab.md)**

This information is provided without any advice, recommendations, or guarantees.

Our paper explores:

**GPU-enabled GROMACS on Colab**: GROMACS compiled from source with CUDA support ran a 22,741-atom membrane system 16 to 26 times faster than the Ubuntu package, which runs only on the CPU.

**Session Management Solutions**: Saving all output to Google Drive and resuming interrupted simulations from their checkpoints.

**GPU and TPU runtimes**: GROMACS cannot use TPUs; the TPU v2 runtime is useful only as a 96-thread CPU node. The GROMACS log files show whether a run is limited by the CPU or the GPU.

## Reproducing the benchmarks of the paper

The benchmarks in the paper were run on the Google Colab runtimes of September 2024; the runs of the Max Planck Institute systems with MPI builds on the TPU v2 runtime were added in November 2024. All runtimes were used with the High-RAM option, which gave the T4 and CPU-only runtimes eight hardware threads and the L4 and A100 runtimes 12; a standard T4 runtime had two in October 2026.

### Contents

| Folder | Contents |
|---|---|
| `Colab-tests/` | The notebook of every benchmark in the paper, with its output, kept unchanged as a record. A note at the top of each notebook explains what has changed on current runtimes. |
| `Colab-tests/run-scripts-2024/` | The run scripts called by these notebooks (`README-bench*`), as used in 2024. |
| `Colab-codes/` | Template notebooks and run scripts. `README-MPI-72` now starts `gmx grompp` without `mpirun`. |
| `Colab-codes/maintained/` | `GROMACS_on_Colab_2026.ipynb`, the maintained notebook for current Colab runtimes. It builds GROMACS 2026.3 with the CUDA 13 toolkit of the runtime, installs the CUDA build of the conda-forge package, runs the reduced benchmark with both, runs the protocol of the paper on Google Drive with a resume test, and runs the Max Planck Institute systems. |
| `charmm-gui-melittin/` | CHARMM-GUI GROMACS input files of the melittin membrane system (22,741 atoms), and `step7_1.gro` and `step7_1.cpt` for the reduced benchmark. |
| `benchmark/` | `bench_melittin.sh`, a reduced benchmark of the melittin system (three repeats with `-resethway`). |
| `scripts/` | `resume_production.sh`, which resumes interrupted simulations from Google Drive. |
| `logs/` | The GROMACS log files of all runs reported in the paper (`Hardware-CHARMM/` for the melittin system, `Hardware-Bench/` for the Max Planck Institute systems). |
| `Supplementary_Information.xlsx` | Supplementary Tables S1 to S7 of the paper. |
| `analysis/` | The Python scripts that parse the log files and produce the tables and figures of the paper. |

### Versions used in the paper

* GROMACS 2021.4 from the Ubuntu 22.04 repositories (`apt-get install -y gromacs`): SSE4.1, thread-MPI, no GPU support.
* GROMACS 2024.3 compiled from source with GCC 11.4.0 and `-DGMX_BUILD_OWN_FFTW=ON`. CUDA builds used the CUDA 12.6 toolkit (nvcc 12.6.68) installed by `apt-get install cuda`, with NVIDIA driver 535.104.05 (CUDA 12.2) of the runtime. MPI builds used Open MPI 4.1.2 (`mpi-default-bin`, `mpi-default-dev`). CMake selected AVX_512 on Cascade Lake and Skylake hosts and AVX2_256 on Broadwell and AMD hosts.

| Notebook | Runtime | GROMACS installation | Runs |
|---|---|---|---|
| [`A100_Gromacs_CUDA_CHARMM`](Colab-tests/A100_Gromacs_CUDA_CHARMM.ipynb) | A100 | 2024.3, CUDA, thread-MPI | melittin (`README-bench`) |
| [`A100_Gromacs_CUDA_all_CHARMM`](Colab-tests/A100_Gromacs_CUDA_all_CHARMM.ipynb) | A100 | 2024.3, CUDA + Open MPI | melittin (`README-bench-12-f`) |
| [`A100_Gromacs_CUDA_MPI_CHARMM`](Colab-tests/A100_Gromacs_CUDA_MPI_CHARMM.ipynb) | A100 | 2024.3, CUDA + Open MPI | melittin (`README-bench-12-GPU-nb`) |
| [`A100_Gromacs_CUDA_MPI_12_CHARMM`](Colab-tests/A100_Gromacs_CUDA_MPI_12_CHARMM.ipynb) | A100 | 2024.3, CUDA + Open MPI | melittin with 12 MPI ranks sharing the GPU (`README-bench-12-MPI-GPU-nb`); incomplete, no log files kept, not analysed in the paper |
| [`A100_Gromacs_CUDA_latest`](Colab-tests/A100_Gromacs_CUDA_latest.ipynb) | A100 | 2024.3, CUDA, thread-MPI | benchMEM, benchRIB, benchPEP-h, benchPEP |
| [`A100_default_Gromacs_CUDA_CHARMM`](Colab-tests/A100_default_Gromacs_CUDA_CHARMM.ipynb) | A100 | 2021.4 Ubuntu package (CPU only) | melittin (`README-bench`) |
| [`L4_Gromacs_CUDA_CHARMM`](Colab-tests/L4_Gromacs_CUDA_CHARMM.ipynb) | L4 | 2024.3, CUDA, thread-MPI | melittin (`README-bench`) |
| [`L4_Gromacs_CUDA_all_CHARMM`](Colab-tests/L4_Gromacs_CUDA_all_CHARMM.ipynb) | L4 | 2024.3, CUDA + Open MPI | melittin (`README-bench-12-f`) |
| [`L4_Gromacs_CUDA_MPI_CHARMM`](Colab-tests/L4_Gromacs_CUDA_MPI_CHARMM.ipynb) | L4 | 2024.3, CUDA + Open MPI | melittin (`README-bench-12-GPU-nb`) |
| [`L4_Gromacs_CUDA_MPI_12_CHARMM`](Colab-tests/L4_Gromacs_CUDA_MPI_12_CHARMM.ipynb) | L4 | 2024.3, CUDA + Open MPI | melittin with 12 MPI ranks sharing the GPU (`README-bench-12-MPI-GPU-nb`); incomplete, no log files kept, not analysed in the paper |
| [`L4_Gromacs_CUDA_latest`](Colab-tests/L4_Gromacs_CUDA_latest.ipynb) | L4 | 2024.3, CUDA, thread-MPI | benchMEM, benchRIB, benchPEP-h (also with `-pme gpu -update gpu -bonded gpu`), benchPEP |
| [`L4_default_Gromacs_CUDA_CHARMM`](Colab-tests/L4_default_Gromacs_CUDA_CHARMM.ipynb) | L4 | 2021.4 Ubuntu package (CPU only) | melittin (`README-bench`) |
| [`T4_Gromacs_CUDA_CHARMM`](Colab-tests/T4_Gromacs_CUDA_CHARMM.ipynb) | T4 | 2024.3, CUDA, thread-MPI | melittin (`README-bench`) |
| [`T4_Gromacs_CUDA_all_CHARMM`](Colab-tests/T4_Gromacs_CUDA_all_CHARMM.ipynb) | T4 | 2024.3, CUDA + Open MPI | melittin (`README-bench-8-f`) |
| [`T4_Gromacs_CUDA_MPI_CHARMM`](Colab-tests/T4_Gromacs_CUDA_MPI_CHARMM.ipynb) | T4 | 2024.3, CUDA + Open MPI | melittin (`README-bench-8-GPU-nb`) |
| [`T4_Gromacs_CUDA_latest`](Colab-tests/T4_Gromacs_CUDA_latest.ipynb) | T4 | 2024.3, CUDA, thread-MPI | benchMEM, benchRIB, benchPEP-h, benchPEP |
| [`T4_default_Gromacs_CUDA_CHARMM`](Colab-tests/T4_default_Gromacs_CUDA_CHARMM.ipynb) | T4 | 2021.4 Ubuntu package (CPU only) | melittin (`README-bench`) |
| [`TPUv2_Gromacs_Bench_and_CHARMM`](Colab-tests/TPUv2_Gromacs_Bench_and_CHARMM.ipynb) | TPU v2 (host CPUs) | 2021.4 Ubuntu package | melittin (`README-bench`), benchMEM, benchRIB, benchPEP-h, benchPEP |
| [`TPUv2_Gromacs_MPI_CHARMM`](Colab-tests/TPUv2_Gromacs_MPI_CHARMM.ipynb) | TPU v2 (host CPUs) | 2024.3, Open MPI | melittin, 48 ranks x 2 threads (`README-bench-mpi`) |
| [`TPUv2_Gromacs_MPI_72_CHARMM`](Colab-tests/TPUv2_Gromacs_MPI_72_CHARMM.ipynb) | TPU v2 (host CPUs) | 2024.3, Open MPI | melittin, 72 ranks x 1 thread (`README-bench-72-o-1`) |
| [`TPUv2_Gromacs_MPI_90_CHARMM`](Colab-tests/TPUv2_Gromacs_MPI_90_CHARMM.ipynb) | TPU v2 (host CPUs) | 2024.3, Open MPI | melittin, 90 ranks (`README-bench-90`), stopped before completing the protocol |
| [`TPUv2_Gromacs_MPI_96_CHARMM`](Colab-tests/TPUv2_Gromacs_MPI_96_CHARMM.ipynb) | TPU v2 (host CPUs) | 2024.3, Open MPI | melittin, 96 ranks x 1 thread (`README-bench-96-o-1`), first production stage only |
| [`TPUv2_Gromacs_MPI_72_Bench`](Colab-tests/TPUv2_Gromacs_MPI_72_Bench.ipynb) | TPU v2 (host CPUs) | 2024.3, Open MPI | benchMEM, benchRIB, benchPEP-h, benchPEP with 72 x 1 and 48 x 2 (November 2024) |
| [`CPU_Gromacs_CHARMM`](Colab-tests/CPU_Gromacs_CHARMM.ipynb) | CPU | 2021.4 Ubuntu package | melittin (`README-bench`) |
| [`CPU_Gromacs_MPI_CHARMM`](Colab-tests/CPU_Gromacs_MPI_CHARMM.ipynb) | CPU | 2024.3, Open MPI | melittin, 4 ranks x 2 threads (`README-bench-mpi`) |
| [`CPU_Gromacs_Bench`](Colab-tests/CPU_Gromacs_Bench.ipynb) | CPU | 2021.4 Ubuntu package | benchMEM, benchRIB, benchPEP-h, benchPEP |

### Current Colab runtimes and CUDA 13

The notebooks in `Colab-tests/` install the CUDA toolkit with `apt-get install cuda`. This installed CUDA 12.6 in September 2024 and now installs CUDA 13. With CUDA 13, GROMACS 2024.3 compiles but fails to link with

```
undefined reference to `void nbnxn_kernel_prune_cuda<false>(NBAtomDataGpu, NBParamGpu, Nbnxm::gpu_plist, int)'
```

because NVCC 13 gives template kernels internal linkage by default (`-static-global-template-stub=true`). GROMACS supports CUDA 13 from version 2025.3 ([release notes](https://manual.gromacs.org/2025.3/release-notes/2025/2025.3.html)).

* On current runtimes, use the maintained notebook in `Colab-codes/maintained/`, which builds GROMACS 2026.3.
* The CUDA build of the conda-forge package is built against CUDA 12.9 and brings its own CUDA runtime. Request it explicitly (`gromacs=2026.3=nompi_cuda*`), because an unpinned `gromacs` request installs the CPU build, which has the higher build number.
* To rebuild GROMACS 2024.3 exactly as in the paper, install the CUDA 12.6 toolkit and point CMake to it. This route has not been tested on current runtimes.

```
!apt-get install -y cuda-toolkit-12-6
!cmake .. -DGMX_BUILD_OWN_FFTW=ON -DGMX_GPU=CUDA -DCMAKE_INSTALL_PREFIX=/usr/local/gromacs -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda-12.6 -DCMAKE_CUDA_COMPILER=/usr/local/cuda-12.6/bin/nvcc
```

### Build time

Installing the packages and compiling GROMACS takes time, and the runtime consumes compute units while it does so. In the paper, the interval from the GROMACS download to the first simulation was 10.5 to 26.3 min per session on the GPU runtimes (GROMACS 2024.3, including pauses between cells; the installation of the build tools and the CUDA toolkit before the download was not timed). On a standard T4 runtime with two hardware threads, the CUDA build of GROMACS 2026.3 took 54 and 55 min in two sessions in October 2026, and the conda-forge package installed in 2 min. The compilation runs on all CPU cores and is shorter on runtimes with more of them, and the maintained notebook records both times in its report. Plan for 30 min or more per session when compiling.

### Max Planck Institute benchmark files

Download benchMEM, benchRIB, benchPEP-h and benchPEP from https://www.mpinat.mpg.de/grubmueller/bench. In the paper, GROMACS 2021.4 and 2024.3 read the distributed .tpr files directly, without conversion; according to their headers, the files were written by development versions of GROMACS 4.6 (4.6.2 to 4.6.8). The .tpr reader of current GROMACS releases, including 2026.3, still accepts files written by GROMACS 4.0 and later. Should a future version refuse a file, rewrite it with GROMACS 2024.3 and select the whole system when asked:

```
echo 0 | gmx convert-tpr -s benchMEM.tpr -o benchMEM_2024.tpr
```

The paper used `gmx mdrun -s benchMEM.tpr -nsteps 5000` and `-nsteps 10000` for benchRIB, benchPEP-h and benchPEP, without resetting the performance counters. For new measurements, add `-resethway` and use at least 10,000 steps; the 5,000-step benchMEM runs lasted only 19 to 26 s on the GPU runtimes and were dominated by start-up overhead.

### Reduced benchmark

`benchmark/bench_melittin.sh` prepares one production segment of the melittin system (NPT, 2-fs time step) from `step7_1.gro` and `step7_1.cpt`, runs it three times for 50,000 steps with `-resethway` and prints the mean and standard deviation of the throughput. Copy `charmm-gui-melittin/` and `benchmark/` to Google Drive, change to the melittin folder and run the script from there, for example

```
%cd /content/drive/MyDrive/<folder>/charmm-gui-melittin
!bash /content/drive/MyDrive/<folder>/benchmark/bench_melittin.sh
!GMX=gmx_mpi MDRUN="mpirun --allow-run-as-root --oversubscribe -np 72 gmx_mpi mdrun" MDRUN_OPTS="-ntomp 1" bash /content/drive/MyDrive/<folder>/benchmark/bench_melittin.sh
```

The header of the script lists the settings of every configuration in the paper. The maintained notebook runs the script with the source build and with the conda-forge package.

### Saving and resuming simulations with Google Drive

Mount Google Drive and run every simulation inside a Drive folder, so that all files written by GROMACS, including the checkpoints written every 15 min, are kept when the session ends. The CHARMM-GUI protocol splits production into 1-ns segments that start from the checkpoint of the previous segment. In a new session, mount Drive, install GROMACS, change to the gromacs folder and run `scripts/resume_production.sh`: it skips finished segments, continues an interrupted segment with `gmx mdrun -deffnm step7_N -cpi step7_N.cpt` and prepares the remaining segments with `gmx grompp -t`.

### Maintained notebook

[`Colab-codes/maintained/GROMACS_on_Colab_2026.ipynb`](Colab-codes/maintained/GROMACS_on_Colab_2026.ipynb) repeats the main steps of the paper on a current GPU runtime. Open it in Colab, select a GPU runtime (T4, L4 or A100) and start Runtime > Run all. It takes its input files from this repository, or from a Google Drive folder given in the parameter `INPUT_DIR`. All results are written to `MyDrive/MD/gromacs_colab_2026/<GPU>/` on Google Drive, with a summary in `report/REPORT_<GPU>_<date>.md`. A cell that meets an error stops the notebook and writes the error to `report/status.json`. The report of a run on a standard T4 runtime in October 2026 is in [`Colab-codes/maintained/example_T4_2026-10/`](Colab-codes/maintained/example_T4_2026-10/REPORT_T4_2026-10-08.md). After a session has ended, run the notebook again on the same GPU type: finished parts are kept and interrupted simulations continue from their checkpoints. The values it measures describe the current runtimes and are not directly comparable with those of the paper (CUDA 13 instead of CUDA 12.6, GROMACS 2026.3 instead of 2024.3).

### Notes on mdrun settings

* Start `gmx grompp` without `mpirun`. Under `mpirun`, every rank writes the same `mdout.mdp`; with 96 ranks this made the run in the paper fail.
* Colab runs as root, so `mpirun` needs `--allow-run-as-root`. On the TPU v2 host, Open MPI counts the 48 physical cores as slots, so more ranks need `--oversubscribe`.
* With one MPI rank per GPU, Open MPI binds the rank to a single core, and GROMACS disables its thread pinning (`Non-default thread affinity set, disabling internal thread affinity` in the log). Use `mpirun --bind-to none`, or the thread-MPI build on single-GPU runtimes.
* Check the task assignment at the start of the log file and the cycle and time accounting at its end. Small systems such as the melittin membrane system were limited by the six host cores of the A100 and L4 runtimes; moving the bonded interactions to the GPU with `-bonded gpu` may help but was not tested in the paper.
* For performance tuning, see the GROMACS documentation, [Getting good performance from mdrun](https://manual.gromacs.org/current/user-guide/mdrun-performance.html), and the webinar of Berk Hess, [Getting good performance in GROMACS](https://www.youtube.com/watch?v=RUqdzntAgMc).

## References
1. Amazon Web Services. "Amazon EC2" Accessed February 22, 2024. https://aws.amazon.com/ec2/.
2. Kutzner, C., Kniep, C., Cherian, A., Nordstrom, L., Grubmüller, H., de Groot, B. L., & Gapsys, V. (2022). GROMACS in the Cloud: A Global Supercomputer to Speed Up Alchemical Drug Design. Journal of chemical information and modeling, 62(7), 1691-1711. https://doi.org/10.1021/acs.jcim.2c00044
3. For Benchmarks: Dept. of Theoretical and Computational Biophysics, Max Planck Institute for Multidisciplinary Sciences, Göttingen, https://www.mpinat.mpg.de/grubmueller/bench
4. Google. "Google Colaboratory" Accessed February 22, 2024. https://colab.research.google.com/.
5. [GROMACS Documentation](http://manual.gromacs.org/)
6. [Google Compute Engine Documentation](https://cloud.google.com/compute)
