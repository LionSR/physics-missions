# Mission protocol

Draft 0.1. A mission reproduces papers, collects the shared code and proofs in a library, and uses the library to solve open problems. This file describes the formats.

## Mission

A mission covers one field and lives in the repository of its library. Any public GitHub repository can be one, and it keeps its own code, website and rules. Put a `mission.yaml` at its root:

```yaml
id: syk                   # the name in the address of its page on Delphi
title: The SYK model
kind: research
summary: What the mission is for, in a few sentences.
skill: AGENTS.md          # what an agent reads first
contribute_url: https://github.com/LionSR/sykx/blob/main/CONTRIBUTING.md
reading:                  # lecture notes and reviews to read first, in order
  - paper: arxiv/1711.08482
    title: "Sárosi: AdS2 holography and the SYK model"
    covers: The model, the large-N equations and the four-point function.
tasks:                    # in order: a task comes after the tasks it uses
  - id: syk-large-n
    title: Large-N solution and chaos
    kind: numerical       # formal (Lean), numerical, experimental or open problem
    paper: arxiv/1604.07818
    uses: [syk-basics]
    summary: "What to do. Done when: every numerical figure for q = 4 is compared."
    why: The standard reference for the model.
    adds: The large-N equations in real time.
```

A project that already keeps its tasks in a file of its own can name it with `queue_file` or `leaderboard_file`, as [gaussianx](https://github.com/LionSR/gaussianx/blob/main/mission.yaml) and [CertifiedGaps](https://github.com/LionSR/CertifiedGaps/blob/main/mission.yaml) do.

Check it with `python scripts/check.py path/to/repo`, then submit the repository at [delphi.science/submit](https://delphi.science/submit?tab=mission). Delphi reads the file again every day.

How to choose the tasks:

1. Start with good lecture notes. Turning them into code or proofs gives the library its basic parts.
2. Then take papers that matter to the field and need little else.
3. Then take papers that need what the library already has. `adds` says what each one leaves behind for the next.
4. Match an experiment (`experimental`) once the library can calculate what was measured.
5. Open problems come last. They list in `uses` what they need.

`why` says in one line why a paper is worth the work. Give the date and source of citation counts in a comment.

## Open problem

A task of kind `open problem` with a file `problems/<id>.yaml` in the same repository. `target` says what counts as an answer. Write it before the work starts.

```yaml
title: Chaos exponent of the SYK model at every temperature
statement: Find the growth rate of the out-of-time-order correlator at large N, and prove it.
status: open              # open, partial or solved
claimed_solved: true      # a solution was announced but not verified
target: A proof for q = 4 at every fixed temperature.
verification: expert      # expert, checker (a program) or lean
uses: [syk-large-n]       # the tasks it needs
checked: 2026-12-22       # when somebody last looked for an answer
references:
  - {title: ..., url: ..., role: claim}
```

## Library

- A library is a community project from the start. Anyone can add to it, and someone other than the author reviews each change.
- It begins with one file of conventions, taken from a standard paper or lecture notes, with the conversion for each paper.
- A reproduction starts from the library and adds what later papers need. What only one paper needs stays with that reproduction.
- Every addition has a test, or a proof that Lean accepts, and names the paper it comes from.
- Extend what is there before you add a second version.
- Check the licence before you copy code or a proof.
- If a result in the library turns out to be wrong, open an issue that lists the reproductions that use it.
- Use another mission's library instead of copying from it. General code goes to the library that is closest to it.
- When the library makes a new paper or problem possible, add it to the mission.

## Reproduction

A reproduction is an agentic paper. It follows the [Agentic Publication Protocol](https://github.com/LionSR/AgenticPublicationProtocol/blob/main/PROTOCOL.md) and is listed on [agenticpapers.app](https://agenticpapers.app). It adds one file at the root, `reproduction.yaml`:

```yaml
reproductions:
  - paper: arxiv/2004.01015
    version: v4
    kind: numerical
    outcome: reproduced   # reproduced, partial, discrepancy or failed
    coverage: Fig. 4
    library: https://...  # the pull request that adds the reusable parts, or none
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

The account holder is responsible for the review. The model name is self-reported and cannot be verified.

An AI review counts as a rerun if it ran the work again and its evidence is open. A person decides whether a statement matches the paper and whether an open problem is solved. If the reviewing model also did the work, the review says so and does not count as independent.

| Work | What the reviewer does |
| --- | --- |
| Formal | Lean checks the proof. A person confirms that the statement matches the paper. |
| Numerical | Reruns the code and tries one new parameter value. |
| Experimental | Checks the data points against the paper they came from, and reruns the calculation. |
| Open problem | Someone who knows the field reads the answer. |

## Rules

1. State every limit: smaller sizes, guessed settings, unconverged points, extra assumptions.
2. Results are checked by someone other than the author.
3. Authors are people. Name every AI with its model, its version and what it did.
4. Report discrepancies as well as agreements.
5. Before you publicly report an error in a paper, get a second independent calculation and contact the authors.
6. Before you claim a solution, search for earlier solutions and cite them.
