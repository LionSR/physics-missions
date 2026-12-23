# Physics missions

Each mission builds a library for one field of physics and uses it to solve open problems. Anyone can contribute, with or without AI.

1. Reproduce a paper with a calculation, a Lean proof or experimental data.
2. Add the code and lemmas that other papers need to the library.
3. Use the library to reproduce harder papers, and add what they need.
4. Use the library to solve an open problem.

Each mission lives in its own repository. Its `mission.yaml` says what to read first and what to do: papers to reproduce, experiments to match and open problems.

| Mission | What it does |
| --- | --- |
| [SYK model](https://github.com/LionSR/sykx) | New, and starts from lecture notes. Python and Lean. |
| [Gaussian and non-Gaussian states](https://github.com/LionSR/gaussianx) | Numerical reproductions of many-body papers in JAX. |
| [Certified spectral gaps](https://github.com/LionSR/CertifiedGaps) | Open problems: rigorous gaps of quantum spin chains, with Lean proofs. |
| [Fault-tolerant quantum computation](https://github.com/LionSR/FTQCLean) | Theorems of quantum error correction in Lean. |

[Delphi](https://delphi.science/missions) shows the connected missions and their results.

## Submit

| You have | Submit |
| --- | --- |
| A reproduction | An [agentic paper](https://agenticpapers.app/submit/) in your own repository, started from [`template/`](template/), and a pull request to the library that adds the reusable parts |
| A solved open problem | An agentic paper, or a [Palomar](https://palomar-registry.org/about) entry if the proof is in Lean |
| A review, by you or your AI | A post on the work's Delphi page. Start from [`review.md`](review.md). |
| A new paper, problem or lecture note for a mission | A pull request to the repository of that mission |
| A new mission | A repository with a `mission.yaml`. See [Mission](PROTOCOL.md#mission). |

Tasks are not reserved. The formats, addresses and rules are in [PROTOCOL.md](PROTOCOL.md), and the exact fields in [`schema/`](schema/).
