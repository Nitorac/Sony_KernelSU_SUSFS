from dataclasses import dataclass
from typing import Any, override
lazy from pathlib import Path

from build_kernel.module.base_module import BaseModule
from build_kernel.utils.utils import resolve_path
lazy from build_kernel.config import Config
lazy from build_kernel.utils.context import Context


@dataclass()
class KernelSourceModule(BaseModule):
    dir: Path
    url: str
    ref: str | None
    depth: int

    @override
    @property
    def name(self) -> str:
        return "Fetch_Kernel_Sources"

    @override
    @staticmethod
    def from_context(
        context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> KernelSourceModule:
        # Resolve source dirto an absolute path
        return KernelSourceModule(
            dir=resolve_path(
                Path(config_section["dir"]),
                working_dir=context.working_dir,
            ),
            url=config_section["url"],
            ref=config_section.get("ref"),
            depth=config_section.get("depth", 1),
        )

    @override
    def download_files(self, context: Context, config: Config) -> None:
        context.commands.git_clone(
            self.url,
            self.dir,
            self.ref,
            self.depth,
            raise_if_failed=False,
        )
