import logging
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from build_kernel.utils.utils import dict_merge, resolve_path


@dataclass(init=False)
class Config:
    arch: str
    device: str
    procs: int
    additional_make_args: dict[str, str]
    out_dir: Path
    sections: dict[str, Any]

    @staticmethod
    def __defaults() -> dict[str, Any]:
        return {
            "source": {"dir": "common"},
            "build": {
                "out_dir": "kernel_out",
                "procs": 8,
                "additional-make-args": {},
                "ccache": {
                    "enabled": True,
                    "cc_wrapper": "ccache clang",
                    "max_size": "5G",
                    "compress": True,
                    "compress_level": 1,
                    "hardlink": True,
                },
            },
        }

    @staticmethod
    def from_raw_path(raw_config_path: str, working_dir: Path) -> Config:
        config_path = Path(raw_config_path).resolve()
        logging.info(f"Using config: {config_path}")
        if not config_path.exists():
            raise Exception(f"Unable to find given configuration: {config_path}")
        try:
            with open(config_path, "rb") as f:
                raw_config = tomllib.load(f)
                config = Config()
                merged = dict_merge(Config.__defaults(), raw_config)

                config.arch = merged["build"]["arch"]
                config.device = merged["build"]["device"]
                config.procs = int(merged["build"]["procs"])
                config.out_dir = resolve_path(
                    Path(merged["build"]["out_dir"]),
                    working_dir=working_dir,
                )
                config.additional_make_args = merged["build"]["additional-make-args"]

                config.sections = {k: v for k, v in merged.items() if type(v) is dict}

                logging.debug(f"Read config: {config}")
                return config
        except Exception as e:
            e.add_note(f"Unable to parse given config file: {config_path}")
            raise e
