---
title: "Projects"
description: "View my past projects."
hideTitle: true
---

## Past Projects

{{< box
    title="CS535 Final Project: QIP = PSPACE"
    meta="December 2026"
    links="Writeup | /files/QIP_Writeup.pdf" >}}
As part of my complexity theory class, I created a short writeup and gave a class presentation on the paper "QIP = PSPACE" by Jain et al., which proves that interactive proofs with a quantum verifier and prover are no more powerful than classical ones. The writeup starts with a classical simplification, expressing a Merlin-Arthur game with classical messages as a linear program. It then moves to the quantum setting, where the messages become quantum states and the linear program becomes a semidefinite program, and gives an overview of how a parallel multiplicative weights algorithm can approximate its optimum in polynomial space.
{{< /box >}}

{{< box
    title="BU CASP Systems Lab: Quantum Clock Synchronization"
    meta="September 2026"
    links="Presentation | /files/QCS_Presentation.pdf" >}}
I gave the first BU CASP Systems Lab reading group talk of the fall semester, a 90-minute presentation describing the paper "Quantum Clock Synchronization Networks: A Survey" by Khalid et al. as well as briefly tying it to classical clock synchronization methods and distributed quantum computing.
{{< /box >}}

{{< box
    title="BU Quantum Seminar: The Variational Quantum Eigensolver"
    meta="September 2026"
    links="Presentation | https://buquantum.org/vqe-slides.pdf" >}}
I gave the first BU Quantum seminar talk of the fall semester, a 90-minute presentation introducing the variational quantum eigensolver assuming no quantum background as well as briefly discussing some experiments I performed using VQE on difficult computational problems.
{{< /box >}}

{{< box
    title="Massachusetts Workforce Data Report"
    meta="May 2026"
    links="Report | https://www.mass.gov/info-details/2026-massachusetts-workforce-data-report-dashboard" >}}
In collaboration with Profs. John Liagouris and Mayank Varia, I wrote secure MPC scripts to privately perform analytics on employment data collected by the state of Massachusetts, contributing to a project of the state's Executive Office of Labor and Workforce Development.
{{< /box >}}

{{< box
    title="MA294 Final Project: Finding (or not) Formulas for Polynomial Roots"
    meta="April 2026"
    links="Writeup | /files/Galois_Writeup.pdf" >}}
As part of my abstract algebra class, I worked on a short writeup re-deriving the quadratic formula and proving the existence of general formulas to find the roots of subquintic polynomials, as well as showing that quintic and higher degree polynomials are not generally solvable and showing how to find polynomials that are unsolvable.
{{< /box >}}

{{< box
    title="iQuHACK 2026: Superquantum Challenge"
    meta="February 2026"
    links="GitHub | https://github.com/adam-godel/2026-Superquantum/, Writeup | /files/iQuHACK_2026_Writeup.pdf" >}}
I participated in iQuHACK 2026, the annual MIT quantum computing hackathon, to investigate various Clifford + T unitary gate decompositions as part of the Superquantum challenge. My team implemented these gate constructions as QASM files, using mathematical reductions and brute-force optimizations, as well as creating a writeup and presentation describing the work we did for the project.
{{< /box >}}

{{< box
    title="PY536 Final Project: Investigating Quantum-Inspired Classical Algorithms"
    meta="September 2025 - December 2025"
    links="Presentation | /files/QICA_Presentation.pdf, Writeup | /files/QICA_Writeup.pdf" >}}
As part of my quantum computing class, I participated in a project with physics PhD student Egemen Tunca where we researched and debated the following proposition: "A quantum inspired classical algorithm will become the default algorithm for an industrially relevant computational task in the next decade." I argued in favor of the proposition and my partner argued against. We created a presentation which lasted roughly 40 minutes in total as well as an associated writeup describing our arguments, specifically centering around quantum-inspired algorithms for linear algebra and search problems.
{{< /box >}}

{{< box
    title="Directed Reading Program: Mathematical Foundations of Quantum Mechanics"
    meta="January 2025 - May 2025"
    links="Presentation | /files/DRP_Presentation.pdf" >}}
I participated in the BU math department's directed reading program, where I met weekly with PhD student John Ivanhoe. Using John Conway's <i>A Course in Functional Analysis</i> and David Griffiths' <i>Introduction to Quantum Mechanics</i>, we built up a physical intuition for mathematical concepts such as the Fourier transform through derivations of solutions for the Schrödinger equation and the uncertainty principle. We also looked at the quantum phase estimation algorithm. The meetings culminated in a 10 minute presentation to the BU math department at the end of the semester.
{{< /box >}}

{{< box
    title="YQuantum 2025: Travelers-Capgemini Challenge"
    meta="April 2025"
    links="GitHub | https://github.com/adam-godel/yquantum-2025-travelers-capgemini" >}}
I participated in YQuantum 2025, the annual Yale quantum computing hackathon, to investigate the viability of a recursive search maximum independent set algorithm for graph coloring and its applicability to risk minimization in insurance. We used the Los Angeles County Fire Hazard Zones database to simulate 20–200 acre zones with a certain wildfire severity level as graphs, creating an algorithmic approach that better ensures that insurance companies diversify their portfolios.
{{< /box >}}

{{< box
    title="iQuHACK 2025: Alice & Bob Challenge"
    meta="February 2025"
    links="GitHub | https://github.com/adam-godel/2025-Alice-and-Bob" >}}
I won second place at iQuHACK 2025, the annual MIT quantum computing hackathon. Working with four other students from BU, I investigated the quantum physics of cat qubits, the qubit model used by Alice & Bob in hopes of reducing bit flip errors at the cost of only a small increase of phase flip errors. We put ourselves in the shoes of an Alice & Bob quantum engineer for 24 hours, working on modeling Wigner plots of concepts such as Zeno gates, quantum decoherence, and parametric optimizations.
{{< /box >}}

{{< box
    title="CGSA Website"
    meta="August 2024 - December 2024"
    links="Website | https://bucgsa.org, GitHub | https://github.com/Hack4Impact-BU/cgsa-website" >}}
I worked on this project to revamp the website of the BU Center for Gender, Sexuality & Activism as lead software engineer for BU Hack4Impact. The website includes native forms and a blog section with an admin page where site admins can view form responses and make blog posts that are also automatically emailed to students in their newsletter. The site was made using React and NodeJS, and uses MongoDB, Netlify, and Heroku for hosting.
{{< /box >}}

{{< box
    title="Glued Trees"
    meta="March 2024 - June 2024"
    links="Website | https://www.gluedtrees.com, GitHub | https://github.com/adam-godel/glued-trees" >}}
I was selected as a winner of QRISE 2024, the Quantum Research & Industry Skills Exchange. I worked with Katie Emerson, a first-year computer science student at Wellesley College, to create a quantum circuit implementation for the glued trees problem using coupled harmonic oscillators as described in [this paper](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.13.041041). We were able to create an implementation using the Classiq software development kit that works for up to 10 qubits efficiently, equivalent to 512 columns per tree. As a winner of the research exchange, I had the opportunity to present our results to Classiq on May 28th, 2024.

I then worked with Classiq, a quantum computing software company, to create a quantum circuit implementation for the glued trees algorithm that can run on real quantum hardware for qubit sizes too large to simulate. I created an algorithm that can run for an arbitrary number of qubits, as well as an educational website that introduces the problem and describes my implementation. The algorithm is featured in the Classiq library GitHub repository and Classiq's software development kit documentation.
{{< /box >}}

{{< box
    title="iQuHACK 2024: QuEra Challenge"
    meta="February 2024"
    links="Documentation | /files/iQuHACK_2024_Documentation.pdf, GitHub | https://github.com/Matthew-Marsicano/2024_QuEra" >}}
I won second place at iQuHACK 2024, the annual MIT quantum computing hackathon. Working with four other students from Northeastern and Yale, I investigated the maximum independent set problem with vertices connecting edges up to three times the lattice constant in a square graph. We used Aquila, QuEra's 256-qubit quantum computer, along with Bloqade, QuEra's software development kit. I did most of the programming for the team, using both Julia to perform classical simulations and Python to interact with the quantum hardware.
{{< /box >}}
