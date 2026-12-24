# /// script
# dependencies = ["jsonschema", "pyyaml"]
# ///
"""Check a mission, a reproduction or a review against PROTOCOL.md.

uv run scripts/check.py path/to/repo        a repository with mission.yaml or reproduction.yaml
uv run scripts/check.py path/to/review.md   a review

The fields are defined in schema/. This script also checks what a schema cannot: the order of the tasks, links to other
missions, files that must exist, and outcomes that must add up. `uv run` installs the packages it needs.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

SCHEMAS = {path.name.split(".")[0]: json.loads(path.read_text(encoding="utf-8")) for path in (Path(__file__).parent.parent / "schema").glob("*.json")}
REGISTRY = Registry().with_resources((schema["$id"], Resource.from_contents(schema)) for schema in SCHEMAS.values())
REVIEW_LINES = ["model", "ai did", "verdict", "version", "evidence", "read by a person"]
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>\n/]* [^<>\n]*>")
APP_FILES = ["AGENTS.md", "README.md", "LICENSE", "paper", "reproduction.yaml"]
CODE_FILES = ["code/figure-reproduction/README.md", "data/README.md", "environment/README.md"]


class Loader(yaml.SafeLoader):
    """Reads a date as text, as other languages do."""


Loader.yaml_implicit_resolvers = {
    first: [(tag, pattern) for tag, pattern in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load(text):
    return yaml.load(text, Loader)


def innermost(error):
    """The errors inside a value that may have several forms, such as a list or none. They say more than the outer one."""
    inside = [inner for inner in error.context or [] if len(inner.absolute_path) > len(error.absolute_path)]
    return [found for inner in inside for found in innermost(inner)] or [error]


def explain(error):
    """The message of a schema error, without the text of a long value."""
    if error.validator == "maxLength":
        return f"longer than {error.validator_value} characters"
    if error.validator == "required":
        return "missing " + ", ".join(field for field in error.validator_value if field not in error.instance)
    if error.validator == "additionalProperties":
        known = error.schema["properties"]
        return "unknown field " + ", ".join(field for field in error.instance if field not in known and not field.startswith("x-"))
    if error.validator == "anyOf" and isinstance(error.instance, dict):
        return "needs one of " + ", ".join(field for form in error.validator_value for field in form["required"])
    if error.validator in ("anyOf", "not", "pattern"):
        about = error.schema.get("description")
        return f"{str(error.instance)[:80]!r} is not allowed" + (f". Expected: {about}" if about else "")
    return error.message


class Checker:
    def __init__(self):
        self.errors = []

    def load(self, path, schema, name):
        """The content of a file if it follows its schema, else None."""
        try:
            doc = load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.errors.append(f"{name}: {error}")
            return None
        found = sorted(Draft202012Validator(SCHEMAS[schema], registry=REGISTRY).iter_errors(doc), key=lambda error: list(map(str, error.path)))
        for error in [inner for outer in found for inner in innermost(outer)]:
            place, item = [], doc
            for step in error.absolute_path:
                item = item[step]
                label = (item.get("id") or item.get("target") or item.get("paper")) if isinstance(item, dict) else None
                place.append(str(label or step))
            message = ": ".join([name, *place, explain(error)])
            if message not in self.errors:
                self.errors.append(message)
        return None if found else doc

    def need(self, where, doc, fields):
        self.errors += [f"{where}: missing {field}" for field in fields if not doc.get(field)]

    def one_of(self, where, doc, field, allowed):
        if doc.get(field) not in allowed:
            self.errors.append(f"{where}: {field} must be one of {', '.join(sorted(allowed))}")

    def link(self, where, address):
        """An address in another repository, such as LionSR/sykx#syk-large-n, leads to a mission and to one of its tasks."""
        repo, _, task = address.partition("#")
        try:
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/HEAD/mission.yaml", timeout=20) as page:
                other = load(page.read()) or {}
        except urllib.error.HTTPError as error:
            self.errors.append(f"{where}: {repo} has no mission.yaml ({error.code})")
            return
        except OSError as error:
            self.errors.append(f"{where}: could not read the mission.yaml of {repo}: {error}")
            return
        # A mission that keeps its tasks in a file of its own has them in its own format.
        if task and other.get("tasks") and task not in {item.get("id") for item in other["tasks"]}:
            self.errors.append(f"{where}: {repo} has no task {task}")


def read_mission(check, folder):
    """mission.yaml, and the files in problems/ that belong to its open problems."""
    doc = check.load(folder / "mission.yaml", "mission", "mission.yaml")
    if doc is None:
        return
    for field in ("skill", "queue_file", "leaderboard_file"):
        if doc.get(field) and not doc[field].startswith("https://") and not (folder / doc[field]).exists():
            check.errors.append(f"mission.yaml: {doc[field]} does not exist")

    seen, problems = set(), folder / "problems"
    for item in doc.get("tasks") or []:
        name = item["id"]
        where = f"task {name}"
        if name in seen:
            check.errors.append(f"{where}: id is used twice")
        for used in item.get("uses") or []:
            if "/" in used:
                check.link(where, used)
            elif used not in seen:
                check.errors.append(f"{where}: uses {used}, which does not come before it")
        seen.add(name)
        answered = set()
        for answer in item.get("answers") or []:
            report = answer["report"]
            place = f"{where}: the answer to {report}"
            if (report.lower(), answer.get("version")) in answered:
                check.errors.append(f"{place} is there twice")
            answered.add((report.lower(), answer.get("version")))
            if not report.startswith("https://") and not answer.get("version"):
                check.errors.append(f"{place}: missing version")
            if answer["answer"] == "not accepted" and answer.get("left"):
                check.errors.append(f"{place}: left is only for an accepted report")
        path = problems / f"{name}.yaml"
        if item["kind"] == "open problem" and path.exists():
            problem = check.load(path, "problem", f"problems/{path.name}")
            if problem and set(problem.get("uses") or []) != set(item.get("uses") or []):
                check.errors.append(f"{where}: uses is not the same in mission.yaml and {path.name}")
    check.errors += [f"problems/{path.name}: not in mission.yaml" for path in sorted(problems.glob("*.yaml")) if path.stem not in seen]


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
    meta = load(front[1]) if front else {}
    if meta.get("protocol") != "agentic-publication-protocol":
        check.errors.append("AGENTS.md: the frontmatter does not follow the Agentic Publication Protocol")
    check.need("AGENTS.md", meta, ["protocol_version", "title", "authors", "paper_format", "version", "domain"])
    for heading in ("Identity", "Paper Summary", "Key Results", "Where to Look", "Reader-Help Operating Mode", "Citation"):
        if not re.search(rf"^## {heading}$", agents, re.MULTILINE):
            check.errors.append(f"AGENTS.md: missing section {heading}")
    for path in [folder / "reproduction.yaml", folder / "AGENTS.md", folder / "README.md", folder / CODE_FILES[0], *sorted((folder / "paper").glob("*.md"))]:
        if path.exists() and PLACEHOLDER.search(path.read_text(encoding="utf-8")):
            check.errors.append(f"{path.relative_to(folder)}: replace the text in <angle brackets>")

    doc = check.load(folder / "reproduction.yaml", "reproduction", "reproduction.yaml")
    for entry in [*(doc.get("reproductions") or []), *(doc.get("solutions") or [])] if doc else []:
        where = f"reproduction.yaml: {entry.get('paper') or entry['task']}"
        if meta.get("arxiv_id") and str(meta["arxiv_id"]) in entry.get("paper", ""):
            check.errors.append("AGENTS.md: arxiv_id is the original paper's. Leave it out.")
        if entry.get("task"):
            check.link(where, entry["task"])
        if entry.get("kind", "formal") != "formal":
            check.errors += [f"missing {name}" for name in CODE_FILES if not (folder / name).exists()]
        for claim in entry["claims"]:
            evidence = claim["evidence"].split("#")[0]
            if not evidence.startswith("https://") and not (folder / evidence).exists():
                check.errors.append(f"{where}: {claim['target']}: {evidence} does not exist")
        if "paper" in entry and entry["outcome"] != (expected := overall({claim["outcome"] for claim in entry["claims"]})):
            check.errors.append(f"{where}: the claims add up to {expected}, not {entry['outcome']}")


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
