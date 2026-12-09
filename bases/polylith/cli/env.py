import sysconfig
from pathlib import Path

from typer import Typer

from polylith import configuration, environment, info, repo

app = Typer()


@app.command("setup")
def setup_command():
    """Setup the current virtual environment, by adding the bases and components paths as module root."""
    root = repo.get_workspace_root(Path.cwd())
    ns = configuration.get_namespace_from_config(root)

    projects_data = info.get_projects_data(root, ns)
    dev_project = next((p for p in projects_data if p["type"] == "development"), None)

    if not dev_project:
        return

    p = sysconfig.get_paths().get("purelib")

    if not p:
        return

    env_dir = Path(p)

    environment.add_paths(dev_project, env_dir, root)
