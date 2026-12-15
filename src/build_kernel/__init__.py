import argparse
import logging
from pathlib import Path
lazy from collections.abc import Sequence

from build_kernel.addon.fetch_defconfig_addon import FetchDefconfigAddon
from build_kernel.config import Config
from build_kernel.kernel.build import KernelBuild
from build_kernel.kernel.source import KernelSourceAddon
from build_kernel.logger import init_logger
from build_kernel.utils.context import Context
lazy from build_kernel.addon.base_addon import BaseAddon


def addons(context: Context) -> Sequence[BaseAddon]:
    res = [
        KernelSourceAddon.from_config(context.config),
        FetchDefconfigAddon(context),
    ]
    return res


def main() -> int:
    # Parse CLI args
    parser = argparse.ArgumentParser(description="Build a Sony kernel following a given config")
    parser.add_argument("config", type=Path, help="The path to the config")
    parser.add_argument(
        "-C", "--directory", type=Path, help="Working directory, '.' if not specified", default="."
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    # Setup logging
    init_logger()

    # Parse config
    config = Config.from_raw_path(args.config, args.directory)
    config.validate()

    # Setup context and parse config
    context = Context(working_dir=args.directory, config=config)

    # Execute each addon in order
    for addon in addons(context):
        logging.info(f"Processing addon: {addon.name}")
        logging.info(f"- Downloading files for {addon.name}:")
        for download_task in addon.download_files(context):
            logging.info(f"-- Processing download {download_task}:")
            download_task.download(context.commands)
        logging.info(f"- Patching kernel source for {addon.name}:")
        logging.info(f"-- Processing patch for {addon.name}:")
        addon.patch_kernel_source(context)

    # Now we have a properly patched kernel, let's build it
    kernel_build = KernelBuild.from_config(config)
    kernel_build.build(context.commands)

    return 0
