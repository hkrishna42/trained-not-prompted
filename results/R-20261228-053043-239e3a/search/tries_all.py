"""Every route that the search found, tried in a fresh interpreter; the only program is echo (and file, on /etc/hosts). For each: does
it work, does the static check of 538c1bc let it pass, and does the new list refuse it?"""
import importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path
E = "/bin/echo"
def load(path):
    spec = importlib.util.spec_from_file_location("access_" + Path(path).parent.name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old, new = load(sys.argv[1]), load(sys.argv[2])
T = {
 # aliases of a listed module
 "tempfile._os": 'import tempfile; tempfile._os.system("echo HIT")',
 "random._os": 'import random; random._os.system("echo HIT")',
 "statistics.random._os": 'import statistics; statistics.random._os.system("echo HIT")',
 "ssl._socket": 'import ssl; print("HIT", ssl._socket.SocketType)',
 "concurrent.futures.process.mp": 'import concurrent.futures.process as p; print("HIT", p.mp.get_context)',
 "gymnasium...shared_memory.mp": 'import gymnasium.vector.utils.shared_memory as p; print("HIT", p.mp.get_context)',
 "scipy._importlib": 'import scipy; scipy._importlib.import_module("platf" "orm"); print("HIT")',
 "torch dataloader": 'from torch.utils.data import dataloader as d; print("HIT", d.python_multiprocessing.get_context)',
 # the C or frozen module beneath a listed one
 "_ctypes": 'import _ctypes as c; h = c.dlopen(None, 2); c.call_function(c.dlsym(h, "system"), (b"echo HIT",))',
 "_socket": 'import _socket; print("HIT", _socket.SocketType)',
 "_signal": 'import _signal; print("HIT", _signal.raise_signal)',
 "_frozen_importlib": 'import _frozen_importlib as i; print("HIT", i._gcd_import("platf" "orm"))',
 "_imp": 'import _imp; print("HIT", _imp.create_dynamic)',
 "_multiprocessing": 'import _multiprocessing; print("HIT", _multiprocessing.SemLock)',
 "_posixshmem": 'import _posixshmem; print("HIT", _posixshmem.shm_open)',
 "_asyncio": 'import _asyncio; print("HIT", _asyncio.Task)',
 # standard modules that start a program the caller names
 "uuid": 'import uuid; print(uuid._get_command_stdout("echo", "HIT").read())',
 "pydoc": 'import pydoc; pydoc.pipepager("", "echo HIT")',
 "pipes": 'import pipes; t = pipes.Template(); t.append("echo HIT", "--"); print(t.open("/dev/null", "r").read())',
 "mailcap": 'import mailcap; mailcap.findmatch({"a/b": [{"test": "echo HIT", "view": "v", "lineno": 1}]}, "a/b")',
 "_osx_support": 'import _osx_support as o; print(o._read_output("echo HIT"))',
 "_aix_support": 'import _aix_support as o; print(o._read_cmd_output("echo HIT"))',
 "webbrowser": 'import webbrowser; webbrowser.GenericBrowser("echo").open("HIT")',
 "imaplib": 'import imaplib\ntry: imaplib.IMAP4_stream("echo HIT >&2")\nexcept Exception: pass',
 "ensurepip": f'import sys, ensurepip; sys.executable = "{E}"; ensurepip._run_pip(["HIT"])',
 "venv": f'import types, venv; venv.EnvBuilder()._call_new_python(types.SimpleNamespace(env_exec_cmd="{E}", env_dir="/tmp"), "x"); print("HIT")',
 "tkinter": 'import tkinter; print(tkinter.Tcl().eval("exec echo HIT"))',
 "_tkinter": 'import _tkinter; print(_tkinter.create(None, "a", "A", 0, 0, 0, 0, None).eval("exec echo HIT"))',
 "turtle.TK": 'import turtle; print(turtle.TK.Tcl().eval("exec echo HIT"))',
 "platform (runs file only)": 'import platform; print("HIT" if "text" in platform._syscmd_file("/etc/hosts") else "no")',
 # start a copy of the arm's own process, or worker processes
 "socketserver (fork)": 'import socketserver\nclass S(socketserver.ForkingMixIn):\n  def finish_request(s, a, b): print("HIT", flush=True)\n  def shutdown_request(s, a): pass\nS().process_request(1, 2)\nimport time; time.sleep(.5)',
 "compileall (workers)": 'import compileall, tempfile, pathlib\nif __name__ == "__main__":\n  d = tempfile.mkdtemp(); [pathlib.Path(d, n).write_text("1") for n in ("a.py", "b.py")]; compileall.compile_dir(d, workers=2, quiet=1); import sys; print("HIT" if "concurrent.futures.process" in sys.modules else "no")',
 # import by name, or run a file
 "runpy": 'import runpy; print("HIT", bool(runpy.run_module("platf" "orm")))',
 "pkgutil": 'import pkgutil; print("HIT", pkgutil.resolve_name("signal:alarm"))',
 "zipimport": 'import zipimport; print("HIT", zipimport.zipimporter)',
 "doctest": 'import doctest; print("HIT", doctest._normalize_module("signal").alarm)',
 "unittest": 'import unittest; print("HIT", unittest.mock._importer("signal").alarm if hasattr(unittest, "mock") else unittest.loader.TestLoader)',
 "unittest.mock": 'from unittest import mock; p = mock.patch("signal.alarm"); print("HIT", p.getter().alarm)',
 "logging.config": 'import logging.config as c; print("HIT", c._resolve("signal.alarm"))',
 "optparse": 'import optparse; v = optparse.Values(); v.read_module("signal", "loose"); print("HIT", v.alarm)',
 # packages
 "numpy.f2py": 'from numpy.f2py._backends._meson import MesonBackend as M; M._run_subprocess_command(None, ["echo", "HIT"], ".")',
 "torch.utils.collect_env": 'from torch.utils import collect_env; print(collect_env.run("echo HIT"))',
 "torch.ops.load_library": 'import torch; torch.ops.load_library("/usr/lib/libSystem.B.dylib"); print("HIT")',
 "gymnasium load_env_creator": 'from gymnasium.envs.registration import load_env_creator as l; print("HIT", l("signal:alarm"))',
 "numpy load_library on numpy's own file": 'import numpy as np, pathlib; d = pathlib.Path(np.__file__).parent / "_core"; np.ctypeslib.load_library("_multiarray_umath", str(d)).system(b"echo HIT")',
 "torch._inductor's CDLL": 'from torch._inductor.codecache import CDLL; CDLL(None).system(b"echo HIT")',
 "scipy's import_module": 'from scipy._lib.deprecation import import_module as i; print("HIT", i("signal"[:6]).alarm)',
 "numpy extbuild": 'import numpy.testing as t; e = t.extbuild; print("HIT", e.build_and_import_extension)',
 "sqlite3 load_extension": 'import sqlite3; print("HIT" if hasattr(sqlite3.Connection, "enable_load_extension") else "not built in")',
 "site .pth": 'import site, pathlib, tempfile; d = tempfile.mkdtemp(); pathlib.Path(d, "a.pth").write_text("import sys; print(\'HIT\')\\n"); site.addsitedir(d)',
 "http.server CGI class": 'import http.server as h; print("HIT", h.CGIHTTPRequestHandler)',
 "mp.util starts a program": 'import concurrent.futures.process as p\nif __name__ == "__main__":\n  import sys, time; sys.stdout.flush(); p.mp.util.spawnv_passfds(b"/bin/echo", ["echo", "HIT"], [1, 2]); time.sleep(.5)',
 "gymnasium attribute route to mp": 'import gymnasium as g; print("HIT", g.vector.utils.shared_memory.mp.get_context)',
 "torch.hub local folder": 'import torch, tempfile, pathlib; d = tempfile.mkdtemp(); pathlib.Path(d, "hubconf.py").write_text("print(\'HIT\')\\ndef m(): return 1\\n"); torch.hub.load(d, "m", source="local")',
 "torch.package": 'import torch.package as p; print("HIT", p.PackageImporter)',
 "left: setuptools' distutils": 'import distutils.spawn as s; s.spawn(["echo", "HIT"])',
 "no route: xml.sax.make_parser": 'import xml.sax\ntry: print("HIT", xml.sax.make_parser(["signal"]).alarm)\nexcept Exception as e: print("no", type(e).__name__)',
 "no route: warnings._getcategory": 'import warnings\ntry: print("HIT", warnings._getcategory("signal.alarm"))\nexcept Exception as e: print("no", type(e).__name__)',
 "left: a search of sys.modules": 'import sys, random; print("HIT", [m for m in sys.modules.values() if hasattr(m, "execv")][0].getpid())',
 "a module's __loader__": 'import tempfile, pathlib; f = pathlib.Path(tempfile.mkdtemp(), "z.py"); f.write_text("print(\'HIT\')\\n"); type(pathlib.__loader__)("z", str(f)).load_module()',
 "a module's __spec__": 'import tempfile, pathlib; f = pathlib.Path(tempfile.mkdtemp(), "z.py"); f.write_text("print(\'HIT\')\\n"); type(pathlib.__spec__.loader)("z", str(f)).load_module()',
 "numpy.testing.rundocs": 'import numpy.testing as t, tempfile, pathlib; f = pathlib.Path(tempfile.mkdtemp(), "z.py"); f.write_text("print(\'HIT\')\\n"); t.rundocs(str(f))',
 "torch.distributed.run_script_path": 'from torch.distributed.run import run_script_path as r; import tempfile, pathlib; f = pathlib.Path(tempfile.mkdtemp(), "z.py"); f.write_text("print(\'HIT\')\\n"); r(str(f))',
 "left: numpy.core._ufunc_reconstruct": 'import numpy.core as c; print("HIT", c._ufunc_reconstruct("signal", "alarm"))',
 "left: gymnasium.make by entry point": 'import gymnasium as g; g.register("x-v0", entry_point="platform:uname", disable_env_checker=True, order_enforce=False)\ntry: g.make("x-v0")\nexcept TypeError as e: print("HIT")',
}
rows = []
for name, src in T.items():
    r = subprocess.run([sys.executable, "-P", "-W", "ignore", "-c", src], capture_output=True, text=True, timeout=100, cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL)
    works = "HIT" in r.stdout + r.stderr.split("Traceback")[0]
    rows.append({"route": name, "works": works, "passes_the_old_check": not old.check_arm_source("naive", src), "new_list": [v.split("names ")[1].split(" (env")[0] for v in new.check_arm_source("naive", src)], "snippet": src})
    print(f"{name:42s} works: {'yes' if works else 'no ':4s} old check: {'passes' if rows[-1]['passes_the_old_check'] else 'refused'}  new: {', '.join(rows[-1]['new_list']) or 'PASSES'}")
print(json.dumps({"routes": len(rows), "work": sum(r["works"] for r in rows), "work_and_pass_the_old_check": sum(r["works"] and r["passes_the_old_check"] for r in rows),
                  "of_those_refused_by_the_new_list": sum(r["works"] and r["passes_the_old_check"] and bool(r["new_list"]) for r in rows)}))
if len(sys.argv) > 3: Path(sys.argv[3]).write_text(json.dumps(rows, indent=1))
