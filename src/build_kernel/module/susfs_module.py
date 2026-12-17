import logging
import re
import shutil
from dataclasses import dataclass
from typing import Any, cast, override
lazy from pathlib import Path

from build_kernel.module.base_module import BaseModule
lazy from build_kernel.config import Config
lazy from build_kernel.module.fetch_defconfig_module import FetchDefconfigModule
lazy from build_kernel.module.kernel_source_module import KernelSourceModule
lazy from build_kernel.utils.context import Context


@dataclass
class SusFSModule(BaseModule):
    local_working_dir: Path

    @override
    @property
    def name(self) -> str:
        return "Install_SUSFS"

    @override
    @staticmethod
    def from_context(
        context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> SusFSModule:
        return SusFSModule(local_working_dir=context.working_dir / "susfs4ksu")

    def find_kernel_version(self, source_dir: Path):
        for file_path in source_dir.glob("build.config.*"):
            with open(file_path, encoding="utf8") as f:
                res = re.search(r"BRANCH=([a-zA-Z0-9\.-]+)", f.read(), re.IGNORECASE)
                if res:
                    return res.group(1)
        raise Exception(
            "Unable to find kernel version in all build.config.* files (no 'BRANCH=' identifier)"
        )

    @override
    def download_files(self, context: Context, config: Config) -> None:
        source_dir = cast("KernelSourceModule", context.loaded_modules["source"]).dir
        kernel_version = self.find_kernel_version(source_dir)

        logging.info(f"Found Kernel version: {kernel_version}")

        context.commands.git_clone(
            url="https://gitlab.com/simonpunk/susfs4ksu",
            dest=self.local_working_dir,
            ref=f"gki-{kernel_version}",
            is_ref_a_branch=True,
            depth=1,
        )

    @override
    def patch_kernel_source(self, source_dir: Path, context: Context, config: Config) -> None:
        kernel_patches = self.local_working_dir / "kernel_patches"
        # Add copy files from susfs to kernel source
        for file in (kernel_patches / "fs").glob("*"):
            shutil.copy(file, source_dir / "fs")
        for file in (kernel_patches / "include" / "linux").glob("*"):
            shutil.copy(file, source_dir / "include" / "linux")

        # Find main susfs patch
        susfs_patch = list(kernel_patches.glob("*_add_susfs_*.patch"))
        if len(susfs_patch) != 1:
            raise Exception(f"Found none or multiple SusFS patches ({susfs_patch}), aborting...")

        # Apply patch in source
        context.commands.execute(["bash", "-c", f"patch -p1 < {susfs_patch[0]}"], cwd=source_dir)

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
                        "CONFIG_KSU_SUSFS_SUS_SU=n",
                        "CONFIG_KSU_SUSFS=y",
                        "CONFIG_KSU_SUSFS_SUS_PATH=y",
                        "CONFIG_KSU_SUSFS_SUS_MOUNT=y",
                        "CONFIG_KSU_SUSFS_AUTO_ADD_SUS_KSU_DEFAULT_MOUNT=y",
                        "CONFIG_KSU_SUSFS_AUTO_ADD_SUS_BIND_MOUNT=y",
                        "CONFIG_KSU_SUSFS_SUS_KSTAT=y",
                        "CONFIG_KSU_SUSFS_SUS_MAP=y",
                        "CONFIG_KSU_SUSFS_TRY_UMOUNT=y",
                        "CONFIG_KSU_SUSFS_AUTO_ADD_TRY_UMOUNT_FOR_BIND_MOUNT=y",
                        "CONFIG_KSU_SUSFS_SPOOF_UNAME=y",
                        "CONFIG_KSU_SUSFS_ENABLE_LOG=y",
                        "CONFIG_KSU_SUSFS_HIDE_KSU_SUSFS_SYMBOLS=y",
                        "CONFIG_KSU_SUSFS_SPOOF_CMDLINE_OR_BOOTCONFIG=y",
                        "CONFIG_KSU_SUSFS_OPEN_REDIRECT=y",
                    ]
                )
            )
