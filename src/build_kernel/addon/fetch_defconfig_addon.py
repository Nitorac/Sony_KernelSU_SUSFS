import logging
from pathlib import Path
from typing import override
lazy from collections.abc import Sequence

import requests

from build_kernel.addon.base_addon import BaseAddon
lazy from build_kernel.addon.tasks import BaseDownloadTask, CurlDownloadTask
lazy from build_kernel.utils.context import Context


class FetchDefconfigAddon(BaseAddon):
    @override
    @property
    def name(self) -> str:
        return "Fetch_Defconfig"

    def __init__(self, context: Context) -> None:
        self.tmp_cwd: Path = context.working_dir / f"lineageos_{context.config['build']['device']}"
        self.boot_img_path: Path = self.tmp_cwd / "boot.img"

    @override
    def download_files(self, context: Context) -> Sequence[BaseDownloadTask]:
        logging.info("Fetching LineageOS latest boot.img...")
        lineage_resp = requests.get(
            f"https://download.lineageos.org/api/v2/devices/{context.config['build']['device']}/builds"
        )
        lineage_resp.raise_for_status()
        lineage_resp = lineage_resp.json()

        boot_img_url = [
            obj["url"] for obj in lineage_resp[0]["files"] if obj["filename"] == "boot.img"
        ][0]

        logging.info(f"Found LineageOS boot.img: {boot_img_url}")

        return [
            CurlDownloadTask(
                url=boot_img_url,
                dest_file=self.boot_img_path,
            ),
        ]

    @override
    def patch_kernel_source(self, context: Context) -> None:
        with open(
            Path(
                context.config["source"]["dir"],
                "arch",
                context.config["build"]["arch"],
                "configs",
                f"{context.config['build']['device']}_defconfig",
            ),
            "w",
        ) as f:
            _, out, _ = context.commands.execute(
                prog=[
                    context.config["source"]["dir"] / "scripts" / "extract-ikconfig",
                    self.boot_img_path,
                ],
                capture_output=True,
            )
            f.write(out.decode())
        logging.info(f"Written extracted ikconfig to {self.boot_img_path}!")
