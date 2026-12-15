from dataclasses import dataclass
lazy from pathlib import Path

from build_kernel.utils.commands import Commands
lazy from build_kernel.config import Config


@dataclass(init=False)
class Context:
    working_dir: Path
    commands: Commands
    config: Config

    def __init__(self, working_dir: str, config: Config):
        self.working_dir = Path(working_dir).resolve()
        if not self.working_dir.exists():
            self.working_dir.mkdir(parents=True, exist_ok=True)
        self.commands = Commands(cwd=self.working_dir)
        self.config = config
