import logging
from dataclasses import dataclass
lazy from pathlib import Path

lazy from build_kernel.config import Config
lazy from build_kernel.utils.commands import Commands


@dataclass(frozen=True)
class KernelBuild:
    source_dir: Path
    device: str
    procs: int
    make_args: dict[str, str]

    @staticmethod
    def from_config(config: Config) -> KernelBuild:
        build_config = config["build"]
        make_args: dict[str, str] = {}
        make_args["O"] = build_config["out_dir"]
        make_args["ARCH"] = build_config["arch"]
        # ccache
        if "ccache" in build_config and build_config["ccache"]["enabled"]:
            ccache_config = build_config["ccache"]
            make_args["CC"] = ccache_config["cc_wrapper"]
            make_args["CCACHE_MAXSIZE"] = ccache_config["max_size"]
            make_args["CCACHE_COMPRESS"] = str(ccache_config["compress"]).lower()
            make_args["CCACHE_COMPRESSLEVEL"] = str(ccache_config["compress_level"])
            make_args["CCACHE_HARDLINK"] = str(ccache_config["hardlink"]).lower()
        if "add-custom-env" in build_config:
            make_args.update(build_config["add-custom-env"])
        return KernelBuild(
            source_dir=Path(config["source"]["dir"]).resolve(),
            device=config["build"]["device"],
            procs=config["build"]["procs"],
            make_args=make_args,
        )

    def build(self, commands: Commands) -> None:
        logging.info(f"Build configuration for {self.device}...")
        commands.make(
            target=f"{self.device}_defconfig",
            cwd=self.source_dir,
            procs=self.procs,
            make_args=self.make_args,
        )
        logging.info("Prepare compilation...")
        commands.make(
            target="prepare",
            cwd=self.source_dir,
            procs=self.procs,
            make_args=self.make_args,
        )
        logging.info("Launch compilation...")
        commands.make(
            target="",
            cwd=self.source_dir,
            procs=self.procs,
            make_args=self.make_args,
        )
