import logging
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


def http_download(
    url: str,
    dest_file: Path,
) -> None:
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    logging.debug(f"Downloading '{url}' to '{dest_file}'...")
    urlretrieve(url, dest_file)
