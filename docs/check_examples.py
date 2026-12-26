#!/usr/bin/env python3
"""Compare the tables and examples of the docs with the source, read as text.

Standard library only. It imports and runs no code of the package.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
NOT_RUN = {
    "bash": "installs from a package index",
    "python": "needs the installed package and its dependencies",
}
NOT_COMPARED = (
    "extract_speech signature and keys (ovos-plugin-manager)",
    "shipped mycroft.conf values (ovos-config)",
    "listener calls (ovos-dinkum-listener)",
)

failures = []


def check(label, got, want):
    if got != want:
        failures.append(f"{label}: docs {got!r}, source {want!r}")
    else:
        print(f"ok  {label}: {want!r}")


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def blocks(page, language):
    return re.findall(rf"^```{language}\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M)


def rows(page, first_header):
    """Body rows of the table whose first header cell is `first_header`."""
    lines = text(page).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {first_header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


silence = ast.parse(text("ovos_vad_plugin_noise/silence.py"))
enum = next(n for n in silence.body if isinstance(n, ast.ClassDef) and n.name == "SilenceMethod")
methods = {n.targets[0].id: n.value.value for n in enum.body if isinstance(n, ast.Assign)}

# config keys and defaults that NoiseVAD reads
defaults = {}
plugin = ast.parse(text("ovos_vad_plugin_noise/__init__.py"))
for node in ast.walk(plugin):
    if isinstance(node, ast.BoolOp) and isinstance(node.values[0], ast.Call):
        call, fallback = node.values
        if ast.unparse(call.func) == "self.config.get" and isinstance(fallback, ast.Attribute):
            defaults[call.args[0].value] = methods[fallback.attr]
for node in ast.walk(plugin):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        key = node.args[0].value
        defaults.setdefault(key, node.args[1].value if len(node.args) > 1 else None)

table = {r[0].strip("`"): r[1] for r in rows("README.md", "Key")}
check("config keys", sorted(table), sorted(defaults))
for key, value in defaults.items():
    cell = table.get(key, "")
    shown = None if cell == "none" else json.loads(cell.strip("`") or "null")
    check(f"default of {key}", shown, value)

# which test each method runs
selected = {}
for node in ast.walk(silence):
    if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
            and ast.unparse(node.test.left) == "self.silence_method"):
        flag = ast.unparse(node.body[0].targets[0])
        selected[flag] = {methods[e.attr] for e in node.test.comparators[0].elts}
exclusive = any(
    isinstance(n, ast.If) and ast.unparse(n.test) == "self.use_ratio" and n.orelse
    and "self.use_current" in ast.unparse(n.orelse[0])
    for n in ast.walk(silence))


def test_of(method):
    ratio = method in selected["self.use_ratio"]
    current = method in selected["self.use_current"]
    if ratio and current and not exclusive:
        return "ratio and threshold"
    return "ratio" if ratio or not current else "threshold"


documented = {r[0].strip('`"'): r[1] for r in rows("docs/detection.md", "`method`")}
check("method values", sorted(documented), sorted(methods.values()))
for method in methods.values():
    check(f"test of method {method}", documented.get(method), test_of(method))

factor = re.search(r"self\.max_energy \* ([\d.]+)", text("ovos_vad_plugin_noise/silence.py")).group(1)
check("reset threshold factor", f"{factor} × `max_energy`" in text("docs/detection.md"), True)

# class and method signatures
class_def = next(n for n in plugin.body if isinstance(n, ast.ClassDef) and n.name == "NoiseVAD")
signatures = []
for node in class_def.body:
    if isinstance(node, ast.FunctionDef):
        node.args.args = node.args.args[1:]
        name = "NoiseVAD" if node.name == "__init__" else node.name
        signatures.append(f"{name}({ast.unparse(node.args)})")
calls = [r[0].strip("`") for r in rows("docs/python.md", "Call")]
check("class signatures",
      sorted(c for c in calls if not c.startswith("extract_speech")), sorted(signatures))

# entry point, package name and config blocks
project = tomllib.loads(text("pyproject.toml"))["project"]
entry = list(project["entry-points"]["opm.VAD"])
for page in PAGES:
    for block in blocks(page, "json"):
        vad = json.loads(block)["listener"]["VAD"]
        check(f"{page.name} module", [vad["module"]], entry)
        for key, value in vad[vad["module"]].items():
            check(f"{page.name} config block {key}", value, defaults.get(key, "unknown key"))
    for name in re.findall(r'"module": "([^"]+)"', page.read_text(encoding="utf-8")):
        check(f"{page.name} module name", [name], entry)
check("install line names the package",
      f"uv pip install --prerelease=allow {project['name']}\n" in text("README.md"), True)

# the README example repeats the test
test_source = text("test/test_e2e_listener.py")
test_tree = ast.parse(test_source)
functions = {n.name: n for n in test_tree.body if isinstance(n, ast.FunctionDef)}
chunk = next(n.value.value for n in test_tree.body
             if isinstance(n, ast.Assign) and n.targets[0].id == "CHUNK_SIZE")
config = next(ast.literal_eval(k.value) for n in ast.walk(functions["_make_vad"])
              if isinstance(n, ast.Call) for k in n.keywords if k.arg == "config")
offset = re.search(r"frames\[(\d+) \* CHUNK_SIZE", test_source).group(1)
example = blocks(ROOT / "README.md", "python")[0]
check("example config", ast.literal_eval(re.search(r"config=(\{.*?\})", example).group(1)), config)
check("example silent chunk", re.search(r'b"\\x00" \* (\d+)\)', example).group(1), str(chunk))
check("example speech chunk",
      re.search(r"frames\[(\d+) \* (\d+):(\d+) \* (\d+)\]", example).groups(),
      (offset, str(chunk), str(int(offset) + 1), str(chunk)))
for function, shown in (("test_vad_silence_on_zero_chunk", 0), ("test_vad_speech_on_fixture_chunk", 1)):
    asserted = next(n.test.comparators[0].value for n in ast.walk(functions[function])
                    if isinstance(n, ast.Assert))
    check(f"example result {shown + 1}",
          re.findall(r"# (True|False)$", example, re.M)[shown], str(asserted))
check("fixture file", (ROOT / "test/fixtures/command.wav").is_file(), True)

for language, reason in NOT_RUN.items():
    count = sum(len(blocks(page, language)) for page in PAGES)
    print(f"NOT_RUN {count} {language} block(s): {reason}")
for name in NOT_COMPARED:
    print(f"NOT_COMPARED {name}")
for failure in failures:
    print(f"FAIL {failure}")
print(f"pages: {len(PAGES)}, differences: {len(failures)}")
sys.exit(1 if failures else 0)
