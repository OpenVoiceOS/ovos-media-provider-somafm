#!/usr/bin/env python3
"""Compare the tables of the README and docs/ with the source files. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_media_provider_somafm"
errors = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def check(what, documented, source):
    if documented != source:
        errors.append(f"{what}: docs {documented!r}, source {source!r}")
    print(f"compared {what}")


def table(path, header):
    """The rows of the table in ``path`` whose first header cell is ``header``."""
    rows, inside = [], False
    for line in read(path).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == header:
            inside = True
        elif inside and not set(cells[0]) <= {"-"}:
            rows.append(cells)
    if not rows:
        errors.append(f"{path}: no table {header}")
    return rows


def bare(cell):
    return cell.strip("`\"")


tree = ast.parse(read("ovos_media_provider_somafm/__init__.py"))
nodes = list(ast.walk(tree))
cls = next(n for n in nodes if isinstance(n, ast.ClassDef))
search = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "search")

# configuration keys that the plugin reads
keys = {n.args[0].value: str(n.args[1].value) for n in nodes
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.config.get"}
rows = table("README.md", "Key")
check("config keys", {bare(r[0]): bare(r[1]) for r in rows if r[2] == "plugin"}, keys)
block = json.loads(re.search(r"```json\n(.*?)```", read("README.md"), re.S).group(1))
check("keys of the JSON block", set(block["media_providers"]["somafm"]) - set(keys), set())

# entry point and names
project = tomllib.loads(read("pyproject.toml"))["project"]
(group, points), = project["entry-points"].items()
(name, target), = points.items()
page = read("docs/python.md")
check("entry point", (f"`{group}`" in page, f"as `{name}`" in page), (True, True))
check("class path", f"`{target.replace(':', '.')}`" in page, True)
check("entry point in the config block", list(block["media_providers"]), [name])

# arguments of search()
positional = search.args.args[1:]
pad = [None] * (len(positional) - len(search.args.defaults))
args = [(a.arg, d) for a, d in zip(positional, pad + search.args.defaults)]
args += list(zip((a.arg for a in search.args.kwonlyargs), search.args.kw_defaults))
source_args = {a: "required" if d is None else repr(d.value).replace("'", '"') for a, d in args}
documented = {bare(r[0]): r[1].strip("`") for r in table("docs/python.md", "Argument")}
check("search() arguments", documented, source_args)

# media types
served = next(n.value for n in cls.body if isinstance(n, ast.AnnAssign)
              and n.target.id == "SERVED_MEDIA")
line = re.search(r"serves these media types: (.*)\.\n", read("docs/search.md")).group(1)
check("served media types", set(re.findall(r"`(\w+)`", line)),
      {e.attr.lower() for e in served.elts})

# word lists
words = {d.name: {f.stem: f.read_text(encoding="utf-8").split("\n") for f in d.glob("*.voc")}
         for d in (PACKAGE / "locale").iterdir()}
words = {lang: {k: sorted(filter(None, v)) for k, v in f.items()} for lang, f in words.items()}
rows = table("docs/search.md", "Language")
check("radio words", {r[0]: sorted(re.findall(r"`([^`]+)`", r[1])) for r in rows if r[1] != "no file"},
      {lang: f["radio"] for lang, f in words.items()})
check("languages without a file", [r[0] for r in rows if r[1] == "no file" and r[0] in words], [])
service = {w for f in words.values() for w in f["somafm"]}
sentence = re.search(r"The words (.*) name the service", read("docs/search.md")).group(1)
check("service words", set(re.findall(r"`([^`]+)`", sentence)), service)

# titles of the tests
score = next(n.value.value for n in tree.body if isinstance(n, ast.Assign)
             and n.targets[0].id == "NAMED_SERVICE")
tests = ast.parse(read("test/test_service_name.py"))
cases = {}
for func in (n for n in tests.body if isinstance(n, ast.FunctionDef)):
    for deco in func.decorator_list:
        for row in ast.literal_eval(deco.args[1]):
            cases[(row[1], "radio")] = row[2] if len(row) > 2 else "all"
    for node in (n for n in ast.walk(func) if isinstance(n, ast.Compare)):
        call, expected = node.left, node.comparators[0]
        if ast.unparse(call).startswith("list("):
            call = call.args[0]
        if not (isinstance(call, ast.Call) and ast.unparse(call.func) == "ask"):
            continue
        if not isinstance(call.args[0], ast.Constant) or not isinstance(call.args[0].value, str):
            continue
        medium = next((k.value.attr.lower() for k in call.keywords if k.arg == "medium"), "radio")
        if isinstance(expected, ast.List):
            result = expected.elts[0].value if expected.elts else "none"
        elif isinstance(expected, ast.Dict) and not expected.keys:
            result = "none"
        else:
            result = "all"
        cases[(call.args[0].value, medium)] = result
for title, medium, channels, confidence in table("docs/search.md", "Title"):
    title, medium = bare(title), bare(medium)
    named = any(re.search(rf"\b{re.escape(w)}\b", title) for w in service)
    want = "none" if channels == "none" else str(score) if named else "0.0"
    check(f"title {title!r}", (channels, confidence), (cases.get((title, medium)), want))
check("score in the text", f"`match_confidence` {score}" in read("docs/search.md"), True)

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
