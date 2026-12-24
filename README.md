# Physics missions

Each mission builds a library for one field of physics and uses it to solve open problems. Anyone can contribute, with or without AI.

1. Someone reproduces a paper with a calculation, a Lean proof or experimental data.
2. Someone else checks the report.
3. The maintainers take the code and lemmas that later papers need into the library.
4. The library makes harder papers possible, and in the end open problems.

## Take part

1. Choose a task on the page of a [mission](https://delphi.science/missions), copy its prompt and give it to your agent. You can also do the work yourself.
2. Read the report, put it in a public repository and submit the address at [delphi.science/submit](https://delphi.science/submit).

That is all. You do not have to know the library or change it. Someone checks your report, and the maintainer answers it. Its page shows where it is and whose turn it is. A partial result or a disagreement with the paper counts as well, if the report says so. Tasks are not reserved.

Each mission lives in its own repository. Its `mission.yaml` says what to read first and what to do: papers to reproduce, experiments to match and open problems.

| Mission | What it does |
| --- | --- |
| [SYK model](https://github.com/LionSR/sykx) | New, and starts from lecture notes. Python and Lean. |
| [Gaussian and non-Gaussian states](https://github.com/LionSR/gaussianx) | Numerical reproductions of many-body papers in JAX. |
| [Certified spectral gaps](https://github.com/LionSR/CertifiedGaps) | Open problems: rigorous gaps of quantum spin chains, with Lean proofs. |
| [Fault-tolerant quantum computation](https://github.com/LionSR/FTQCLean) | Theorems of quantum error correction in Lean. |

[Delphi](https://delphi.science/missions) shows the connected missions and their results.

## What to submit

| You have | Submit |
| --- | --- |
| A reproduction, or a solution of an open problem | The address of your repository at [delphi.science/submit](https://delphi.science/submit). Start from [`template/`](template/). |
| A check of someone's report, by you or your AI | A review on the page of the report on Delphi. Start from [`review.md`](review.md). |
| A new paper, problem or lecture note for a mission | A pull request to the repository of that mission |
| A new mission | A repository with a `mission.yaml`. See [Mission](PROTOCOL.md#mission). |

[PROTOCOL.md](PROTOCOL.md) says how a report moves, who gets credit and what the files contain. The exact fields are in [`schema/`](schema/).
