import re, sys, os, glob, json
def parse(path):
    s = open(path, errors='replace').read()
    d = {'file': path}
    def g(p, flags=0, grp=1):
        m = re.search(p, s, flags)
        return m.group(grp).strip() if m else None
    d['version'] = g(r'GROMACS version:\s+(\S+)')
    d['cmd'] = g(r'Command line:\n\s+(.+)')
    d['mpi_lib'] = g(r'MPI library:\s+(.+)')
    d['gpu_support'] = g(r'GPU support:\s+(.+)')
    d['simd'] = g(r'SIMD instructions:\s+(.+)')
    d['fft'] = g(r'CPU FFT library:\s+(.+)')
    d['ccomp'] = g(r'C compiler:\s+(.+)')
    d['cflags_march'] = g(r'C compiler flags:.*?(-march=\S+|-mcpu=\S+)')
    d['cuda_compiler'] = g(r'Cuda compilation tools, release ([^;,]+)')
    d['cuda_driver'] = g(r'CUDA driver:\s+(\S+)')
    d['cuda_runtime'] = g(r'CUDA runtime:\s+(\S+)')
    d['running_on'] = g(r'Running on (.+)')
    d['cpu_vendor'] = g(r'Vendor:\s+(.+)')
    d['cpu_brand'] = g(r'Brand:\s+(.+)')
    d['cpu_fms'] = g(r'(Family:.+)')
    d['packages'] = len(re.findall(r'^\s+Package\s+\d+:', s, re.M)) or None
    d['gpus'] = re.findall(r'#\d+: (NVIDIA .+?), compute cap', s)
    d['gpu_map'] = g(r'Mapping of GPU IDs.*?\n\s+(.+)')
    d['pp_gpu'] = g(r'(PP tasks will do .+)')
    d['update'] = g(r'(PP task will update .+)')
    d['pme_gpu'] = g(r'(PME tasks will do .+)')
    d['mpi_ranks'] = g(r'Using (\d+) MPI (?:thread|process|threads|processes)')
    d['mpi_kind'] = g(r'Using \d+ MPI (thread|process|threads|processes)')
    d['omp'] = g(r'Using (\d+) OpenMP thread')
    d['pinning'] = g(r'(Pinning threads.+|Non-default thread affinity set.+|Thread pinning.+|NOTE: Thread affinity.+)')
    d['atoms'] = g(r'There are:\s+(\d+) Atoms')
    d['dt'] = g(r'^\s+dt\s+=\s+(\S+)', re.M)
    d['nsteps'] = g(r'^\s+nsteps\s+=\s+(\S+)', re.M)
    d['integrator'] = g(r'^\s+integrator\s+=\s+(\S+)', re.M)
    d['tcoupl'] = g(r'^\s+tcoupl\s+=\s+(\S+)', re.M)
    d['pcoupl'] = g(r'^\s+pcoupl\s+=\s+(\S+)', re.M)
    d['pcoupltype'] = g(r'^\s+pcoupltype\s+=\s+(\S+)', re.M)
    d['coulombtype'] = g(r'^\s+coulombtype\s+=\s+(\S+)', re.M)
    d['rcoulomb'] = g(r'^\s+rcoulomb\s+=\s+(\S+)', re.M)
    d['rvdw'] = g(r'^\s+rvdw\s+=\s+(\S+)', re.M)
    d['vdw_mod'] = g(r'^\s+vdw-modifier\s+=\s+(\S+)', re.M)
    d['constraints'] = g(r'^\s+constraints\s+=\s+(\S+)', re.M)
    d['nstlist_change'] = g(r'(Changing nstlist from .+)')
    d['dd'] = g(r'(Domain decomposition grid .+)')
    d['pme_ranks'] = g(r'(Using \d+ separate PME ranks.*)')
    d['ns_day'] = g(r'Performance:\s+(\S+)')
    d['wall'] = g(r'Time:\s+\S+\s+(\S+)')
    d['steps_stat'] = g(r'Statistics over (\d+) steps')
    d['reset'] = g(r'(resetting all time and cycle counters|Reset all .+counters.*)', re.I)
    # cycle accounting rows
    acc = {}
    m = re.search(r'R E A L   C Y C L E   A N D   T I M E   A C C O U N T I N G(.*?)Core t \(s\)', s, re.S)
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r'\s(\S.{0,22}?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$', line)
            if mm:
                acc[mm.group(1).strip()] = float(mm.group(7))
            mm2 = re.match(r'\s(Rest)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', line)
            if mm2: acc['Rest'] = float(mm2.group(4))
        d['onranks'] = g(r'On (\d+ MPI rank.+)')
    d['acc'] = acc
    d['pme_tune'] = g(r'(optimal pme grid .+)')
    d['started'] = g(r'Started mdrun on rank 0 (.+)')
    d['host'] = g(r'Hardware detected on host (\S+)')
    d['cpu_limit'] = g(r'(CPU limit set by OS.+)')
    return d
if __name__ == '__main__':
    out = []
    for p in sys.argv[1:]:
        out.append(parse(p))
    print(json.dumps(out, indent=1, ensure_ascii=False))
