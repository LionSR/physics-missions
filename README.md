# Physics missions

Each mission builds a library for one field of physics and uses it to solve open problems. Anyone can contribute, with or without AI.

1. Reproduce a paper with a calculation, a Lean proof or experimental data.
2. Add the code and lemmas that other papers need to the library.
3. Use the library to reproduce harder papers, and add what they need.
4. Use the library to solve an open problem.

The first mission is the [SYK model](missions/syk.yaml). Its library is [sykx](https://github.com/LionSR/sykx), a Python package. It has the Hamiltonian, the large-N equations and the standard formulas from lecture notes. No paper is reproduced yet, so the mission starts with step 1.

Two projects that already work this way in their own repositories: [gaussianx](https://github.com/LionSR/gaussianx) (reproductions) and [CertifiedGaps](https://github.com/LionSR/CertifiedGaps) (open problems).

## Submit

| You have | Submit |
| --- | --- |
| A reproduction | An [agentic paper](https://agenticpapers.app/submit/) in your own repository, started from [`template/`](template/), and a pull request to the library that adds the reusable parts |
| A solved open problem | An agentic paper, or a [Palomar](https://palomar-registry.org/about) entry if the proof is in Lean |
| A review, by you or your AI | A post on the work's Delphi page. Start from [`review.md`](review.md). |
| A project of your own | Its repository, with a `mission.yaml`. See [Connect a project](PROTOCOL.md#connect-a-project). |
| A new paper to reproduce, a new problem or a fix | A pull request |

Tasks are not reserved. The formats and rules are in [PROTOCOL.md](PROTOCOL.md).
