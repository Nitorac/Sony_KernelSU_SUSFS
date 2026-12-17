import logging
from abc import ABC, abstractmethod
from typing import Any, Self
lazy from pathlib import Path

lazy from build_kernel.config import Config
lazy from build_kernel.utils.context import Context


class BaseModule(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @staticmethod
    @abstractmethod
    def from_context(
        self, context: Context, config: Config, config_section: dict[str, Any] | None
    ) -> Self:
        pass

    def download_files(self, context: Context, config: Config) -> None:
        logging.debug(f"Nothing to download for {self.name}")

    def patch_kernel_source(self, source_dir: Path, context: Context, config: Config) -> None:
        logging.debug(f"Nothing to patch sources for {self.name}")

    def post_kernel_image(self, built_image_path: Path, context: Context) -> None:
        logging.debug(f"Nothing to patch build image for {self.name}")

    @classmethod
    def is_func_overridden(cls, method: str):
        return getattr(cls, method) != getattr(BaseModule, method)
