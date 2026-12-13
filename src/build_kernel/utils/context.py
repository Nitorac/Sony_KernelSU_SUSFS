from dataclasses import dataclass
lazy from pathlib import Path

from build_kernel.config import Config
from build_kernel.utils.commands import Commands


@dataclass
class Context:
    working_dir: Path
    commands: Commands
    config: Config

    def __init__(self, working_dir: str, config_path: str):
        self.working_dir = Path(working_dir)
        self.config = Config.from_file(config_path)
        self.commands = Commands(cwd=self.working_dir)
