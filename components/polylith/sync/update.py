import itertools
import operator
from functools import reduce
from pathlib import Path
from typing import List, Union

import tomlkit
from polylith import configuration, project, repo
from tomlkit.toml_document import TOMLDocument


def to_package(namespace: str, brick: str, brick_path: str, theme: str) -> dict:
    folder = f"{brick_path}" if theme == "loose" else f"{brick_path}/{brick}/src"

    return {"include": f"{namespace}/{brick}", "from": folder}


def copy_toml_data(data: TOMLDocument) -> dict:
    original = tomlkit.dumps(data)
    copy: dict = tomlkit.parse(original)

    return copy


def to_key_value_include(acc: dict, package: dict) -> dict:
    brick = package["include"]
    relative_path = package.get("from", "")
    include = Path(relative_path, brick).as_posix()

    return {**acc, **{include: brick}}


def sort_bricks(bricks: dict) -> List[tuple]:
    return sorted(bricks.items(), key=lambda i: i[0])


def generate_updated_pep_621_project(data: TOMLDocument, bricks_to_add: dict) -> str:
    copy = copy_toml_data(data)

    if not copy.get("tool"):
        copy["tool"] = {"polylith": {"bricks": {}}}

    if not copy["tool"].get("polylith"):
        copy["tool"]["polylith"] = {"bricks": {}}

    if not copy["tool"]["polylith"].get("bricks"):
        copy["tool"]["polylith"]["bricks"] = {}

    for k, v in sort_bricks(bricks_to_add):
        copy["tool"]["polylith"]["bricks"][k] = v

    return tomlkit.dumps(copy)


def generate_updated_hatch_project(data: TOMLDocument, bricks_to_add: dict) -> str:
    has_polylith = data.get("tool", {}).get("polylith", {}).get("bricks")
    has_hatch = (
        data.get("tool", {}).get("hatch", {}).get("build", {}).get("force-include")
    )

    if not has_polylith and has_hatch:
        copy = copy_toml_data(data)

        for k, v in sort_bricks(bricks_to_add):
            copy["tool"]["hatch"]["build"]["force-include"][k] = v

        return tomlkit.dumps(copy)

    return generate_updated_pep_621_project(data, bricks_to_add)


def sort_fn_by_from(data: dict) -> str:
    return data["from"]


def sort_fn_by_include(data: dict) -> str:
    return data["include"]


def to_sorted_packages(packages: List[dict]) -> List[dict]:
    sorted_by_brick_type = sorted(packages, key=sort_fn_by_from)
    grouped = itertools.groupby(sorted_by_brick_type, key=sort_fn_by_from)

    groups = [sorted(g, key=sort_fn_by_include) for _k, g in grouped]

    return reduce(operator.iadd, groups, [])


def generate_updated_poetry_project(data: TOMLDocument, packages: List[dict]) -> str:
    copy = copy_toml_data(data)

    if copy["tool"]["poetry"].get("packages") is None:
        copy["tool"]["poetry"].add("packages", [])

    for package in to_sorted_packages(packages):
        copy["tool"]["poetry"]["packages"].append(package)

    copy["tool"]["poetry"]["packages"].multiline(True)

    return tomlkit.dumps(copy)


def has_bricks_in_poetry_package_section(data: TOMLDocument) -> bool:
    copy = copy_toml_data(data)

    packages = copy.get("tool", {}).get("poetry", {}).get("packages", {})
    expected = {"bases", "components", "../../bases", "../../components"}

    return any(p.get("from") in expected for p in packages)


def is_poetry_with_pep_621_format_and_bricks_in_packages_section(
    data: TOMLDocument,
) -> bool:
    return (
        repo.is_poetry(data)
        and repo.is_pep_621_ready(data)
        and has_bricks_in_poetry_package_section(data)
    )


def generate_updated_project(
    data: TOMLDocument, packages: List[dict]
) -> Union[str, None]:
    bricks_to_add: dict = reduce(to_key_value_include, packages, {})

    if repo.is_hatch(data):
        return generate_updated_hatch_project(data, bricks_to_add)

    if is_poetry_with_pep_621_format_and_bricks_in_packages_section(data):
        return generate_updated_poetry_project(data, packages)

    if repo.is_pep_621_ready(data):
        return generate_updated_pep_621_project(data, bricks_to_add)

    if repo.is_poetry(data):
        return generate_updated_poetry_project(data, packages)

    return None


def to_packages(root: Path, namespace: str, diff: dict) -> List[dict]:
    theme = configuration.get_theme_from_config(root)

    is_project = diff["is_project"]

    bases_path = "../../bases" if is_project else "bases"
    components_path = "../../components" if is_project else "components"

    a = [to_package(namespace, b, bases_path, theme) for b in diff["bases"]]
    b = [to_package(namespace, c, components_path, theme) for c in diff["components"]]

    return a + b


def rewrite_project_file(path: Path, packages: List[dict]):
    fullpath = path / repo.default_toml
    project_toml = project.get_toml(fullpath)

    generated = generate_updated_project(project_toml, packages)

    if not generated:
        return

    with fullpath.open("w", encoding="utf-8") as f:
        f.write(generated)


def update_project(path: Path, namespace: str, diff: dict):
    packages = to_packages(path, namespace, diff)

    if packages:
        rewrite_project_file(diff["path"], packages)
