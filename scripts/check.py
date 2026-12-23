"""Check a mission, a reproduction or a review against PROTOCOL.md.

python scripts/check.py path/to/repo        a repository with mission.yaml or reproduction.yaml
python scripts/check.py path/to/review.md   a review
"""

import re
import sys
from pathlib import Path

import yaml

KINDS = {"formal", "numerical", "experimental"}
MISSION_KINDS = {"reproduction", "certification", "formalization", "benchmark", "research"}
OUTCOMES = {"reproduced", "partial", "discrepancy", "failed"}
# Delphi cuts longer texts.
LENGTHS = {"summary": 360, "adds": 240, "why": 240, "covers": 240}
REVIEW_LINES = ["model", "ai did", "verdict", "version", "evidence", "read by a person"]
RECORD = re.compile(r"^[a-z0-9-]+/\S+$")
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>\n/]* [^<>\n]*>")
APP_FILES = ["AGENTS.md", "README.md", "LICENSE", "paper", "reproduction.yaml"]
CODE_FILES = ["code/figure-reproduction/README.md", "data/README.md", "environment/README.md"]


class Checker:
    def __init__(self):
        self.errors = []

    def load(self, path):
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.errors.append(f"{path}: {error}")
            return {}
        if not isinstance(doc, dict):
            self.errors.append(f"{path}: should be a list of fields")
            return {}
        return doc

    def need(self, where, doc, fields):
        self.errors += [f"{where}: missing {field}" for field in fields if not doc.get(field)]

    def one_of(self, where, doc, field, allowed):
        if doc.get(field) not in allowed:
            self.errors.append(f"{where}: {field} must be one of {', '.join(sorted(allowed))}")

    def paper(self, where, doc):
        if not RECORD.match(str(doc.get("paper", ""))) or re.search(r"^arxiv/.*v\d+$", str(doc.get("paper", ""))):
            self.errors.append(f"{where}: write the paper as arxiv/2004.01015, with the version in its own field")


def read_problem(check, where, path):
    doc = check.load(path)
    check.need(where, doc, ["title", "statement", "target", "checked"])
    check.one_of(where, doc, "status", {"open", "partial", "solved"})
    check.one_of(where, doc, "verification", {"expert", "checker", "lean"})
    for reference in doc.get("references") or []:
        check.need(f"{where}: references", reference, ["title", "url", "role"])
    return doc


def read_mission(check, folder):
    """mission.yaml, and the files in problems/ that belong to its open problems."""
    doc = check.load(folder / "mission.yaml")
    check.need("mission.yaml", doc, ["title", "summary"])
    check.one_of("mission.yaml", doc, "kind", MISSION_KINDS)
    if len(str(doc.get("summary") or "")) > 600:
        check.errors.append("mission.yaml: summary is longer than 600 characters")
    if doc.get("id") and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(doc["id"])):
        check.errors.append("mission.yaml: write id in lower case, with digits and hyphens")
    if doc.get("skill") and not str(doc["skill"]).startswith("https://") and not (folder / doc["skill"]).exists():
        check.errors.append(f"mission.yaml: {doc['skill']} does not exist")

    def lengths(where, item):
        for field, limit in LENGTHS.items():
            if len(str(item.get(field) or "")) > limit:
                check.errors.append(f"{where}: {field} is longer than {limit} characters")

    for item in doc.get("reading") or []:
        where = f"reading: {item.get('title') or item.get('paper')}"
        check.need(where, item, ["paper", "title", "covers"])
        lengths(where, item)
        if not str(item.get("paper")).startswith("https://"):
            check.paper(where, item)

    tasks = doc.get("tasks") or []
    if not tasks and not doc.get("queue_file") and not doc.get("leaderboard_file"):
        check.errors.append("mission.yaml: lists no tasks")
    if len(tasks) > 60:
        check.errors.append("mission.yaml: Delphi shows at most 60 tasks")
    seen, problems = set(), folder / "problems"
    for item in tasks:
        name = item.get("id") or item.get("title")
        where = f"task {name}"
        check.need(where, item, ["title"])
        check.one_of(where, item, "kind", KINDS | {"open problem"})
        lengths(where, item)
        if item.get("paper"):
            check.paper(where, item)
        if name in seen:
            check.errors.append(f"{where}: id is used twice")
        check.errors += [f"{where}: uses {used}, which does not come before it" for used in item.get("uses") or [] if used not in seen]
        seen.add(name)
        path = problems / f"{name}.yaml"
        if item.get("kind") == "open problem" and path.exists():
            problem = read_problem(check, where, path)
            if set(problem.get("uses") or []) != set(item.get("uses") or []):
                check.errors.append(f"{where}: uses is not the same in mission.yaml and {path.name}")
    check.errors += [f"problems/{path.name}: not in mission.yaml" for path in sorted(problems.glob("*.yaml")) if path.stem not in seen]


def read_ai(check, where, doc):
    """Every AI is named with its model, the program it ran in and what it did."""
    if doc.get("ai") == "none":
        return
    if not isinstance(doc.get("ai"), list) or not doc["ai"]:
        check.errors.append(f"{where}: list the AI used, or write ai: none")
        return
    for item in doc["ai"]:
        item = item if isinstance(item, dict) else {}
        check.need(f"{where}: ai", item, ["model", "agent", "did"])
        if item.get("model") and not re.search(r"\d", str(item["model"])):
            check.errors.append(f"{where}: ai: give the version of {item['model']}")


def read_review(check, path):
    """The lines a review starts with, as Delphi reads them."""
    head, _, text = path.read_text(encoding="utf-8").partition("\n\n")
    given = {}
    for line in head.splitlines():
        name, colon, value = line.partition(":")
        if not colon or name.lower() not in REVIEW_LINES:
            check.errors.append(f"{path.name}: {line!r} is not one of the first lines of a review")
            continue
        given.setdefault(name.lower(), []).append(value.strip())
    check.need(path.name, given, REVIEW_LINES[:-1] if given.get("model") != ["none"] else ["verdict", "version", "evidence"])
    check.errors += [f"{path.name}: {name} is given twice" for name in given if name not in ("model", "evidence") and len(given[name]) > 1]
    for model in given.get("model", []):
        if model != "none" and not re.search(r"\d", model):
            check.errors.append(f"{path.name}: give the version of {model}")
    for link in given.get("evidence", []):
        if not re.match(r"https?://\S+$", link):
            check.errors.append(f"{path.name}: evidence is not a link: {link}")
    first = {name: values[0].lower() for name, values in given.items()}
    check.one_of(path.name, first, "verdict", {"holds", "fails", "unclear"})
    check.one_of(path.name, first, "read by a person", {"yes", "no"})
    if not text.strip():
        check.errors.append(f"{path.name}: the review has no text")
    if PLACEHOLDER.search(f"{head}\n{text}"):
        check.errors.append(f"{path.name}: replace the text in <angle brackets>")


def overall(outcomes):
    """The outcome for a paper, from the outcomes of its claims."""
    if "discrepancy" in outcomes:
        return "discrepancy"
    if outcomes in ({"reproduced"}, {"failed"}):
        return outcomes.pop()
    return "partial"


def read_reproduction(check, folder):
    check.errors += [f"missing {name}" for name in APP_FILES if not (folder / name).exists()]
    agents = (folder / "AGENTS.md").read_text(encoding="utf-8") if (folder / "AGENTS.md").exists() else ""
    front = re.match(r"^---\n(.*?)\n---\n", agents, re.DOTALL)
    meta = yaml.safe_load(front[1]) if front else {}
    if meta.get("protocol") != "agentic-publication-protocol":
        check.errors.append("AGENTS.md: the frontmatter does not follow the Agentic Publication Protocol")
    check.need("AGENTS.md", meta, ["protocol_version", "title", "authors", "paper_format", "version", "domain"])
    for heading in ("Identity", "Paper Summary", "Key Results", "Where to Look", "Reader-Help Operating Mode", "Citation"):
        if not re.search(rf"^## {heading}$", agents, re.MULTILINE):
            check.errors.append(f"AGENTS.md: missing section {heading}")
    for path in [folder / "reproduction.yaml", folder / "AGENTS.md", folder / "README.md", folder / CODE_FILES[0], *sorted((folder / "paper").glob("*.md"))]:
        if path.exists() and PLACEHOLDER.search(path.read_text(encoding="utf-8")):
            check.errors.append(f"{path.relative_to(folder)}: replace the text in <angle brackets>")

    entries = check.load(folder / "reproduction.yaml").get("reproductions") or []
    if not entries:
        check.errors.append("reproduction.yaml: lists nothing")
    for entry in entries:
        where = f"reproduction.yaml: {entry.get('paper')}"
        check.need(where, entry, ["paper", "version", "coverage", "library", "claims"])
        check.one_of(where, entry, "kind", KINDS)
        check.one_of(where, entry, "outcome", OUTCOMES)
        check.paper(where, entry)
        if str(meta.get("arxiv_id") or "-") in str(entry.get("paper")):
            check.errors.append("AGENTS.md: arxiv_id is the original paper's. Leave it out.")
        if entry.get("kind") != "formal":
            check.errors += [f"missing {name}" for name in CODE_FILES if not (folder / name).exists()]
        read_ai(check, where, entry)
        claims = entry.get("claims") or []
        for claim in claims:
            at = f"{where}: {claim.get('target', 'claim without target')}"
            check.need(at, claim, ["target", "evidence"])
            check.one_of(at, claim, "outcome", OUTCOMES)
            if claim.get("outcome") != "reproduced":
                check.need(at, claim, ["limits"])
            evidence = str(claim.get("evidence") or "").split("#")[0]
            if not evidence.startswith("https://") and not (folder / evidence).exists():
                check.errors.append(f"{at}: {evidence} does not exist")
        if claims and entry.get("outcome") != (expected := overall({claim.get("outcome") for claim in claims})):
            check.errors.append(f"{where}: the claims add up to {expected}, not {entry.get('outcome')}")


def main(args):
    if len(args) != 1:
        sys.exit(__doc__)
    check, path = Checker(), Path(args[0])
    if path.suffix == ".md":
        read_review(check, path)
        done = "The review follows the format"
    elif (path / "mission.yaml").exists():
        read_mission(check, path)
        done = "The mission follows the format"
    else:
        read_reproduction(check, path)
        done = "The reproduction follows the format"
    if check.errors:
        sys.exit("\n".join(check.errors))
    print(done)


if __name__ == "__main__":
    main(sys.argv[1:])
