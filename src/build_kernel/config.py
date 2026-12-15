import logging
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from build_kernel.utils.utils import dict_merge, resolve_path


@dataclass(init=False)
class Config:
    __inner: dict[str, Any]

    @staticmethod
    def __defaults() -> dict[str, Any]:
        return {
            "source": {"dir": "common"},
            "build": {
                "out_dir": "kernel_out",
                "procs": 8,
                "add-custom-env": {},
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

    def validate(self) -> None:
        build_config = self.__inner["build"]
        source_config = self.__inner["source"]
        if "arch" not in build_config:
            raise Exception("Missing 'arch' in section 'build' from TOML config")
        if "device" not in build_config:
            raise Exception("Missing 'device' in section 'build' from TOML config")
        if "url" not in source_config:
            raise Exception("Missing 'url' in section 'source' from TOML config")

    @staticmethod
    def from_raw_path(raw_config_path: str, working_dir: Path) -> Config:
        config_path = Path(raw_config_path).resolve()
        logging.info(f"Using config: {config_path}")
        if not config_path.exists():
            raise Exception(f"Unable to find given configuration: {config_path}")
        try:
            with open(config_path, "rb") as f:
                config = tomllib.load(f)
                res = Config()
                res.__inner = dict_merge(Config.__defaults(), config)

                # Edit paths with current working directory
                res.__inner["source"]["dir"] = resolve_path(
                    Path(res.__inner["source"]["dir"]), working_dir
                )
                res.__inner["build"]["out_dir"] = resolve_path(
                    Path(res.__inner["build"]["out_dir"]), working_dir
                )

                logging.debug(f"Read config: {res.__inner}")
                return res
        except Exception as e:
            e.add_note(f"Unable to parse given config file: {config_path}")
            raise e

    # Ignore return type here because the inner dict is already Any
    def __getitem__(self, item) -> Any:  # type: ignore[no-untyped-def]
        return self.__inner[item]
