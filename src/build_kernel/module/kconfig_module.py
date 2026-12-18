import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, override

from build_kernel.module.base_module import BaseModule
lazy from build_kernel.config import Config
lazy from build_kernel.utils.context import Context


@dataclass
class KconfigModule(BaseModule):
    defconfig_rel_path: Path

    @override
    @property
    def name(self) -> str:
        return "Configure_Kconfig"

    @override
    @staticmethod
    def from_context(
        context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> KconfigModule:
        return KconfigModule(
            defconfig_rel_path=Path("arch", config.arch, "configs", f"{config.device}_defconfig"),
        )

    @override
    def patch_kernel_source(self, source_dir: Path, context: Context, config: Config) -> None:
        with open(
            Path(
                source_dir,
                "arch",
                config.arch,
                "configs",
                f"{config.device}_defconfig",
            ),
            "w",
        ) as f:
            f.write(
                "\n"
                + "\n".join(
                    [
                        "",
                    ]
                )
            )
        logging.info("Written added params to Kconfig")
