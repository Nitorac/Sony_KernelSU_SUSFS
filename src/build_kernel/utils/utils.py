import logging
import re
from typing import Any
from urllib.request import urlretrieve
lazy from pathlib import Path


def resolve_path(path: Path, working_dir: Path) -> Path:
    return (path if path.is_absolute() else working_dir / path).resolve()


def dict_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = dict_merge(result[key], value)
        else:
            result[key] = value
    return result


def find_kernel_version(source_dir: Path) -> str:
    for file_path in source_dir.glob("build.config.*"):
        with open(file_path, encoding="utf8") as f:
            res = re.search(r"BRANCH=([a-zA-Z0-9\.-]+)", f.read(), re.IGNORECASE)
            if res:
                return res.group(1)
    raise Exception(
        "Unable to find kernel version in all build.config.* files (no 'BRANCH=' identifier)"
    )


def http_download(
    url: str,
    dest_file: Path,
) -> None:
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    logging.debug(f"Downloading '{url}' to '{dest_file}'...")
    urlretrieve(url, dest_file)
