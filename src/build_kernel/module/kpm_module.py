from dataclasses import dataclass
from typing import Any, cast, override
lazy from pathlib import Path

from build_kernel.module.base_module import BaseModule
from build_kernel.utils.utils import http_download
lazy from build_kernel.config import Config
lazy from build_kernel.module.fetch_defconfig_module import FetchDefconfigModule
lazy from build_kernel.utils.context import Context

KPM_BASE_URL = "https://codeberg.org/ShirkNeko/SukiSU_KernelPatch_patch/releases/download/kpm-ci"
# Key used by SukiSU Nova
KPM_SIGNING_KEY = "123"


@dataclass
class KpmModule(BaseModule):
    local_working_dir: Path
    kpmimg_file: Path
    kptools_file: Path

    @override
    @property
    def name(self) -> str:
        return "Install_KPM"

    @override
    @staticmethod
    def from_context(
        context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> KpmModule:
        cwd = context.working_dir / "kpm-patch"
        return KpmModule(
            local_working_dir=cwd,
            kpmimg_file=cwd / "kpimg",
            kptools_file=cwd / "kptools-linux",
        )

    @override
    def download_files(self, context: Context, config: Config) -> None:
        http_download(KPM_BASE_URL + "/kpimg", self.kpmimg_file)
        http_download(KPM_BASE_URL + "/kptools-linux", self.kptools_file)
        context.commands.execute(["chmod", "+x", self.kptools_file])

    @override
    def patch_kernel_source(self, source_dir: Path, context: Context, config: Config) -> None:
        # Add config to defconfig
        defconfig_path = (
            source_dir
            / cast("FetchDefconfigModule", context.loaded_modules["defconfig"]).defconfig_rel_path
        )

        with open(defconfig_path, "a") as defconfig:
            defconfig.write(
                "\n"
                + "\n".join(
                    [
                        "CONFIG_KALLSYMS=y",
                        "CONFIG_KALLSYMS_ALL=y",
                        "CONFIG_KPM=y",
                    ]
                )
            )

    @override
    def post_kernel_image(self, built_image_path: Path, context: Context) -> None:
        original_image = built_image_path.rename(
            built_image_path.parent / (built_image_path.name + ".without-kpm")
        )
        context.commands.execute(
            [
                self.kptools_file,
                "-p",
                "-s",
                KPM_SIGNING_KEY,
                "-i",
                original_image,
                "-k",
                self.kpmimg_file,
                "-o",
                built_image_path,
            ]
        )
