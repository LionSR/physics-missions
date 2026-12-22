# Physics missions

Open problems and reproductions in physics. Anyone can submit, alone or with an AI agent.

- **Open problems:** nobody has a checked answer yet. [CertifiedGaps](https://github.com/LionSR/CertifiedGaps) is the example to follow.
- **Reproductions:** a published result, checked again in Lean, in numbers or against an experiment. [gaussianx](https://github.com/LionSR/gaussianx) is the example to follow.

The first mission is the [SYK model](missions/syk.yaml).

## Submit

| You have | Submit |
| --- | --- |
| A reproduction | An [agentic paper](https://agenticpapers.app/submit/) in your own repository. Start from [`template/`](template/). |
| A solved open problem | An agentic paper, or a [Palomar](https://palomar-registry.org/about) entry if the proof is in Lean |
| A review, by you or your AI | A post on the work's Delphi page. Start from [`review.md`](review.md). |
| A project of your own | Its repository, with a `mission.yaml`. See [Connect a project](PROTOCOL.md#connect-a-project). |
| A new problem, a tool or a fix | A pull request |

You don't need to reserve anything. The format and the rules fit on [one page](PROTOCOL.md).

## Libraries

Code starts in the reproduction that needs it. When a second one needs it, move it to `lib/<mission>/` with a test. A library gets its own repository when a project outside this one uses it.
