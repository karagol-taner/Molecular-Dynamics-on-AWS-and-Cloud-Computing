# Molecular Dynamics Simulation on Google Colab

Update 2025.9: Fixed minor issues

Update 2026.10: The build instructions now use GROMACS 2026.3. Current Colab runtimes install CUDA 13 with `apt-get install cuda`, and GROMACS versions before 2025.3 fail to link with CUDA 13 (`undefined reference to nbnxn_kernel_prune_cuda`). The packages are now installed before the build, and the notes at the end describe benchmarking, MPI runs and resuming simulations. The notebooks and settings used in our paper are described in the [README](README.md#reproducing-the-benchmarks-of-the-paper).

This guide provides detailed instructions for setting up and running molecular dynamics (MD) simulations on Google Colab Pro+, with GROMACS compiled from source to use the GPU of the runtime. 

Note: Google Colab Pro+ sessions have an unset runtime limit (typically 12-24 hours), and high-performance GPUs may not always be available. For longer simulations, this guide includes methods for saving and resuming interrupted simulations using Google Drive integration. If your simulation requires continuous computation beyond Colab's limitations, you may consider alternative cloud resources such as Google Compute Engine or AWS.

This information is provided without any advice, recommendations, or guarantees.

Please cite [our paper in the Journal of Computer-Aided Molecular Design](https://doi.org/10.1007/s10822-026-00988-y) ([full-text view via SharedIt](https://rdcu.be/ptoSzBNEzxha)) if you find these instructions useful.

## Prerequisites

Before you begin, make sure you have the following:

- A Google account to access Google Colab and Drive.
- Knowledge of molecular dynamics simulations and BASH commands
- Familiarity with using Google Colab notebooks

Our [paper in the Journal of Computer-Aided Molecular Design](https://doi.org/10.1007/s10822-026-00988-y) explores:

- GPU-enabled GROMACS on Colab: GROMACS compiled from source with CUDA support ran our 22,741-atom membrane benchmark 16 to 26 times faster than the Ubuntu package, which runs only on the CPU.
- Session Management Solutions: Methods to address session timeouts and hardware limitations by saving progress to Google Drive and resuming interrupted simulations.
- GPU and TPU runtimes: GROMACS cannot use TPUs, so the TPU v2 runtime is useful for GROMACS only as a 96-thread CPU node; the GROMACS log files show whether a run is limited by the CPU or the GPU.



## Setup

1. **Open a Google Colab Notebook:**
   - Go to [Google Colab](https://colab.research.google.com/).
   - Sign in with your Google account if you're not already signed in.
   - Create a new notebook or open an existing one.
   - Select processor type or you can integrate custom Google Compute Engine virtual machines (VMs) for faster computing.

2. **For longer background runtime (considered up to 24 hours) and better hardware availability, consider subscribing to Google Colab Pro+.**

Important: Please check our paper to decide which processor type you prefer and detailed information: [Benchmarking Source-Compiled GROMACS on Google Colab Runtimes for Cloud-Based Molecular Dynamics](https://doi.org/10.1007/s10822-026-00988-y)

3a. **Option 1**: Quick Setup - Less performance: Install GROMACS:
```
!apt-get install -y gromacs
```

3b. **Option 2**: Recompile GROMACS with CUDA Support (Recommended):
For significantly better performance, especially when using GPUs, recompile GROMACS with CUDA support. This is the suggested method for running simulations efficiently on Google Colab. Follow the detailed instructions in this repository to set up a CUDA-enabled installation.


```
# Install required packages
!apt-get update
!apt-get install -y build-essential cmake git libfftw3-dev libgsl-dev

# Current GPU runtimes come with the CUDA 13 toolkit (check with !nvcc --version), which needs GROMACS 2025.3 or later.
# Install CUDA only if nvcc is missing:
# !apt-get install cuda

# Check if GPU is available (optional, but useful for verification)
!nvidia-smi
```
```
# remove if gromacs already installed:
!gmx --version

!apt-get remove --purge gromacs

```
```
# Download the latest version of GROMACS (2026.3)
!wget https://ftp.gromacs.org/gromacs/gromacs-2026.3.tar.gz

# Extract the tarball
!tar xfz gromacs-2026.3.tar.gz

```
```
# Navigate to the GROMACS source directory
%cd gromacs-2026.3

# Create a build directory
!mkdir build
%cd build

# Configure the build with CUDA (GPU) support
!cmake .. -DGMX_BUILD_OWN_FFTW=ON -DGMX_GPU=CUDA -DCMAKE_INSTALL_PREFIX=/usr/local/gromacs

# Compile the source code using all available cores (this takes 20 to 40 min with CUDA)
!make -j$(nproc)

# Install GROMACS
!make install

# Manually export GROMACS binary to the PATH
import os
os.environ['PATH'] += ":/usr/local/gromacs/bin"
```
```

# Check GROMACS version to confirm installation
!gmx --version

```


4a. Option 1: You can upload files from the side-bar, files section.
   
4b. Option 2 (Recommended): You can mount your google drive with this command: (NOTE: Google Drive mounting may not work if you use custom Google Compute Engine VM)
```
from google.colab import drive
drive.mount('/content/drive')
```

5. For benchmark files, you check this website: (https://www.mpinat.mpg.de/grubmueller/bench)

6. Add another code for the benchmark. Resetting the performance counters halfway (`-resethway`) removes the start-up phase from the measured throughput; very short runs are dominated by start-up overhead:
```
!gmx mdrun -s benchMEM.tpr -nsteps 10000 -resethway -deffnm benchMEM && tar cvzf benchMEM.tar benchMEM*
```

7. You can download .log file from side-bar.

8. If you want to run .sh script file, you can use the following code:
```
!apt-get update && apt-get install dos2unix
!chmod +x start.sh
!dos2unix start.sh
!./start.sh
```

9. If you want to run .csh script file, you can use the following code:
```
!apt-get install -y csh
!chmod +x start.csh
!csh start.csh
```

10. To resume simulations after a session ends, run every simulation inside a Google Drive folder and use [`scripts/resume_production.sh`](scripts/resume_production.sh) in the new session. It skips finished production segments, continues an interrupted segment from its checkpoint (`gmx mdrun -deffnm step7_N -cpi step7_N.cpt`) and prepares the remaining segments with `gmx grompp -t`.

11. With MPI builds, start `gmx grompp` without `mpirun`, add `--allow-run-as-root` to `mpirun` (Colab runs as root) and, with a single rank per GPU, `--bind-to none`; otherwise Open MPI binds the rank to one core. `--oversubscribe` is needed for more ranks than physical cores.

12. To check the throughput of your runtime with the melittin membrane system of our paper, see [`benchmark/bench_melittin.sh`](benchmark/bench_melittin.sh).

13. The maintained notebook [`Colab-codes/maintained/GROMACS_on_Colab_2026.ipynb`](Colab-codes/maintained/GROMACS_on_Colab_2026.ipynb) performs these steps on a current GPU runtime and writes all results to Google Drive.
