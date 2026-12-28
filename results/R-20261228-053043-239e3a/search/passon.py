"""Scratch: functions that hand one of their own parameters on to a call that starts a program, loads a C library or imports by name."""
import ast, json, sys, sysconfig
from pathlib import Path
START = {"system", "popen", "Popen", "execv", "execve", "execvp", "execvpe", "posix_spawn", "posix_spawnp", "spawnv", "spawnve", "spawnvp", "startfile", "check_output", "check_call", "getoutput",
         "getstatusoutput", "fork_exec", "create_subprocess_exec", "create_subprocess_shell"}
RUN = {("subprocess", "run"), ("subprocess", "call"), ("sp", "run"), ("sp", "call")}
LIB = {"CDLL", "PyDLL", "LoadLibrary", "dlopen", "create_dynamic", "load_dynamic", "ExtensionFileLoader"}
IMP = {"import_module", "__import__", "resolve_name", "spec_from_file_location", "run_path", "run_module", "SourceFileLoader", "zipimporter", "find_spec", "load_module", "exec_module"}
FORK = {"fork", "forkpty", "ProcessPoolExecutor", "Pool", "Process"}
def kind(call):
    f = call.func
    last = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
    base = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else None
    if last in START or (base, last) in RUN: return "program"
    if last in LIB: return "library"
    if last in IMP: return "import"
    if isinstance(f, ast.Name) and last in ("exec", "eval"): return "text"
    if last in FORK and base in (None, "os", "multiprocessing", "mp", "ctx", "context", "concurrent"): return "worker"
def scan(tree):
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        a = fn.args
        tainted = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y]} - {"self", "cls"}
        for _ in range(4):                                       # follow plain assignments inside the function
            for n in ast.walk(fn):
                if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and n.value is not None and any(isinstance(x, ast.Name) and x.id in tainted for x in ast.walk(n.value)):
                    for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                        tainted |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
                if isinstance(n, ast.For) and any(isinstance(x, ast.Name) and x.id in tainted for x in ast.walk(n.iter)):
                    tainted |= {x.id for x in ast.walk(n.target) if isinstance(x, ast.Name)}
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and (k := kind(n)):
                args = n.args[:1] or [w.value for w in n.keywords if w.arg in ("args", "name", "cmd")]
                if k == "worker" or any(isinstance(x, ast.Name) and x.id in tainted for g in args for x in ast.walk(g)):
                    yield k, fn.name, n.lineno
std, site = Path(sysconfig.get_path("stdlib")), Path(sysconfig.get_path("purelib"))
out = {}
for pkg in sys.argv[2:]:
    base = std if pkg == "stdlib" else site / pkg
    for f in sorted(base.rglob("*.py")):
        rel = f.relative_to(std if pkg == "stdlib" else site)
        if "site-packages" in rel.parts and pkg == "stdlib" or any(p in ("tests", "testing", "idlelib", "turtledemo") for p in rel.parts[:-1]) and pkg != "numpy" or "tests" in rel.parts: continue
        mod = ".".join(p for p in rel.with_suffix("").parts if p != "__init__")
        for k, name, line in scan(ast.parse(f.read_bytes())):
            out.setdefault(pkg, {}).setdefault(k, {}).setdefault(mod, []).append(f"{name}:{line}")
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
for pkg, kinds in out.items():
    for k in ("program", "library", "import", "text", "worker"):
        print(f"== {pkg} | {k}: {len(kinds.get(k, {}))} modules")
        if pkg != "torch" or k in ("program", "library"):
            for mod, w in kinds.get(k, {}).items():
                print(f"   {mod:50s} {', '.join(dict.fromkeys(w))[:130]}")
