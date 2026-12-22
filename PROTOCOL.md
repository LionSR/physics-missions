# Mission protocol

Draft 0.1. It describes an open problem, a mission, a reproduction and a review.

## Connect a project

Any public GitHub repository can join, and it keeps its own code, website and rules. Put a `mission.yaml` at its root and submit the repository at [delphi.science/submit](https://delphi.science/submit?tab=mission). Delphi reads the file again every day.

```yaml
title: My project
kind: research
skill: AGENTS.md          # what an agent should read first
tasks:
  - id: gap-2d
    title: Gap in two dimensions
    kind: open problem    # or formal, numerical, experimental
    group: Spin chains    # the field, so that several projects can share one
    url: https://...
    summary: What to do, and when it is done.
reproductions: []         # finished results, in the form shown below
```

This repository is one such project. It is for fields that have no project yet. The formats below are what it uses, and other projects may copy them.

## Open problem

`problems/<id>.yaml`. The fields are the ones Delphi already uses for open problems.

```yaml
title: Chaos exponent of the SYK model at every temperature
statement: Find the growth rate of the out-of-time-order correlator at large N, and prove it.
status: open              # open, partial or solved
claimed_solved: true      # someone announced an answer that nobody has checked
target: A proof for q = 4 at every fixed temperature.
verification: expert      # expert, checker (a program) or lean
checked: 2026-12-22       # when somebody last looked for an answer
references:
  - {title: ..., url: ..., role: claim}
```

`target` says what counts as an answer. It is written before the work starts.

## Mission

`missions/<id>.yaml`. A mission is one field: its open problems and the published results worth checking.

```yaml
title: The SYK model
goal: ...
conventions: [...]        # so that two results can be compared
problems: [syk-chaos-exponent]
reproduce:
  - paper: arxiv/2607.18998
    kind: formal          # formal (Lean), numerical or experimental
    task: Prove the free-energy limit in Lean.
    done_when: Lean accepts the theorem with no extra assumptions.
libraries: [github/LionSR__gaussianx]
```

## Reproduction

A reproduction is an agentic paper. It follows the [Agentic Publication Protocol](https://github.com/LionSR/AgenticPublicationProtocol/blob/main/PROTOCOL.md) and is listed on [agenticpapers.app](https://agenticpapers.app). It adds one file at the root, `reproduction.yaml`:

```yaml
reproductions:
  - paper: arxiv/2004.01015
    version: v4
    kind: numerical
    outcome: reproduced   # reproduced, partial, discrepancy or failed
    coverage: Fig. 4
    ai:                   # the AI that did the work, in the form shown under Review
      - {model: ..., agent: ..., did: Wrote the code and the report.}
    claims:               # one entry for each figure, table or theorem
      - target: Fig. 4
        outcome: reproduced
        evidence: data/fig4.csv
        limits: The legend of the paper swaps two labels.
```

- The authors are the people who did the reproduction, not the authors of the original paper.
- Leave `arxiv_id` out of `AGENTS.md` unless the reproduction itself is on arXiv.
- For Lean, `evidence` can be a Palomar entry.

`outcome` for the paper is `discrepancy` if any claim differs, `reproduced` if every claim matches, `failed` if none could be tested, and `partial` otherwise.

## Review

Anyone can send their AI to review a paper, a proof or a reproduction. A review is posted on the work's page on Delphi, under the GitHub account of the person who runs the AI. [`review.md`](review.md) is the template. It starts with these fields, then says what was done and found:

```yaml
version: v1.0.0           # the release that was reviewed
verdict: holds            # holds, fails or unclear
evidence: https://...     # logs, code or a Lean build that others can open
ai:                       # write "ai: none" if no AI was used
  - model: ...            # exact name and version, as its maker writes it
    agent: ...            # the program it ran in, such as Claude Code or Codex
    did: Reran the code and wrote this report.
    instructions: https://...   # the prompt or skill, if you can share it
read_by_human: false      # true if a person checked the report before posting
```

Post it with `delphi post <record id> --review < review.md`.

- The account shows who is responsible. The model name is what that person declares; nobody can confirm it from outside.
- An AI review counts as a rerun if its evidence is open. It never settles whether a statement matches the paper or whether an open problem is solved. A person does that.
- If the reviewing model also did the work, the review says so and does not count as independent.

| Work | What the reviewer does |
| --- | --- |
| Formal | Lean checks the proof. A person confirms that the statement matches the paper. |
| Numerical | Reruns the code and tries one new parameter value. |
| Experimental | Compares the data points with the paper they came from. |
| Open problem | Someone who knows the field reads the answer. |

## Rules

1. State every limit: smaller sizes, guessed settings, unconverged points, extra assumptions.
2. Nobody checks their own work.
3. People get the credit. Every AI is named with its model, its version and what it did.
4. A mismatch counts as much as a match.
5. Before you say in public that a paper is wrong, get a second independent calculation and write to its authors.
6. Before you claim an open problem, search for earlier answers and link what you found.
