import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self, override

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
    @classmethod
    def from_context(cls, context: Context, config: Config, config_section: dict[str, Any]) -> Self:
        return cls(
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
            "a",
        ) as f:
            f.write(
                "\n"
                + "\n".join(
                    [
                        "CONFIG_LTO_CLANG_FULL=y",
                    ]
                )
            )
        logging.info("Written added params to Kconfig")
