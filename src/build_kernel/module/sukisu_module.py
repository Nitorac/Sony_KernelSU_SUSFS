from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast, override

from build_kernel.module.base_module import BaseModule
lazy from build_kernel.config import Config
lazy from build_kernel.module.fetch_defconfig_module import FetchDefconfigModule
lazy from build_kernel.utils.context import Context


@dataclass
class SukiSUModule(BaseModule):
    @override
    @property
    def name(self) -> str:
        return "Install_SukiSU"

    @override
    @staticmethod
    def from_context(
        context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> SukiSUModule:
        return SukiSUModule()

    @override
    def patch_kernel_source(self, source_dir: Path, context: Context, config: Config) -> None:
        context.commands.execute(
            [
                "bash",
                "-c",
                'curl -LSs "https://git.zako.shirkneko.top:20004/shirkneko/SukiSU/raw/branch/main/kernel/setup.sh" | bash -s builtin',
            ],
            cwd=source_dir,
        )

        defconfig_path = (
            source_dir
            / cast("FetchDefconfigModule", context.loaded_modules["defconfig"]).defconfig_rel_path
        )

        with open(defconfig_path, "a") as defconfig:
            defconfig.write("\nCONFIG_KSU=y\n")
