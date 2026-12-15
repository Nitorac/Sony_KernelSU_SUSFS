from dataclasses import dataclass
from typing import override
lazy from collections.abc import Sequence
lazy from pathlib import Path

from build_kernel.addon.base_addon import BaseAddon
lazy from build_kernel.addon.tasks import BaseDownloadTask, GitDownloadTask
lazy from build_kernel.config import Config
lazy from build_kernel.utils.context import Context


@dataclass(frozen=True)
class KernelSourceAddon(BaseAddon):
    dest: Path
    url: str
    ref: str | None

    @override
    @property
    def name(self) -> str:
        return "KernelSource"

    @staticmethod
    def from_config(config: Config) -> KernelSourceAddon:
        return KernelSourceAddon(
            dest=Path(config["source"]["dir"]).resolve(),
            url=config["source"]["url"],
            ref=config["source"].get("ref"),
        )

    @override
    def download_files(self, context: Context) -> Sequence[BaseDownloadTask]:
        return [GitDownloadTask(self.dest, self.url, self.ref)]

    @override
    def patch_kernel_source(self, context: Context) -> None:
        # Nothing to patch, just downloading source without any changes
        pass
