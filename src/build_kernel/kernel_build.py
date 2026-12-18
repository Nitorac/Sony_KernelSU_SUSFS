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
    def from_config(config: Config, source_dir: Path) -> KernelBuild:
        make_args: dict[str, str] = {}
        make_args["O"] = str(config.out_dir)
        make_args["ARCH"] = config.arch
        # ccache
        ccache_section = config.sections["build"].get("ccache")
        if ccache_section is not None and ccache_section["enabled"]:
            make_args["CC"] = ccache_section["cc_wrapper"]
            make_args["CCACHE_MAXSIZE"] = ccache_section["max_size"]
            make_args["CCACHE_COMPRESS"] = str(ccache_section["compress"]).lower()
            make_args["CCACHE_COMPRESSLEVEL"] = str(ccache_section["compress_level"])
            make_args["CCACHE_HARDLINK"] = str(ccache_section["hardlink"]).lower()
            make_args.update(config.additional_make_args)
        return KernelBuild(
            source_dir=source_dir,
            device=config.device,
            procs=config.procs,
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
