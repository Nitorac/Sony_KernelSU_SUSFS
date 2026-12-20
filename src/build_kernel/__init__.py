import argparse
import logging
from pathlib import Path
from typing import cast

from build_kernel.config import Config
from build_kernel.kernel_build import KernelBuild
from build_kernel.logger import init_logger
from build_kernel.module.fetch_defconfig_module import FetchDefconfigModule
from build_kernel.module.kconfig_module import KconfigModule
from build_kernel.module.kernel_source_module import KernelSourceModule
from build_kernel.module.kpm_module import KpmModule
from build_kernel.module.sukisu_module import SukiSUModule
from build_kernel.module.susfs_module import SusFSModule
from build_kernel.utils.context import Context
lazy from build_kernel.module.base_module import BaseModule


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

    context = Context(working_dir=args.directory)

    # Instantiate all wanted modules
    wanted_modules: dict[str, type[BaseModule]] = {
        "source": KernelSourceModule,
        "defconfig": FetchDefconfigModule,
        "sukisu": SukiSUModule,
        "susfs": SusFSModule,
        # "kpm": KpmModule,
        "kconfig": KconfigModule,
    }

    for key, module_class in wanted_modules.items():
        context.load_module(
            key, module_class.from_context(context, config, config.sections.get(key, {}))
        )

    # Execute each module in order
    for module in context.loaded_modules.values():
        if module.is_func_overridden("download_files") or module.is_func_overridden(
            "patch_kernel_source"
        ):
            logging.info(f"Preprocessing module: {module.name}")
        if module.is_func_overridden("download_files"):
            logging.info(f"- Downloading files for {module.name}:")
            module.download_files(
                context,
                config,
            )
        if module.is_func_overridden("patch_kernel_source"):
            logging.info(f"- Patching kernel source for {module.name}:")
            module.patch_kernel_source(
                cast("KernelSourceModule", context.loaded_modules["source"]).dir,
                context,
                config,
            )

    # Now we have a properly patched kernel, let's build it
    kernel_build = KernelBuild.from_config(
        config, cast("KernelSourceModule", context.loaded_modules["source"]).dir
    )
    kernel_build.build(context.commands)

    built_image_path = config.out_dir / "arch" / config.arch / "boot" / "Image"
    if not built_image_path.exists():
        raise Exception(
            f"Final image not found at path '{built_image_path}', investigate for errors..."
        )

    for module in context.loaded_modules.values():
        if module.is_func_overridden("post_kernel_image"):
            logging.info(f"Postprocessing module: {module.name}")
            logging.info(f"- Patching built image for {module.name}:")
            module.post_kernel_image(
                built_image_path,
                context,
            )

    logging.info("All done !")
    return 0
