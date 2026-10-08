# Melittin membrane system (CHARMM-GUI)

GROMACS input files of the custom benchmark system of the paper, generated with the Membrane Builder of CHARMM-GUI 3.7 from the AlphaFold model of the melittin precursor (UniProt P01501, 70 residues): 42 POPC and 18 cholesterol molecules (21 and 9 per leaflet), 4,890 CHARMM TIP3P water molecules, 15 potassium and 12 chloride ions (0.15 M KCl), 22,741 atoms in an initial box of 4.57 x 4.57 x 11.76 nm, CHARMM36m and CHARMM36 force fields.

| File | Content |
|---|---|
| `step5_input.gro`, `step5_input.pdb` | Initial structure |
| `topol.top`, `toppar/` | Topology and force-field parameters |
| `index.ndx` | Index groups used by the .mdp files |
| `step6.0_minimization.mdp` | Steepest-descent energy minimization |
| `step6.1_equilibration.mdp` ... `step6.6_equilibration.mdp` | Equilibration stages (the paper ran step6.1 and step6.2: NVT, 1-fs time step, 125,000 steps, restraints) |
| `step7_production.mdp` | Production segments (NPT, 2-fs time step, 500,000 steps = 1 ns, no restraints) |
| `step7_1.gro`, `step7_1.cpt` | Structure and checkpoint after the first production segment, used by `benchmark/bench_melittin.sh` |

Short-range interactions: Verlet scheme, 1.2 nm cutoff, Lennard-Jones force switching from 1.0 nm. Electrostatics: PME, 0.12 nm Fourier spacing, fourth-order interpolation. Constraints: LINCS for bonds to hydrogen atoms, SETTLE for water. Thermostat: stochastic velocity rescaling, 303.15 K, 1 ps. Barostat (NPT stages): semi-isotropic stochastic cell rescaling, 1 bar, 5 ps.
