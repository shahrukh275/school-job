"""Check every backtick expression in content modules and report errors."""
import importlib
import pathlib
import re
import sys
import traceback

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "content"))
import mh  # noqa: E402
from bookkit import interp  # noqa: E402

ns = {k: getattr(mh, k) for k in dir(mh) if not k.startswith("_")}
FIELDS = ["intro", "exam_topics", "part2", "part3", "part4", "part5"]


def walk(obj, path, out):
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, f"{path}.{k}", out)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            walk(v, f"{path}[{i}]", out)


bad = 0
for f in sorted((ROOT / "content").glob("[gh]??.py")):
    mod = importlib.import_module(f.stem)
    chunks = []
    walk(mod.CH, f.stem, chunks)
    for path, text in chunks:
        if "`" not in text:
            continue
        left = interp(text, ns)
        for m in re.finditer(r"`([^`]+)`", left):
            bad += 1
            print(f"[{path}] unresolved expression\n    expr: {m.group(1)}")
print("errors:", bad)
