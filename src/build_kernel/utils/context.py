from collections import OrderedDict
from dataclasses import dataclass
lazy from pathlib import Path

from build_kernel.utils.commands import Commands
lazy from build_kernel.module.base_module import BaseModule


@dataclass(init=False)
class Context:
    working_dir: Path
    commands: Commands
    loaded_modules: OrderedDict[str, BaseModule]

    def __init__(self, working_dir: str):
        self.working_dir = Path(working_dir).resolve()
        if not self.working_dir.exists():
            self.working_dir.mkdir(parents=True, exist_ok=True)
        self.commands = Commands(cwd=self.working_dir)
        self.loaded_modules = OrderedDict()

    def load_module(self, key: str, module: BaseModule) -> None:
        if key in self.loaded_modules:
            raise Exception(
                f"Already loaded module with same key: new={module} old={self.loaded_modules[key]}"
            )
        self.loaded_modules[key] = module
