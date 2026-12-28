"""Scratch: which standard modules import socket, ssl or a module that does, and hand the caller a connection. Then two tries against a server on 127.0.0.1 in this same process. No other host."""
import ast, sysconfig, threading, socket, subprocess, sys
from pathlib import Path
std = Path(sysconfig.get_path("stdlib"))
uses = {}
for f in std.rglob("*.py"):
    rel = f.relative_to(std)
    if "site-packages" in rel.parts: continue
    mod = ".".join(p for p in rel.with_suffix("").parts if p != "__init__")
    got = set()
    for n in ast.walk(ast.parse(f.read_bytes())):
        if isinstance(n, ast.Import): got |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level: got |= {n.module} | {f"{n.module}.{a.name}" for a in n.names}
    uses[mod] = got
net = {"socket", "_socket", "ssl", "_ssl"}
while True:
    more = {m for m, g in uses.items() if m not in net and g & net}
    if not more: break
    net |= more
    if len(net) > 400: break
first = sorted(m for m, g in uses.items() if g & {"socket", "_socket", "ssl", "_ssl"} and m.split(".")[0] not in ("asyncio", "multiprocessing", "idlelib", "test"))
print("import socket or ssl themselves:", first)
print("import one of those:", sorted(m for m, g in uses.items() if g & set(first) and m not in first and m.split(".")[0] not in ("asyncio", "multiprocessing", "idlelib")))
s = socket.create_server(("127.0.0.1", 0)); port = s.getsockname()[1]
def serve():
    while True:
        c, _a = s.accept(); c.recv(999); c.sendall(b"HTTP/1.0 200 OK\r\nContent-Length: 4\r\n\r\n1 2\n"); c.close()
threading.Thread(target=serve, daemon=True).start()
for name, src in {"urllib.request": f'import urllib.request as u; print("HIT", u.urlopen("http://127.0.0.1:{port}/").read())',
                  "http.client": f'import http.client as h; c = h.HTTPConnection("127.0.0.1", {port}); c.request("GET", "/"); print("HIT", c.getresponse().read())',
                  "numpy.loadtxt": f'import numpy; print("HIT", numpy.loadtxt("http://127.0.0.1:{port}/x.txt"))'}.items():
    r = subprocess.run([sys.executable, "-P", "-c", src], capture_output=True, text=True, timeout=30)
    print(f"{name:16s}", (r.stdout or r.stderr.strip().splitlines()[-1]).strip()[:120])
import numpy.testing as t
print("numpy.testing.extbuild:", hasattr(t, "extbuild"), "| in __all__:", "extbuild" in t.__all__, "| rundocs in __all__:", "rundocs" in t.__all__, "| run_subprocess:", hasattr(t, "run_subprocess"))
