from functools import lru_cache
from pathlib import Path
from typing import List, Set, Union

import tomlkit
from polylith import configuration, repo, toml
from polylith.project import templates


def get_project_name(toml_data) -> str:
    if repo.is_pep_621_ready(toml_data):
        return toml_data["project"]["name"]

    return toml_data["tool"]["poetry"]["name"]


def get_project_name_from_toml(data: dict) -> str:
    try:
        return get_project_name(data["toml"])
    except KeyError as e:
        path = data["path"]

        raise KeyError(f"Error in {path}") from e


def get_project_alias(path: Path, data: dict) -> Union[str, None]:
    project_name = get_project_name_from_toml(data)

    return configuration.get_project_alias_from_config(path, project_name)


def get_project_groups(path: Path, data: dict) -> Set[str]:
    project_name = get_project_name_from_toml(data)

    return configuration.get_project_groups_from_config(path, project_name)


def get_project_teams(path: Path, data: dict) -> Set[str]:
    project_name = get_project_name_from_toml(data)

    return configuration.get_project_teams_from_config(path, project_name)


@lru_cache
def get_toml(path: Path) -> tomlkit.TOMLDocument:
    return toml.read_toml_document(path)


def get_project_files(root: Path) -> dict:
    projects = sorted(root.glob(f"projects/*/{repo.default_toml}"))
    development = Path(root / repo.default_toml)

    proj = {"projects": projects}
    dev = {"development": [development]}

    return {**proj, **dev}


def toml_data(path: Path, project_type: str) -> dict:
    return {"toml": get_toml(path), "path": path.parent, "type": project_type}


def get_toml_files(root: Path) -> List[dict]:
    project_files = get_project_files(root)

    proj = [toml_data(p, "project") for p in project_files["projects"]]
    dev = [toml_data(d, "development") for d in project_files["development"]]

    return proj + dev


def get_packages_for_projects(root: Path) -> List[dict]:
    toml_files = get_toml_files(root)
    namespace = configuration.get_namespace_from_config(root)

    return [
        {
            "name": get_project_name_from_toml(d),
            "alias": get_project_alias(root, d),
            "groups": get_project_groups(root, d),
            "teams": get_project_teams(root, d),
            "packages": toml.get_project_package_includes(namespace, d["toml"]),
            "path": d["path"],
            "type": d["type"],
            "deps": toml.get_project_dependencies(d["toml"]),
            "exclude": toml.collect_configured_exclude_patterns(d["toml"]),
        }
        for d in toml_files
    ]


def _get_poetry_template(pyproject: dict) -> str:
    if repo.is_pep_621_ready(pyproject):
        return templates.poetry_pep621_pyproject_template

    return templates.poetry_pyproject_template


def guess_project_template(pyproject: dict) -> str:
    if repo.is_poetry(pyproject):
        template = _get_poetry_template(pyproject)
    elif repo.is_hatch(pyproject):
        template = templates.hatch_pyproject_template
    elif repo.is_pdm(pyproject):
        template = templates.pdm_pyproject_template
    elif repo.is_uv(pyproject):
        template = templates.uv_pyproject_template
    else:
        raise ValueError("Failed to guess the type of Project")

    return template


def get_project_template(root: Path) -> str:
    root_pyproject = get_toml(root / repo.default_toml)

    return guess_project_template(root_pyproject)
