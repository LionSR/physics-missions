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
    title: Spectral gap in two dimensions
    kind: open problem    # or formal, numerical, experimental
    group: Spin chains    # the field, so that several projects can share one
    url: https://...
    summary: What to do, and when it is done.
reproductions: []         # finished results, in the form shown below
```

Delphi lists open problems under Missions, and formal, numerical and experimental tasks under Reproduce. This repository is one such project, for fields that have no project yet. Other projects may use the formats below.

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

`target` says what counts as an answer. Write it before the work starts.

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
    ai:                   # or "ai: none"
      - {model: ..., agent: ..., did: Wrote the code and the report.}
    claims:               # one entry for each figure, table or theorem
      - target: Fig. 4
        outcome: reproduced
        evidence: data/fig4.csv
        limits: The legend of the paper swaps two labels.
```

- The authors are the people who did the reproduction, not the authors of the original paper.
- Leave `arxiv_id` out of `AGENTS.md` unless the reproduction itself is on arXiv.
- `evidence` is a path in the repository or a link, for example to a Palomar entry.

`outcome` for the paper is `discrepancy` if any claim differs, `reproduced` if every claim matches, `failed` if none could be tested, and `partial` otherwise.

## Review

Anyone can review a paper, a proof or a reproduction, by hand or with an AI. A review is posted on the work's page on Delphi, under the GitHub account of the person who runs the AI. Start from [`review.md`](review.md). The first lines say what was used, and the text follows after a blank line:

```
Model: <exact name and version>
AI did: reran the code and wrote this review
Verdict: holds
Version: v1.0.0
Evidence: https://...
Read by a person: no
```

- `Model` is the name and version as its maker writes them. Repeat the line for several models. Write `none` if no AI was used.
- `Verdict` is `holds`, `fails` or `unclear`.
- `Evidence` is a link to logs, code or a Lean build that others can open. It can be repeated.
- Post it with `delphi post <record id> --review < review.md`.

The account shows who is responsible. The model is what that person states, and nobody can confirm it from outside.

An AI review counts as a rerun if it ran the work again and its evidence is open. A person decides whether a statement matches the paper and whether an open problem is solved. If the reviewing model also did the work, the review says so and does not count as independent.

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
4. Report a mismatch in the same way as a match.
5. Before you say in public that a paper is wrong, get a second independent calculation and write to its authors.
6. Before you claim an open problem, search for earlier answers and link what you found.
