import operator
from functools import reduce
from typing import List, Set

from polylith import info
from polylith.reporting import theme
from rich import box
from rich.console import Console
from rich.padding import Padding
from rich.table import Table


def print_diff_details(
    projects_data: List[dict], bases: List[str], components: List[str]
) -> None:
    if not bases and not components:
        return

    console = Console(theme=theme.poly_theme)

    options = {"command": "diff"}
    table = info.build_bricks_in_projects_table(
        projects_data, bases, components, options
    )

    console.print(table, overflow="ellipsis")


def print_detected_changes(changes: List[str], markup: str, short: bool) -> None:
    if not changes:
        return

    console = Console(theme=theme.poly_theme)

    if short:
        console.out(",".join(changes))
        return

    for brick in changes:
        console.print(f"[data]:gear: Changes found in [/][{markup}]{brick}[/]")


def print_detected_dependent(bases: List[str], components: List[str]) -> None:
    console = Console(theme=theme.poly_theme)

    printable_bases = [f"[base]{b}[/]" for b in bases]
    printable_components = [f"[comp]{c}[/]" for c in components]

    printable_bricks = printable_bases + printable_components
    joined = ", ".join(printable_bricks) or "-"

    console.print(f"[data]:gear: Used by: [/]{joined}")


def print_detected_changes_in_bricks(
    changed_bases: List[str],
    changed_components: List[str],
    dependent_bricks: dict,
    options: dict,
) -> None:
    short = options.get("short", False)
    with_deps = options.get("deps", False)

    dependent_bases = sorted(dependent_bricks.get("bases", set()))
    dependent_components = sorted(dependent_bricks.get("components", set()))

    bricks = changed_bases + changed_components + dependent_bases + dependent_components

    if short:
        print_detected_changes(bricks, "data", short)
        return

    print_detected_changes(changed_components, "comp", short)
    print_detected_changes(changed_bases, "base", short)

    if with_deps:
        print_detected_dependent(dependent_bases, dependent_components)


def print_detected_changes_in_projects(projects_data: List[dict], short: bool) -> None:
    projects = [p.get("alias") or p["name"] for p in projects_data]
    print_detected_changes(projects, "proj", short)


def print_projects_affected_by_changes(projects: Set[str], short: bool) -> None:
    sorted_projects = sorted(projects)

    print_detected_changes(sorted_projects, "proj", short)


def print_teams_affected_by_changes(teams: Set[str], short: bool) -> None:
    if not teams:
        return

    sorted_teams = sorted(teams)

    console = Console(theme=theme.poly_theme)

    if short:
        console.out(",".join(sorted_teams))
        return

    table = Table(box=box.SIMPLE_HEAD)
    table.add_column("[data]Teams affected by the changes[/]")

    for t in sorted_teams:
        table.add_row(f"[data]{t}[/]")

    console.print(table, overflow="ellipsis")


def print_groups_affected_by_changes(projects_data: List[dict]) -> None:
    matrix = [list(p["groups"]) for p in projects_data]
    flattened: List[str] = reduce(operator.iadd, matrix, [])
    sorted_groups = sorted(set(flattened))

    if not sorted_groups:
        return

    console = Console(theme=theme.poly_theme)

    table = Table(box=box.SIMPLE_HEAD)
    table.add_column("[data]Groups affected by the changes[/]")

    for t in sorted_groups:
        table.add_row(f"[data]{t}[/]")

    console.print(table, overflow="ellipsis")


def print_changes_usage(dependent_bricks: dict) -> None:
    bases = sorted(dependent_bricks.get("bases", set()))
    components = sorted(dependent_bricks.get("components", set()))

    if not bases and not components:
        return

    console = Console(theme=theme.poly_theme)

    printable_bases = ", ".join([f"[base]{b}[/]" for b in bases])
    printable_components = ", ".join([f"[comp]{c}[/]" for c in components])

    table = Table(box=box.SIMPLE_HEAD)
    table.add_column("[data]Changed bricks usage[/]")

    if printable_bases:
        table.add_row(f"[data]bases: [/]{printable_bases}")

    if printable_components:
        table.add_row(f"[data]components: [/]{printable_components}")

    console.print(table, overflow="ellipsis")


def print_diff_summary(tag: str, bases: List[str], components: List[str]) -> None:
    console = Console(theme=theme.poly_theme)

    console.print(Padding(f"[data]Diff: based on {tag}[/]", (1, 0, 1, 0)))

    if not bases and not components:
        console.print("[data]No brick changes found.[/]")
        return

    if components:
        console.print(f"[comp]Changed components[/]: [data]{len(components)}[/]")

    if bases:
        console.print(f"[base]Changed bases[/]: [data]{len(bases)}[/]")
