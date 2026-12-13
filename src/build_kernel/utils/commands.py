import logging
import subprocess
import sys
lazy from pathlib import Path


class Commands:
    def __init__(self, cwd: Path = Path(".")):
        self.cwd: Path = cwd

    def git_clone(
        self,
        url: str,
        dest: Path,
        ref: str | None,
        depth: int = 1,
    ) -> None:
        cmd = ["git", "clone"]
        if depth > 0:
            cmd.append(f"--depth={depth}")
        self.__execute(
            [
                *cmd,
                url,
                dest.resolve().as_posix(),
            ]
        )
        if ref:
            self.__execute(["git", "checkout", ref], cwd=dest)

    def __execute(
        self, prog: list[str], raise_if_failed: bool = True, cwd: Path | None = None
    ) -> int:
        logging.info(f"Running process {prog}")
        out = subprocess.run(
            prog,
            cwd=cwd or self.cwd,
            stdout=sys.stdout,
            stderr=sys.stderr,
        )
        if raise_if_failed and out.returncode != 0:
            raise Exception(
                f"Command {prog} has failed with error {out.returncode}, see errors above"
            )
        logging.debug(f"Process {prog} returned with code {out.returncode}")
        return out.returncode
