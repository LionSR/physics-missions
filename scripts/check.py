"""Check the files here, or one reproduction, against PROTOCOL.md.

python scripts/check.py                     check missions and problems
python scripts/check.py path/to/repo        check a reproduction (an agentic paper)
python scripts/check.py path/to/review.md   check a review
python scripts/check.py --write owner/name  check, then write mission.yaml, which Delphi reads
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
KINDS = {"formal", "numerical", "experimental"}
OUTCOMES = {"reproduced", "partial", "discrepancy", "failed"}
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


def read_problems(check):
    problems = {}
    for path in sorted((ROOT / "problems").glob("*.yaml")):
        doc = check.load(path)
        check.need(path.stem, doc, ["title", "statement", "target", "checked"])
        check.one_of(path.stem, doc, "status", {"open", "partial", "solved"})
        check.one_of(path.stem, doc, "verification", {"expert", "checker", "lean"})
        check.need(path.stem, doc, ["uses"])
        for reference in doc.get("references") or []:
            check.need(f"{path.stem}: references", reference, ["title", "url", "role"])
        problems[path.stem] = doc
    return problems


def read_missions(check, problems):
    missions, seen = {}, set()
    for path in sorted((ROOT / "missions").glob("*.yaml")):
        doc = check.load(path)
        check.need(path.stem, doc, ["title", "goal", "library", "reproduce"])
        library = str(doc.get("library") or "")
        if library and not library.startswith("https://") and not (ROOT / library).is_dir():
            check.errors.append(f"{path.stem}: {library} does not exist")
        for item in doc.get("foundations") or []:
            check.need(f"{path.stem}: foundations", item, ["paper", "covers"])
            check.paper(f"{path.stem}: foundations", item)
        for item in doc.get("reproduce") or []:
            where = f"{path.stem}: {item.get('id', 'item without id')}"
            check.need(where, item, ["id", "title", "why", "task", "done_when", "adds"])
            check.one_of(where, item, "kind", KINDS)
            check.paper(where, item)
            if item.get("id") in seen or item.get("id") in problems:
                check.errors.append(f"{where}: id is used twice")
            check.errors += [f"{where}: uses {used}, which does not come before it" for used in item.get("uses") or [] if used not in seen]
            seen.add(item.get("id"))
        for problem in doc.get("problems") or []:
            if problem not in problems and not RECORD.match(problem):
                check.errors.append(f"{path.stem}: no problem called {problem}")
            uses = problems.get(problem, {}).get("uses") or []
            check.errors += [f"{problem}: uses {used}, which is not in the mission" for used in uses if used not in seen]
        missions[path.stem] = doc
    return missions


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


def for_delphi(repo, missions, problems):
    """The mission.yaml that Delphi reads today: one list of tasks, grouped by mission."""
    home = f"https://github.com/{repo}"
    tasks = []
    for name, mission in missions.items():
        for key in mission.get("problems") or []:
            if (problem := problems.get(key)) and problem["status"] != "solved":
                tasks.append({
                    "id": key, "title": problem["title"], "kind": "open problem", "group": mission["title"],
                    "url": f"{home}/blob/main/problems/{key}.yaml",
                    "summary": f"{problem['statement']} Done when: {problem['target']}", "uses": problem["uses"],
                })
        for item in mission.get("reproduce") or []:
            tasks.append({
                "id": item["id"], "title": item["title"], "kind": item["kind"], "group": mission["title"],
                "paper": item["paper"], "url": f"{home}/blob/main/missions/{name}.yaml",
                "summary": f"{item['task']} Done when: {item['done_when']}",
                **({"uses": item["uses"]} if item.get("uses") else {}), "adds": item["adds"],
            })
    return {
        "title": "Physics missions",
        "kind": "research",
        "summary": "Each mission reproduces papers, collects the shared code and proofs in a library, and uses "
                   "the library to solve open problems. The first mission is the SYK model.",
        "skill": "AGENTS.md",
        "queue_url": f"{home}/tree/main/missions",
        "protocol_url": f"{home}/blob/main/PROTOCOL.md",
        "contribute_url": f"{home}#submit",
        "prompt": f"Read AGENTS.md and PROTOCOL.md in {home}, pick one task from missions/ and do it. "
                  "Ask me before you submit or publish anything.",
        "tasks": tasks,
    }


def main(args):
    check = Checker()
    if args and args[0].endswith(".md"):
        read_review(check, Path(args[0]))
        done = "The review follows the format"
    elif args and args[0] != "--write":
        read_reproduction(check, Path(args[0]))
        done = "The reproduction follows the format"
    else:
        problems = read_problems(check)
        missions = read_missions(check, problems)
        done = f"{len(missions)} missions and {len(problems)} open problems are valid"
    if check.errors:
        sys.exit("\n".join(check.errors))
    if args and args[0] == "--write":
        text = yaml.safe_dump(for_delphi(args[1], missions, problems), sort_keys=False, allow_unicode=True, width=100)
        (ROOT / "mission.yaml").write_text(f"# Written by scripts/check.py. Edit missions/ and problems/ instead.\n{text}", encoding="utf-8")
    print(done)


if __name__ == "__main__":
    main(sys.argv[1:])
