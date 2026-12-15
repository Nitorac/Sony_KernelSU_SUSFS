from abc import ABC, abstractmethod
lazy from collections.abc import Sequence

lazy from build_kernel.addon.tasks import BaseDownloadTask
lazy from build_kernel.utils.context import Context


class BaseAddon(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def download_files(self, context: Context) -> Sequence[BaseDownloadTask]:
        pass

    @abstractmethod
    def patch_kernel_source(self, context: Context) -> None:
        pass
