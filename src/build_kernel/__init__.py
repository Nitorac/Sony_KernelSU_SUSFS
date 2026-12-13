import argparse
import logging
from pathlib import Path

from build_kernel.logger import init_logger
from build_kernel.utils.context import Context


def download_files(context: Context) -> None:
    # Kernel source
    source = context.config.source
    context.commands.git_clone(url=source.url, dest=source.dir, ref=source.ref)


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

    # Setup context
    context = Context(working_dir=args.directory, config_path=args.config)

    # Starting the work
    logging.info("----------------------")
    logging.info("|   Download files   |")
    logging.info("----------------------")
    logging.info("")

    download_files(context)

    return 0
