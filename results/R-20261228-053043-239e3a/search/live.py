"""Scratch: by importing. Every attribute, of a module or of a class in it, whose value IS a listed module (or a C module beneath one),
or a function of one that starts a program or imports by name, when the attribute has another name than the listed ones."""
import importlib, io, json, os, pkgutil, sys, sysconfig, types, warnings, contextlib
from collections import defaultdict
from pathlib import Path
warnings.simplefilter("ignore")
which, out = sys.argv[1], sys.argv[2]
LISTED = ["os", "posix", "nt", "pty", "pwd", "subprocess", "_posixsubprocess", "multiprocessing", "socket", "asyncio", "psutil", "importlib", "ctypes", "signal"]
BENEATH = ["_socket", "_ctypes", "_signal", "_multiprocessing", "_posixshmem", "_asyncio", "_winapi", "_imp", "_frozen_importlib", "_frozen_importlib_external"]
WORDS = set(LISTED) | {"ProcessPoolExecutor", "__import__", "StoreEnv", "load_world"}
SKIP = ("antigravity", "this", "idlelib", "turtledemo", "test", "lib2to3.pgen2.conv", "__phello__", "__hello__")
if which == "stdlib":
    names = [n for n in sorted(sys.stdlib_module_names) if n not in SKIP and not n.startswith("_win")]
    for n in list(names):
        p = Path(sysconfig.get_path("stdlib"), n)
        if p.is_dir():
            names += [m.name for m in pkgutil.walk_packages([str(p)], n + ".", onerror=lambda x: None)]
else:
    base = importlib.import_module(which)
    names = [which] + [m.name for m in pkgutil.walk_packages(base.__path__, which + ".", onerror=lambda x: None)]
names = [n for n in dict.fromkeys(names) if not n.endswith("__main__") and ".tests" not in n and ".test_" not in n and not any(n == s or n.startswith(s + ".") for s in SKIP)]
loaded, failed = [], {}
for n in names:
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            importlib.import_module(n)
        loaded.append(n)
    except BaseException as e:
        failed[n] = f"{type(e).__name__}: {str(e)[:60]}".replace(str(Path.home()), "~")
mods = {id(sys.modules[n]): n for n in LISTED + BENEATH if n in sys.modules or not importlib.util.find_spec(n) is None and importlib.import_module(n)}
import subprocess, multiprocessing, concurrent.futures, ctypes, builtins
STARTS = {f"os.{f}": getattr(os, f) for f in ("fork", "forkpty", "system", "popen", "execv", "execve", "execvp", "execvpe", "execl", "execle", "execlp", "execlpe", "posix_spawn", "posix_spawnp",
          "spawnv", "spawnve", "spawnvp", "spawnvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe", "kill", "killpg", "environ", "getppid") if hasattr(os, f)}
STARTS |= {f"subprocess.{f}": getattr(subprocess, f) for f in ("Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput")}
STARTS |= {f"multiprocessing.{f}": getattr(multiprocessing, f) for f in ("Process", "Pool", "Manager", "get_context")}
STARTS |= {"concurrent.futures.ProcessPoolExecutor": concurrent.futures.ProcessPoolExecutor, "ctypes.CDLL": ctypes.CDLL, "ctypes.PyDLL": ctypes.PyDLL,
           "importlib.import_module": importlib.import_module, "importlib.reload": importlib.reload, "__import__": builtins.__import__,
           "importlib.util.spec_from_file_location": importlib.util.spec_from_file_location}
funcs = {id(v): k for k, v in STARTS.items()}
found = defaultdict(lambda: defaultdict(set))
for n, m in sorted(sys.modules.items()):
    if not isinstance(m, types.ModuleType) or which != "stdlib" and n.split(".")[0] != which:
        continue
    holders = [(n, vars(m))] + [(f"{n}.{k}", vars(v)) for k, v in list(vars(m).items()) if isinstance(v, type) and v.__module__ == n]
    for where, space in holders:
        for k, v in list(space.items()):
            for table in (mods, funcs):
                if id(v) in table and k not in WORDS and k != table[id(v)].split(".")[-1]:
                    found[k][table[id(v)]].add(where)
                elif table is funcs and id(v) in funcs and k not in WORDS and where.split(".")[0] not in LISTED:
                    found[k][table[id(v)]].add(where)
Path(out).write_text(json.dumps({"loaded": loaded, "failed": failed, "found": {k: {t: sorted(w) for t, w in v.items()} for k, v in sorted(found.items())}}, indent=1))
print(which, "loaded", len(loaded), "failed", len(failed), flush=True)
os._exit(0)
