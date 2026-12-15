---
title: "QuantumBenchPhase: A quantum simulation and benchmarking library for generating phase diagrams"
date: 2026-12-10
---

QuantumBenchPhase, the largest project of my undergraduate career, is now public! This work is the product of my [WISER Quantum Solutions Launchpad Fellowship](https://www.thewiser.org/about/wiser-research-fellows) with the [Naval Nuclear Laboratory](https://navalnuclearlab.energy.gov/) which started in April 2025, and was done in collaboration with an amazing team comprising of four other student fellows—Adrian Acosta, Maggie Bao, Connor Howe, and Shannen Espinosa—and four mentors—Sarah Chehade (WISER), Vardaan Sahgal (WISER), Joan Étude Arrow (NNL), and Brian J. McDermott (NNL). 

In short, QuantumBenchPhase (also known as QBP) is a full software library for benchmarking quantum simulation algorithms on physical systems with a very wide range of modularity and configuration options. We also wrote [a full paper](https://arxiv.org/abs/2612.15933) on QBP, which describes the library's design in detail and evaluates it across a variety of physical models, simulation methods, and real quantum hardware. So far, we've presented QBP at the [NERSC User Group 2026 User Forum](https://youtu.be/6OHKnMScEso?t=5764), [Munich Quantum Software Forum 2026](https://youtu.be/NafCFuJITqw?t=6332), and [Quantum Innovation 2026](https://www.qi2026.jp).

QBP is on PyPI, so you can install it with:

```bash
pip install qbp
```

The library has a full documentation available at [quantumbenchphase.org](https://quantumbenchphase.org), and the code is on [GitHub](https://github.com/Quantum-Solutions-Launchpad/Quantum-Bench-Phase).

Benchmarking quantum computers has long been tricky, especially in the noisy intermediate-scale quantum era, where hardware metrics like gate fidelities don't tell you much about how well a device actually solves a problem. A recent proposed framework [HamPerf](https://dl.acm.org/doi/10.1145/3637543.3653431) has pushed toward application-oriented benchmarks, where the unit of benchmarking is a *Hamiltonian* (the operator that describes a system's total energy) rather than a specific circuit, and [HamLib](https://quantum-journal.org/papers/q-2024-12-11-1559/) provides a big library of problem Hamiltonians to benchmark with. But a Hamiltonian alone isn't a benchmark that you can actually run. You still have to map it onto qubits, sweep it across a family of parameters, run it on some backend, and reduce the output to an observable you can check, and right now everyone ends up needing to write their own custom infrastructure to do that.

Our argument is that phase diagrams are a natural way to organize this whole workflow. A phase diagram measures an observable across a scan of one or two parameters, so instead of asking whether a method gets one circuit right, you ask whether it reproduces the *shape* of an entire parameterized family.

A classic example is the [Haldane model](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.61.2015), a model of spinless fermions on a honeycomb lattice that is the foundational example of a topological insulator. It has a staggered mass $M$ that distinguishes its two sublattices and a complex next-nearest-neighbor hopping $t_2 e^{\pm i\varphi}$, and its phase diagram has two topological lobes with Chern numbers $\pm 1$, separated from a trivial insulator by sinusoidal boundaries.

{{< svg src="phase-diagram.svg" caption=`The canonical phase diagram of the Haldane model at half filling. The boundaries $M/t_2 = \pm 3\sqrt{3} \sin\varphi$ enclose two topologically nontrivial lobes with Chern numbers $\nu = \pm 1$, separated from the trivial insulator ($\nu = 0$).` >}}

The Haldane model is non-interacting, so it can be solved exactly, which makes it an easily verifiable benchmark. From there, you can make the task harder in a bunch of ways, such as imposing open boundary conditions to make a finite flake (or a quantum dot), or adding the interaction term of the [Hubbard model](https://royalsocietypublishing.org/doi/10.1098/rspa.1963.0204) to get the Haldane–Hubbard model, which is no longer classically easy. Phase diagrams don't have to be physical, either: 3-SAT instances get much harder to satisfy around a critical ratio of clauses to variables, so that ratio can serve as the axis of a phase diagram too.

QBP configures this whole workflow in one command. It has five stages: a **model**, encoded in a custom lattice-aware YAML format (we ship six built-in models, each on several lattices, and registering your own often takes under 100 lines of YAML); a **mapper**, which converts the fermionic Hamiltonian into qubits using the Jordan–Wigner, Bravyi–Kitaev, or Parity mapping; a **simulation** method, which can also include error mitigation; a **result**, logged to JSON; and a **plot**, in 2D, 3D, or as a heatmap. Any HamLib Hamiltonian (or your own qubit-mapped Hamiltonian) can skip the first two stages and enter directly at simulation.

{{< svg src="pipeline.svg" maxWidth="100%" caption="The five-stage QBP pipeline. Built-in and custom models flow through the model, mapper, simulation, result, and plot stages (purple), while qubit-mapped Hamiltonians from HamLib or elsewhere enter directly at the simulation stage (orange). The stages both paths share are outlined in both colors." >}}

QBP supports four simulation methods:

- **Exact diagonalization** (QBP's analytic mode) builds the Hamiltonian as a matrix and diagonalizes it directly. It's the exact reference every other method is checked against, but for interacting models the matrix grows exponentially with system size, so it only works for small systems.
- **The variational quantum eigensolver (VQE)** prepares a trial state with a parameterized circuit (an *ansatz*), measures its energy on the quantum computer, and lets a classical optimizer tune the parameters to push that energy down. Its circuits are shallow, which suits today's noisy hardware, but it can only get as close to the true ground state as the ansatz can represent.
- **Iterative quantum phase estimation (IQPE)** evolves a state under the Hamiltonian and reads the energy off the phase it picks up, one bit per round, using a single extra qubit. It can be very precise, at the cost of much deeper circuits, and in QBP it can start from a state that a short VQE run has already nudged toward the ground state.
- **The density matrix renormalization group (DMRG)** is a classical tensor-network method that stores the state compactly as a matrix product state and optimizes it a couple of sites at a time. We included it because beating exact diagonalization isn't a meaningful bar for a quantum algorithm; it has to be compared against the best classical methods. QBP runs DMRG through a bridge to the [ITensor](https://itensor.org) library in Julia, configured through the same interface as the quantum methods.

Everything goes through a single entry point, `run`, which is exposed both as a Python function and as a command-line tool. For example, this generates a heatmap of the spectral gap of the Su–Schrieffer–Heeger model over its two hopping parameters, which closes exactly on its phase boundary $t_1 = t_2$:

```python
import qbp
from qbp import Method

result = qbp.run(
    model="ssh",
    method=[Method.ANALYTIC],
    lattice=(8,),
    x_param="t1",
    x_range=(0.0, 2.0, 0.02),
    y_param="t2",
    y_range=(0.0, 2.0, 0.02),
    observable="gap",
    heatmap=True,
)
```

The key design choice is that the model, geometry, observable, method, backend, and error mitigation are all independent parameters of one specification. Changing one thing isolates one variable, so you can directly compare a quantum method against a classical one, a periodic lattice against a finite flake, or a run with error mitigation against one without. For mitigation, QBP implements zero-noise extrapolation (ZNE) for gate errors, dynamical decoupling (DD) for dephasing during idle time, and [M3](https://journals.aps.org/prxquantum/abstract/10.1103/PRXQuantum.2.040326) for readout errors. Each is a self-contained strategy that any simulation method can opt into, rather than relying on a backend's built-in options.[^resilience] Runs can execute on an ideal simulator, a noisy simulator built from a real device's calibration data, or real quantum hardware (we have two experiments on an IQM quantum computer), and large sweeps can be parallelized (we heavily sharded our runs on NERSC's Perlmutter supercomputer).

[^resilience]: Qiskit IBM Runtime's resilience options are effectively inert on local Aer simulation, which is where most noisy-simulation experiments run, so relying on them would silently apply no mitigation at all.

For our evaluation, we ran QBP across a wide range of Hamiltonians and every execution mode it supports. The first test is the Haldane model's own phase diagram, swept over the flux $\varphi$ and mass $M$ on a periodic $2 \times 2$ lattice (8-qubit circuits). Despite the name, this is a landscape benchmark rather than a transition benchmark: a lattice this small never actually closes the Haldane gap, so the energy changes smoothly across the phase boundary, even though its shape still follows it.[^dirac] VQE reproduces that landscape to a mean absolute error of 0.90, while DMRG gets to 0.011. Even optimized to convergence, a 5-layer excitation-preserving ansatz carries a variational gap that a converged DMRG sweep does not.

[^dirac]: The Haldane gap closes at two special momenta, and a finite periodic lattice only contains them when both of its dimensions are divisible by 3. A $2 \times 2$ lattice doesn't, so its gap stays open everywhere. Its energy surface still traces the analytic phase diagram, though: the extremes sit at $M \approx \pm 3\sqrt{3}$ when $\varphi = \pm\pi/2$, exactly where the boundaries peak.

{{< svg src="haldane-energy.svg" maxWidth="100%" caption=`Ground-state energy of the Haldane model over flux $\varphi$ and mass $M$, on a periodic ${2 \times 2}$ lattice with both hoppings, $t_1$ and $t_2$, set to 1, using an ideal simulator. The exact and VQE surfaces share a color scale; the error panels give each method's absolute error against exact diagonalization on its own scale. Note DMRG's is about a hundred times smaller.` >}}

Phase diagrams can also go beyond energy. In the Hubbard model, varying the interaction strength $U$ and the occupation number $N_\text{occ}$ moves the ground state between paramagnetic, ferromagnetic, and antiferromagnetic phases. On a finite cluster the magnetization itself is always zero, so we instead measure two spin structure factors: the staggered factor $S_\text{stag}$, which is enhanced by antiferromagnetic order, and the uniform factor $S_\text{total}$, which is enhanced by ferromagnetic order. Since these are expectation values in the ground state, they need a method that actually recovers the state, like VQE.

{{< svg src="hubbard-spin.svg" maxWidth="100%" caption=`Spin structure factors of the Hubbard model on a periodic ${2 \times 1}$ honeycomb lattice (four sites, 8-qubit circuits), swept over filling $N_\text{occ}$ and repulsion $U$ at $t = 1$ with VQE on an ideal simulator. Top: the staggered factor, normalized so that 1 is paramagnetic. Bottom: the uniform factor. Exact and VQE share a color scale in each row, and the black columns are undefined (an empty or full lattice).` >}}

The exact reference resolves both phases: at half filling, $S_\text{stag}$ rises from 1.00 to 2.25 (antiferromagnetic), and one electron away from half filling, the ground state jumps to being fully polarized at $U \approx 53$ (ferromagnetic). VQE recovers 80% of the antiferromagnetic enhancement, but it enters the ferromagnetic phase at $U \approx 16$, more than three times too early. The cause turns out to be variational: the fully polarized state is a product state that costs the ansatz nothing to represent, whereas the correlated state that's actually the ground state below the transition is much harder to build, so the optimizer takes the cheaper state as soon as the two are close in energy. This is exactly the kind of failure that a single benchmark circuit would never reveal, but a phase diagram makes evident.

Finally, we took the same specifications onto real quantum hardware: the 20-qubit [IQM Garnet](https://www.iqmacademy.com/qpu/garnet/) quantum computer. We ran a Hubbard energy sweep over $N_\text{occ}$ and a sweep of random 3-SAT instances from HamLib over the clause-to-variable ratio $\alpha$, each twice, once with QBP's full error mitigation stack and once without, so the only difference between the two runs is the mitigation. For 3-SAT, the observable is the minimum number of violated clauses, which is 0 exactly when an instance is satisfiable.

{{< svg src="hardware.svg" maxWidth="100%" caption=`VQE on the IQM Garnet quantum computer, with and without QBP's error mitigation (M3, DD, and ZNE). Left: ground-state energy of the Hubbard model over filling at $t = 1$ and $U = 3$. Right: minimum violated clauses of four-variable random 3-SAT instances over the clause-to-variable ratio $\alpha$.` >}}

Mitigation cut the Hubbard run's mean energy error from 2.08 to 0.79, and the 3-SAT run's error from 0.39 to 0.10 clauses. Both runs resolve where these 3-SAT instances cross out of satisfiability (between $\alpha = 3$ and $\alpha = 4$), and rounding either one to the nearest integer recovers the exact answer at every $\alpha$. So mitigation helps by a similar factor in both cases, but what differs is whether the residual error is small enough to matter: it leaves a discrete verdict intact for 3-SAT, while on the wider and deeper Hubbard circuits, even the mitigated run is off by about one unit of energy.

The paper has a lot more that I didn't get to here, such as substantial work analyzing different boundary conditions for the Haldane model, a sharding infrastructure for executing QBP on quantum simulators run on HPCs, and a modular framework for different error mitigation techniques. Each one of these was a thread of research one of my amazing co-authors Adrian, Maggie, Connor, and Shannen focused on, and I highly recommend you check out [our paper](https://arxiv.org/abs/2612.15933) to read more about them!

QBP is fully open source, and we built it in a robust way to allow for easy extensions. New simulation methods and new physical modifications to a Hamiltonian (like the quantum dot geometries) each plug into their own small framework, and we'd love to see contributions. Give it a try with `pip install qbp`, and check out the [docs](https://quantumbenchphase.org) to get started!
