from dataclasses import dataclass
lazy from pathlib import Path


@dataclass(frozen=True)
class KernelSource:
    dir: Path
    url: str
    ref: str | None

    @staticmethod
    def from_dict(section: dict[str, str]) -> KernelSource:
        return KernelSource(
            dir=Path(section.get("dir", "common")), url=section["url"], ref=section.get("ref")
        )
