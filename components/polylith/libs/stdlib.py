"""Borrowed from github.com/PyCQA/isort library. Thank you!"""

stdlib_python_3_8 = {
    "_ast",
    "_dummy_thread",
    "_thread",
    "abc",
    "aifc",
    "argparse",
    "array",
    "ast",
    "asynchat",
    "asyncio",
    "asyncore",
    "atexit",
    "audioop",
    "base64",
    "bdb",
    "binascii",
    "binhex",
    "bisect",
    "builtins",
    "bz2",
    "cProfile",
    "calendar",
    "cgi",
    "cgitb",
    "chunk",
    "cmath",
    "cmd",
    "code",
    "codecs",
    "codeop",
    "collections",
    "colorsys",
    "compileall",
    "concurrent",
    "configparser",
    "contextlib",
    "contextvars",
    "copy",
    "copyreg",
    "crypt",
    "csv",
    "ctypes",
    "curses",
    "dataclasses",
    "datetime",
    "dbm",
    "decimal",
    "difflib",
    "dis",
    "distutils",
    "doctest",
    "dummy_threading",
    "email",
    "encodings",
    "ensurepip",
    "enum",
    "errno",
    "faulthandler",
    "fcntl",
    "filecmp",
    "fileinput",
    "fnmatch",
    "formatter",
    "fractions",
    "ftplib",
    "functools",
    "gc",
    "getopt",
    "getpass",
    "gettext",
    "glob",
    "grp",
    "gzip",
    "hashlib",
    "heapq",
    "hmac",
    "html",
    "http",
    "imaplib",
    "imghdr",
    "imp",
    "importlib",
    "inspect",
    "io",
    "ipaddress",
    "itertools",
    "json",
    "keyword",
    "lib2to3",
    "linecache",
    "locale",
    "logging",
    "lzma",
    "mailbox",
    "mailcap",
    "marshal",
    "math",
    "mimetypes",
    "mmap",
    "modulefinder",
    "msilib",
    "msvcrt",
    "multiprocessing",
    "netrc",
    "nis",
    "nntplib",
    "ntpath",
    "numbers",
    "operator",
    "optparse",
    "os",
    "ossaudiodev",
    "parser",
    "pathlib",
    "pdb",
    "pickle",
    "pickletools",
    "pipes",
    "pkgutil",
    "platform",
    "plistlib",
    "poplib",
    "posix",
    "posixpath",
    "pprint",
    "profile",
    "pstats",
    "pty",
    "pwd",
    "py_compile",
    "pyclbr",
    "pydoc",
    "queue",
    "quopri",
    "random",
    "re",
    "readline",
    "reprlib",
    "resource",
    "rlcompleter",
    "runpy",
    "sched",
    "secrets",
    "select",
    "selectors",
    "shelve",
    "shlex",
    "shutil",
    "signal",
    "site",
    "smtpd",
    "smtplib",
    "sndhdr",
    "socket",
    "socketserver",
    "spwd",
    "sqlite3",
    "sre",
    "sre_compile",
    "sre_constants",
    "sre_parse",
    "ssl",
    "stat",
    "statistics",
    "string",
    "stringprep",
    "struct",
    "subprocess",
    "sunau",
    "symbol",
    "symtable",
    "sys",
    "sysconfig",
    "syslog",
    "tabnanny",
    "tarfile",
    "telnetlib",
    "tempfile",
    "termios",
    "test",
    "textwrap",
    "threading",
    "time",
    "timeit",
    "tkinter",
    "token",
    "tokenize",
    "trace",
    "traceback",
    "tracemalloc",
    "tty",
    "turtle",
    "turtledemo",
    "types",
    "typing",
    "unicodedata",
    "unittest",
    "urllib",
    "uu",
    "uuid",
    "venv",
    "warnings",
    "wave",
    "weakref",
    "webbrowser",
    "winreg",
    "winsound",
    "wsgiref",
    "xdrlib",
    "xml",
    "xmlrpc",
    "zipapp",
    "zipfile",
    "zipimport",
    "zlib",
}


def omit(data: set, keys: set) -> set:
    return {k for k in data if k not in keys}


def union(stdlib: set, news: set, removed: set) -> set:
    return omit(stdlib.union(news), removed)


def with_extras(stdlib: set) -> set:
    extras = {"__future__", "pkg_resources"}

    return stdlib.union(extras)


def to_py39(stdlib: set) -> set:
    news = {"graphlib", "zoneinfo"}
    removed = {"_dummy_thread", "dummy_threading"}

    return union(stdlib, news, removed)


def to_py310(stdlib: set) -> set:
    news = {"idlelib"}
    removed = {"formatter", "parser", "symbol"}

    return union(stdlib, news, removed)


def to_py311(stdlib: set) -> set:
    news = {"tomllib", "_tkinter", "sitecustomize", "usercustomize"}
    removed = {"binhex"}

    return union(stdlib, news, removed)


def to_py312(stdlib: set) -> set:
    news: set = set()
    removed = {"asynchat", "asyncore", "distutils", "imp", "smtpd"}

    return union(stdlib, news, removed)


def to_py313(stdlib: set) -> set:
    news: set = set()
    removed = {
        "aifc",
        "audioop",
        "cgi",
        "cgitb",
        "chunk",
        "crypt",
        "imghdr",
        "lib2to3",
        "mailcap",
        "msilib",
        "nis",
        "nntplib",
        "ossaudiodev",
        "pipes",
        "sndhdr",
        "spwd",
        "sunau",
        "telnetlib",
        "uu",
        "xdrlib",
    }

    return union(stdlib, news, removed)


def to_py314(stdlib: set) -> set:
    news = {"annotationlib", "compression"}
    removed: set = set()

    return union(stdlib, news, removed)


def to_py315(stdlib: set) -> set:
    news = {"profiling"}
    removed = {"sre", "sre_compile", "sre_constants", "sre_parse"}

    return union(stdlib, news, removed)


py38 = with_extras(stdlib_python_3_8)
py39 = to_py39(py38)
py310 = to_py310(py39)
py311 = to_py311(py310)
py312 = to_py312(py311)
py313 = to_py313(py312)
py314 = to_py314(py313)
py315 = to_py315(py314)

standard_libs = {
    "3.8": py38,
    "3.9": py39,
    "3.10": py310,
    "3.11": py311,
    "3.12": py312,
    "3.13": py313,
    "3.14": py314,
    "3.15": py315,
}
