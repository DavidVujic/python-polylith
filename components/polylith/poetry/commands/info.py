# ruff: noqa: RUF012
from pathlib import Path

from polylith import commands, configuration, repo
from polylith.poetry.commands import command_options

from poetry.console.commands.command import Command


class InfoCommand(Command):
    name = "poly info"
    description = "Info about the <comment>Polylith</> workspace."

    options = [
        command_options.save,
        command_options.short,
        command_options.group,
        command_options.team,
    ]

    def handle(self) -> int:
        short = bool(self.option("short"))
        save = self.option("save")

        root = repo.get_workspace_root(Path.cwd())
        output = configuration.get_output_dir(root, "info") if save else None

        options = {
            "short": short,
            "save": save,
            "output": output,
            "groups": set(self.option("group") or []),
            "teams": set(self.option("team") or []),
        }
        commands.info.run(root, options)

        return 0
