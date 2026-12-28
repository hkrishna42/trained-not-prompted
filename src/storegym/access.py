"""What an arm may touch (env_spec 14.5): the arm view and the static check of arm code."""
import ast
import codecs
import re
import tokenize
import unicodedata

from storegym.world import load_world

PRIVILEGED_ARMS = ("oracle", "oracle-list", "hindsight")  # 14.4: the only arms that may name `privileged`
TRAIN_FAMILIES = ("train", "small")                       # D-0134: where a view may hand out the reward
# D-0141: the simulator objects, then the routes to objects behind the view. The list changes only by
# decision, with a test.
INTERNALS = ("StoreEnv", "load_world", "unwrapped",
             "__closure__", "cell_contents", "__globals__", "__self__", "f_locals", "f_globals", "f_back",
             "_getframe", "currentframe", "get_referrers", "get_objects", "getclosurevars", "ctypes")
# D-0328: through these Python code can start or read another process.
PROCESSES = ("os", "posix", "nt", "pty", "pwd", "subprocess", "_posixsubprocess", "multiprocessing", "ProcessPoolExecutor",
             "socket", "asyncio", "psutil", "importlib", "__import__")
# D-0348: what a search of Python and of the packages that an arm loads found beside them, in this order: the names under which one of
# them, or a function of theirs, stands elsewhere; the C modules beneath them; the other standard modules that start a process or load a
# C library; those that import a module or run a file for their caller; those that open a connection; and the packages' public functions
# that do any of this.
ROUTES = ("_os", "_socket", "_importlib", "python_multiprocessing", "__loader__", "__spec__", "Popen", "CDLL", "cdll", "import_module",
          "_ctypes", "_imp", "_frozen_importlib", "_frozen_importlib_external", "_multiprocessing", "_posixshmem", "_asyncio",
          "uuid", "pydoc", "mailcap", "webbrowser", "antigravity", "imaplib", "_osx_support", "_aix_support", "ensurepip", "venv",
          "compileall", "socketserver", "CGIHTTPRequestHandler", "tkinter", "_tkinter", "idlelib", "turtledemo", "lib2to3", "sqlite3",
          "_sqlite3",
          "runpy", "pkgutil", "zipimport", "doctest", "unittest", "optparse",
          "ssl", "_ssl", "urllib", "ftplib", "nntplib", "poplib", "smtplib", "telnetlib", "xmlrpc", "wsgiref",
          "f2py", "load_library", "extbuild", "rundocs", "collect_env", "cpp_extension", "PackageImporter", "run_script_path",
          "load_env_creator")
# Refused as an import only: words that a policy may use, the runner itself, and the lab's folders that no arm loads from.
IMPORTS = ("signal", "_signal", "platform", "pipes", "site", "turtle", "http", "logging.config", "logging.handlers",
           "__main__", "analysis", "docs", "scripts", "tests", "tools")
PARTS = ("mp", "hub")  # refused only where they are taken from something, as multiprocessing is from concurrent.futures.process


class ArmView:
    """reset, step and the two spaces, and no attribute that leads to the simulator (14.5). Python cannot
    make this airtight; the static check and the red team cover the rest.

    With the default train=False, step returns None in the reward's place on every day of every world.
    With train=True (set by the runner only for train-world fitting and training), it returns the
    simulator's r_t, and both reset and step refuse a world whose family is not train or small (D-0134)."""
    __slots__ = ("action_space", "observation_space", "reset", "step")

    def __init__(self, env, *, train=False):
        def guard(family):
            if train and family not in TRAIN_FAMILIES:
                raise PermissionError(f"a train view hands out the reward only on {TRAIN_FAMILIES} worlds, "
                                      f"not on a {family!r} world (env_spec 14.5, D-0134)")

        def reset(*, seed=None, options=None):
            if options and "world" in options:
                guard(load_world(options["world"]).raw["family"])  # before the simulator switches world
            else:
                guard(env.world_family)
            return env.reset(seed=seed, options=options)

        def step(action):
            guard(env.world_family)
            obs, reward, terminated, truncated, info = env.step(action)
            return obs, (reward if train else None), terminated, truncated, info

        self.reset, self.step = reset, step
        self.observation_space, self.action_space = env.observation_space, env.action_space


def _utf8(source: str) -> bool:
    """Whether Python reads the source as UTF-8, as this check does. A comment on its first or second line can name another encoding,
    and in some of those a file shows none of the names that it uses."""
    try:
        name = tokenize.detect_encoding(iter(source.encode().splitlines(True)).__next__)[0]  # of bytes: a line ends where Python ends it
    except SyntaxError:                                          # an encoding that Python does not know
        return False
    return codecs.lookup(name).name in ("utf-8", "utf-8-sig")    # by codec, since utf8 is one of its names; -sig: a byte-order mark


def _taken(source: str) -> str:
    """The source's imports, each as "import a.b.", and each .name that it takes from anything as ".name.", on lines of their own.
    Relative imports are left out: they reach only a file beside their own, which the check reads itself. A source that does not
    parse has none: Python cannot run it."""
    try:
        nodes = list(ast.walk(ast.parse(source.encode())))  # bytes, as Python reads a file: a byte-order mark is no error
    except SyntaxError:
        return ""
    return "\n".join([f"import {a.name}." for n in nodes if isinstance(n, ast.Import) for a in n.names]
                     + [f"import {n.module}.{a.name}." for n in nodes if isinstance(n, ast.ImportFrom) and not n.level for a in n.names]
                     + [f".{n.attr}." for n in nodes if isinstance(n, ast.Attribute)])


def check_arm_source(arm: str, source: str) -> list[str]:
    """14.5's static check (D-0141, D-0328, D-0348). Arm code may not name episode_record, a simulator internal or a way to another
    process, with no exception, and may name privileged only for oracle, oracle-list and hindsight. A name matches as a
    whole word anywhere, strings and comments included, so getattr(env, "privileged") is caught; a longer
    identifier that contains it is not. The source is NFKC-normalised first, as Python normalises
    identifiers, so a look-alike spelling of a name is the name. The words in IMPORTS and PARTS may stand; what they import may not.
    A source that declares another encoding than UTF-8 is refused for that alone."""
    text = unicodedata.normalize("NFKC", source)
    banned = ("episode_record", *INTERNALS, *PROCESSES, *ROUTES, *(() if arm in PRIVILEGED_ARMS else ("privileged",)))
    found = [name for name in banned if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text)]
    taken = _taken(source)
    found += [f"import {name}" for name in IMPORTS if f"import {name}." in taken] + [f".{name}" for name in PARTS if f".{name}." in taken]
    encoding = [] if _utf8(source) else [f"{arm}: declares another encoding than UTF-8 (env_spec 14.5)"]
    return encoding + [f"{arm}: names {name!r} (env_spec 14.5)" for name in found]
