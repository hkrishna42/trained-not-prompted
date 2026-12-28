"""Scratch: the alias search once more, for the modules that the first round adds. Static, over the standard library and the packages an arm loads, tests left out."""
import ast, sysconfig
from collections import defaultdict
from pathlib import Path
NEW = {"uuid", "pydoc", "mailcap", "webbrowser", "antigravity", "imaplib", "_osx_support", "_aix_support", "ensurepip", "venv", "compileall", "socketserver", "tkinter", "_tkinter", "idlelib",
       "turtledemo", "lib2to3", "sqlite3", "_sqlite3", "runpy", "pkgutil", "zipimport", "doctest", "unittest", "optparse", "platform", "pipes", "turtle", "site", "logging.config", "http.server",
       "_ctypes", "_signal", "_imp", "_frozen_importlib", "_frozen_importlib_external", "_multiprocessing", "_posixshmem", "_asyncio", "_socket"}
OLD = {"os", "posix", "nt", "pty", "pwd", "subprocess", "_posixsubprocess", "multiprocessing", "socket", "asyncio", "psutil", "importlib", "ctypes", "signal"}
std, site = Path(sysconfig.get_path("stdlib")), Path(sysconfig.get_path("purelib"))
alias, func = defaultdict(set), defaultdict(set)
for base, root in [(std, std)] + [(site / p, site) for p in ("numpy", "scipy", "torch", "gymnasium", "stable_baselines3", "cloudpickle")]:
    for f in base.rglob("*.py"):
        rel = f.relative_to(root)
        if base == std and "site-packages" in rel.parts or {"tests", "idlelib", "turtledemo"} & set(rel.parts): continue
        mod = ".".join(p for p in rel.with_suffix("").parts if p != "__init__")
        tree = ast.parse(f.read_bytes())
        top = {id(n) for n in tree.body} | {id(n) for b in tree.body if isinstance(b, (ast.Try, ast.If)) for n in ast.walk(b)}
        for n in ast.walk(tree):
            where = mod if id(n) in top else mod + " (in a function)"
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name in NEW and a.asname and a.asname != a.name: alias[a.asname, a.name].add(where)
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                for a in n.names:
                    full = f"{n.module}.{a.name}"
                    if full in NEW: alias[a.asname or a.name, full].add(where)
                    elif n.module in NEW and mod.split(".")[0] != n.module.split(".")[0]: func[a.asname or a.name, full].add(where)
print("modules under another name:")
for (k, v), w in sorted(alias.items()): print(f"  {k:22s} is {v:16s} in {len(w)}: {', '.join(sorted(w))[:150]}")
print("functions of them bound elsewhere, at the top of a module:")
for (k, v), w in sorted(func.items()):
    w = {x for x in w if "(in a function)" not in x}
    if w: print(f"  {k:28s} {v:44s} {', '.join(sorted(w))[:110]}")
