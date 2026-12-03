import operator
import re
import subprocess
from functools import reduce
from pathlib import Path
from typing import List, Set, Union

from polylith import configuration, repo


def _parse_folder_parts(pattern: str, changed_file: Path) -> str:
    parts = re.split(pattern, changed_file.as_posix())
    remainder = parts[-1]

    file_path = Path(remainder)

    return next(p for p in file_path.parts if p != file_path.root)


def _is_in_workspace(root: Path, top_dir: str, changed_file: Path) -> bool:
    file_path = changed_file.as_posix()

    if file_path.startswith(top_dir):
        return True

    return f"{root.name}/{top_dir}" in file_path


def _is_match(root: Path, top_dir: str, pattern: str, file_path: Path) -> bool:
    if re.match(pattern, file_path.as_posix()):
        return True

    found = re.search(pattern, file_path.as_posix())

    return found is not None and _is_in_workspace(root, top_dir, file_path)


def _get_changed(
    root: Path, top_dir: str, pattern: str, changed_files: List[Path]
) -> set:
    return {
        _parse_folder_parts(pattern, f)
        for f in changed_files
        if _is_match(root, top_dir, pattern, f)
    }


def _parse_path_pattern(root: Path, top_dir: str, namespace: str) -> str:
    theme = configuration.get_theme_from_config(root)

    if theme == "loose":
        return f"{top_dir}/{namespace}/"

    return rf"({top_dir}\/).+(\/src\/)({namespace})"


def _get_changed_bricks(
    root: Path, top_dir: str, changed_files: List[Path], namespace: str
) -> list:
    pattern = _parse_path_pattern(root, top_dir, namespace)

    return sorted(_get_changed(root, top_dir, pattern, changed_files))


def get_changed_components(
    root: Path, changed_files: List[Path], namespace: str
) -> list:
    return _get_changed_bricks(root, repo.components_dir, changed_files, namespace)


def get_changed_bases(root: Path, changed_files: List[Path], namespace: str) -> list:
    return _get_changed_bricks(root, repo.bases_dir, changed_files, namespace)


def get_changed_projects(root: Path, changed_files: List[Path]) -> list:
    res = _get_changed(root, repo.projects_dir, repo.projects_dir, changed_files)
    filtered = {p for p in res if p != repo.projects_dir}
    return sorted(filtered)


def get_latest_tag(root: Path, key: Union[str, None]) -> Union[str, None]:
    tag_pattern = configuration.get_tag_pattern_from_config(root, key)

    if not tag_pattern:
        return None

    sorting_options = [
        f"--sort={option}"
        for option in configuration.get_tag_sort_options_from_config(root)
    ]

    res = subprocess.run(
        ["git", "tag", "-l"] + sorting_options + [f"{tag_pattern}"],
        capture_output=True,
    )

    return next(iter(res.stdout.decode("utf-8").split()), None)


def get_files(tag: str) -> List[Path]:
    res = subprocess.run(
        ["git", "diff", tag, "--stat", "--name-only"],
        capture_output=True,
    )

    return [Path(p) for p in res.stdout.decode("utf-8").split()]


def _affected(projects_data: List[dict], brick_type: str, bricks: List[str]) -> set:
    res = {
        p["path"].name: set(p.get(brick_type, [])).intersection(bricks)
        for p in projects_data
    }

    return {k for k, v in res.items() if v}


def get_projects_for_changed_bricks(
    projects_data: List[dict],
    bases: List[str],
    components: List[str],
) -> Set[str]:
    a = _affected(projects_data, "components", components)
    b = _affected(projects_data, "bases", bases)

    return {*a, *b}


def get_projects_affected_by_changes(
    projects_data: List[dict],
    projects: List[str],
    bases: List[str],
    components: List[str],
) -> Set[str]:
    res = get_projects_for_changed_bricks(projects_data, bases, components)
    extra = set(projects)

    return {*res, *extra}


def get_affected_teams(projects_data: List[dict]) -> Set[str]:
    teams_matrix = [list(p["teams"]) for p in projects_data]
    flattened: List[str] = reduce(operator.iadd, teams_matrix, [])

    return set().union(flattened)
