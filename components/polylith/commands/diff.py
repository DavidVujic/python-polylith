import functools
import operator
from pathlib import Path

from polylith import configuration, deps, diff, info, repo


def get_imports(root: Path, ns: str, bases: set[str], components: set[str]) -> dict:
    brick_imports = deps.get_brick_imports(root, ns, bases, components)

    return {**brick_imports["bases"], **brick_imports["components"]}


def get_projects_data(root: Path, ns: str) -> list[dict]:
    data = info.get_projects_data(root, ns)

    return [p for p in data if info.is_project(p)]


def flatten_bricks(projects_data: list[dict], brick_type: str) -> set[str]:
    matrix = [p[brick_type] for p in projects_data]

    flattened: list[str] = functools.reduce(operator.iadd, matrix, [])

    return set(flattened)


def flatten_dependent_bricks(
    changed_bricks: set[str], bases: set[str], components: set[str], import_data: dict
) -> set[str]:
    matrix = [
        deps.sorted_used_by(brick, bases, components, import_data)
        for brick in changed_bricks
    ]

    flattened: list[str] = functools.reduce(operator.iadd, matrix, [])
    filtered = set(flattened).difference(changed_bricks)

    return filtered


def calculate_dependent_bricks(
    root: Path, ns: str, projects_data: list[dict], changed_bricks: set[str]
) -> dict:
    bases = flatten_bricks(projects_data, "bases")
    components = flatten_bricks(projects_data, "components")
    import_data = get_imports(root, ns, bases, components)

    dependent_bricks = flatten_dependent_bricks(
        changed_bricks, bases, components, import_data
    )

    dependent_bases = {b for b in dependent_bricks if b in bases}
    dependent_components = {c for c in dependent_bricks if c in components}

    return {"bases": dependent_bases, "components": dependent_components}


def _filter_projects_data(projects_data: list[dict], projects: set) -> list[dict]:
    return [p for p in projects_data if p["path"].name in projects]


def print_detected_project_changes(
    projects_data: list[dict], changed_projects: list[str], short: bool
) -> None:
    changed_projects_data = _filter_projects_data(projects_data, set(changed_projects))

    diff.report.print_detected_changes_in_projects(changed_projects_data, short)


def print_diff_details(
    projects_data: list[dict], bases: list, components: list
) -> None:
    projects = diff.collect.get_projects_for_changed_bricks(
        projects_data, bases, components
    )
    changed_bricks_projects_data = _filter_projects_data(projects_data, projects)

    diff.report.print_diff_details(changed_bricks_projects_data, bases, components)


def print_views(root: Path, tag: str, options: dict) -> None:
    short = options.get("short", False)
    only_bricks = options.get("bricks", False)
    with_deps = options.get("deps", False)
    teams = options.get("teams", False)

    ns = configuration.get_namespace_from_config(root)
    files = diff.collect.get_files(tag)
    projects_data = get_projects_data(root, ns)

    bases = diff.collect.get_changed_bases(root, files, ns)
    components = diff.collect.get_changed_components(root, files, ns)
    projects = diff.collect.get_changed_projects(root, files)

    affected_projects = diff.collect.get_projects_affected_by_changes(
        projects_data, projects, bases, components
    )
    affected_projects_data = _filter_projects_data(projects_data, affected_projects)
    affected_teams = diff.collect.get_affected_teams(affected_projects_data)

    dependent_bricks = (
        calculate_dependent_bricks(root, ns, projects_data, set(bases + components))
        if with_deps
        else {}
    )

    if only_bricks:
        diff.report.print_detected_changes_in_bricks(
            bases, components, dependent_bricks, options
        )

        return

    if teams:
        diff.report.print_teams_affected_by_changes(affected_teams, short)

        return

    if short:
        diff.report.print_projects_affected_by_changes(affected_projects, short)

        return

    diff.report.print_diff_summary(tag, bases, components)

    print_detected_project_changes(projects_data, projects, short)
    print_diff_details(projects_data, bases, components)

    diff.report.print_teams_affected_by_changes(affected_teams, short)
    diff.report.print_groups_affected_by_changes(affected_projects_data)
    diff.report.print_changes_usage(dependent_bricks)


def run(tag_name: str | None, options: dict):
    root = repo.get_workspace_root(Path.cwd())

    tag = diff.collect.get_latest_tag(root, tag_name) or tag_name

    if not tag:
        print("No matching tags or commits found in repository.")
        return

    print_views(root, tag, options)
