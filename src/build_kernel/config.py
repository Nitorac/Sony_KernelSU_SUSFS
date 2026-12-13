import tomllib
from dataclasses import dataclass
from pathlib import Path

from build_kernel.kernel.source import KernelSource


@dataclass(frozen=True)
class Config:
    dest_path: Path
    source: KernelSource

    @staticmethod
    def from_file(path: str) -> Config:
        if not (config_path := Path(path).resolve()).exists():
            raise Exception(f"Unable to find given configuration: {config_path}")
        try:
            with open(config_path, "rb") as f:
                parsed = tomllib.load(f)

            # Validation
            if "source" not in parsed:
                raise Exception("No section 'source' found in config.toml")

            return Config(
                dest_path=Path(parsed["dest_path"]),
                source=KernelSource.from_dict(parsed["source"]),
            )
        except Exception as e:
            e.add_note(f"Unable to parse given config file: {config_path}")
            raise e
