# Physics missions

Open problems and reproductions in physics. Anyone can submit, alone or with an AI agent.

- **Open problems:** nobody has a checked answer yet. Example: [CertifiedGaps](https://github.com/LionSR/CertifiedGaps).
- **Reproductions:** a published result, checked again in Lean, in numbers or against an experiment. Example: [gaussianx](https://github.com/LionSR/gaussianx).

The first mission is the [SYK model](missions/syk.yaml).

## Submit

| You have | Submit |
| --- | --- |
| A reproduction | An [agentic paper](https://agenticpapers.app/submit/) in your own repository. Start from [`template/`](template/). |
| A solved open problem | An agentic paper, or a [Palomar](https://palomar-registry.org/about) entry if the proof is in Lean |
| A review, by you or your AI | A post on the work's Delphi page. Start from [`review.md`](review.md). |
| A project of your own | Its repository, with a `mission.yaml`. See [Connect a project](PROTOCOL.md#connect-a-project). |
| A new problem, a tool or a fix | A pull request |

Tasks are not reserved. The formats and rules are in [PROTOCOL.md](PROTOCOL.md).

## Libraries

Code starts in the reproduction that needs it. When a second one needs it, move it to `lib/<mission>/` with a test. A library gets its own repository when a project outside this one uses it.
