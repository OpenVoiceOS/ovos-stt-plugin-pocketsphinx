"""Compare the tables and examples in the pages with the source files.

Standard library only; the package is read as text, never imported.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_stt_plugin_pocketsphinx"

readme = (ROOT / "readme.md").read_text()
models = (ROOT / "docs/models.md").read_text()
python = (ROOT / "docs/python.md").read_text()
quirks = (ROOT / "docs/prerelease-quirks.md").read_text()
init_src = (PKG / "__init__.py").read_text()
rec_src = (PKG / "recognizer.py").read_text()
project = (ROOT / "pyproject.toml").read_text()

errors = []


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        errors.append(name)


def rows(text, header):
    """Cells of the table that starts with `header`, without backticks."""
    lines = text[text.index(header):].splitlines()[2:]
    out = []
    for line in lines:
        if not line.startswith("|"):
            break
        out.append([c.strip().replace("`", "") for c in line.strip("|").split("|")])
    return out


init = ast.parse(init_src)
rec = ast.parse(rec_src)

# configuration keys and the variable each one fills
config_vars = {}
for node in ast.walk(init):
    if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
            and ast.unparse(node.value.func) == "self.config.get"):
        config_vars[node.targets[0].id] = node.value.args[0].value
keys = set(config_vars.values())
table = {r[0] for r in rows(readme, "| Key | Default |")}
check("readme key table", table == keys | {"lang"}, f"{sorted(table)}")

# built-in model paths
method = next(n for n in ast.walk(rec)
              if isinstance(n, ast.FunctionDef) and n.name == "get_default_english_model")
joins = {}
for node in method.body:
    if isinstance(node, ast.Assign):
        parts = [a.value if isinstance(a, ast.Constant) else a.id if isinstance(a, ast.Name) else None
                 for a in node.value.args]
        joins[node.targets[0].id] = parts
base = joins["language_directory"][1]
paths = {var: f"{base}/{joins[var][1]}" for var in ("hmm", "lm", "pho")}
expected = {config_vars[var]: path for var, path in paths.items()}
found = dict(rows(models, "| Key | Built-in path |"))
check("built-in model paths", found == expected, f"{found}")

# fallback log messages, by the variable that the branch fills
logs = {}
for node in ast.walk(init):
    if isinstance(node, ast.If):
        calls = [s for s in node.body if isinstance(s, ast.Expr) and ast.unparse(s.value).startswith("LOG.info")]
        assigns = [s for s in node.body if isinstance(s, ast.Assign)]
        if calls and assigns:
            logs[config_vars[assigns[0].targets[0].id]] = calls[0].value.args[0].value
found = dict(rows(models, "| Key | Log message |"))
check("log messages", found == logs, f"{found}")

# default column: the keys with an English fallback have a built-in file
defaults = {r[0]: r[1] for r in rows(readme, "| Key | Default |")}
for key in logs:
    noun = "dictionary" if expected[key].endswith(".dict") else "model"
    check(f"default {key}", defaults[key] == f"English: the built-in {noun}. Other languages: none.", defaults[key])
check("default lang", defaults["lang"] == "stt.lang, then the global lang", defaults["lang"])

# path errors, in source order
messages = []
for node in ast.walk(rec):
    if isinstance(node, ast.Raise) and ast.unparse(node.exc.func) == "sr.RequestError":
        arg = node.exc.args[0]
        first = arg.values[0].value if isinstance(arg, ast.JoinedStr) else arg.value
        messages.append(first.split(":")[0] + ":")
found = [r[1] for r in rows(models, "| Checked | Message starts with |")]
check("error messages", found == messages, f"{len(found)} of {len(messages)}")

# checked column: recognizer parameter -> variable of the constructor call -> key
ctor = next(n for n in ast.walk(rec) if isinstance(n, ast.FunctionDef) and n.name == "__init__")
params = [a.arg for a in ctor.args.args if a.arg != "self"]
call = next(n for n in ast.walk(init)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "PocketSphinxRecognizer")
key_of = {param: config_vars[arg.id] for param, arg in zip(params, call.args)}
kinds = {"isdir": "Folder", "isfile": "File"}
checked = [f"{kinds[n.test.operand.func.id]} of {key_of[n.test.operand.args[0].id]}"
           for n in ctor.body if isinstance(n, ast.If)]
found = [r[0] for r in rows(models, "| Checked | Message starts with |")]
check("checked column", found == checked, f"{found}")

# entry points
points = set()
for group, body in re.findall(r'\[project\.entry-points\."([^"]+)"\]\n(.*?)(?=\n\[|\Z)', project, re.S):
    for name, target in re.findall(r'"([^"]+)"\s*=\s*"([^"]+)"', body):
        points.add((group, name, target))
found = {(r[0], "ovos-stt-plugin-pocketsphinx", r[1]) for r in rows(models, "| Group | Object |")}
check("entry points", found == points, f"{len(found)} of {len(points)}")
found = set(re.findall(r"`((?:opm|mycroft)\.[a-z_.]+)`", quirks))
check("quirks entry point groups", found == {p[0] for p in points}, f"{sorted(found)}")

# mycroft.conf blocks
names = {p[1] for p in points}
blocks = re.findall(r"```json\n(.*?)```", readme, re.S)
for i, block in enumerate(blocks):
    stt = json.loads(block)["stt"]
    check(f"json block {i} module", stt["module"] in names, stt["module"])
    extra = set(stt.get(stt["module"], {}))
    check(f"json block {i} keys", extra <= keys, f"{sorted(extra)}")

# listed languages
langs = next(ast.literal_eval(n.generators[0].iter) for n in ast.walk(init) if isinstance(n, ast.DictComp))
found = re.findall(r"lists only `([^`]+)`", models)
check("listed languages", found == langs, f"{found}")

# method signatures
cls = next(n for n in rec.body if isinstance(n, ast.ClassDef))
for row in rows(python, "| Method | Input |"):
    name = row[0].split("(")[0]
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    args = [a.arg for a in fn.args.args if a.arg != "self"]
    defaults = [None] * (len(args) - len(fn.args.defaults)) + [ast.unparse(d) for d in fn.args.defaults]
    signature = f"{name}({', '.join(a if d is None else f'{a}={d}' for a, d in zip(args, defaults))})"
    check(f"signature {name}", row[0] == signature, row[0])

# Python examples: syntax, imported names, called methods
defined = {n.name for tree in (init, rec) for n in ast.walk(tree)
           if isinstance(n, (ast.ClassDef, ast.FunctionDef))} | {"execute", "recognizer"}
for label, text in (("readme", readme), ("python.md", python)):
    for i, block in enumerate(re.findall(r"```python\n(.*?)```", text, re.S)):
        tree = ast.parse(block)
        used = [a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names]
        used += [n.func.attr for n in ast.walk(tree)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                 and ast.unparse(n.func.value) in ("plugin", "recognizer", "PocketSphinxRecognizer")]
        missing = [u for u in used if u not in defined]
        check(f"{label} python block {i}", not missing, f"{used}")

# outputs and keyword values come from test assertions
test_plugin = (ROOT / "test/test_plugin.py").read_text()
said = re.search(r'assertEqual\(plugin\.execute\(audio\), "([^"]+)"\)', test_plugin).group(1)
output = re.search(r"```text\n(.*?)\n```", readme, re.S).group(1)
check("readme output", output == said, output)

test_rec = "".join(p.read_text() for p in sorted((ROOT / "test").glob("test_recognizer*.py")))
for word, value in (("forward", "1.0"), ("aardvark", "0.1")):
    check(f"test keyword {word}", f'("{word}", {value})' in test_rec)
check("python.md keyword call", 'keyword_entries=[("forward", 1.0)]' in python)
check("python.md low sensitivity", 'at 0.1 it reports "aardvark"' in python)

formula = re.search(r'/1e\{(.+?)\}/', rec_src).group(1)
check("threshold formula", f"1e({formula})" in python, formula)

check("quirks get_model_path", ("get_model_path()" in quirks) == ("get_model_path()" in rec_src))

command = "ovos-stt-server --engine ovos-stt-plugin-pocketsphinx"
check("server command", command in readme and command in (ROOT / "Dockerfile").read_text())

print(f"failures: {len(errors)}")
sys.exit(1 if errors else 0)
