import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self, override

import requests

from build_kernel.module.base_module import BaseModule
from build_kernel.utils.utils import http_download
lazy from build_kernel.config import Config
lazy from build_kernel.utils.context import Context


@dataclass
class FetchDefconfigModule(BaseModule):
    local_working_dir: Path
    boot_image_path: Path
    defconfig_rel_path: Path

    @override
    @property
    def name(self) -> str:
        return "Fetch_Device_Defconfig"

    @override
    @classmethod
    def from_context(cls, context: Context, config: Config, config_section: dict[str, Any]) -> Self:
        local_working_dir = context.working_dir / f"lineageos_{config.device}"
        return cls(
            local_working_dir=local_working_dir,
            boot_image_path=local_working_dir / "boot.img",
            defconfig_rel_path=Path("arch", config.arch, "configs", f"{config.device}_defconfig"),
        )

    @override
    def download_files(self, context: Context, config: Config) -> None:
        logging.info("Fetching LineageOS latest boot.img...")
        lineage_resp = requests.get(
            f"https://download.lineageos.org/api/v2/devices/{config.device}/builds"
        )
        lineage_resp.raise_for_status()
        lineage_resp = lineage_resp.json()

        boot_img_url = [
            obj["url"] for obj in lineage_resp[0]["files"] if obj["filename"] == "boot.img"
        ][0]

        logging.info(f"Found LineageOS boot.img: {boot_img_url}")

        http_download(
            url=boot_img_url,
            dest_file=self.boot_image_path,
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
            _, stdout, _ = context.commands.execute(
                prog=[
                    source_dir / "scripts" / "extract-ikconfig",
                    self.boot_image_path,
                ],
                capture_output=True,
            )
            if not stdout:
                raise Exception("ikconfig exitcode is ok but returned nothing")
            f.write(stdout)
        logging.info(f"Written extracted ikconfig to {self.boot_image_path}!")
