from pathlib import Path

from polylith import configuration, toml


def paths_from_config(ns: str, data: dict) -> set[str]:
    packages = toml.get_project_package_includes(ns, data)

    return {p["from"] for p in packages}


def parse_paths(root: Path, theme: str, ns: str, data: dict) -> set[str]:
    defaults = {"bases", "components"}

    paths = defaults if theme == "loose" else paths_from_config(ns, data)

    return {(root / p).as_posix() for p in paths}


def write_pth_file(target_dir: Path, paths: set[str]) -> None:
    filepath = target_dir / "polylith_workspace.pth"

    if filepath.exists():
        return

    with open(filepath, "w") as f:
        f.writelines(f"{p}\n" for p in paths)


def add_paths(config_data: dict, target_dir: Path, root: Path) -> None:
    theme = configuration.get_theme_from_config(root)
    ns = configuration.get_namespace_from_config(root)

    paths = parse_paths(root, theme, ns, config_data)

    if not paths:
        return

    write_pth_file(target_dir, paths)
