import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from urllib.request import urlretrieve
lazy from pathlib import Path

lazy from build_kernel.utils.commands import Commands


class BaseDownloadTask(ABC):
    @abstractmethod
    def download(self, commands: Commands) -> None:
        pass


@dataclass
class GitDownloadTask(BaseDownloadTask):
    dest: Path
    url: str
    ref: str | None = None
    depth: int = 1

    def download(self, commands: Commands) -> None:
        commands.git_clone(self.url, self.dest, self.ref, self.depth, raise_if_failed=False)


@dataclass
class CurlDownloadTask(BaseDownloadTask):
    dest_file: Path
    url: str

    def download(self, _: Commands) -> None:
        self.dest_file.parent.mkdir(parents=True, exist_ok=True)
        logging.debug(f"Downloading '{self.url}' to '{self.dest_file}'...")
        urlretrieve(self.url, self.dest_file)
