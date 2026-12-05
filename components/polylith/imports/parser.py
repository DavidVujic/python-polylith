import ast
from collections.abc import Iterable
from functools import cache
from pathlib import Path

typing_ns = "typing"
type_checking = "TYPE_CHECKING"


def parse_import(node: ast.Import) -> list[str]:
    return [name.name for name in node.names]


def extract_import_from(node: ast.ImportFrom) -> list:
    return (
        [f"{node.module}.{alias.name}" for alias in node.names]
        if node.names
        else [node.module]
    )


def parse_import_from(node: ast.ImportFrom) -> list[str]:
    return extract_import_from(node) if node.module and node.level == 0 else []


def parse_imports(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Import):
        return parse_import(node)

    if isinstance(node, ast.ImportFrom):
        return parse_import_from(node)

    return []


def find_type_checking_body(node: ast.If) -> list[ast.stmt]:
    if isinstance(node.test, ast.Name) and node.test.id == type_checking:
        return node.body

    if (
        isinstance(node.test, ast.Attribute)
        and node.test.attr == type_checking
        and isinstance(node.test.value, ast.Name)
        and node.test.value.id == typing_ns
    ):
        return node.body

    return []


def flatten(data: Iterable) -> list:
    return [item for nested in data for item in nested]


def parse_node(node: ast.AST) -> dict | None:
    if isinstance(node, ast.Import):
        return {"include": parse_import(node)}

    if isinstance(node, ast.ImportFrom):
        return {"include": parse_import_from(node)}

    if isinstance(node, ast.If):
        found = find_type_checking_body(node)
        parsed = flatten(parse_imports(f) for f in found)

        if not parsed:
            return None

        return {"exclude": parsed}

    return None


def parse_module(path: Path) -> ast.Module:
    with open(path.as_posix(), "r", encoding="utf-8", errors="ignore") as f:
        tree = ast.parse(f.read(), path.name)

    return tree


@cache
def extract_imports(path: Path) -> list[str]:
    tree = parse_module(path)

    nodes = (parse_node(n) for n in ast.walk(tree))
    parsed_nodes = [n for n in nodes if n is not None]

    includes = [i for n in parsed_nodes for i in n.get("include", [])]
    excludes = {i for n in parsed_nodes for i in n.get("exclude", [])}

    return [i for i in includes if i not in excludes]


def extract_imports_and_flatten(py_modules: Iterable) -> set[str]:
    return {i for m in py_modules for i in extract_imports(m)}


def is_python_file(path: Path) -> bool:
    return path.is_file() and path.suffix == ".py"


def find_files(path: Path) -> Iterable:
    return [path] if is_python_file(path) else path.rglob("*.py")


@cache
def list_imports(path: Path) -> set[str]:
    py_modules = find_files(path)

    return extract_imports_and_flatten(py_modules)


def fetch_all_imports(paths: set[Path]) -> dict:
    rows = [{p.name: list_imports(p)} for p in paths]

    return {k: v for row in rows for k, v in row.items()}


def should_exclude(path: Path, excludes: set[str]):
    return any(path.match(pattern) for pattern in excludes)


def list_excluded_imports(path: Path, excludes: set[str]) -> set[str]:
    py_modules = find_files(path)

    filtered = [p for p in py_modules if should_exclude(p, excludes)]

    return extract_imports_and_flatten(filtered)


def fetch_excluded_imports(paths: set[Path], excludes: set[str]) -> dict:
    rows = [{p.name: list_excluded_imports(p, excludes)} for p in paths]

    return {k: v for row in rows for k, v in row.items()}


def extract_top_ns_from_imports(imports: set[str]) -> set:
    return {imp.split(".")[0] for imp in imports}


def extract_top_ns(import_data: dict) -> dict:
    return {k: extract_top_ns_from_imports(v) for k, v in import_data.items()}
