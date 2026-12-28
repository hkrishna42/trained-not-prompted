# D-0348: The static check's list after the search that D-0345 asks for: other names of a listed module, what else starts a process, imports by name or opens a connection, and the lab's own modules (T4.2d)

- Date: 2026-12-28T05:35:23Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0345 (point 1) asks for a search of Python 3.12.13's standard library and of the packages that an arm's files load, for every name under which a module of D-0328's list stands, and for every module that starts a program or imports code by name. prof-rl had found that the list lets os through as tempfile._os. The search is scratch run R-20261228-053043-239e3a, made on branch t42d at cb8db4d (the ledger names main's commit). Its folder search/ holds the scripts and every finding. It looked at the standard library, numpy 2.5.5, scipy 1.18.1, torch 2.16.0, gymnasium 1.4.0 and stable-baselines3 2.9.2, in four ways: (a) by reading the sources for imports under another name and for calls that start a process, load a C library or import by name; (b) by importing every module that can be imported here, and comparing each attribute of a module or class with the listed modules and their functions; (c) by reading for functions that pass a parameter of their own on to such a call, which finds numpy.ctypeslib.load_library; (d) by reading once more, for other names of what the first rounds had found. Then each route was tried in a fresh interpreter with nothing but an echo: 65 tried, 63 work, and the check as it stands lets all 63 of those through. Two more routes lie in the lab's own code, which nobody had asked about, and were played through the real runner with the check on. An arm that writes import __main__ can start any program with the runner's own child(). An arm that writes import tools.harness holds the harness and the path of its ledger, and the record of the arm's process does not show it, because the check and the record look under experiments/ only, while the arm's PYTHONPATH has the whole checkout. The new list refuses 59 of the 63 and both of these two; the other 4 are among what stays with the reading, below.

## Options considered

(1) Words of ordinary language: (a) whole words like the rest; (b) refused as an import only (D-0345). (2) mp, which is multiprocessing in concurrent.futures.process, gymnasium and stable-baselines3: (a) a whole word; (b) refused only where it is taken from something, as in x.mp or from x import mp. (3) Standard modules that open a connection, which D-0345 does not ask for: (a) left out and reported; (b) on the list, since socket is. (4) The runner itself and the lab's folders beside experiments/ and src/: (a) left to the auditor's reading; (b) refused as an import; (c) the runner's check reads every file of the checkout that an arm loads. (5) Of the packages: (a) every function that the search finds, private ones too; (b) the public ones.

## Decision

1b, 2b, 3b, 4b, 5b.
Whole words, beside those of D-0141 and D-0328:
- other names of a listed module or of its functions: _os, _socket, _importlib, python_multiprocessing, __loader__, __spec__, Popen, CDLL, cdll, import_module;
- the C or frozen module beneath a listed one: _ctypes, _signal, _imp, _frozen_importlib, _frozen_importlib_external, _multiprocessing, _posixshmem, _asyncio;
- standard modules that start a process or load a C library: uuid, pydoc, mailcap, webbrowser, antigravity, imaplib, _osx_support, _aix_support, ensurepip, venv, compileall, socketserver, CGIHTTPRequestHandler (of http.server), tkinter, _tkinter, idlelib, turtledemo, lib2to3, sqlite3, _sqlite3;
- standard modules that import a module or run a file for their caller: runpy, pkgutil, zipimport, doctest, unittest, optparse;
- standard modules that open a connection: ssl, _ssl, urllib, ftplib, nntplib, poplib, smtplib, telnetlib, xmlrpc, wsgiref;
- public functions and modules of the packages that do any of this: f2py, load_library, extbuild and rundocs (numpy), load_library, collect_env, cpp_extension, PackageImporter and run_script_path (torch), load_env_creator (gymnasium).
As an import only, beside signal: platform, pipes, site, turtle, http, logging.config, logging.handlers, __main__, analysis, docs, scripts, tests, tools. "from logging import config" is an import of logging.config too.
Only where it is taken from something: mp, and hub (torch.hub).
No arm file, and no module that the check reads with one, has any of these on t42d, T3.1's branch (c065f84), t35a (27da55d), t3.3b-by-sku (14ad451) or main (097735b). T4.6 takes the list for the model's instruction (protocol 9.8) from src/storegym/access.py and types none of it.
With the integrity-auditor's reading stay: exec, eval, compile, pickle and names put together from pieces (D-0345), and what does the same with a text or a stored object (code, codeop, timeit, trace, profile, cProfile, bdb, pdb, rlcompleter, typing's get_type_hints, marshal, shelve, torch.load); a search through sys.modules; the standard modules that import by name but give their caller nothing of the module (dbm, encodings, sysconfig, traceback, warnings, xml.dom.domreg, xml.sax); private helpers of the packages, such as numpy.core._ufunc_reconstruct, which imports by name; gymnasium.make, which calls the function that a string names; further processes that run only the arm's own functions (the workers= of scipy, torch's DataLoader, the vector environments of gymnasium and stable-baselines3); numpy.loadtxt and genfromtxt, which open a URL; and packages of the environment that no arm loads (setuptools with distutils, pytest, sympy and others).

## Why

(1) and (2): protocol 9.8 makes this list part of what a file that a model writes may not hold, and a refused file is a crashed attempt. A pricing policy may call a variable mp, and platform, site and http stand in ordinary text, so refusing the bare word would cost the model an attempt for nothing. (3) D-0328 refuses socket. urllib.request and http.client open the same connection without the word (tried on 127.0.0.1), so without them that name stops nobody. (4) A few words, and no change to the runner, which is about to be frozen. (c) would have the check read src/ too, which holds the very names it refuses. (5) A list takes what a reader would miss (D-0345). The packages have many private helpers that import by name or start a compiler, and an arm of ours has no reason to import a private name from a package, which a reader sees at once. The rest follows the question as asked: the standard library completely as far as the search goes, whether or not anyone would use the module. The seal does not rest on this list.

## How we would know it was wrong

An arm that the protocol allows needs one of the names; a policy file that a model wrote is refused for one of these words and not for what it does; the integrity-auditor or the red team finds a name that the standard library or one of these packages gives to a listed module, or a standard module that starts a process or imports by name, which is neither on the list nor among those left to the reading; or uv.lock changes and nobody makes the search again.
