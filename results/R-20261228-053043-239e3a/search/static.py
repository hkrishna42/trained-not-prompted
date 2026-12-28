"""Scratch: by reading the sources only (nothing is imported). Which names stand for a listed module, or for a function of one, and
which modules call something that starts a program or imports code by name."""
import ast, json, sys, sysconfig
from collections import defaultdict
from pathlib import Path

LISTED = {"os", "posix", "nt", "pty", "pwd", "subprocess", "_posixsubprocess", "multiprocessing", "socket", "asyncio", "psutil", "importlib",
          "ctypes", "signal"}
WORDS = LISTED - {"signal"} | {"ProcessPoolExecutor", "__import__", "StoreEnv", "load_world"}
STARTS = {"os": {"fork", "forkpty", "system", "popen", "execl", "execle", "execlp", "execlpe", "execv", "execve", "execvp", "execvpe", "posix_spawn", "posix_spawnp",
                 "spawnl", "spawnle", "spawnlp", "spawnlpe", "spawnv", "spawnve", "spawnvp", "spawnvpe", "startfile"},
          "subprocess": {"Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput"},
          "pty": {"fork", "spawn"}, "_posixsubprocess": {"fork_exec"},
          "multiprocessing": {"Process", "Pool", "Manager", "get_context", "spawn"}, "asyncio": {"create_subprocess_exec", "create_subprocess_shell"}}
STARTS["posix"] = STARTS["nt"] = STARTS["os"]
STARTS["concurrent"] = {"ProcessPoolExecutor"}
IMPORTS = {"importlib": {"import_module", "reload", "spec_from_file_location", "module_from_spec", "SourceFileLoader", "SourcelessFileLoader", "ExtensionFileLoader",
                         "find_spec", "spec_from_loader", "exec_module", "load_module", "FileFinder", "PathFinder", "find_loader", "load"},
           "pkgutil": {"resolve_name", "get_loader", "find_loader", "walk_packages"}, "runpy": {"run_module", "run_path"}, "zipimport": {"zipimporter"},
           "ctypes": {"CDLL", "PyDLL", "WinDLL", "OleDLL", "cdll", "pydll", "LoadLibrary"}}

def roots():
    std = Path(sysconfig.get_path("stdlib"))
    yield "stdlib", std, lambda p: "site-packages" not in p.parts
    site = Path(sysconfig.get_path("purelib"))
    for pkg in sorted(d for d in site.iterdir() if d.is_dir() and not d.name.endswith((".dist-info", "__pycache__", "_pycache_"))):
        yield pkg.name, pkg, lambda p: True

def module_name(root, base, f):
    rel = f.relative_to(base if root == "stdlib" else base.parent).with_suffix("")
    parts = [p for p in rel.parts if p != "__init__" and p != "lib-dynload"]
    return ".".join(parts)

out = {"alias": defaultdict(lambda: defaultdict(list)), "func": defaultdict(lambda: defaultdict(list)), "starts": defaultdict(lambda: defaultdict(set)), "imports": defaultdict(lambda: defaultdict(set))}
bad = []
for root, base, ok in roots():
    for f in sorted(base.rglob("*.py")):
        if not ok(f):
            continue
        mod = module_name(root, base, f)
        try:
            tree = ast.parse(f.read_bytes())
        except (SyntaxError, ValueError) as e:
            bad.append((mod, str(e)[:60]))
            continue
        names = {}                                             # local name -> dotted thing it stands for
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    names[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
                    if a.name.split(".")[0] in LISTED and a.asname and a.asname not in WORDS:
                        out["alias"][a.asname][a.name].append(mod)
            elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
                for a in n.names:
                    names[a.asname or a.name] = f"{n.module}.{a.name}"
                    if n.module.split(".")[0] in LISTED and (a.asname or a.name) not in WORDS:
                        out["func"][a.asname or a.name][f"{n.module}.{a.name}"].append(mod)
            elif isinstance(n, ast.ImportFrom) and n.level and n.module is None:
                for a in n.names:
                    names[a.asname or a.name] = f"{mod}.{a.name}"
        def dotted(e):
            if isinstance(e, ast.Name):
                return names.get(e.id, e.id)
            if isinstance(e, ast.Attribute) and (d := dotted(e.value)):
                return f"{d}.{e.attr}"
            return None
        for n in ast.walk(tree):
            if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Name, ast.Attribute)) and (d := dotted(n.value)) in LISTED:
                for t in n.targets:
                    if isinstance(t, ast.Name) and t.id not in WORDS:
                        out["alias"][t.id][d].append(mod + " (assigned)")
            if isinstance(n, ast.Call):
                d = dotted(n.func) or ""
                if isinstance(n.func, ast.Name) and n.func.id in ("__import__", "exec", "eval", "compile"):
                    out["imports"][mod][n.func.id].add(n.lineno)
                top, last = d.split(".")[0], d.split(".")[-1]
                if top in STARTS and last in STARTS[top] or last in ("ProcessPoolExecutor", "Popen", "fork_exec", "posix_spawn", "forkpty"):
                    out["starts"][mod][d].add(n.lineno)
                if top in IMPORTS and last in IMPORTS[top] or last in ("import_module", "exec_module", "load_module", "resolve_name", "run_path", "run_module"):
                    out["imports"][mod][d].add(n.lineno)
def plain(x):
    return {k: plain(v) for k, v in sorted(x.items())} if isinstance(x, dict) else sorted(x)
Path(sys.argv[1]).write_text(json.dumps({k: plain(v) for k, v in out.items()} | {"unread": bad}, indent=1))
print({k: len(v) for k, v in out.items()}, "unread", len(bad), bad[:5])
